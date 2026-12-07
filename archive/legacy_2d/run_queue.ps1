# Pocket Rules — T19 Batch Queue Runner
# Usage:
#   .\run_queue.ps1
#   .\run_queue.ps1 -ContinueOnFail
#   .\run_queue.ps1 -Tts kokoro -TimeoutSec 420
param(
    [switch]$ContinueOnFail,
    [ValidateSet("", "auto", "edge", "kokoro")]
    [string]$Tts = "",
    [int]$TimeoutSec = 420,
    [string]$QueueDir = "",
    [string]$RendersDir = ""
)

$ErrorActionPreference = "Stop"
$ROOT = "D:\Roshan\PocketRules"
$PY = Join-Path $ROOT "pipeline\.venv\Scripts\python.exe"
$RUNNER = Join-Path $ROOT "pipeline\queue_runner.py"

$pyArgs = @($RUNNER, "--timeout-sec", "$TimeoutSec")
if ($ContinueOnFail) { $pyArgs += "--continue-on-fail" }
if ($Tts) { $pyArgs += @("--tts", $Tts) }
if ($QueueDir) { $pyArgs += @("--queue-dir", $QueueDir) }
if ($RendersDir) { $pyArgs += @("--renders-dir", $RendersDir) }

& $PY @pyArgs
exit $LASTEXITCODE
