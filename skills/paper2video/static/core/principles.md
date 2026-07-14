# Paper2video — core principles

## Purpose

Turn an existing scientific **PPTX deck** plus per-slide narration scripts into a **1080p narrated MP4** with burned-in captions. Paper2video is the video companion to paper-to-PPTX skills (e.g. `nature-paper2ppt`).

## Source of truth

1. **Deck** — `presentation.pptx` (or name in `project.yaml`)
2. **Narration** — `video/script/slide_XX.md` (one file per slide; non-heading lines are spoken)
3. **Config** — `project.yaml` + `video/config.env`

Do not regenerate slide visuals here unless the user explicitly asks. Fix the deck upstream, then re-render.

## Operating mode

- **Deck-first:** assume PPTX already exists from a paper2ppt workflow.
- **Script-first timing:** default captions are timed from narration scripts + audio duration (reliable on Windows agent shells).
- **Incremental:** support `--slides 1-3` and `--step preview` before full builds.
- **Conservative claims:** narration must match the paper; include preprint / limitation disclaimers where the science requires it.

## TTS priority

| Rank | Engine | When |
|------|--------|------|
| 1 | ElevenLabs | API key present; best quality |
| 2 | edge-tts | Free cloud fallback; no key |
| 3 | Piper | Offline / open-source; downloads voice model on first use |

Set `TTS_ENGINE` in `video/config.env` or pass `--tts`.

## Deliverables

Under `video/`:

- `slides/slide_XX.png` + `contact_sheet.png`
- `audio/slide_XX.mp3`
- `{prefix}_narrated_clean.mp4` — no captions
- `{prefix}_narrated_1080p.mp4` — captions burned in
- `captions/*.srt`
- `qa_report.md`
