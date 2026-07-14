"""Project configuration for a paper-to-video job."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore


PIPER_VOICES = {
    "en_US-lessac-medium": (
        "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx",
        "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json",
    ),
}


@dataclass
class ProjectConfig:
    project_dir: Path
    title: str = "Paper video"
    pptx_name: str = "presentation.pptx"
    output_prefix: str = "paper"
    slide_count: int | None = None
    fps: int = 30
    width: int = 1920
    height: int = 1080
    lead_out_s: float = 0.4
    env: dict[str, str] = field(default_factory=dict)

    @property
    def pptx(self) -> Path:
        return self.project_dir / self.pptx_name

    @property
    def video_dir(self) -> Path:
        return self.project_dir / "video"

    @property
    def slides_dir(self) -> Path:
        return self.video_dir / "slides"

    @property
    def audio_dir(self) -> Path:
        return self.video_dir / "audio"

    @property
    def script_dir(self) -> Path:
        return self.video_dir / "script"

    @property
    def captions_dir(self) -> Path:
        return self.video_dir / "captions"

    @property
    def segments_dir(self) -> Path:
        return self.video_dir / "segments"

    @property
    def piper_models_dir(self) -> Path:
        return self.video_dir / "piper_models"

    @property
    def config_env(self) -> Path:
        return self.video_dir / "config.env"

    @property
    def clean_mp4(self) -> Path:
        return self.video_dir / f"{self.output_prefix}_narrated_clean.mp4"

    @property
    def final_mp4(self) -> Path:
        return self.video_dir / f"{self.output_prefix}_narrated_1080p.mp4"

    @property
    def srt(self) -> Path:
        name = self.env.get("CAPTIONS_FILE", f"{self.output_prefix}_captions.srt")
        return self.captions_dir / name

    @property
    def qa_report(self) -> Path:
        return self.video_dir / "qa_report.md"

    def resolve_slide_count(self) -> int:
        if self.slide_count:
            return self.slide_count
        if not self.pptx.is_file():
            raise FileNotFoundError(f"PPTX not found: {self.pptx}")
        from pptx import Presentation

        return len(Presentation(str(self.pptx)).slides)


def _parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip()
        if key not in values or value:
            values[key] = value
    return values


def load_project(project_dir: Path) -> ProjectConfig:
    project_dir = project_dir.resolve()
    yaml_path = project_dir / "project.yaml"
    data: dict = {}
    if yaml_path.is_file():
        if yaml is None:
            raise RuntimeError("PyYAML required for project.yaml. pip install pyyaml")
        data = yaml.safe_load(yaml_path.read_text(encoding="utf-8")) or {}

    video_dir = project_dir / "video"
    env = _parse_env_file(video_dir / "config.env")
    example = _parse_env_file(video_dir / "config.env.example")
    for key, value in example.items():
        env.setdefault(key, value)
    for key, value in os.environ.items():
        if key.startswith(
            ("ELEVENLABS_", "EDGE_TTS_", "WHISPER_", "TTS_", "PIPER_", "CAPTIONS_")
        ):
            env[key] = value

    return ProjectConfig(
        project_dir=project_dir,
        title=data.get("title", project_dir.name),
        pptx_name=data.get("pptx", "presentation.pptx"),
        output_prefix=data.get("output_prefix", project_dir.name),
        slide_count=data.get("slide_count"),
        fps=int(data.get("fps", 30)),
        width=int(data.get("width", 1920)),
        height=int(data.get("height", 1080)),
        lead_out_s=float(data.get("lead_out_s", 0.4)),
        env=env,
    )
