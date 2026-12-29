<#
.SYNOPSIS
  Install Art Director Studio plugin & skills across detected AI agents on Windows.
.PARAMETER DryRun
  Show what would be installed without copying or modifying any files.
#>
param(
  [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$HomeDir = $env:USERPROFILE

Write-Host "Art Director Studio — Multi-Agent Installer (Windows)" -ForegroundColor Cyan
if ($DryRun) { Write-Host "[DRY RUN MODE — no files will be written]" -ForegroundColor Yellow }

function Copy-Safe([string]$Src, [string]$Dst) {
  if ($DryRun) {
    Write-Host "  [would copy] $Src -> $Dst"
    return
  }
  New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Dst) | Out-Null
  if (Test-Path $Dst) { Remove-Item -Recurse -Force $Dst }
  Copy-Item -Path $Src -Destination $Dst -Recurse -Force
  Write-Host "  [installed]  $Dst" -ForegroundColor Green
}

$installed = 0

# 1. Antigravity plugin (full bundle: plugin.json + skills + agents + logo)
$agyRoot = Join-Path $HomeDir ".gemini\config\plugins"
if ((Test-Path (Join-Path $HomeDir ".gemini")) -or $DryRun) {
  $agyDst = Join-Path $agyRoot "art-director-studio"
  Write-Host "`nDetected Antigravity:" -ForegroundColor White
  if ($DryRun) {
    Write-Host "  [would install plugin] $agyDst"
  } else {
    if (Test-Path $agyDst) { Remove-Item -Recurse -Force $agyDst }
    New-Item -ItemType Directory -Force -Path $agyDst | Out-Null
    Copy-Item (Join-Path $RepoRoot "plugin.json") $agyDst -Force
    Copy-Item (Join-Path $RepoRoot "README.md") $agyDst -Force
    Copy-Item (Join-Path $RepoRoot "assets") (Join-Path $agyDst "assets") -Recurse -Force
    Copy-Item (Join-Path $RepoRoot "skills") (Join-Path $agyDst "skills") -Recurse -Force
    Copy-Item (Join-Path $RepoRoot "agents") (Join-Path $agyDst "agents") -Recurse -Force
    Write-Host "  [installed plugin] $agyDst" -ForegroundColor Green
  }
  $installed++
}

# 2. Claude Code / Cursor / Codex / Generic Agent Skills (~/.agents/skills)
$targets = @(
  @{ Name = "Claude Code"; Check = (Join-Path $HomeDir ".claude"); Skills = (Join-Path $HomeDir ".claude\skills"); Agents = (Join-Path $HomeDir ".claude\agents") },
  @{ Name = "Cursor";      Check = (Join-Path $HomeDir ".cursor"); Skills = (Join-Path $HomeDir ".cursor\skills"); Agents = "" },
  @{ Name = "Codex";       Check = (Join-Path $HomeDir ".codex");  Skills = (Join-Path $HomeDir ".codex\skills");  Agents = "" },
  @{ Name = "Skills.sh";   Check = (Join-Path $HomeDir ".agents"); Skills = (Join-Path $HomeDir ".agents\skills"); Agents = "" }
)

foreach ($t in $targets) {
  if (Test-Path $t.Check) {
    Write-Host "`nDetected $($t.Name):" -ForegroundColor White
    Get-ChildItem (Join-Path $RepoRoot "skills") -Directory | ForEach-Object {
      Copy-Safe $_.FullName (Join-Path $t.Skills $_.Name)
    }
    if ($t.Agents) {
      Get-ChildItem (Join-Path $RepoRoot "agents") -Filter "*.md" | ForEach-Object {
        if ($DryRun) { Write-Host "  [would copy] $($_.FullName) -> $(Join-Path $t.Agents $_.Name)" }
        else {
          New-Item -ItemType Directory -Force -Path $t.Agents | Out-Null
          Copy-Item $_.FullName (Join-Path $t.Agents $_.Name) -Force
          Write-Host "  [installed]  $(Join-Path $t.Agents $_.Name)" -ForegroundColor Green
        }
      }
    }
    $installed++
  }
}

Write-Host "`nDone. Configured $installed agent environment(s)." -ForegroundColor Cyan
Write-Host "Tip: Scaffold a project brief anytime with:"
Write-Host "  python `"$RepoRoot\cli\scaffold_brief.py`" --interactive"
