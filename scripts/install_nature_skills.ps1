# Link upstream nature-skills needed for paper-to-video workflows.
param(
    [string]$NatureSkillsRoot = ""
)

$ErrorActionPreference = "Stop"

$RequiredSkills = @(
    "_shared",
    "nature-figure",
    "nature-paper2ppt"
)

if (-not $NatureSkillsRoot) {
    $NatureSkillsRoot = Join-Path (Split-Path -Parent $PSScriptRoot) "nature-skills"
}

$SkillsSrc = Join-Path $NatureSkillsRoot "skills"
if (-not (Test-Path $SkillsSrc)) {
    throw @"
nature-skills checkout not found at: $NatureSkillsRoot

Clone it first:
  git clone https://github.com/Yuan1z0825/nature-skills.git `"$NatureSkillsRoot`"

Then rerun:
  .\scripts\install_nature_skills.ps1 -NatureSkillsRoot `"$NatureSkillsRoot`"
"@
}

$Targets = @(
    @{ Name = "Codex"; Path = Join-Path $env:USERPROFILE ".codex\skills" },
    @{ Name = "Claude"; Path = Join-Path $env:USERPROFILE ".claude\skills" },
    @{ Name = "Cursor"; Path = Join-Path $env:USERPROFILE ".cursor\skills" }
)

foreach ($skill in $RequiredSkills) {
    $src = Join-Path $SkillsSrc $skill
    if (-not (Test-Path $src)) {
        throw "Missing required skill directory: $src"
    }
}

foreach ($t in $Targets) {
    if (-not (Test-Path $t.Path)) {
        New-Item -ItemType Directory -Path $t.Path -Force | Out-Null
    }
    foreach ($skill in $RequiredSkills) {
        $src = Join-Path $SkillsSrc $skill
        $dest = Join-Path $t.Path $skill
        if (Test-Path $dest) {
            Remove-Item $dest -Force -Recurse
        }
        New-Item -ItemType Junction -Path $dest -Target $src | Out-Null
        Write-Host "Linked $($t.Name) $skill -> $src"
    }
}

Write-Host "Done. Restart Cursor / Claude / Codex to pick up nature skills."
