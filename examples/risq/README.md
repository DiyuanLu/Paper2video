# RisQ English presentation — Paper2video example

This example shows the expected layout for a paper-specific video project. Keep the live project in your paper repository, not inside the Paper2video tooling repo.

```
my-paper-repo/analysis/presentations/risq_english/
  project.yaml
  risq_english_scientific_presentation.pptx
  slides2video.md
  build_video.py          # optional thin wrapper → paper2video CLI
  video/
    script/slide_01.md … slide_11.md
    config.env
    risq_narrated_1080p.mp4
```

## Run from the project directory

```powershell
cd path\to\my-paper-repo\analysis\presentations\risq_english
python -m paper2video --project-dir . --step all --tts auto

# Or preview first
python -m paper2video --project-dir . --step preview --slides 1-3 --tts piper
```

Install Paper2video once:

```powershell
git clone <REPOSITORY-URL> Paper2video
cd Paper2video
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[windows]"
```
