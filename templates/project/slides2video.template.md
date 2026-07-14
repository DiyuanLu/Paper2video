# {{TITLE}} — narrated MP4 production plan

## Goal

Create a polished **16:9, 1080p, 30 fps** narrated MP4 from the presentation deck, with burned-in captions.

**Source deck:** `{{PPTX}}`  
**Orchestrator:** Paper2video (`python -m paper2video`)  
**Project dir:** this folder

---

## Inputs

| File | Purpose |
|------|---------|
| `{{PPTX}}` | Slide visuals |
| `video/script/slide_XX.md` | Approved spoken narration (one file per slide) |
| `video/config.env` | TTS credentials and engine selection |
| `project.yaml` | Output names, slide count, render settings |

---

## Quick commands

```powershell
# Initialize (once), from your Paper2video checkout
python path\to\Paper2video\scripts\init_project.py `
  . --pptx presentation.pptx --title "{{TITLE}}"

# Full build
python -m paper2video --project-dir . --step all --tts auto

# Preview slides 1–3 with Piper (offline)
python -m paper2video --project-dir . --step preview --slides 1-3 --tts piper
```

---

## Narration rules

- One `video/script/slide_XX.md` per slide; body text is read verbatim.
- Keep claims aligned with the paper/preprint; state limitations where required.
- Target ~45–90 seconds per content slide unless cover/conclusion is shorter.

---

## QA checklist

- [ ] `video/slides/contact_sheet.png` — all slides render correctly
- [ ] Audio pacing matches slide complexity
- [ ] Captions spell gene names, metrics, and abbreviations correctly
- [ ] Preprint / not-peer-reviewed disclaimer audible on cover or interpretation slide
- [ ] Final MP4: `{output_prefix}_narrated_1080p.mp4`
