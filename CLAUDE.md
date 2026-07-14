# Claude Code — Paper2video

This file mirrors `AGENTS.md` for Claude Code sessions.

## Skill

Install once from your local Paper2video checkout:

```powershell
cd path\to\Paper2video
.\scripts\install_skills.ps1
```

Then invoke **paper2video** when the user wants slides/PPTX → narrated MP4.

Read `skills/paper2video/SKILL.md` and load manifest fragments before running builds.

## Python

Use the project virtual environment:

```powershell
cd path\to\Paper2video
.\.venv\Scripts\Activate.ps1
python -m paper2video --project-dir PROJECT_DIR --step all
```

Install package: `python -m pip install -e ".[windows]"` from this repo root.

## Paper content vs tooling

- **This repo:** CLI, templates, skills
- **Paper repo:** PPTX, narration scripts, final MP4 outputs

Never put paper-specific logic in the shared package; use `project.yaml` in the paper project directory.
