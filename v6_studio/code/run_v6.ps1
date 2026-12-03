param(
  [Parameter(Mandatory=$true)][string]$Video,
  [ValidateSet("gates","still","preview","full")][string]$Mode = "gates",
  [ValidateSet("lite","full")][string]$Look = "full",
  [int]$Frame = 0
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$env:VIDEO = $Video
$env:REMOTION_LOOK = $Look

Write-Host "== GATES ($Video) ==" -ForegroundColor Cyan
npx tsx --tsconfig "src/videos/$Video/tsconfig.json" src/engine/check/gates.ts
if ($LASTEXITCODE -ne 0) { Write-Host "GATES FAILED. Fix before rendering." -ForegroundColor Red; exit 1 }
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
  npx remotion still src/index.ts Preview $out --frame=$Frame
} elseif ($Mode -eq "preview") {
  $out = Next-VersionPath ("{0}_{1}_preview" -f $Video, $Look) "mp4"
  Write-Host "== PREVIEW $out ==" -ForegroundColor Cyan
  npx remotion render src/index.ts Preview $out --codec h264 --concurrency=2
} elseif ($Mode -eq "full") {
  $out = Next-VersionPath ("{0}_{1}_1080p" -f $Video, $Look) "mp4"
  Write-Host "== FULL 1080p $out ==" -ForegroundColor Cyan
  npx remotion render src/index.ts Video $out --codec h264 --concurrency=2
}
if ($LASTEXITCODE -eq 0) { Write-Host "SAVED: $out" -ForegroundColor Green }