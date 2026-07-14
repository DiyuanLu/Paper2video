"""Scaffold a new paper-to-video project directory."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates" / "project"


def _extract_speaker_notes(pptx: Path) -> list[str]:
    from pptx import Presentation

    prs = Presentation(str(pptx))
    notes: list[str] = []
    for slide in prs.slides:
        text = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame.text:
            text = slide.notes_slide.notes_text_frame.text.strip()
        notes.append(text)
    return notes


def init_project(target: Path, pptx: Path | None, title: str, output_prefix: str) -> None:
    if yaml is None:
        raise RuntimeError("PyYAML required. pip install pyyaml")
    target.mkdir(parents=True, exist_ok=True)
    video = target / "video"
    script = video / "script"
    script.mkdir(parents=True, exist_ok=True)

    shutil.copy2(TEMPLATE / "video" / "config.env.example", video / "config.env.example")
    if not (video / "config.env.example").exists():
        (video / "config.env.example").write_text(
            (ROOT / "templates" / "project" / "video" / "config.env.example").read_text(encoding="utf-8"),
            encoding="utf-8",
        )

    dest_pptx = target / "presentation.pptx"
    if pptx:
        shutil.copy2(pptx, dest_pptx)
    elif not dest_pptx.is_file():
        print("Note: copy your deck to presentation.pptx")

    slide_count = None
    if dest_pptx.is_file():
        notes = _extract_speaker_notes(dest_pptx)
        slide_count = len(notes)
        for index, note in enumerate(notes, start=1):
            body = note or f"[Write narration for slide {index}]"
            (script / f"slide_{index:02d}.md").write_text(
                f"# Slide {index:02d}\n\n{body}\n",
                encoding="utf-8",
            )

    meta = {
        "title": title,
        "pptx": "presentation.pptx",
        "output_prefix": output_prefix,
        "slide_count": slide_count,
    }
    (target / "project.yaml").write_text(yaml.safe_dump(meta, sort_keys=False), encoding="utf-8")
    print(f"Initialized {target}")
    if slide_count:
        print(f"  slides: {slide_count}")
        print(f"  scripts seeded from speaker notes in video/script/")


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize a Paper2video project")
    parser.add_argument("target", type=Path, help="New project directory")
    parser.add_argument("--pptx", type=Path, help="Source PPTX to copy")
    parser.add_argument("--title", default="Paper video")
    parser.add_argument("--output-prefix", default=None)
    args = parser.parse_args()
    prefix = args.output_prefix or args.target.name.replace(" ", "_").lower()
    init_project(args.target.resolve(), args.pptx, args.title, prefix)


if __name__ == "__main__":
    main()
