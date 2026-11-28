# Thin wrapper delegating to pipeline\analytics\run_weekly.ps1
& "$PSScriptRoot\pipeline\analytics\run_weekly.ps1" @args
exit $LASTEXITCODE
