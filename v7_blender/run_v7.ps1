<#
.SYNOPSIS
    PocketRules v7_blender One-Command Production Orchestrator (PowerShell 5.1).

.EXAMPLE
    .\run_v7.ps1 -EpisodeDir "D:\Roshan\PocketRules\v7_blender\episodes\_e2e_smoke" -Format short -Backend local_eevee -MockAudio -SkipPreviewConfirm -MaxFrames 96
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$EpisodeDir,

    [ValidateSet("short", "long")]
    [string]$Format = "short",

    [ValidateSet("local_eevee", "local_eevee_fast", "cloud_cycles")]
    [string]$Backend = "local_eevee",

    [switch]$MockAudio,
    [switch]$ForceAudio,
    [switch]$SkipPreviewConfirm,
    [switch]$DryRun,
    [int]$MaxFrames = 0
)

$ErrorActionPreference = "Stop"

$V7Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$PyExe = "C:\Users\sathv\AppData\Local\Programs\Python\Python314\python.exe"
if (-not (Test-Path $PyExe)) { $PyExe = "python" }
$BlenderExe = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$KeepAwakeScript = "D:\Roshan\PR3_Blender\tools\stay_awake_while_rendering.ps1"
$PocketTools = "D:\Roshan\PocketRules\tools"

$EpPath = (Resolve-Path $EpisodeDir).Path
$EpJson = Join-Path $EpPath "episode.json"
if (-not (Test-Path $EpJson)) {
    Write-Error "Missing episode.json inside $EpPath"
    exit 1
}

$EpStem = Split-Path -Leaf $EpPath
$env:POCKET_PYTHON = $PyExe

function Invoke-Step {
    param(
        [string]$Label,
        [string]$Exe,
        [string[]]$ArgList
    )
    $cmdText = "`"$Exe`" " + ($ArgList -join " ")
    Write-Host "`n[$Label] $cmdText" -ForegroundColor Cyan
    if ($DryRun) {
        Write-Host "  [DRY-RUN] skipped execution." -ForegroundColor DarkGray
        return
    }
    & $Exe @ArgList
    if ($LASTEXITCODE -ne 0) {
        Write-Error "[$Label] FAILED with exit code $LASTEXITCODE"
        exit $LASTEXITCODE
    }
}

Write-Host "=== PocketRules v7_blender Pipeline ===" -ForegroundColor Green
Write-Host "Episode   : $EpPath ($EpStem)"
Write-Host "Format    : $Format"
Write-Host "Backend   : $Backend"
Write-Host "MaxFrames : $MaxFrames"
Write-Host "DryRun    : $($DryRun.IsPresent)"

# 1. Gate 1: Script Structural & Policy Check
$CheckScript = Join-Path $V7Root "tools\01_check_script.py"
Invoke-Step -Label "GATE 1: Script Check" -Exe $PyExe -ArgList @($CheckScript, $EpJson)

# 2. Multi-Voice Audio + Pause Pockets + 16 GB RAM Teardown
$VoMaster = Join-Path $EpPath "audio\vo_master.wav"
$SkipAudio = $false
if ((-not $ForceAudio) -and (-not $DryRun) -and (Test-Path $VoMaster)) {
    $voDur = & $PyExe -c "import wave,sys; w=wave.open(sys.argv[1],'rb'); print(w.getnframes()/float(w.getframerate() or 48000))" $VoMaster
    if ($LASTEXITCODE -eq 0 -and $voDur) {
        $voSec = [double]$voDur
        if (($Format -ne "short") -or ($voSec -le 59.5)) {
            $SkipAudio = $true
            Write-Host "`n[AUDIO + RAM TEARDOWN] Using existing vo_master.wav ($([math]::Round($voSec, 2))s) — pass -ForceAudio to rebuild." -ForegroundColor DarkCyan
        }
    }
}
if (-not $SkipAudio) {
    $BuildAudio = Join-Path $V7Root "tools\02_build_audio.py"
    $AudioArgs = @($BuildAudio, $EpJson)
    if ($MockAudio) { $AudioArgs += "--mock" }
    Invoke-Step -Label "AUDIO + RAM TEARDOWN" -Exe $PyExe -ArgList $AudioArgs
}

# 3. Preview Render (`build_episode_v7.py --preview`) + Gate 2 Contact Sheet (`02_preview_sheet.py`)
$BuildEpPy = Join-Path $V7Root "tools\build_episode_v7.py"
$PreviewArgs = @("-b", "--factory-startup", "--python-exit-code", "1", "-P", $BuildEpPy, "--", $EpPath, "--format", $Format, "--backend", "local_eevee", "--preview")
if ($MaxFrames -gt 0) { $PreviewArgs += @("--max-frames", "$MaxFrames") }
Invoke-Step -Label "PREVIEW RENDER (build_episode_v7)" -Exe $BlenderExe -ArgList $PreviewArgs

$PreviewSheet = Join-Path $V7Root "tools\02_preview_sheet.py"
$Gate2Args = @($PreviewSheet, $EpPath, "--format", $Format)
if ($SkipPreviewConfirm) { $Gate2Args += "--non-interactive" }
Invoke-Step -Label "GATE 2: Preview Sheet" -Exe $PyExe -ArgList $Gate2Args

# 4. Full Render (Local EEVEE vs Cloud Cycles Bundle)
$FinalFramesDir = Join-Path $EpPath "frames"
if ($Backend -eq "cloud_cycles") {
    $CloudArgs = @("-b", "--factory-startup", "--python-exit-code", "1", "-P", $BuildEpPy, "--", $EpPath, "--format", $Format, "--backend", "cloud_cycles")
    if ($MaxFrames -gt 0) { $CloudArgs += @("--max-frames", "$MaxFrames") }
    Invoke-Step -Label "CLOUD BUNDLE (build_episode_v7)" -Exe $BlenderExe -ArgList $CloudArgs

    $ZipOut = Join-Path $EpPath "cloud_bundle.zip"
    Write-Host "`n[CLOUD HANDOFF] Upload $ZipOut to Google Colab/Kaggle and run cloud\cloud_render.ipynb (--fmt $Format --backend cloud_cycles --quality final)." -ForegroundColor Magenta
    Write-Host "When rendered_frames.zip returns, extract frames into $FinalFramesDir and re-run assemble_v7.py." -ForegroundColor Magenta
    if (-not (Test-Path (Join-Path $FinalFramesDir "frame_0001.png"))) {
        Write-Host "[STOP] Pausing pipeline cleanly for cloud render return." -ForegroundColor Yellow
        exit 0
    }
} else {
    $KeepAwakeProc = $null
    if ((-not $DryRun) -and (Test-Path $KeepAwakeScript)) {
        Write-Host "[KEEP-AWAKE] Starting $KeepAwakeScript..." -ForegroundColor DarkCyan
        $KeepAwakeProc = Start-Process -FilePath "powershell.exe" -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", $KeepAwakeScript) -WindowStyle Hidden -PassThru
    }
    try {
        $FullArgs = @("-b", "--factory-startup", "--python-exit-code", "1", "-P", $BuildEpPy, "--", $EpPath, "--format", $Format, "--backend", $Backend)
        if ($MaxFrames -gt 0) { $FullArgs += @("--max-frames", "$MaxFrames") }
        Invoke-Step -Label ("FULL RENDER ({0})" -f $Backend) -Exe $BlenderExe -ArgList $FullArgs
    } finally {
        if ($KeepAwakeProc -and (-not $KeepAwakeProc.HasExited)) {
            Stop-Process -Id $KeepAwakeProc.Id -Force -ErrorAction SilentlyContinue
        }
    }
}

# 5. Final Assembly + Gate 3 Technical Verification
$AssemblePy = Join-Path $V7Root "tools\assemble_v7.py"
$FinalMp4 = Join-Path $EpPath ("final_{0}.mp4" -f $Format)
Invoke-Step -Label "ASSEMBLE + GATE 3" -Exe $PyExe -ArgList @($AssemblePy, $EpPath, "--format", $Format, "--out", $FinalMp4)

# 6. Publishing Handoff (Zero edits to existing tools)
Write-Host "`n=== PUBLISHING HANDOFF (Existing PocketRules Tools) ===" -ForegroundColor Green
Write-Host "1. Publish Packet : `"$PyExe`" `"$PocketTools\make_publish_packet.py`" `"$FinalMp4`" --script `"$EpJson`""
Write-Host "2. YouTube Draft  : `"$PyExe`" `"$PocketTools\youtube_upload.py`" --episode `"$EpStem`" --mp4 `"$FinalMp4`" --dry-run"
Write-Host "3. Meta Reels     : `"$PyExe`" `"$PocketTools\meta_upload.py`" --episode `"$EpStem`" --platform all --dry-run"
Write-Host "4. Mark Published : `"$PyExe`" `"$PocketTools\mark_published.py`" --episode `"$EpStem`""
Write-Host "5. Learning Log   : `"$PyExe`" `"$PocketTools\learning_log.py`" --sync"
exit 0
