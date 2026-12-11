<#
.SYNOPSIS
    PocketRules v7_blender 1-Command Continuous Pipeline Runner (PowerShell 5.1).

.DESCRIPTION
    Chains:
      00_plan_episode.py -> run_v7.ps1 -> make_publish_packet.py ->
      youtube_upload.py --schedule-from-analytics -> meta_upload.py --platform all -> mark_published.py
    Stops immediately on any non-zero exit code.

.EXAMPLE
    .\run_pipeline.ps1 -Pillar 1 -Format short -Backend local_eevee_fast -AutoApprove
    .\run_pipeline.ps1 -Episode _phase6_test -DryRun
#>
[CmdletBinding()]
param(
    [ValidateRange(1, 4)]
    [int]$Pillar = 1,

    [ValidateSet("short", "long")]
    [string]$Format = "short",

    [ValidateSet("local_eevee_fast", "local_eevee", "cloud_cycles")]
    [string]$Backend = "local_eevee",

    [string]$Episode = "",
    [string]$EpisodeDir = "",
    [string]$Topic = "",
    [switch]$AutoApprove,
    [switch]$DryRun,
    [switch]$ResumeFromMix
)

$ErrorActionPreference = "Stop"

$V7Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$PocketRoot = Split-Path -Parent $V7Root
$PocketTools = Join-Path $PocketRoot "tools"
$V7Tools = Join-Path $V7Root "tools"

$PyExe = "C:\Users\sathv\AppData\Local\Programs\Python\Python314\python.exe"
if (-not (Test-Path $PyExe)) { $PyExe = "python" }

$PlanPy = Join-Path $V7Tools "00_plan_episode.py"
$RunV7Ps1 = Join-Path $V7Root "run_v7.ps1"
$AssemblePy = Join-Path $V7Tools "assemble_v7.py"
$PacketPy = Join-Path $PocketTools "make_publish_packet.py"
$YtUploadPy = Join-Path $PocketTools "youtube_upload.py"
$MetaUploadPy = Join-Path $PocketTools "meta_upload.py"
$MarkPubPy = Join-Path $PocketTools "mark_published.py"

function Invoke-PipelineStep {
    param(
        [string]$Label,
        [string]$Exe,
        [string[]]$ArgList,
        [switch]$SkipInDryRun
    )
    $cmdText = "`"$Exe`" " + ($ArgList -join " ")
    Write-Host "`n[$Label] $cmdText" -ForegroundColor Cyan
    if ($DryRun -and $SkipInDryRun) {
        Write-Host "  [DRY-RUN] skipped execution." -ForegroundColor DarkGray
        return
    }
    & $Exe @ArgList
    if ($LASTEXITCODE -ne 0) {
        Write-Error "[$Label] FAILED with exit code $LASTEXITCODE"
        exit $LASTEXITCODE
    }
}

Write-Host "=== PocketRules v7_blender 1-Command Pipeline ===" -ForegroundColor Green
Write-Host "Pillar        : $Pillar"
Write-Host "Format        : $Format"
Write-Host "Backend       : $Backend"
Write-Host "Episode       : $(if ($Episode) { $Episode } else { '<auto-plan>' })"
Write-Host "AutoApprove   : $($AutoApprove.IsPresent)"
Write-Host "DryRun        : $($DryRun.IsPresent)"
Write-Host "ResumeFromMix : $($ResumeFromMix.IsPresent)"

# 1. Resolve or Plan Episode (00_plan_episode.py)
if ($EpisodeDir) {
    $EpDir = (Resolve-Path $EpisodeDir).Path
    $EpStem = Split-Path -Leaf $EpDir
    $EpJson = Join-Path $EpDir "episode.json"
} else {
    $EpStem = $Episode.Trim()
    $EpDir = if ($EpStem) { Join-Path $V7Root ("episodes\" + $EpStem) } else { "" }
    $EpJson = if ($EpDir) { Join-Path $EpDir "episode.json" } else { "" }
}

if ($EpisodeDir -and (Test-Path $EpJson)) {
    Write-Host "`n[1/6 PLAN] Skipped (-EpisodeDir provided): $EpJson" -ForegroundColor DarkCyan
} elseif ($ResumeFromMix) {
    if (-not $EpStem) {
        Write-Error "-ResumeFromMix requires -Episode <slug>."
        exit 2
    }
    Write-Host "`n[1/6 PLAN] Skipped (-ResumeFromMix)." -ForegroundColor DarkGray
} elseif ($EpStem -and (Test-Path $EpJson)) {
    Write-Host "`n[1/6 PLAN] Using existing episode.json: $EpJson" -ForegroundColor DarkCyan
} elseif ($DryRun) {
    if (-not $EpStem) { $EpStem = "_dryrun_episode"; $EpDir = Join-Path $V7Root ("episodes\" + $EpStem); $EpJson = Join-Path $EpDir "episode.json" }
    $planArgs = @($PlanPy, "--format", $Format, "--pillar", "$Pillar", "--out", $EpJson)
    if ($Topic) { $planArgs += @("--topic", $Topic) }
    Invoke-PipelineStep -Label "1/6 PLAN (00_plan_episode)" -Exe $PyExe -ArgList $planArgs -SkipInDryRun
} else {
    $planArgs = @($PlanPy, "--format", $Format, "--pillar", "$Pillar")
    if ($Topic) { $planArgs += @("--topic", $Topic) }
    if ($EpJson) { $planArgs += @("--out", $EpJson) }
    Write-Host "`n[1/6 PLAN] `"$PyExe`" $($planArgs -join ' ')" -ForegroundColor Cyan
    $planOut = & $PyExe @planArgs 2>&1
    $planRc = $LASTEXITCODE
    $planOut | ForEach-Object { Write-Host $_ }
    if ($planRc -ne 0) {
        Write-Error "[1/6 PLAN] FAILED with exit code $planRc"
        exit $planRc
    }
    if (-not $EpJson) {
        $savedLine = $planOut | Where-Object { $_ -match "SAVED & VERIFIED -> (.+)$" } | Select-Object -Last 1
        if ($savedLine -and ($savedLine -match "SAVED & VERIFIED -> (.+)$")) {
            $EpJson = $Matches[1].Trim()
            $EpDir = Split-Path -Parent $EpJson
            $EpStem = Split-Path -Leaf $EpDir
        } else {
            Write-Error "[1/6 PLAN] Could not parse output episode.json path from 00_plan_episode.py."
            exit 2
        }
    }
}

$FinalMp4 = Join-Path $EpDir ("final_{0}.mp4" -f $Format)

# 2. Render + Audio + Assemble (run_v7.ps1) or Assemble only (-ResumeFromMix)
if ($ResumeFromMix) {
    Invoke-PipelineStep -Label "2/6 ASSEMBLE (ResumeFromMix)" -Exe $PyExe -ArgList @($AssemblePy, $EpDir, "--format", $Format, "--out", $FinalMp4) -SkipInDryRun
} else {
    $v7Args = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", $RunV7Ps1, "-EpisodeDir", $EpDir, "-Format", $Format, "-Backend", $Backend)
    if ($AutoApprove) { $v7Args += "-SkipPreviewConfirm" }
    if ($DryRun) { $v7Args += "-DryRun" }
    Invoke-PipelineStep -Label "2/6 RENDER & ASSEMBLE (run_v7.ps1)" -Exe "powershell.exe" -ArgList $v7Args
    if ((-not $DryRun) -and ($Backend -eq "cloud_cycles") -and (-not (Test-Path $FinalMp4))) {
        Write-Host "`n[PIPELINE PAUSED] Cloud bundle ready; complete Colab render and re-run with -ResumeFromMix." -ForegroundColor Yellow
        exit 0
    }
}

# 3. Publish Packet (make_publish_packet.py)
$canRunLiveChecks = (-not $DryRun) -or ((Test-Path $FinalMp4) -and (Test-Path $EpJson))
$pktArgs = @($PacketPy, $FinalMp4, "--script", $EpJson)
Invoke-PipelineStep -Label "3/6 PUBLISH PACKET" -Exe $PyExe -ArgList $pktArgs -SkipInDryRun:(-not $canRunLiveChecks)

# 4. YouTube Upload / Schedule (youtube_upload.py --schedule-from-analytics)
$ytArgs = @($YtUploadPy, "--episode", $EpStem, "--mp4", $FinalMp4, "--format", $Format, "--schedule-from-analytics")
if ($AutoApprove) { $ytArgs += "--verified-elements" }
if ($DryRun) { $ytArgs += "--dry-run" }
Invoke-PipelineStep -Label "4/6 YOUTUBE UPLOAD" -Exe $PyExe -ArgList $ytArgs -SkipInDryRun:(-not $canRunLiveChecks)

# 5. Meta Upload (meta_upload.py --platform all for Shorts; skip on 16:9 Long-Form)
if ($Format -eq "long") {
    Write-Host "`n[5/6 META UPLOAD] Skipped for 16:9 Long-Form (YouTube only)." -ForegroundColor DarkGray
} else {
    $metaArgs = @($MetaUploadPy, "--episode", $EpStem, "--platform", "all")
    if ($AutoApprove) { $metaArgs += "--verified-elements" }
    if ($DryRun) { $metaArgs += "--dry-run" }
    Invoke-PipelineStep -Label "5/6 META UPLOAD" -Exe $PyExe -ArgList $metaArgs -SkipInDryRun:(-not $canRunLiveChecks)
}

# 6. Mark Published (mark_published.py)
$pubJsonPath = Join-Path $PocketRoot "data\published.json"
$markArgs = @($MarkPubPy, "--episode", $EpStem)
if ((-not $DryRun) -and (Test-Path $pubJsonPath)) {
    $pubCheck = & $PyExe -c "import json,sys; d=json.load(open(sys.argv[1], encoding='utf-8')); r=d.get(sys.argv[2]) or {}; print(r.get('youtube_id') or '')" $pubJsonPath $EpStem
    if ($pubCheck) { $markArgs += @("--youtube", $pubCheck.Trim()) }
}
Invoke-PipelineStep -Label "6/6 MARK PUBLISHED" -Exe $PyExe -ArgList $markArgs -SkipInDryRun

Write-Host "`n=== Pipeline Complete: $EpStem ($Format) ===" -ForegroundColor Green
exit 0
