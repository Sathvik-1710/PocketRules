param([switch]$DryRun)

$ErrorActionPreference = "Stop"
$ROOT = "D:\Roshan\PocketRules"
$PY = Join-Path $ROOT "pipeline\.venv\Scripts\python.exe"
$LOG = Join-Path $ROOT "pipeline\analytics\logs\meta_schedule.log"

Set-Location $ROOT
$env:PYTHONUTF8 = "1"
New-Item -ItemType Directory -Force -Path (Split-Path $LOG) | Out-Null

$ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss IST"
$argsList = @("tools\meta_upload.py", "--run-due")
if ($DryRun) { $argsList += "--dry-run" }

$out = & $PY @argsList 2>&1 | ForEach-Object { "$_" }
$code = $LASTEXITCODE
"[$ts] (exit=$code) $($out -join ' | ')" | Add-Content -Path $LOG -Encoding UTF8
$out | Write-Host
exit $code
