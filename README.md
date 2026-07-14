# Paper2video

Reusable pipeline for turning **scientific PPTX decks** into **1080p narrated MP4s** with burned-in captions.

Companion to paper-to-PPTX workflows (`nature-paper2ppt`). Paper-specific content stays in your paper repo; reusable tooling lives here.

## Features

- PPTX → 1920×1080 PNG (PowerPoint on Windows, LibreOffice elsewhere)
- Per-slide TTS: **ElevenLabs** → **edge-tts** → **Piper** (offline)
- FFmpeg assembly with loudness normalization
- Script-timed captions (Whisper optional)
- Incremental builds: `--slides 1-3`, `--step preview`

## Install

```powershell
git clone <REPOSITORY-URL> Paper2video
cd Paper2video
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[windows]"
```

On macOS or Linux, use `source .venv/bin/activate` and `python -m pip install -e .`.

## Quick start

```powershell
# 1. Scaffold a project
python scripts\init_project.py `
  "path\to\my_talk" --pptx deck.pptx --title "My paper talk"

# 2. Edit video/script/slide_XX.md and video/config.env

# 3. Preview
python -m paper2video `
  --project-dir "path\to\my_talk" --step preview --slides 1-3 --tts piper

# 4. Full build
python -m paper2video `
  --project-dir "path\to\my_talk" --step all --tts auto
```

## Project layout

```
my_talk/
  project.yaml              # title, pptx name, output prefix
  presentation.pptx
  slides2video.md           # optional production plan
  video/
    config.env              # TTS keys / engine
    script/slide_01.md      # narration (required, one per slide)
    slides/                 # rendered PNGs
    audio/                  # per-slide MP3
    captions/               # SRT
    *_narrated_1080p.mp4    # final output
```

## CLI reference

```text
python -m paper2video --project-dir PATH [--step STEP] [--slides 1-3] [--tts auto|edge-tts|elevenlabs|piper]
```

Steps: `init-check`, `render`, `audio`, `assemble`, `preview`, `captions`, `burn`, `list-voices`, `all`

## Agent skills (Cursor / Codex / Claude)

Install the skill symlink:

```powershell
.\scripts\install_skills.ps1
```

Skill path: `skills/paper2video/` — invoke as `/paper2video` or ask the agent to "build a narrated video from my slides".

For a collaborator-friendly setup and usage walkthrough, including Claude Code prompts and troubleshooting, see [Using Paper2video with Claude Code](docs/using-with-claude-code.md).

Upstream figure and deck skills live in [nature-skills](https://github.com/Yuan1z0825/nature-skills). Link the required skills with:

```powershell
git clone https://github.com/Yuan1z0825/nature-skills.git ..\nature-skills
.\scripts\install_nature_skills.ps1
.\scripts\install_skills.ps1
```

## Example

See `examples/risq/README.md` for a sample project layout based on the RisQ English presentation.

## License

Research tooling — use and adapt within your group.
