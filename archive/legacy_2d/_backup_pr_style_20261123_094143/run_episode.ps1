param(
    [switch]$SkipScriptGate,
    [switch]$Draft
)

$ErrorActionPreference = "Stop"
$ROOT = "D:\Roshan\PocketRules"
$PIPE = Join-Path $ROOT "pipeline"
$VENV_PY = Join-Path $PIPE ".venv\Scripts\python.exe"
$OUT_DIR = Join-Path $ROOT "renders"
$OUT_MP4 = Join-Path $OUT_DIR "out.mp4"

Set-Location $ROOT
$env:PYTHONUTF8 = "1"
if (-not $env:CHROME) {
    $env:CHROME = "C:\Program Files\Google\Chrome\Application\chrome.exe"
}

Write-Host "=== 1. SCRIPT STAGE ===" -ForegroundColor Cyan
Set-Location $PIPE
if (-not $SkipScriptGate -and (Test-Path ".\run_script_stage.py")) {
    & $VENV_PY ".\run_script_stage.py"
}
if (Test-Path ".\build_script.py") {
    & $VENV_PY ".\build_script.py"
}

Write-Host "=== 2. AUDIO & WORD TIMINGS ===" -ForegroundColor Cyan
if (Test-Path ".\build_audio.py") {
    & $VENV_PY ".\build_audio.py"
}

Write-Host "=== 3. CONTEXT PROPS MANIFEST ===" -ForegroundColor Cyan
if (Test-Path ".\fetch_props.py") {
    & $VENV_PY ".\fetch_props.py"
}

Write-Host "=== 4. CUES, MIX & VIDEO RENDER ===" -ForegroundColor Cyan
Set-Location $ROOT
New-Item -ItemType Directory -Force -Path $OUT_DIR | Out-Null
node "tools\capture.mjs" cues

if (Test-Path "tools\mix.py") {
    & $VENV_PY "tools\mix.py" "."
}

if (Test-Path "tools\capture.mjs") {
    if ($Draft) {
        node "tools\capture.mjs" video $OUT_MP4 --draft
    } else {
        node "tools\capture.mjs" video $OUT_MP4
    }
}

Write-Host "=== DONE: $OUT_MP4 ===" -ForegroundColor Green
