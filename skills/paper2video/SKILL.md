---
name: paper2video
description: Build a narrated 1080p MP4 with burned-in captions from an existing scientific PPTX deck and per-slide narration scripts. Use when the user asks to turn slides/PPT/PPTX into a video, narrated talk, MP4, webinar recording, or slides2video workflow — especially after a paper2ppt deck exists. Supports ElevenLabs, edge-tts, and Piper TTS; PowerPoint export on Windows; incremental preview with --slides 1-3. Trigger on phrases like slides to video, paper to video, narrated presentation, make a video from my talk, 幻灯片转视频, 论文汇报视频, 配音PPT.
version: 0.1.0
author: Community contribution
---

# Paper2video — Router

Turn a **PPTX deck + narration scripts** into a **1080p narrated MP4**. This skill complements deck-building skills (e.g. `nature-paper2ppt`); it does not replace them.

**Repo:** local Paper2video checkout (the directory containing `paper2video/` and `skills/`)

## Routing protocol

### 1. Load manifest and core layer

Read [manifest.yaml](manifest.yaml). Load every file under `always_load`:

- `static/core/principles.md` — source of truth, TTS priority, deliverables
- `static/core/workflow.md` — init → preview → full build → QA
- `static/core/output-and-quality.md` — artifacts and quality gates

### 2. Confirm inputs

The project directory must contain:

- `project.yaml` (or run `scripts/init_project.py` first)
- Presentation PPTX (name from `project.yaml`)
- `video/script/slide_XX.md` for each slide

If the deck does not exist yet, use `nature-paper2ppt` first, then return here.

### 3. Configure TTS

Read `static/core/tts.md` when choosing voice engine. Default path:

- ElevenLabs if keys in `video/config.env`
- else edge-tts
- user-requested offline → Piper

### 4. Run the pipeline

Use the installed CLI (preferred):

```powershell
python -m paper2video `
  --project-dir PATH_TO_PROJECT --step all --tts auto
```

Preview first when scripts are new:

```powershell
... --step preview --slides 1-3 --tts piper
```

Do **not** reimplement FFmpeg/PowerPoint logic in the agent unless debugging a specific failure.

### 5. QA and delivery

Verify `video/qa_report.md`, `contact_sheet.png`, and final `{prefix}_narrated_1080p.mp4`. Fix narration scripts and re-run from `--step audio` for content errors.

## Project layout

```
my_talk/
  project.yaml
  presentation.pptx
  slides2video.md          # optional production plan
  video/
    config.env
    script/slide_01.md ...
    slides/ audio/ captions/ segments/
```

## Skill install (Cursor / Codex / Claude)

From the Paper2video repo root:

```powershell
$Paper2videoRoot = "path\to\Paper2video"
$SkillSrc = Join-Path $Paper2videoRoot "skills\paper2video"

New-Item -ItemType Junction -Force `
  -Path "$env:USERPROFILE\.claude\skills\paper2video" `
  -Target $SkillSrc
```

Or run `scripts/install_skills.ps1` from the Paper2video repo root.

## Why this split

- Reusable Python package (`paper2video/`) for deterministic builds
- Skill fragments for agent routing, QA, and TTS policy
- Per-paper content stays in the source paper repo, not in this tooling repo
