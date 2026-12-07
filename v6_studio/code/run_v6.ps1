param(
  [Parameter(Mandatory=$true)][string]$Video,
  [ValidateSet("gates","still","sheet","preview","full","build")][string]$Mode = "gates",
  [ValidateSet("lite","full")][string]$Look = "lite",
  [int]$Frame = 0,
  [switch]$SafeZone
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$env:VIDEO = $Video
$env:REMOTION_LOOK = $Look

$pyExe = Join-Path $PSScriptRoot "..\..\pipeline\.venv\Scripts\python.exe"
if (!(Test-Path $pyExe)) { $pyExe = "python" }

if ($Mode -eq "build") {
  Write-Host "== SCRIPT GATE ($Video) ==" -ForegroundColor Cyan
  & $pyExe src/engine/tools/script_gate.py $Video
  if ($LASTEXITCODE -ne 0) { Write-Host "SCRIPT GATE FAILED. Fix before building audio/rendering." -ForegroundColor Red; exit 1 }
  Write-Host "== AUDIO ENGINE + QC ($Video) ==" -ForegroundColor Cyan
  & $pyExe src/engine/tools/audio_engine.py $Video
  if ($LASTEXITCODE -ne 0) { Write-Host "AUDIO ENGINE / QC FAILED." -ForegroundColor Red; exit 1 }
}

Write-Host "== GATES ($Video) ==" -ForegroundColor Cyan
npx tsx --tsconfig "src/videos/$Video/tsconfig.json" src/engine/check/gates.ts
if ($LASTEXITCODE -ne 0) { Write-Host "GATES FAILED. Fix before rendering." -ForegroundColor Red; exit 1 }
$pfArgs = @("src/engine/tools/preflight.py", $Video)
if ($Mode -eq "preview" -or $Mode -eq "full" -or $Mode -eq "build") { $pfArgs += "--require-audio" }
& $pyExe @pfArgs
if ($LASTEXITCODE -ne 0) { Write-Host "PREFLIGHT FAILED. Fix before rendering." -ForegroundColor Red; exit 1 }
if ($Mode -eq "gates") { Write-Host "GATES PASSED." -ForegroundColor Green; exit 0 }

if (!(Test-Path "out")) { New-Item -ItemType Directory -Path "out" | Out-Null }

function Next-VersionPath([string]$base, [string]$ext) {
  $v = 1
  while (Test-Path ("out/{0}_v{1}.{2}" -f $base, $v, $ext)) { $v++ }
  return ("out/{0}_v{1}.{2}" -f $base, $v, $ext)
}

if ($Mode -eq "still") {
  $out = Next-VersionPath ("{0}_{1}_f{2}" -f $Video, $Look, $Frame) "png"
  Write-Host "== STILL $out ==" -ForegroundColor Cyan
  npx remotion still src/index.ts Preview $out --frame=$Frame --gl=angle
} elseif ($Mode -eq "sheet" -or $Mode -eq "build") {
  $out = Next-VersionPath ("{0}_{1}_sheet" -f $Video, $Look) "png"
  $tmp = "out/_sheet_tmp"
  if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
  New-Item -ItemType Directory -Path $tmp | Out-Null
  $tl = Get-Content "src/videos/$Video/timeline.ts" -Raw
  $m = [regex]::Match($tl, 'SHOT_START:[^=]+=\s*(\{[^\}]+\})')
  $json = $m.Groups[1].Value | ConvertFrom-Json
  $oldTotalMatch = [regex]::Match($tl, 'OLD_TOTAL\s*=\s*(\d+)')
  $oldTotal = if ($oldTotalMatch.Success) { [int]$oldTotalMatch.Groups[1].Value } else { 1800 }
  $beats = @($json.PSObject.Properties)

  $tiles = @()
  $tiles += [PSCustomObject]@{ Label = "f0 $($beats[0].Name)"; Frame = 0 }
  for ($i = 0; $i -lt $beats.Count; $i++) {
    $bStart = [int]$beats[$i].Value
    $bEnd = if ($i + 1 -lt $beats.Count) { [int]$beats[$i + 1].Value } else { $oldTotal }
    $mid = [int][Math]::Floor(($bStart + $bEnd) / 2)
    $tiles += [PSCustomObject]@{ Label = "$($beats[$i].Name) f$mid"; Frame = $mid }
  }

  $fontPath = Join-Path $env:WINDIR 'Fonts\arialbd.ttf'
  $ffFont = ($fontPath -replace '\\','/' -replace ':','\:')
  $szFilters = ""
  if ($SafeZone -or $Mode -eq "build") {
    $szFilters = ",drawbox=x=0:y=0:w=iw:h=ih*0.10:color=red@0.28:t=fill,drawbox=x=0:y=ih*0.78:w=iw:h=ih*0.22:color=red@0.28:t=fill,drawbox=x=iw*0.85:y=ih*0.10:w=iw*0.15:h=ih*0.68:color=red@0.28:t=fill"
  }

  $idx = 0
  foreach ($tile in $tiles) {
    $rawPng = "{0}/r{1:D2}.png" -f $tmp, $idx
    $tilePng = "{0}/s{1:D2}.png" -f $tmp, $idx
    Write-Host ("  [{0}] frame {1} -> {2}" -f $tile.Label, $tile.Frame, $tilePng)
    npx remotion still src/index.ts Preview $rawPng --frame=$($tile.Frame) --gl=angle | Out-Null
    $vf = "scale=360:640${szFilters},drawtext=fontfile='${ffFont}':text='$($tile.Label)':x=8:y=8:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=5"
    cmd /c "ffmpeg -loglevel error -y -i $rawPng -vf ""$vf"" $tilePng"
    if ($LASTEXITCODE -ne 0) { throw "ffmpeg failed on tile $idx" }
    $idx++
  }
  $cols = [Math]::Min(5, $idx)
  $rows = [Math]::Ceiling($idx / 5.0)
  cmd /c "ffmpeg -loglevel error -y -i $tmp/s%02d.png -vf tile=${cols}x${rows} $out"
  $endFr = $oldTotal - 2
  if ($endFr -gt 0) {
    $seam = Next-VersionPath ("{0}_{1}_loop_seam" -f $Video, $Look) "png"
    npx remotion still src/index.ts Preview "$tmp/f0.png" --frame=0 --gl=angle | Out-Null
    npx remotion still src/index.ts Preview "$tmp/fend.png" --frame=$endFr --gl=angle | Out-Null
    cmd /c "ffmpeg -loglevel error -y -i $tmp/fend.png -i $tmp/f0.png -filter_complex hstack=inputs=2 $seam"
    Write-Host "LOOP SEAM: $seam" -ForegroundColor Green
  }
  npx remotion still src/index.ts Preview "$tmp/r15.png" --frame=15 --gl=angle | Out-Null
  $qcArgs = @("src/engine/tools/pixel_qc.py", "$tmp/r00.png", "$tmp/r15.png")
  if ($Video -match '^0[1-6]_') { $qcArgs += "--legacy" }
  & $pyExe @qcArgs
  if ($LASTEXITCODE -ne 0) { Write-Host "PIXEL QC FAILED." -ForegroundColor Red; Remove-Item -Recurse -Force $tmp; exit 1 }
  if ($Mode -eq "build") {
    & $pyExe src/engine/tools/write_meta.py $Video
    if ($LASTEXITCODE -ne 0) { Write-Host "WRITE META FAILED." -ForegroundColor Red; Remove-Item -Recurse -Force $tmp; exit 1 }
  }
  Remove-Item -Recurse -Force $tmp
} elseif ($Mode -eq "preview") {
  $out = Next-VersionPath ("{0}_{1}_preview" -f $Video, $Look) "mp4"
  Write-Host "== PREVIEW $out ==" -ForegroundColor Cyan
  npx remotion render src/index.ts Preview $out --gl=angle --concurrency=4 --codec h264
} elseif ($Mode -eq "full") {
  $out = Next-VersionPath ("{0}_{1}_1080p" -f $Video, $Look) "mp4"
  Write-Host "== FULL 1080p $out ==" -ForegroundColor Cyan
  npx remotion render src/index.ts Video $out --gl=angle --concurrency=4 --codec h264
}
if ($LASTEXITCODE -eq 0) { Write-Host "SAVED: $out" -ForegroundColor Green }