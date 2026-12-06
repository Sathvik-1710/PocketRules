param(
  [Parameter(Mandatory=$true)][string]$Video,
  [ValidateSet("gates","still","sheet","preview","full")][string]$Mode = "gates",
  [ValidateSet("lite","full")][string]$Look = "lite",
  [int]$Frame = 0
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$env:VIDEO = $Video
$env:REMOTION_LOOK = $Look

Write-Host "== GATES ($Video) ==" -ForegroundColor Cyan
npx tsx --tsconfig "src/videos/$Video/tsconfig.json" src/engine/check/gates.ts
if ($LASTEXITCODE -ne 0) { Write-Host "GATES FAILED. Fix before rendering." -ForegroundColor Red; exit 1 }
$pfArgs = @("src/engine/tools/preflight.py", $Video)
if ($Mode -eq "preview" -or $Mode -eq "full") { $pfArgs += "--require-audio" }
python @pfArgs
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
} elseif ($Mode -eq "sheet") {
  $out = Next-VersionPath ("{0}_{1}_sheet" -f $Video, $Look) "png"
  $tmp = "out/_sheet_tmp"
  if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
  New-Item -ItemType Directory -Path $tmp | Out-Null
  $tl = Get-Content "src/videos/$Video/timeline.ts" -Raw
  $m = [regex]::Match($tl, 'SHOT_START:[^=]+=\s*(\{[^\}]+\})')
  $json = $m.Groups[1].Value | ConvertFrom-Json
  $idx = 0
  foreach ($prop in $json.PSObject.Properties) {
    $fr = [int]$prop.Value + 30
    $fpng = "{0}/s{1:D2}.png" -f $tmp, $idx
    Write-Host ("  [{0}] frame {1} -> {2}" -f $prop.Name, $fr, $fpng)
    npx remotion still src/index.ts Preview $fpng --frame=$fr --gl=angle | Out-Null
    $idx++
  }
  $cols = [Math]::Min(5, $idx)
  $rows = [Math]::Ceiling($idx / 5.0)
  cmd /c "ffmpeg -loglevel error -y -i $tmp/s%02d.png -vf scale=270:480,tile=${cols}x${rows} $out"
  $endFr = [int]([regex]::Match($tl, 'OLD_TOTAL\s*=\s*(\d+)').Groups[1].Value) - 2
  if ($endFr -gt 0) {
    $seam = Next-VersionPath ("{0}_{1}_loop_seam" -f $Video, $Look) "png"
    npx remotion still src/index.ts Preview "$tmp/f0.png" --frame=0 --gl=angle | Out-Null
    npx remotion still src/index.ts Preview "$tmp/fend.png" --frame=$endFr --gl=angle | Out-Null
    cmd /c "ffmpeg -loglevel error -y -i $tmp/fend.png -i $tmp/f0.png -filter_complex hstack=inputs=2 $seam"
    Write-Host "LOOP SEAM: $seam" -ForegroundColor Green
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