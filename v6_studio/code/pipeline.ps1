param(
  [Parameter(Mandatory=$true)][string]$Video,
  [ValidateSet("vector-mg","host-overlay","three-d-animation")][string]$Pipeline = "three-d-animation",
  [string]$Provider = "edge",
  [string]$Voice = "en-US-AndrewNeural",
  [string]$Music = "",
  [switch]$Full,
  [switch]$TestOnly
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "== STAGE 0: SCRIPT GATE ($Video) ==" -ForegroundColor Cyan
python "$PSScriptRoot\src\engine\tools\script_gate.py" $Video
if ($LASTEXITCODE -ne 0) { exit 1 }

Write-Host "== STAGE 1: BROADCAST AUDIO ($Video) ==" -ForegroundColor Cyan
python "$PSScriptRoot\src\engine\tools\audio_engine.py" $Video $Provider $Voice $Music
if ($LASTEXITCODE -ne 0) { exit 1 }

if ($Pipeline -eq "three-d-animation") {
  Write-Host "== STAGE 2: SELF-HEALING GATES ($Video) ==" -ForegroundColor Cyan
  python "$PSScriptRoot\src\engine\tools\auto_heal.py" $Video
  if ($LASTEXITCODE -ne 0) { exit 1 }

  Write-Host "== STAGE 3: CONTACT SHEET ($Video) ==" -ForegroundColor Cyan
  & "$PSScriptRoot\run_v6.ps1" -Video $Video -Mode sheet -Look lite
  if ($LASTEXITCODE -ne 0) { exit 1 }
}
elseif ($Pipeline -eq "vector-mg") {
  Write-Host "== STAGE 2: VECTOR MG BEAT GENERATION & VIRAL AUDIT ($Video) ==" -ForegroundColor Cyan
  npx tsx "$PSScriptRoot\src\engine\pipelines\vector-mg\test-silent-trader.ts" 2>&1 | Out-Host
  if ($LASTEXITCODE -ne 0) { exit 1 }

  Write-Host "== STAGE 3: VECTOR MG CONTACT SHEET ($Video) ==" -ForegroundColor Cyan
  Write-Host "Vector MG contact sheet not yet implemented - skipping to render" -ForegroundColor Yellow
}
elseif ($Pipeline -eq "host-overlay") {
  Write-Host "== STAGE 2: HOST+OVERLAY BEAT GENERATION & VIRAL AUDIT ($Video) ==" -ForegroundColor Cyan
  npx tsx "$PSScriptRoot\src\engine\pipelines\host-overlay\test-silent-trader.ts" 2>&1 | Out-Host
  if ($LASTEXITCODE -ne 0) { exit 1 }

  Write-Host "== STAGE 3: HOST+OVERLAY CONTACT SHEET ($Video) ==" -ForegroundColor Cyan
  Write-Host "Host+Overlay contact sheet not yet implemented - skipping to render" -ForegroundColor Yellow
}

if ($TestOnly) {
  Write-Host "TEST MODE: Stopping after beat generation and viral audit." -ForegroundColor Yellow
  exit 0
}

if ($Full) {
  Write-Host "== STAGE 4: 1080p RENDER ($Video) via $Pipeline ==" -ForegroundColor Green
  
  if ($Pipeline -eq "three-d-animation") {
    & "$PSScriptRoot\run_v6.ps1" -Video $Video -Mode full -Look lite
  }
  elseif ($Pipeline -eq "vector-mg") {
    npx tsx "$PSScriptRoot\src\engine\pipelines\vector-mg\render-silent-trader.ts" 2>&1 | Out-Host
  }
  elseif ($Pipeline -eq "host-overlay") {
    npx tsx "$PSScriptRoot\src\engine\pipelines\host-overlay\render-silent-trader.ts" 2>&1 | Out-Host
  }
  elseif ($Pipeline -eq "three-d-animation") {
    npx tsx "$PSScriptRoot\src\engine\pipelines\three-d-animation\render-silent-trader.ts" 2>&1 | Out-Host
  }
  
  if ($LASTEXITCODE -ne 0) { exit 1 }
} else {
  Write-Host "STOPPED AFTER CONTACT SHEET. Pass Mute-Test Critic & Human-Ear Audio Check, then re-run with -Full." -ForegroundColor Yellow
}