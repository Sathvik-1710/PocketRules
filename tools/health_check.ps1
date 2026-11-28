# tools\health_check.ps1 - Pocket Rules Phase 0 Health Check (CLAUDE.md Section 12)
# Usage:
#   .\tools\health_check.ps1                  Run all checks (verifies baseline hashes if data\baseline_hashes.json exists)
#   .\tools\health_check.ps1 -InitBaseline    Capture & save baseline frame hashes for the_24_option_trap into data\baseline_hashes.json

param(
    [switch]$InitBaseline
)

$ErrorActionPreference = "Continue"
$ROOT = (Resolve-Path "$PSScriptRoot\..").Path
$env:PYTHONUTF8=1; Push-Location $ROOT

$PY = "$ROOT\pipeline\.venv\Scripts\python.exe"
if (-not (Test-Path $PY)) { $PY = "python" }

$passed = 0
$failed = 0

function Report-Check {
    param([string]$Name, [bool]$Ok, [string]$Detail = "")
    if ($Ok) {
        $script:passed++
        Write-Host ("PASS | {0}{1}" -f $Name, $(if ($Detail) { " - $Detail" } else { "" })) -ForegroundColor Green
    } else {
        $script:failed++
        Write-Host ("FAIL | {0}{1}" -f $Name, $(if ($Detail) { " - $Detail" } else { "" })) -ForegroundColor Red
    }
}

Write-Host "=== Pocket Rules Health Check ($ROOT) ==="

# 1. Git branch & status
$branch = (git rev-parse --abbrev-ref HEAD 2>$null)
$gitStatus = (git status --porcelain 2>$null)
$branchOk = ($LASTEXITCODE -eq 0) -and ($branch -ne "harvey-experiment")
$statusSummary = if ($gitStatus) { "$($gitStatus.Count) uncommitted item(s)" } else { "clean" }
Report-Check "git branch != harvey-experiment" $branchOk "branch=$branch, status=$statusSummary"

# 2. Python syntax check (py_compile)
$pyFiles = @(
    "pipeline\build_script.py",
    "pipeline\gate\script_gate.py",
    "pipeline\queue_runner.py",
    "tools\check_props.py",
    "tools\qa_check.py",
    "tools\make_publish_packet.py",
    "tools\mark_published.py",
    "tools\tts_check.py",
    "tools\youtube_upload.py"
)
$pyOk = $true
$pyErr = ""
foreach ($f in $pyFiles) {
    if (Test-Path $f) {
        $out = & $PY -m py_compile $f 2>&1
        if ($LASTEXITCODE -ne 0) { $pyOk = $false; $pyErr = "$f : $out"; break }
    }
}
Report-Check "python -m py_compile" $pyOk $(if ($pyOk) { "$($pyFiles.Count) files" } else { $pyErr })

# 3. Node syntax check
$nodeOk = $true
$nodeErr = ""
foreach ($jf in @("tools\capture.mjs", "src\main.js", "src\core\director.js", "src\core\kit.js")) {
    if (Test-Path $jf) {
        $out = & node --check $jf 2>&1
        if ($LASTEXITCODE -ne 0) { $nodeOk = $false; $nodeErr = "$jf : $out"; break }
    }
}
Report-Check "node --check" $nodeOk $(if ($nodeOk) { "capture.mjs + core JS" } else { $nodeErr })

# 4. script_gate.py (expected: pass, pass, fail)
& $PY "pipeline\gate\script_gate.py" "pipeline\gate\queue\the_24_option_trap.json" > $null 2>&1; $rc1 = $LASTEXITCODE
& $PY "pipeline\gate\script_gate.py" "pipeline\gate\sample_good.json" > $null 2>&1; $rc2 = $LASTEXITCODE
& $PY "pipeline\gate\script_gate.py" "pipeline\gate\sample_bad.json" > $null 2>&1; $rc3 = $LASTEXITCODE
$gateOk = ($rc1 -eq 0) -and ($rc2 -eq 0) -and ($rc3 -eq 1)
Report-Check "script_gate.py (pass/pass/fail)" $gateOk "trap=$rc1, good=$rc2, bad=$rc3"

# 5. tools\check_props.py
& $PY "tools\check_props.py" > $null 2>&1
Report-Check "tools\check_props.py" ($LASTEXITCODE -eq 0) "exit=$LASTEXITCODE"

# 6. Baseline render frame hashes (frame 0 and mid frame 20.0s of the_24_option_trap)
$hashFile = Join-Path $ROOT "data\baseline_hashes.json"
$frameDir = Join-Path $ROOT "review\baseline_check"
New-Item -ItemType Directory -Force -Path $frameDir | Out-Null
& node "tools\capture.mjs" frames "review\baseline_check" "0.0,20.0" > $null 2>&1
$capRc = $LASTEXITCODE
$frames = Get-ChildItem -Path $frameDir -Filter "*.jpg" | Sort-Object Name
if ($capRc -eq 0 -and $frames.Count -ge 2) {
    $curHashes = [ordered]@{}
    foreach ($fr in $frames) {
        $curHashes[$fr.Name] = (Get-FileHash -Path $fr.FullName -Algorithm SHA256).Hash
    }
    if ($InitBaseline) {
        ($curHashes | ConvertTo-Json -Depth 3) | Set-Content -Path $hashFile -Encoding UTF8
        Report-Check "baseline frame hashes (initialized)" $true "saved to data\baseline_hashes.json"
    } elseif (Test-Path $hashFile) {
        $ref = Get-Content -Path $hashFile -Raw | ConvertFrom-Json
        $match = $true
        foreach ($k in $curHashes.Keys) {
            if ($ref.$k -ne $curHashes[$k]) { $match = $false }
        }
        Report-Check "baseline frame hashes (0.0s & 20.0s)" $match $(if ($match) { "exact SHA-256 match" } else { "HASH MISMATCH vs data\baseline_hashes.json" })
    } else {
        Report-Check "baseline frame hashes" $false "data\baseline_hashes.json not found - run with -InitBaseline first"
    }
} else {
    Report-Check "baseline frame hashes" $false "capture.mjs exited $capRc (frames=$($frames.Count))"
}

# 7. tools\qa_check.py on baseline MP4
$baseMp4 = Join-Path $ROOT "renders\the_24_option_trap.mp4"
if (Test-Path $baseMp4) {
    & $PY "tools\qa_check.py" $baseMp4 > $null 2>&1
    Report-Check "tools\qa_check.py (baseline MP4)" ($LASTEXITCODE -eq 0) "exit=$LASTEXITCODE"
} else {
    Report-Check "tools\qa_check.py (baseline MP4)" $false "renders\the_24_option_trap.mp4 not found"
}

# 8. Analytics 17 fixture tests
& $PY "pipeline\analytics\tests\test_t11_all.py" > $null 2>&1
Report-Check "pipeline\analytics\tests\test_t11_all.py" ($LASTEXITCODE -eq 0) "exit=$LASTEXITCODE"

# 9. run_weekly.ps1 --mock
& powershell -NoProfile -ExecutionPolicy Bypass -File "$ROOT\run_weekly.ps1" --mock > $null 2>&1
Report-Check "run_weekly.ps1 --mock" ($LASTEXITCODE -eq 0) "exit=$LASTEXITCODE"

# 10. .secrets git-ignored and untracked
& git check-ignore -q .secrets 2>$null
$ignRc = $LASTEXITCODE
$trackedSecrets = (git ls-files .secrets 2>$null)
$secOk = ($ignRc -eq 0) -and (-not $trackedSecrets)
Report-Check ".secrets ignored & untracked" $secOk $(if ($secOk) { "ignored, 0 tracked" } else { "check .gitignore / tracked secrets" })

Pop-Location
Write-Host ""
Write-Host "Summary: $passed PASS, $failed FAIL"
if ($failed -gt 0) { exit 1 } else { exit 0 }
