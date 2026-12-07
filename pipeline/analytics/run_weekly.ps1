# pipeline\analytics\run_weekly.ps1 — Pocket Rules weekly analytics chain
# Safe to run any time; continues if any platform step fails; non-zero only on fatal config error.
# Mock mode writes strictly to data\mock\ and never modifies live data\ files.
# Usage:
#   .\pipeline\analytics\run_weekly.ps1           (default: --mock -> data\mock\)
#   .\pipeline\analytics\run_weekly.ps1 --dry-run
#   .\pipeline\analytics\run_weekly.ps1 --live
#
# Secrets: keep tokens in Windows env vars (YOUTUBE_OAUTH_TOKEN, YOUTUBE_API_KEY,
# META_ACCESS_TOKEN, META_PAGE_ACCESS_TOKEN) or git-ignored .secrets\. Never paste in chat/SYNC.md.

$ErrorActionPreference = "Continue"
$ROOT = (Resolve-Path "$PSScriptRoot\..\..").Path
$PY = "$ROOT\pipeline\.venv\Scripts\python.exe"
$mode = "--mock"
if ($args -contains "--live") { $mode = "--live" }
elseif ($args -contains "--dry-run") { $mode = "--dry-run" }

Write-Host "=== Pocket Rules Weekly Analytics Collector ==="
Write-Host "Mode: $mode | Started: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss IST')"
Write-Host ""

Write-Host "--- Step 1: YouTube (metrics + retention + competitor outliers) ---"
& $PY "$PSScriptRoot\collect_youtube.py" $mode
if ($LASTEXITCODE -eq 2) { Write-Host "FATAL CONFIG ERROR in collect_youtube.py"; exit 2 }
if ($LASTEXITCODE -ne 0) { Write-Host "WARNING: collect_youtube.py exited $LASTEXITCODE — continuing" }

Write-Host ""
Write-Host "--- Step 2: Meta (Instagram Reels + Facebook Page Video Insights) ---"
& $PY "$PSScriptRoot\collect_meta.py" --check
& $PY "$PSScriptRoot\collect_meta.py" $mode
if ($LASTEXITCODE -eq 2) { Write-Host "FATAL CONFIG ERROR in collect_meta.py"; exit 2 }
if ($LASTEXITCODE -ne 0) { Write-Host "WARNING: collect_meta.py exited $LASTEXITCODE — continuing" }

Write-Host ""
Write-Host "--- Step 3: Merge + Retention + Summary ---"
if ($mode -eq "--mock") {
    & $PY "$PSScriptRoot\merge.py" --mock --report
} else {
    & $PY "$PSScriptRoot\merge.py" --report
}
if ($LASTEXITCODE -eq 2) { Write-Host "FATAL CONFIG ERROR in merge.py"; exit 2 }
if ($LASTEXITCODE -ne 0) { Write-Host "WARNING: merge.py exited $LASTEXITCODE" }

Write-Host ""
Write-Host "--- Step 4: T13 Weekly Report + Learnings ---"
if ($mode -eq "--mock") {
    & $PY "$PSScriptRoot\weekly_report.py" --mock
} else {
    & $PY "$PSScriptRoot\weekly_report.py"
}
if ($LASTEXITCODE -eq 2) { Write-Host "FATAL CONFIG ERROR in weekly_report.py"; exit 2 }
if ($LASTEXITCODE -ne 0) { Write-Host "WARNING: weekly_report.py exited $LASTEXITCODE" }

Write-Host ""
if ($mode -eq "--mock") {
    Write-Host "=== Complete (MOCK ONLY). Files: data\mock\analytics.jsonl | data\mock\analytics_latest.json | data\mock\competitor_outliers.md | data\mock\weekly_report.md | data\mock\learnings.json | data\mock\hook_swipe_file.json ==="
} else {
    Write-Host "=== Complete (LIVE). Files: data\analytics.jsonl | data\analytics_latest.json | data\competitor_outliers.md | data\weekly_report.md | data\learnings.json | data\hook_swipe_file.json ==="
}
exit 0
