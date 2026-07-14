"""CLI entrypoint for Paper2video."""

from __future__ import annotations

import argparse
from pathlib import Path

from .config import load_project
from .pipeline import VideoPipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build narrated MP4 from a paper presentation project")
    parser.add_argument(
        "--project-dir",
        type=Path,
        required=True,
        help="Directory containing project.yaml, presentation.pptx, and video/",
    )
    parser.add_argument(
        "--step",
        choices=["init-check", "render", "audio", "assemble", "preview", "captions", "burn", "list-voices", "all"],
        default="all",
    )
    parser.add_argument("--slides", metavar="START-END", help="Limit to slide range, e.g. 1-3")
    parser.add_argument(
        "--tts",
        choices=["auto", "edge-tts", "elevenlabs", "piper"],
        default="auto",
    )
    parser.add_argument("--force-elevenlabs", action="store_true")
    parser.add_argument("--whisper-captions", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    project = load_project(args.project_dir)
    project.video_dir.mkdir(parents=True, exist_ok=True)
    pipe = VideoPipeline(project)
    slide_range = pipe.parse_slide_range(args.slides)
    steps: list[str] = []
    engine = project.env.get("EDGE_TTS_VOICE", "edge-tts")
    total_s = 0.0

    if args.step == "list-voices":
        pipe.list_elevenlabs_voices()
        return

    if args.step == "init-check":
        print(f"Project: {project.title}")
        print(f"PPTX: {project.pptx} ({'ok' if project.pptx.is_file() else 'missing'})")
        print(f"Slides: {pipe.n_slides}")
        print(f"Scripts: {len(list(project.script_dir.glob('slide_*.md')))} files")
        return

    if args.step in ("render", "all"):
        print("== render slides ==")
        pipe.render_slides()
        steps.append("render")

    if args.step in ("audio", "all"):
        print("== synthesize audio ==")
        engine = pipe.synthesize_audio(slide_range, args.force_elevenlabs, args.tts)
        steps.append("audio")

    if args.step in ("assemble", "all"):
        print("== assemble video ==")
        total_s = pipe.assemble_video(slide_range)
        steps.append("assemble")

    if args.step == "preview":
        if not slide_range:
            raise ValueError("Use --slides 1-3 with --step preview")
        print("== preview ==")
        engine = pipe.synthesize_audio(slide_range, args.force_elevenlabs, args.tts)
        preview = project.video_dir / (
            f"{project.output_prefix}_preview_{args.tts}_slides_{slide_range[0]:02d}-{slide_range[1]:02d}.mp4"
        )
        total_s = pipe.assemble_video(slide_range, output=preview)
        steps.extend(["audio", f"preview->{preview.name}"])

    if args.step in ("captions", "all"):
        if not project.clean_mp4.is_file():
            raise FileNotFoundError("Run assemble first")
        print("== captions ==")
        pipe.build_captions(args.whisper_captions, slide_range)
        steps.append("captions")

    if args.step == "burn":
        pipe.burn_captions()
        steps.append("burn")

    if steps:
        if total_s == 0 and project.clean_mp4.is_file():
            total_s = pipe.audio_duration(project.clean_mp4)
        pipe.write_qa(engine, total_s, steps)
        print(f"Done. See {project.video_dir}")


if __name__ == "__main__":
    main()
