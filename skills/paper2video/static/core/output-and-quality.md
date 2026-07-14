# Paper2video — output and QA

## Required outputs

| Artifact | Location |
|----------|----------|
| Slide PNGs | `video/slides/slide_XX.png` |
| Contact sheet | `video/slides/contact_sheet.png` |
| Audio | `video/audio/slide_XX.mp3` |
| Clean video | `video/{output_prefix}_narrated_clean.mp4` |
| Final video | `video/{output_prefix}_narrated_1080p.mp4` |
| Captions | `video/captions/*.srt` |
| QA report | `video/qa_report.md` |

## Quality gates

### Render

- Slide count matches PPTX (PowerPoint may export duplicates — pipeline dedupes by slide number, keeps largest PNG).
- No clipped figures; fix upstream in PPTX if layout is wrong.

### Audio

- No slide script file missing.
- Pacing: ~45–90 s per content slide unless intentionally shorter.
- Technical terms pronounced correctly (edit script, re-run `--step audio`).

### Video

- 1920×1080, H.264 + AAC, loudness normalized.
- Total duration within target (typically 0.8–1.5 min × slide count for dense science talks).

### Captions

- Spell gene/protein names, cohort names, and metrics exactly as in the paper.
- Preprint disclaimer visible/heard where required.

## Severity rubric

| Level | Example | Action |
|-------|---------|--------|
| Blocker | Wrong primary result number | Fix script + rebuild audio onward |
| Major | Mispronounced gene name | Fix script + `--step audio` for that slide |
| Minor | Caption line break awkward | Edit SRT + `--step burn` |
| Cosmetic | Contact sheet label offset | Ignore |

## Integration with paper2ppt

1. `nature-paper2ppt` (or manual) → PPTX + speaker notes
2. `paper2video` init → seed `video/script/` from notes
3. Human edit scripts → full video build

Do not conflate the two skills in one invocation unless the user asks for both deliverables.
