# Symlink paper2video skill for Cursor, Codex, and Claude Code
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$SkillSrc = Join-Path $Root "skills\paper2video"

$Targets = @(
    @{ Name = "Codex"; Path = Join-Path $env:USERPROFILE ".codex\skills\paper2video" },
    @{ Name = "Claude"; Path = Join-Path $env:USERPROFILE ".claude\skills\paper2video" },
    @{ Name = "Cursor"; Path = Join-Path $env:USERPROFILE ".cursor\skills\paper2video" }
)

foreach ($t in $Targets) {
    $parent = Split-Path -Parent $t.Path
    if (-not (Test-Path $parent)) {
        New-Item -ItemType Directory -Path $parent -Force | Out-Null
    }
    if (Test-Path $t.Path) {
        Remove-Item $t.Path -Force -Recurse
    }
    New-Item -ItemType Junction -Path $t.Path -Target $SkillSrc | Out-Null
    Write-Host "Linked $($t.Name) -> $SkillSrc"
}

Write-Host "Done. Restart Cursor / Claude / Codex to pick up the skill."
