# From Paper to Video with Claude Code

This guide is for collaborators starting from a fresh machine. The standard workflow always begins with a scientific paper and ends with a captioned 1080p MP4. Claude Code coordinates the scientific-content, presentation, and video stages; the local tools render the slides and assemble the video.

## End-to-end workflow

Use the skills in this order:

1. **Read and scope the paper.** Identify the research question, evidence, limitations, target audience, presentation language, and expected talk length. Use only claims and figures supported by the paper; do not invent results.
2. **Create or verify figures with `nature-figure`.** Use the paper’s approved figures where possible. If a figure must be created, reanalysed, or polished, `nature-figure` prepares it. It requires an explicit choice of Python or R.
3. **Build and review the deck with `nature-paper2ppt`.** It turns the paper and approved figures into a coherent PPTX with speaker notes, validates visual quality, and produces the deck used for video production.
4. **Produce the video with `paper2video`.** It converts speaker notes into per-slide narration, synthesizes audio, renders slides, creates captions, performs a preview build, and assembles the final MP4.
5. **Perform final QA.** Check the rendered contact sheet, narration, captions, `qa_report.md`, and the final video before sharing it.

Before beginning, install all three Claude skills used in this workflow: `nature-figure`, `nature-paper2ppt`, and `paper2video`.

## What you need

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) installed and signed in.
- Git and Python 3.10 or later.
- The source paper (PDF, manuscript, or another complete scientific source) and any approved source data or figures.
- A slide renderer:
  - **Windows:** Microsoft PowerPoint desktop application. This is required because the current Windows renderer uses PowerPoint automation.
  - **macOS/Linux:** LibreOffice, with `soffice` available on your `PATH`.
- Internet access for `edge-tts`, ElevenLabs, and the initial Piper voice-model download. A later Piper build can run offline once its voice model has been downloaded.

No separate FFmpeg installation is required: the Python package supplies the FFmpeg binary used by the pipeline.

## One-time setup

Set paths once for your machine. Replace the example values with your own checkout locations:

```powershell
$Paper2videoRoot = "path\to\Paper2video"
$NatureSkillsRoot = "path\to\nature-skills"
$PaperProject = "path\to\paper-project"
$VideoProject = "path\to\my-talk"
```

Clone Paper2video and install it in an isolated virtual environment:

```powershell
git clone <REPOSITORY-URL> $Paper2videoRoot
cd $Paper2videoRoot
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[windows]"
```

On macOS or Linux, activate with `source .venv/bin/activate` and install the base package instead:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

If PowerShell blocks virtual-environment activation, run `Set-ExecutionPolicy -Scope Process Bypass` in the current terminal, then activate again.

### Install upstream nature skills

The figure and deck stages come from the upstream **[nature-skills](https://github.com/Yuan1z0825/nature-skills)** repository. For this workflow you need:

| Skill | Purpose | Upstream docs |
|-------|---------|---------------|
| `nature-figure` | Create or polish scientific figures | [skills/nature-figure/README.md](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-figure) |
| `nature-paper2ppt` | Turn the paper into a reviewed PPTX | [skills/nature-paper2ppt/README.md](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-paper2ppt) |
| `_shared` | Shared terminology and fragments used by `nature-paper2ppt` | [skills/_shared](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/_shared) |

Clone the upstream repository once:

```powershell
git clone https://github.com/Yuan1z0825/nature-skills.git $NatureSkillsRoot
```

Then link the required skills into Claude Code from the Paper2video repository root:

```powershell
cd $Paper2videoRoot
.\scripts\install_nature_skills.ps1 -NatureSkillsRoot $NatureSkillsRoot
```

By default, the script looks for a sibling checkout at `..\nature-skills`. If you cloned there, you can omit `-NatureSkillsRoot`.

The linker creates junctions under `~/.claude/skills/` (and also Cursor/Codex if you use those tools). Copy the **full skill directories**, not just `SKILL.md`; these skills depend on `manifest.yaml`, `static/`, `references/`, and `_shared`.

If you use Codex instead of Claude Code, follow the upstream installer in [nature-skills/README_EN.md](https://github.com/Yuan1z0825/nature-skills/blob/main/README_EN.md) and run `scripts/update-codex-skills.sh --pull`.

### Install the Paper2video skill

From the Paper2video repository root, run:

```powershell
cd $Paper2videoRoot
.\scripts\install_skills.ps1
```

Restart Claude Code afterward. The script creates a junction at `~/.claude/skills/paper2video` that points to this checkout. Re-run both install scripts after moving or recloning either repository.

> The installers replace existing skill junctions or directories at those locations. Back up customized skills first.

## Create the presentation and video project

Keep the paper source, figures, deck, scripts, and generated output in a separate paper or talk directory—not inside this reusable tooling repository.

Start Claude Code from that directory:

```powershell
cd $PaperProject
claude
```

Ask Claude to complete the paper-to-deck stages before initializing video production:

```text
Create a presentation video from the paper in this project. First, identify the paper type, central claim, evidence chain, target audience, language, and an appropriate talk length. Use nature-figure only where figures need creation, re-analysis, or revision, and use nature-paper2ppt to create and review the PPTX. Reuse approved figures where possible. Do not invent results, numbers, or figure details. Stop after the PPTX review and report the final deck path.
```

When the deck has passed review, initialize the Paper2video project from the Paper2video repository:

```powershell
cd $Paper2videoRoot
python scripts\init_project.py $VideoProject `
  --pptx "$PaperProject\final-presentation.pptx" `
  --title "My paper talk"
```

The command copies the reviewed deck as `presentation.pptx`, creates `project.yaml`, and creates `video/script/slide_XX.md` files from the deck's speaker notes when they exist. Review every narration file for scientific accuracy and natural spoken language before building.

Copy the configuration template and choose a voice engine:

```powershell
Copy-Item "$VideoProject\video\config.env.example" `
  "$VideoProject\video\config.env"
```

Use one of these options in `video/config.env`:

- **Piper:** set `TTS_ENGINE=piper` for a local voice after the initial model download.
- **edge-tts:** set `TTS_ENGINE=edge-tts` for Microsoft’s cloud voices; no API key is required.
- **ElevenLabs:** set `TTS_ENGINE=elevenlabs`, `ELEVENLABS_API_KEY`, and `ELEVENLABS_VOICE_ID`.

Do not commit `video/config.env`: it can contain API keys.

## Produce and review the video with Claude Code

Open the newly initialized video project:

```powershell
cd $VideoProject
claude
```

Ask Claude to revise the narration without changing the approved deck:

```text
Use the paper2video skill. Review every file in video/script for scientific clarity and natural spoken English. Do not change the PPTX. Show me the proposed narration changes before editing.
```

After approving the scripts, ask it to build a small preview:

```text
Use the paper2video skill to render slides 1–3 with Piper and inspect the QA artifacts. Report any problems before building the full video.
```

Once the preview is satisfactory:

```text
Use the paper2video skill to build the complete video with the TTS engine configured in video/config.env. Verify the QA report and tell me the final output path.
```

Claude Code should use the project directory as `--project-dir`; it should not add paper-specific code to the Paper2video package.

## Manual commands

Run these from the Paper2video repository while the virtual environment is active:

```powershell
cd $Paper2videoRoot
.\.venv\Scripts\Activate.ps1

# Check whether the project has required inputs
python -m paper2video --project-dir $VideoProject --step init-check

# Render and narrate only the first three slides
python -m paper2video --project-dir $VideoProject `
  --step preview --slides 1-3 --tts piper

# Build the complete video using config.env
python -m paper2video --project-dir $VideoProject --step all --tts auto
```

The final MP4 is `video/<output_prefix>_narrated_1080p.mp4`. Review `video/qa_report.md` and `video/slides/contact_sheet.png` before sharing it.

## Common problems

- **`pywin32 required` or PowerPoint export fails on Windows:** activate the same virtual environment used for installation and confirm that Microsoft PowerPoint desktop is installed.
- **`LibreOffice (soffice) required` on macOS/Linux:** install LibreOffice and add its executable directory to `PATH`.
- **ElevenLabs credentials missing:** add both the API key and voice ID to `video/config.env`, or select Piper/edge-tts.
- **Piper model download fails:** use an internet connection for the first Piper build, or select `edge-tts`.
- **Wrong slide count or missing narration:** make sure the PPTX has not changed since initialization, then create one `video/script/slide_XX.md` file for each slide.
- **Claude does not recognize `nature-figure` or `nature-paper2ppt`:** clone [nature-skills](https://github.com/Yuan1z0825/nature-skills), run `.\scripts\install_nature_skills.ps1`, restart Claude Code, and confirm `~/.claude/skills/nature-paper2ppt`, `nature-figure`, and `_shared` exist.

