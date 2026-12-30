<#
.SYNOPSIS
  Install Art Director Studio plugin & skills across detected AI agents on Windows.
  Works both from a local clone and when invoked via scriptblock from raw GitHub URL.
.PARAMETER DryRun
  Preview detected targets and planned actions without downloading or modifying any files.
.PARAMETER Force
  Replace existing installations non-interactively (always backs up existing copies first
  into <HomeDir>\.art-director-studio-backups\<timestamp>\ so scanners never double-load backups).
.PARAMETER HomeDir
  Override target home directory (defaults to $env:USERPROFILE).
#>
param(
  [switch]$DryRun,
  [switch]$Force,
  [string]$HomeDir = $env:USERPROFILE
)

$ErrorActionPreference = "Stop"
$Timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$BackupRoot = Join-Path $HomeDir (Join-Path ".art-director-studio-backups" $Timestamp)
$RepoZipUrl = "https://github.com/DeepakSB77/art-director-studio/archive/refs/heads/main.zip"
$ScriptPath = $MyInvocation.MyCommand.Path
$TempDir = $null
$RemoteMode = $false
$RepoRoot = $null

if (-not [string]::IsNullOrWhiteSpace($ScriptPath)) {
  $CandidateRoot = Split-Path -Parent $ScriptPath
  if (Test-Path (Join-Path $CandidateRoot "skills")) {
    $RepoRoot = $CandidateRoot
  }
}

Write-Host "Art Director Studio — Multi-Agent Installer (Windows)" -ForegroundColor Cyan
if ($DryRun) { Write-Host "[DRY RUN MODE — no files will be downloaded or written]" -ForegroundColor Yellow }

$installed = 0
$skipped = 0
$backedUp = 0

function Backup-And-Replace([string]$Dst, [string]$Label, [scriptblock]$CopyAction) {
  if ($DryRun) {
    if (Test-Path $Dst) {
      Write-Host "  [would back up & update] $Dst -> $BackupRoot\$Label"
    } else {
      Write-Host "  [would install] $Dst"
    }
    return $true
  }

  if (Test-Path $Dst) {
    $shouldReplace = $false
    if ($Force) {
      $shouldReplace = $true
    } elseif ([Environment]::UserInteractive -and -not [Console]::IsInputRedirected) {
      $ans = Read-Host "  Target already exists: $Dst. Back up & replace? [y/N]"
      if ($ans -match '^[Yy]') { $shouldReplace = $true }
    } else {
      Write-Host "  [skipped]   $Dst (already exists; re-run with -Force to back up & replace)" -ForegroundColor Yellow
      $script:skipped++
      return $false
    }

    if (-not $shouldReplace) {
      Write-Host "  [skipped]   $Dst" -ForegroundColor Yellow
      $script:skipped++
      return $false
    }

    $bakDst = Join-Path $BackupRoot $Label
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $bakDst) | Out-Null
    Move-Item -Path $Dst -Destination $bakDst -Force
    Write-Host "  [backed up] $bakDst" -ForegroundColor DarkGray
    $script:backedUp++
  }

  New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Dst) | Out-Null
  & $CopyAction
  Write-Host "  [installed] $Dst" -ForegroundColor Green
  return $true
}

try {
  if (-not $RepoRoot) {
    if ($DryRun) {
      $RemoteMode = $true
      Write-Host "  [remote preview] Source archive: $RepoZipUrl" -ForegroundColor DarkGray
    } else {
      $TempDir = Join-Path ([System.IO.Path]::GetTempPath()) ("ads-install-" + [guid]::NewGuid().ToString("N"))
      New-Item -ItemType Directory -Force -Path $TempDir | Out-Null
      $ZipPath = Join-Path $TempDir "repo.zip"
      Write-Host "Downloading $RepoZipUrl ..." -ForegroundColor DarkGray
      Invoke-WebRequest -Uri $RepoZipUrl -OutFile $ZipPath -UseBasicParsing
      Expand-Archive -Path $ZipPath -DestinationPath $TempDir -Force
      $Extracted = Get-ChildItem -Path $TempDir -Directory | Select-Object -First 1
      if (-not $Extracted -or -not (Test-Path (Join-Path $Extracted.FullName "skills"))) {
        throw "Downloaded archive did not contain expected skills/ directory."
      }
      $RepoRoot = $Extracted.FullName
    }
  }

  $DefaultSkillNames = @("art-director-studio", "ad-brief", "ad-research", "ad-packaging", "ad-campaign", "ad-demo-video")
  $DefaultAgentNames = @("art-director-agent.md", "brand-researcher.md", "production-qa.md")

  # 1. Antigravity plugin (full bundle: plugin.json + skills + agents + cli + assets)
  $agyRoot = Join-Path $HomeDir ".gemini\config\plugins"
  if ((Test-Path (Join-Path $HomeDir ".gemini")) -or $DryRun) {
    $agyDst = Join-Path $agyRoot "art-director-studio"
    Write-Host "`nDetected Antigravity:" -ForegroundColor White
    $null = Backup-And-Replace -Dst $agyDst -Label "antigravity\art-director-studio" -CopyAction {
      New-Item -ItemType Directory -Force -Path $agyDst | Out-Null
      Copy-Item (Join-Path $RepoRoot "plugin.json") $agyDst -Force
      Copy-Item (Join-Path $RepoRoot "README.md") $agyDst -Force
      Copy-Item (Join-Path $RepoRoot "assets") (Join-Path $agyDst "assets") -Recurse -Force
      Copy-Item (Join-Path $RepoRoot "skills") (Join-Path $agyDst "skills") -Recurse -Force
      Copy-Item (Join-Path $RepoRoot "agents") (Join-Path $agyDst "agents") -Recurse -Force
      if (Test-Path (Join-Path $RepoRoot "cli")) {
        Copy-Item (Join-Path $RepoRoot "cli") (Join-Path $agyDst "cli") -Recurse -Force
      }
    }
    $installed++
  }

  # 2. Claude Code / Cursor / Codex / Generic Agent Skills (~/.agents/skills)
  $targets = @(
    @{ Name = "Claude Code"; Key = "claude"; Check = (Join-Path $HomeDir ".claude"); Skills = (Join-Path $HomeDir ".claude\skills"); Agents = (Join-Path $HomeDir ".claude\agents") },
    @{ Name = "Cursor";      Key = "cursor"; Check = (Join-Path $HomeDir ".cursor"); Skills = (Join-Path $HomeDir ".cursor\skills"); Agents = "" },
    @{ Name = "Codex";       Key = "codex";  Check = (Join-Path $HomeDir ".codex");  Skills = (Join-Path $HomeDir ".codex\skills");  Agents = "" },
    @{ Name = "Skills.sh";   Key = "agents"; Check = (Join-Path $HomeDir ".agents"); Skills = (Join-Path $HomeDir ".agents\skills"); Agents = "" }
  )

  foreach ($t in $targets) {
    if (Test-Path $t.Check) {
      Write-Host "`nDetected $($t.Name):" -ForegroundColor White
      if ($RemoteMode) {
        foreach ($sn in $DefaultSkillNames) {
          $dst = Join-Path $t.Skills $sn
          $null = Backup-And-Replace -Dst $dst -Label "$($t.Key)\skills\$sn" -CopyAction {}
        }
        if ($t.Agents) {
          foreach ($an in $DefaultAgentNames) {
            $dst = Join-Path $t.Agents $an
            $null = Backup-And-Replace -Dst $dst -Label "$($t.Key)\agents\$an" -CopyAction {}
          }
        }
      } else {
        Get-ChildItem (Join-Path $RepoRoot "skills") -Directory | ForEach-Object {
          $src = $_.FullName
          $dst = Join-Path $t.Skills $_.Name
          $lbl = "$($t.Key)\skills\$($_.Name)"
          $null = Backup-And-Replace -Dst $dst -Label $lbl -CopyAction {
            Copy-Item -Path $src -Destination $dst -Recurse -Force
          }
        }
        if ($t.Agents) {
          Get-ChildItem (Join-Path $RepoRoot "agents") -Filter "*.md" | ForEach-Object {
            $src = $_.FullName
            $dst = Join-Path $t.Agents $_.Name
            $lbl = "$($t.Key)\agents\$($_.Name)"
            $null = Backup-And-Replace -Dst $dst -Label $lbl -CopyAction {
              Copy-Item -Path $src -Destination $dst -Force
            }
          }
        }
      }
      $installed++
    }
  }

  Write-Host "`nDone. Environments processed: $installed | Backed up: $backedUp | Skipped: $skipped" -ForegroundColor Cyan
  if ($backedUp -gt 0) {
    Write-Host "Backups saved safely outside agent scan dirs at: $BackupRoot" -ForegroundColor DarkGray
  }
  $scaffoldTip = Join-Path $HomeDir ".gemini\config\plugins\art-director-studio\skills\ad-brief\scripts\scaffold_brief.py"
  Write-Host "Tip: Scaffold a project brief anytime with:"
  Write-Host "  python `"$scaffoldTip`" --interactive"
} finally {
  if ($TempDir -and (Test-Path $TempDir)) {
    Remove-Item -Recurse -Force $TempDir -ErrorAction SilentlyContinue
  }
}
