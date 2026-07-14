# Paper2video — TTS selection

## Auto mode (`--tts auto` or `TTS_ENGINE=auto`)

1. If `ELEVENLABS_API_KEY` and `ELEVENLABS_VOICE_ID` are set → **ElevenLabs**
2. Else if `TTS_ENGINE=piper` or `PIPER_VOICE` set → **Piper**
3. Else → **edge-tts** with `EDGE_TTS_VOICE` (default `en-US-JennyNeural`)

## ElevenLabs

- Best for final delivery when API budget allows.
- Use `eleven_turbo_v2_5` for lower character usage on free tier.
- List voices: `--step list-voices`

## edge-tts

- No API key; good draft quality.
- Regenerates per slide; existing audio backed up to `video/audio/tts_backup/`.

## Piper (open-source offline)

- Package: `piper-tts` (OHF-Voice/piper1-gpl).
- Default voice: `en_US-lessac-medium` (downloaded to `video/piper_models/` on first use).
- Slower than cloud TTS but fully local.

## Captions

- **Default:** script-timed SRT from narration text chunked ~12 words per cue.
- **Optional:** `--whisper-captions` transcribes clean MP4 with faster-whisper (may fail in some Windows agent shells — fall back to script timing).

## Environment variables

See `templates/project/video/config.env.example` for the full list.
