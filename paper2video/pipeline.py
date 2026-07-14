"""End-to-end narrated video pipeline."""

from __future__ import annotations

import asyncio
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import wave
from pathlib import Path

from .config import PIPER_VOICES, ProjectConfig


class VideoPipeline:
    def __init__(self, config: ProjectConfig) -> None:
        self.cfg = config
        self.n_slides = config.resolve_slide_count()

    def ffmpeg_exe(self) -> str:
        try:
            import imageio_ffmpeg

            return imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError as exc:
            raise RuntimeError("imageio-ffmpeg required. pip install imageio-ffmpeg") from exc

    @staticmethod
    def run(cmd: list[str], **kwargs) -> None:
        print("+", " ".join(cmd))
        subprocess.run(cmd, check=True, **kwargs)

    def read_script(self, slide_num: int) -> str:
        path = self.cfg.script_dir / f"slide_{slide_num:02d}.md"
        if not path.is_file():
            raise FileNotFoundError(f"Missing narration script: {path}")
        text = path.read_text(encoding="utf-8")
        lines = [ln for ln in text.splitlines() if not ln.startswith("#")]
        return " ".join(ln.strip() for ln in lines if ln.strip())

    def parse_slide_range(self, spec: str | None) -> tuple[int, int] | None:
        if not spec:
            return None
        match = re.fullmatch(r"(\d+)\s*[-:]\s*(\d+)", spec.strip())
        if not match:
            raise ValueError(f"Invalid slide range '{spec}'. Use e.g. 1-3")
        start, end = int(match.group(1)), int(match.group(2))
        if start < 1 or end > self.n_slides or start > end:
            raise ValueError(f"Slide range must be within 1–{self.n_slides}")
        return start, end

    def render_slides(self) -> None:
        cfg = self.cfg
        if not cfg.pptx.is_file():
            raise FileNotFoundError(f"PPTX not found: {cfg.pptx}")
        cfg.slides_dir.mkdir(parents=True, exist_ok=True)
        for old in cfg.slides_dir.glob("slide_*.png"):
            old.unlink()

        if sys.platform == "win32":
            try:
                import win32com.client  # type: ignore
            except ImportError as exc:
                raise RuntimeError("pywin32 required on Windows for PowerPoint export") from exc
            ppt = win32com.client.Dispatch("PowerPoint.Application")
            ppt.Visible = 1
            presentation = ppt.Presentations.Open(str(cfg.pptx.resolve()), WithWindow=False)
            export_dir = str((cfg.slides_dir / "_export").resolve())
            shutil.rmtree(export_dir, ignore_errors=True)
            Path(export_dir).mkdir(parents=True, exist_ok=True)
            presentation.Export(export_dir, "PNG", cfg.width, cfg.height)
            presentation.Close()
            ppt.Quit()
            exported = list(Path(export_dir).glob("*.PNG")) + list(Path(export_dir).glob("*.png"))
            by_num: dict[int, Path] = {}
            for src in exported:
                match = re.search(r"(\d+)", src.stem)
                if not match:
                    continue
                num = int(match.group(1))
                prev = by_num.get(num)
                if prev is None or src.stat().st_size > prev.stat().st_size:
                    by_num[num] = src
            if len(by_num) != self.n_slides:
                raise RuntimeError(
                    f"Expected {self.n_slides} slides, exported {len(by_num)} unique PNGs"
                )
            for index in range(1, self.n_slides + 1):
                shutil.copy2(by_num[index], cfg.slides_dir / f"slide_{index:02d}.png")
            shutil.rmtree(export_dir, ignore_errors=True)
        else:
            soffice = shutil.which("soffice")
            if not soffice:
                raise RuntimeError("LibreOffice (soffice) required on non-Windows")
            self.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(cfg.video_dir), str(cfg.pptx)])
            pdf = cfg.video_dir / cfg.pptx.with_suffix(".pdf").name
            import fitz

            doc = fitz.open(pdf)
            if len(doc) != self.n_slides:
                raise RuntimeError(f"Expected {self.n_slides} PDF pages, got {len(doc)}")
            matrix = fitz.Matrix(cfg.width / doc[0].rect.width, cfg.height / doc[0].rect.height)
            for index in range(self.n_slides):
                pix = doc[index].get_pixmap(matrix=matrix, alpha=False)
                pix.save(str(cfg.slides_dir / f"slide_{index + 1:02d}.png"))
            doc.close()
        self._make_contact_sheet()

    def _make_contact_sheet(self) -> None:
        from PIL import Image, ImageDraw

        cfg = self.cfg
        thumbs = []
        for i in range(1, self.n_slides + 1):
            img = Image.open(cfg.slides_dir / f"slide_{i:02d}.png").convert("RGB")
            img.thumbnail((480, 270))
            thumbs.append(img)
        cols = min(4, max(1, self.n_slides))
        rows = (self.n_slides + cols - 1) // cols
        canvas = Image.new("RGB", (cols * 500, rows * 320), "white")
        draw = ImageDraw.Draw(canvas)
        for i, thumb in enumerate(thumbs):
            x = (i % cols) * 500 + 10
            y = (i // cols) * 320 + 30
            canvas.paste(thumb, (x, y))
            draw.text((x, y - 22), f"Slide {i + 1:02d}", fill="black")
        canvas.save(cfg.slides_dir / "contact_sheet.png")

    def list_elevenlabs_voices(self) -> None:
        from elevenlabs.client import ElevenLabs

        api_key = self.cfg.env.get("ELEVENLABS_API_KEY", "")
        if not api_key:
            raise ValueError("Set ELEVENLABS_API_KEY in video/config.env")
        client = ElevenLabs(api_key=api_key)
        response = client.voices.get_all()
        voices = getattr(response, "voices", response)
        print("Available ElevenLabs voices (name | voice_id):")
        for voice in voices:
            print(f"  {getattr(voice, 'name', '?')} | {getattr(voice, 'voice_id', '?')}")

    def _synthesize_elevenlabs(self, text: str, out_mp3: Path) -> None:
        from elevenlabs.client import ElevenLabs

        env = self.cfg.env
        client = ElevenLabs(api_key=env["ELEVENLABS_API_KEY"])
        audio = client.text_to_speech.convert(
            voice_id=env["ELEVENLABS_VOICE_ID"],
            text=text,
            model_id=env.get("ELEVENLABS_MODEL", "eleven_turbo_v2_5"),
            output_format="mp3_44100_128",
        )
        out_mp3.write_bytes(b"".join(audio))

    async def _edge_tts_save(self, text: str, out_mp3: Path, voice: str) -> None:
        import edge_tts

        await edge_tts.Communicate(text, voice=voice).save(str(out_mp3))

    def _ensure_piper_model(self, voice_name: str) -> tuple[Path, Path]:
        if voice_name not in PIPER_VOICES:
            raise ValueError(f"Unknown Piper voice '{voice_name}'. Options: {list(PIPER_VOICES)}")
        models_dir = self.cfg.piper_models_dir
        models_dir.mkdir(parents=True, exist_ok=True)
        onnx = models_dir / f"{voice_name}.onnx"
        cfg = models_dir / f"{voice_name}.onnx.json"
        if not onnx.is_file() or not cfg.is_file():
            onnx_url, cfg_url = PIPER_VOICES[voice_name]
            print(f"  downloading Piper model {voice_name} ...")
            urllib.request.urlretrieve(onnx_url, onnx)
            urllib.request.urlretrieve(cfg_url, cfg)
        return onnx, cfg

    def _synthesize_piper(self, text: str, out_mp3: Path) -> None:
        from piper import PiperVoice

        voice_name = self.cfg.env.get("PIPER_VOICE", "en_US-lessac-medium")
        onnx, cfg_path = self._ensure_piper_model(voice_name)
        wav = out_mp3.with_suffix(".wav")
        voice = PiperVoice.load(str(onnx), config_path=str(cfg_path))
        chunks = list(voice.synthesize(text))
        if not chunks:
            raise RuntimeError("Piper returned no audio")
        with wave.open(str(wav), "wb") as handle:
            handle.setnchannels(chunks[0].sample_channels)
            handle.setsampwidth(chunks[0].sample_width)
            handle.setframerate(chunks[0].sample_rate)
            for chunk in chunks:
                handle.writeframes(chunk.audio_int16_bytes)
        ff = self.ffmpeg_exe()
        self.run([ff, "-y", "-i", str(wav), "-codec:a", "libmp3lame", "-qscale:a", "2", str(out_mp3)])
        wav.unlink(missing_ok=True)

    def _resolve_tts_engine(self, tts: str, force_elevenlabs: bool) -> str:
        env = self.cfg.env
        if force_elevenlabs:
            return "elevenlabs"
        if tts != "auto":
            return tts
        if env.get("TTS_ENGINE") in {"piper", "edge-tts", "elevenlabs"}:
            return env["TTS_ENGINE"]
        if env.get("ELEVENLABS_API_KEY") and env.get("ELEVENLABS_VOICE_ID"):
            return "elevenlabs"
        if env.get("TTS_ENGINE") == "piper" or env.get("PIPER_VOICE"):
            return "piper"
        return "edge-tts"

    def synthesize_audio(
        self,
        slide_range: tuple[int, int] | None = None,
        force_elevenlabs: bool = False,
        tts: str = "auto",
    ) -> str:
        cfg = self.cfg
        cfg.audio_dir.mkdir(parents=True, exist_ok=True)
        engine = self._resolve_tts_engine(tts, force_elevenlabs)
        if engine == "elevenlabs" and not (
            cfg.env.get("ELEVENLABS_API_KEY") and cfg.env.get("ELEVENLABS_VOICE_ID")
        ):
            raise ValueError("ElevenLabs selected but credentials missing in video/config.env")
        edge_voice = cfg.env.get("EDGE_TTS_VOICE", "en-US-JennyNeural")
        start, end = slide_range or (1, self.n_slides)
        backup_dir = cfg.audio_dir / "tts_backup"

        for slide_num in range(start, end + 1):
            text = self.read_script(slide_num)
            out_mp3 = cfg.audio_dir / f"slide_{slide_num:02d}.mp3"
            if out_mp3.is_file() and not (backup_dir / out_mp3.name).is_file():
                backup_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(out_mp3, backup_dir / out_mp3.name)
            if engine == "elevenlabs":
                self._synthesize_elevenlabs(text, out_mp3)
            elif engine == "piper":
                self._synthesize_piper(text, out_mp3)
            else:
                asyncio.run(self._edge_tts_save(text, out_mp3, edge_voice))
            print(f"  audio slide_{slide_num:02d}.mp3 ({engine})")
        return engine

    def audio_duration(self, path: Path) -> float:
        result = subprocess.run(
            [self.ffmpeg_exe(), "-i", str(path), "-f", "null", "-"],
            capture_output=True,
            text=True,
        )
        match = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", result.stderr)
        if not match:
            raise RuntimeError(f"Could not read duration of {path}")
        h, m, s = match.groups()
        return int(h) * 3600 + int(m) * 60 + float(s)

    def assemble_video(
        self,
        slide_range: tuple[int, int] | None = None,
        output: Path | None = None,
    ) -> float:
        cfg = self.cfg
        cfg.segments_dir.mkdir(parents=True, exist_ok=True)
        ff = self.ffmpeg_exe()
        durations: list[float] = []
        segment_paths: list[Path] = []
        start, end = slide_range or (1, self.n_slides)
        out_mp4 = output or cfg.clean_mp4

        for slide_num in range(start, end + 1):
            image = cfg.slides_dir / f"slide_{slide_num:02d}.png"
            audio = cfg.audio_dir / f"slide_{slide_num:02d}.mp3"
            if not image.is_file() or not audio.is_file():
                raise FileNotFoundError(f"Missing slide or audio for slide {slide_num}")
            dur = self.audio_duration(audio) + cfg.lead_out_s
            durations.append(dur)
            segment = cfg.segments_dir / f"seg_{slide_num:02d}.mp4"
            self.run(
                [
                    ff, "-y", "-loop", "1", "-i", str(image), "-i", str(audio),
                    "-c:v", "libx264", "-t", f"{dur:.3f}", "-pix_fmt", "yuv420p",
                    "-vf",
                    f"scale={cfg.width}:{cfg.height}:force_original_aspect_ratio=decrease,"
                    f"pad={cfg.width}:{cfg.height}:(ow-iw)/2:(oh-ih)/2:color=white",
                    "-r", str(cfg.fps), "-c:a", "aac", "-b:a", "192k", "-shortest", str(segment),
                ]
            )
            segment_paths.append(segment)

        concat_list = cfg.video_dir / "concat.txt"
        concat_list.write_text(
            "".join(f"file '{p.resolve().as_posix()}'\n" for p in segment_paths),
            encoding="utf-8",
        )
        self.run(
            [
                ff, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                str(out_mp4),
            ]
        )
        return sum(durations)

    @staticmethod
    def _format_srt_time(seconds: float) -> str:
        ms = int(round(seconds * 1000))
        hours, rem = divmod(ms, 3_600_000)
        minutes, rem = divmod(rem, 60_000)
        secs, millis = divmod(rem, 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    def build_script_captions(self, slide_range: tuple[int, int] | None = None) -> None:
        cfg = self.cfg
        cfg.captions_dir.mkdir(parents=True, exist_ok=True)
        start, end = slide_range or (1, self.n_slides)
        lines: list[str] = []
        cursor = 0.0
        cue = 1
        for slide_num in range(start, end + 1):
            audio = cfg.audio_dir / f"slide_{slide_num:02d}.mp3"
            text = self.read_script(slide_num)
            duration = self.audio_duration(audio) + cfg.lead_out_s
            words = text.split()
            if not words:
                cursor += duration
                continue
            chunk_count = max(1, (len(words) + 11) // 12)
            chunk_len = max(1, (len(words) + chunk_count - 1) // chunk_count)
            chunk_dur = duration / chunk_count
            for chunk_index in range(chunk_count):
                start_t = cursor + chunk_index * chunk_dur
                end_t = cursor + (chunk_index + 1) * chunk_dur
                chunk_words = words[chunk_index * chunk_len : (chunk_index + 1) * chunk_len]
                if not chunk_words:
                    continue
                lines.extend([str(cue), f"{self._format_srt_time(start_t)} --> {self._format_srt_time(end_t)}", " ".join(chunk_words), ""])
                cue += 1
            cursor += duration
        cfg.srt.write_text("\n".join(lines), encoding="utf-8")

    def build_whisper_captions(self) -> None:
        from faster_whisper import WhisperModel

        cfg = self.cfg
        model = WhisperModel(cfg.env.get("WHISPER_MODEL", "base.en"), device="cpu", compute_type="int8")
        segments, _ = model.transcribe(str(cfg.clean_mp4), beam_size=5, word_timestamps=False)
        lines: list[str] = []
        for index, segment in enumerate(segments, start=1):
            lines.extend([
                str(index),
                f"{self._format_srt_time(segment.start)} --> {self._format_srt_time(segment.end)}",
                segment.text.strip(),
                "",
            ])
        cfg.srt.write_text("\n".join(lines), encoding="utf-8")

    def burn_captions(self) -> None:
        cfg = self.cfg
        if not cfg.srt.is_file() or not cfg.clean_mp4.is_file():
            raise FileNotFoundError("Missing clean MP4 or SRT for caption burn-in")
        ff = self.ffmpeg_exe()
        cwd = os.getcwd()
        rel_srt = cfg.srt.relative_to(cfg.video_dir).as_posix()
        try:
            os.chdir(cfg.video_dir)
            self.run(
                [
                    ff, "-y", "-i", cfg.clean_mp4.name,
                    "-vf",
                    f"subtitles={rel_srt}:force_style="
                    "'FontName=Arial,FontSize=22,PrimaryColour=&HFFFFFF,"
                    "OutlineColour=&H000000,Outline=2,MarginV=40'",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "copy",
                    cfg.final_mp4.name,
                ]
            )
        finally:
            os.chdir(cwd)

    def build_captions(self, use_whisper: bool = False, slide_range: tuple[int, int] | None = None) -> None:
        if use_whisper:
            try:
                self.build_whisper_captions()
            except Exception as exc:
                print(f"Whisper failed ({exc}); using script-timed captions")
                self.build_script_captions(slide_range)
        else:
            self.build_script_captions(slide_range)
        self.burn_captions()

    def write_qa(self, engine: str, total_s: float, steps: list[str]) -> None:
        cfg = self.cfg
        cfg.video_dir.mkdir(parents=True, exist_ok=True)
        cfg.qa_report.write_text(
            "\n".join([
                f"# QA report — {cfg.title}",
                "",
                f"- **Steps run:** {', '.join(steps)}",
                f"- **Slides:** {self.n_slides}",
                f"- **TTS engine:** {engine}",
                f"- **Approx. duration:** {total_s / 60:.1f} min",
                f"- **Clean MP4:** `{cfg.clean_mp4.name}`",
                f"- **Captioned MP4:** `{cfg.final_mp4.name}`" if cfg.final_mp4.is_file() else "- **Captioned MP4:** not built",
                f"- **Captions:** `{cfg.srt.name}`" if cfg.srt.is_file() else "- **Captions:** not built",
                "",
                "## Manual follow-up",
                "- Review `video/slides/contact_sheet.png`",
                "- Correct scientific terms in SRT if needed",
                "- Confirm preprint / limitation disclaimers are audible where required",
            ]) + "\n",
            encoding="utf-8",
        )
