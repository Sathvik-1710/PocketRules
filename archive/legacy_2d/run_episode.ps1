# Pocket Rules: one command from script.json to a VALIDATED video ($0 extra API cost).
#   .\run_episode.ps1                     renders renders\out.mp4
#   .\run_episode.ps1 -Name my_episode    renders renders\my_episode.mp4 + review\my_episode_sheet.jpg
#   .\run_episode.ps1 -Draft              fast draft render (same checks)
#   .\run_episode.ps1 -Offline            use local Kokoro fallback instead of edge-tts Andrew
#   -SkipSfx  skip Openverse SFX fetch (procedural SFX always work)
param(
    [string]$Name = "out",
    [switch]$Draft,
    [switch]$Offline,
    [switch]$SkipSfx,
    [ValidateSet("", "auto", "edge", "kokoro", "gemini")]
    [string]$Tts = ""
)

$ErrorActionPreference = "Stop"
$ROOT = "D:\Roshan\PocketRules"
$PIPE = Join-Path $ROOT "pipeline"
$VENV_PY = Join-Path $PIPE ".venv\Scripts\python.exe"
$OUT_DIR = Join-Path $ROOT "renders"
$OUT_MP4 = Join-Path $OUT_DIR "$Name.mp4"
$PART_MP4 = Join-Path $OUT_DIR "$Name.part.mp4"
$SHEET = Join-Path $ROOT "review\${Name}_sheet.jpg"

Set-Location $ROOT
$env:PYTHONUTF8 = "1"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
if (-not $env:CHROME) { $env:CHROME = "C:\Program Files\Google\Chrome\Application\chrome.exe" }
if (-not (Test-Path $VENV_PY)) { throw "Python venv not found: $VENV_PY" }
if (-not (Test-Path $env:CHROME)) { throw "Chrome not found: $($env:CHROME)" }

# run a native command, keep its output, never let stderr text abort PowerShell 5.1
function Invoke-Native([string]$exe, [string[]]$argv) {
    $prev = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try { $out = & $exe @argv 2>&1 | ForEach-Object { "$_" } } finally { $ErrorActionPreference = $prev }
    return [pscustomobject]@{ Code = $LASTEXITCODE; Text = ($out -join "`n") }
}
function Fail-IfBad([string]$label, $r) {
    if ($r.Code -ne 0) { Write-Host $r.Text; throw "$label failed (exit code $($r.Code))" }
}

# ---------- the validator: ffprobe + a full decode + a loudness check ----------
function Test-Render([string]$file, [double]$expectedDur) {
    $errs = @()
    if (-not (Test-Path $file)) { throw "render missing: $file" }
    $size = (Get-Item $file).Length
    if ($size -lt 200000) { $errs += "file is only $size bytes" }

    $p = Invoke-Native "ffprobe" @("-v", "error", "-print_format", "json", "-show_streams", "-show_format", $file)
    $info = $null
    try { $info = $p.Text | ConvertFrom-Json } catch { }
    if ($p.Code -ne 0 -or -not $info) { throw "ffprobe cannot read $file (moov atom missing / truncated render?):`n$($p.Text)" }

    $v = @($info.streams | Where-Object { $_.codec_type -eq "video" })[0]
    $a = @($info.streams | Where-Object { $_.codec_type -eq "audio" })[0]
    if (-not $v) { $errs += "no video stream" }
    else {
        if ($v.codec_name -ne "h264") { $errs += "video codec is $($v.codec_name), expected h264" }
        if ($v.pix_fmt -ne "yuv420p") { $errs += "pix_fmt is $($v.pix_fmt), expected yuv420p" }
        if ([int]$v.width -ne 1080 -or [int]$v.height -ne 1920) { $errs += "size is $($v.width)x$($v.height), expected 1080x1920" }
        if ($v.r_frame_rate -ne "30/1") { $errs += "frame rate is $($v.r_frame_rate), expected 30/1" }
    }
    if (-not $a) { $errs += "no audio stream" }
    elseif ($a.codec_name -ne "aac") { $errs += "audio codec is $($a.codec_name), expected aac" }

    $dur = [double]::Parse($info.format.duration, [Globalization.CultureInfo]::InvariantCulture)
    if ($expectedDur -gt 0 -and [math]::Abs($dur - $expectedDur) -gt 0.4) { $errs += ("duration {0:N2}s but the narration is {1:N2}s" -f $dur, $expectedDur) }
    if ($dur -gt 60) { $errs += ("duration {0:N1}s is over the 60s Shorts limit" -f $dur) }

    $d = Invoke-Native "ffmpeg" @("-v", "error", "-i", $file, "-f", "null", "-")
    if ($d.Code -ne 0 -or $d.Text.Trim().Length -gt 0) { $errs += "decode errors: $($d.Text.Trim())" }

    $m = Invoke-Native "ffmpeg" @("-hide_banner", "-i", $file, "-vn", "-af", "volumedetect", "-f", "null", "-")
    $mean = $null; $max = $null
    if ($m.Text -match "mean_volume:\s*(-?[\d\.]+) dB") { $mean = [double]::Parse($Matches[1], [Globalization.CultureInfo]::InvariantCulture) }
    if ($m.Text -match "max_volume:\s*(-?[\d\.]+) dB") { $max = [double]::Parse($Matches[1], [Globalization.CultureInfo]::InvariantCulture) }
    if ($null -eq $mean) { $errs += "could not measure loudness" }
    else {
        if ($mean -lt -40) { $errs += "audio is nearly silent (mean $mean dB)" }
        if ($max -gt -0.1) { $errs += "audio clips (max $max dB)" }
    }

    $summary = [pscustomobject]@{
        file = $file; bytes = $size; duration = [math]::Round($dur, 2); narration = [math]::Round($expectedDur, 2)
        video = "$($v.codec_name) $($v.width)x$($v.height) $($v.pix_fmt) $($v.r_frame_rate)"; audio = "$($a.codec_name)"
        mean_db = $mean; max_db = $max; ok = ($errs.Count -eq 0); problems = $errs
    }
    return $summary
}

# ---------- 1. CHECK GATE (if queued script exists) & PROPS ----------
$GATE_JSON = Join-Path $PIPE "gate\queue\$Name.json"
if (Test-Path $GATE_JSON) {
    Write-Host "=== 0. SCRIPT GATE CHECK ($GATE_JSON) ===" -ForegroundColor Cyan
    $gt = Invoke-Native $VENV_PY @("pipeline\gate\script_gate.py", $GATE_JSON)
    Write-Host $gt.Text
    if ($gt.Code -eq 2) {
        throw "STOPPED: script_gate.py FLAGGED FOR ROSH (exit 2) - review flags and approve before rendering."
    } elseif ($gt.Code -ne 0) {
        throw "script_gate.py failed (exit code $($gt.Code))"
    }
}
Write-Host "=== 1. CHECK PROPS (script.json vs kit.js) ===" -ForegroundColor Cyan
$chkProps = Invoke-Native $VENV_PY @("tools\check_props.py")
Write-Host $chkProps.Text
Fail-IfBad "tools\check_props.py" $chkProps

# ---------- 2. AUDIO + WORD TIMINGS (T22 <=3s edge probe + single-engine guarantee) ----------
Write-Host "=== 2. AUDIO & WORD TIMINGS ===" -ForegroundColor Cyan
$TTS_RECORD = Join-Path $OUT_DIR "$Name.tts.json"
if ($Tts -eq "gemini") {
    $gemRes = Invoke-Native $VENV_PY @("manual_run\build_timing_gemini.py")
    Write-Host $gemRes.Text
    Fail-IfBad "build_timing_gemini.py" $gemRes
} else {
    $ttsArgs = @("tools\tts_check.py", "--record-out", $TTS_RECORD)
    if ($Offline) { $ttsArgs += @("--tts", "kokoro") }
    elseif ($Tts) { $ttsArgs += @("--tts", $Tts) }
    $ttsChk = Invoke-Native $VENV_PY $ttsArgs
    Write-Host $ttsChk.Text
    Fail-IfBad "tools\tts_check.py" $ttsChk
    $chosenEngine = if ($ttsChk.Text -match "TTS_ENGINE=kokoro") { "kokoro" } else { "edge-tts" }
    if ($chosenEngine -eq "kokoro") {
        Fail-IfBad "build_timing_kokoro.py" (Invoke-Native $VENV_PY @("manual_run\build_timing_kokoro.py"))
    } else {
        $ttsRes = Invoke-Native $VENV_PY @("manual_run\build_timing_v2.py")
        Write-Host $ttsRes.Text
        if ($ttsRes.Code -ne 0) {
            if ($Tts -eq "edge") { throw "build_timing_v2.py failed under forced -Tts edge" }
            Write-Warning "edge-tts failed mid-run (code $($ttsRes.Code)) - restarting full episode in Kokoro so engines never mix..."
            $fbChk = Invoke-Native $VENV_PY @("tools\tts_check.py", "--tts", "kokoro", "--record-out", $TTS_RECORD)
            Write-Host $fbChk.Text
            Fail-IfBad "build_timing_kokoro.py" (Invoke-Native $VENV_PY @("manual_run\build_timing_kokoro.py"))
        }
    }
}
foreach ($f in "data\narration.wav", "data\lines.json", "data\words.json") { if (-not (Test-Path $f)) { throw "missing $f after the audio stage" } }
$expected = [double]((Get-Content "data\lines.json" -Raw | ConvertFrom-Json).duration)

# ---------- 3. OPTIONAL PROP MANIFEST (the auto-director no longer needs it; failure is not fatal) ----------
Write-Host "=== 3. PROPS ===" -ForegroundColor Cyan
foreach ($f in "paper_grid.png", "stickman.png", "logo.png") { if (-not (Test-Path (Join-Path $ROOT "assets\brand\$f"))) { Write-Warning "assets\brand\$f is missing: the renderer will use a code fallback" } }
if (Test-Path (Join-Path $PIPE "fetch_props.py")) {
    Set-Location $PIPE
    $r = Invoke-Native $VENV_PY @(".\fetch_props.py")
    Set-Location $ROOT
    if ($r.Code -ne 0) { Write-Warning "fetch_props.py failed (continuing): $($r.Text)" }
}

# ---------- 4. CHECK + CUES + CONTACT SHEET ----------
Write-Host "=== 4. CHECK, CUES, CONTACT SHEET ===" -ForegroundColor Cyan
New-Item -ItemType Directory -Force -Path $OUT_DIR | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $ROOT "review") | Out-Null
$chk = Invoke-Native "node" @("tools\capture.mjs", "check")
Write-Host $chk.Text
if ($chk.Code -ne 0 -or $chk.Text -notmatch "CHECK OK") { throw "capture.mjs check did not say CHECK OK" }
Fail-IfBad "capture.mjs cues" (Invoke-Native "node" @("tools\capture.mjs", "cues"))
Remove-Item $SHEET -ErrorAction SilentlyContinue
Fail-IfBad "contact sheet" (Invoke-Native "node" @("tools\capture.mjs", "sheet", $SHEET, "0.5", "10"))
if (-not (Test-Path $SHEET) -or (Get-Item $SHEET).Length -lt 30000) { throw "contact sheet was not created: $SHEET" }
Write-Host "contact sheet: $SHEET  (open it and look before you publish)" -ForegroundColor Yellow

# ---------- 5. SOUND: Openverse SFX (cached, optional) + mix ----------
Write-Host "=== 5. SFX & MIX ===" -ForegroundColor Cyan
if (-not $SkipSfx -and (Test-Path (Join-Path $PIPE "fetch_sfx.py"))) {
    $r = Invoke-Native $VENV_PY @((Join-Path $PIPE "fetch_sfx.py"))
    Write-Host $r.Text
}
$mx = Invoke-Native $VENV_PY @("tools\mix.py", ".")
Write-Host $mx.Text
Fail-IfBad "mix.py" $mx
if (-not (Test-Path "data\mix.wav") -or (Get-Item "data\mix.wav").Length -lt 100000) { throw "data\mix.wav missing or empty" }

# ---------- 6. STOPFRAME PRE-FLIGHT + RENDER to a temp file, validate, only then publish ----------
Write-Host "=== 5b. STOPFRAME CHECK (3 snapshots/shot) ===" -ForegroundColor Cyan
$sf = Invoke-Native $VENV_PY @("tools\stopframe.py")
Write-Host $sf.Text
Fail-IfBad "tools\stopframe.py" $sf

Write-Host "=== 6. RENDER ===" -ForegroundColor Cyan
Remove-Item $PART_MP4 -ErrorAction SilentlyContinue
$vargs = @("tools\capture.mjs", "video", $PART_MP4)
if ($Draft) { $vargs += "--draft" }
& node @vargs
if ($LASTEXITCODE -ne 0) { throw "capture.mjs video failed (exit code $LASTEXITCODE); partial file kept as $PART_MP4" }

Write-Host "=== 7. VALIDATE ===" -ForegroundColor Cyan
$res = Test-Render $PART_MP4 $expected
$res | ConvertTo-Json | Set-Content (Join-Path $OUT_DIR "out.validation.json") -Encoding UTF8
if (-not $res.ok) {
    $res.problems | ForEach-Object { Write-Host "  PROBLEM: $_" -ForegroundColor Red }
    throw "validation FAILED: renders\out.part.mp4 was NOT promoted to out.mp4"
}
Fail-IfBad "tools\qa_check.py" (Invoke-Native $VENV_PY @("tools\qa_check.py", $PART_MP4))
$res | Add-Member -NotePropertyName "step1_automated_pass" -NotePropertyValue $true -Force
$res | Add-Member -NotePropertyName "sheet" -NotePropertyValue $SHEET -Force
$res | ConvertTo-Json | Set-Content (Join-Path $OUT_DIR "$Name.validation.json") -Encoding UTF8
Move-Item -Force $PART_MP4 $OUT_MP4
Write-Host ("OK  {0}s  {1}  audio {2}  mean {3} dB  max {4} dB" -f $res.duration, $res.video, $res.audio, $res.mean_db, $res.max_db) -ForegroundColor Green
Write-Host "[2-STEP GATE] Step 1 PASS (script_gate + props + stopframe + ffprobe + qa_check)" -ForegroundColor Cyan
Write-Host "[2-STEP GATE] Step 2 REQUIRED: Inspect $SHEET element-by-element + renders\$Name.publish.json before --verified-elements upload." -ForegroundColor Yellow
Write-Host "=== DONE: $OUT_MP4 ===" -ForegroundColor Green
if (Test-Path (Join-Path $ROOT "data\sfx_credits.txt")) { $c = Get-Content (Join-Path $ROOT "data\sfx_credits.txt"); if ($c) { Write-Host "Add to the video description:" -ForegroundColor Yellow; $c | ForEach-Object { Write-Host "  $_" } } }
