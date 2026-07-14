# Agent instructions — Paper2video

Conservative, minimal changes. This repo holds **reusable** video tooling, not paper-specific narration.

## Default Python

Activate the project virtual environment, then use `python`:

```powershell
cd path\to\Paper2video
.\.venv\Scripts\Activate.ps1
python -m paper2video --project-dir PATH ...
```

## When to use

User has (or will have) a PPTX deck and wants a narrated MP4. If no deck exists, use `nature-paper2ppt` first in the paper repo.

## Workflow

1. `scripts/init_project.py TARGET --pptx deck.pptx` if no `project.yaml`
2. Edit `video/script/slide_XX.md`
3. `python -m paper2video --project-dir TARGET --step preview --slides 1-3`
4. `python -m paper2video --project-dir TARGET --step all`

Load skill fragments from `skills/paper2video/` when routing agent behavior.

## Do not

- Commit API keys (`video/config.env`)
- Hardcode paper-specific paths into `paper2video/` package code
- Regenerate PPTX here unless explicitly asked

## Skill install

```powershell
cd path\to\Paper2video
.\scripts\install_skills.ps1
```
