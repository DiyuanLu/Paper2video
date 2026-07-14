# Paper2video — workflow

Run these steps in order. Use the Paper2video CLI; do not reimplement FFmpeg/PowerPoint logic inline unless debugging.

## 0. Prerequisites

- Python 3.10+ with dependencies from `requirements.txt`
- **Windows:** Microsoft PowerPoint + `pywin32` for slide export
- **Linux/macOS:** LibreOffice (`soffice`) + PyMuPDF for PDF→PNG fallback
- FFmpeg via `imageio-ffmpeg` (installed with requirements)

Install once:

```powershell
cd path\to\Paper2video
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[windows]"
```

## 1. Initialize project

If starting fresh:

```powershell
python scripts\init_project.py TARGET_DIR --pptx deck.pptx --title "My paper talk"
```

This creates `project.yaml`, `video/script/slide_XX.md` (from speaker notes), and `video/config.env.example`.

**Edit narration scripts** before building. Remove markdown headings from spoken text (lines starting with `#` are ignored).

## 2. Write / refine `slides2video.md`

Copy `templates/project/slides2video.template.md` to the project dir. Document slide arc, claim guardrails, and target duration.

## 3. Configure TTS

Copy `video/config.env.example` → `video/config.env`. Set ElevenLabs keys or `TTS_ENGINE=piper|edge-tts`.

## 4. Preview (recommended)

```powershell
python -m paper2video --project-dir PROJECT --step preview --slides 1-3 --tts piper
```

Review audio pacing and slide rendering before a full run.

## 5. Full build

```powershell
python -m paper2video --project-dir PROJECT --step all --tts auto
```

Steps executed: `render` → `audio` → `assemble` → `captions` (script-timed SRT + burn-in).

## 6. QA

Read `video/qa_report.md`. Manually check:

- `video/slides/contact_sheet.png`
- Gene names, metrics, abbreviations in SRT
- Scientific disclaimers on cover / limitations slides

## Partial steps

| Step | Purpose |
|------|---------|
| `init-check` | Verify paths and script count |
| `render` | PPTX → PNG |
| `audio` | TTS per slide |
| `assemble` | Concat segments → clean MP4 |
| `captions` | SRT + burn into final MP4 |
| `burn` | Re-burn captions only |
| `list-voices` | ElevenLabs voice IDs |
