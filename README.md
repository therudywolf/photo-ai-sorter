# photo-ai-sorter

**English** · [Русский](README.ru.md)

[![License: PolyForm Noncommercial 1.0.0](https://img.shields.io/badge/license-PolyForm%20Noncommercial%201.0.0-orange)](LICENSE)
[![tests](https://github.com/therudywolf/photo-ai-sorter/actions/workflows/tests.yml/badge.svg)](https://github.com/therudywolf/photo-ai-sorter/actions/workflows/tests.yml)
![platform: Windows, Linux](https://img.shields.io/badge/platform-Windows%20%7C%20Linux-blue)

Desktop app that sorts a mixed library of photos, videos and GIFs into folders with a vision model, finds duplicates and lets you review them before anything is deleted. The model runs locally (OpenCLIP) or behind any OpenAI-compatible API such as LM Studio. Python and CustomTkinter; the interface is in Russian.

![Duplicate review window: a group of three identical files, two named IMG_1001.jpg in different folders](docs/img/duplicates.png)

*The duplicate review window on a synthetic library: 66 pictures drawn with Pillow, no photographs. Five groups were found; the open one holds three identical files. Under each name is the folder relative to the scanned one, so two files named `IMG_1001.jpg` can be told apart. [tools/make_screenshots.py](tools/make_screenshots.py) rebuilds this picture.*

## Get it running

There is no release binary: no GitHub release exists yet, the app runs from source. Three steps:

1. Install Python 3.10 or newer (on Windows tick "Add python.exe to PATH").
2. Get the source: `git clone https://github.com/therudywolf/photo-ai-sorter.git`, or "Code → Download ZIP" on GitHub.
3. Start it. Windows: double-click [`Photo AI Sorter.cmd`](Photo%20AI%20Sorter.cmd). Linux: `chmod +x run.sh && ./run.sh` (macOS: the same script, not tried).

The launcher creates `.venv`, installs `requirements.txt` (PyTorch is large, so the first start can take several minutes), installs the CUDA build of PyTorch on an NVIDIA GPU when needed, starts the window and, on Windows, puts a shortcut on the desktop. Then pick a source and a result folder and press "Старт". `run.bat` and `run.sh` also take `gui` and `test`. More: [docs/USAGE.md](docs/USAGE.md).

## What it does

- **Scanning.** Photos (jpg, png, webp, heic, avif and more), videos (mp4, mov, mkv and more) and GIFs. Video frames come from FFmpeg, with OpenCV as a fallback.
- **Five tag modes.** "Стандартный" (Standard): 25 built-in categories. "Авто" (Auto): the model proposes folders. "Свободно" (Free): the model's own tag. "Свой список" (Custom list): only your tags. "Быстрая CLIP" (Fast CLIP).
- **Fast CLIP.** OpenCLIP scores every file against your tags on your machine, in four accuracy tiers up to ViT-L-14 at 576 px. Reference photos in `data/refs/<tag>/` raise the score of their tag. Unsure files go to review or, if enabled, to a vision model.
- **Vision model through an API.** `GET /v1/models` and `POST /v1/chat/completions`; the author uses LM Studio. Four profiles (`classifier`, `duplicate_verifier`, `screenshot_ocr`, `fast_preview`) keep their own model, timeout and prompt addition.
- **Review first, then resume.** "Только отчёт" (report only) classifies without copying and writes `_review_runs/sort-YYYYMMDD-HHMMSS/manifest.jsonl`. A stopped sort resumes from the local SQLite database; a hash cache skips files that are already sorted.
- **Duplicates.** Exact copies by size and SHA-256, perceptual signatures for similar photos and video frames (a moderately downscaled copy is matched too; the size and aspect-ratio limits are the `max_area_ratio` and `max_aspect_ratio` options), four search levels and an optional check of unclear pairs by the vision model. Deleting goes to the recycle bin; permanent deletion is a separate button with its own confirmation. Speed notes: [docs/DUPLICATE_SPEED.md](docs/DUPLICATE_SPEED.md).
- **Category aliases.** A JSON editor for the auto mode, for example `{"auto": "vehicles", "screen": "screenshots"}`. A larger map: [examples/category_aliases.example.json](examples/category_aliases.example.json).

## What you get

![Sort tab after a finished run: tag mode, folded LM Studio block, progress 66 / 66, summary line in the log](docs/img/main.png)

*The Sort tab at 1280x800 after a run on the same library, with the "LM Studio / OpenAI-compatible API" block folded. The classifier is a stub from the script, not a model.*

The result folder of that run (`docs/sort-example.txt`, written by the script; numbers are files per folder, the two exact copies were skipped as already processed):

```text
sorted/  (64 files in 6 folders)
|-- city/            12
|-- forest/          12
|-- night/           11
|-- sea/             13
|-- sunset/          12
|-- uncategorized/    4
`-- _review_runs/sort-YYYYMMDD-HHMMSS/  manifest.jsonl, meta.json
```

## What is not here

- **Telemetry.** There is none. The app talks to the API server you set. If that server is local, files stay on your machine; if it is remote, the images or video frames it classifies are sent there.
- **Downloads you may not expect.** The first run installs pip packages. Fast CLIP fetches the CLIP weights from OpenAI (up to about 900 MB for `ViT-L-14`) into `data/clip_weights/`.
- **Your data in git.** `.env.local`, `context_tags.json`, `category_aliases.json`, `gui_settings.json`, `tmp/`, `data/refs/`, `data/clip_weights/`, SQLite databases, review runs, duplicate journals and `ffmpeg-runtime` are in `.gitignore`: they can hold private photos and paths. Publish from git, not from a zip of the working folder.
- **Sample photos.** `examples/` holds JSON files only, with neutral tags. The pictures above are drawn by a script.

## Checks

```bash
python -m pip install -r requirements-dev.txt
python -m compileall -q app tests main.py
python -m ruff check app tests main.py scripts
python -m pytest -q                        # 240 tests
```

[CI](.github/workflows/tests.yml) runs them on Ubuntu and Windows with Python 3.10 to 3.12; a second workflow runs gitleaks. The Dockerfile repeats the compile and test steps only (`docker build -t photo-ai-sorter:test .`); it does not start the window. Folder map: [docs/PROJECT_LAYOUT.md](docs/PROJECT_LAYOUT.md). Changes: [CHANGELOG.md](CHANGELOG.md). State of the project: [docs/STATUS.md](docs/STATUS.md).

## Licence

[PolyForm Noncommercial License 1.0.0](LICENSE): source-available, free for noncommercial use, not open source. [LICENSE](LICENSE) is the text that counts; this summary is not legal advice.

- You may run, read, change, fork and share it for any noncommercial purpose: personal use, study, hobby projects, research, and use by charities, schools, public research bodies and government institutions.
- Keep the licence text and the notice from [NOTICE](NOTICE) with every copy and with the changes you share: `Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)`.
- Commercial use needs the author's written permission: selling it, putting it into a paid product or service, using it for a company's business.

Third-party components and the CLIP weights keep their own licences: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Formerly named PhotoAISorter. Contributions: [CONTRIBUTING.md](CONTRIBUTING.md).

## Security

See [SECURITY.md](SECURITY.md).
