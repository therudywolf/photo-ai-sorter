# photo-ai-sorter

**English** · [Русский](README.ru.md)

[![License: PolyForm Noncommercial 1.0.0](https://img.shields.io/badge/license-PolyForm%20Noncommercial%201.0.0-orange)](LICENSE)
[![tests](https://github.com/therudywolf/photo-ai-sorter/actions/workflows/tests.yml/badge.svg)](https://github.com/therudywolf/photo-ai-sorter/actions/workflows/tests.yml)

Desktop tool that sorts mixed photo, video and GIF libraries into folders with a vision model, finds duplicates and lets you review them before anything is deleted. Python and CustomTkinter; Windows is the main platform, Linux works through `run.sh`. The interface is in Russian. Source-available under the PolyForm Noncommercial License: free for noncommercial use, not open source. Formerly PhotoAISorter.

It is meant for private local libraries. Files stay on your machine when the API server you configure is local. If you point the app at a remote server, the images or video frames it classifies are sent there.

## What it does

- **Scanning.** Photos (jpg, png, webp, heic, avif and more), videos (mp4, mov, mkv and more) and GIFs. Video frames come from FFmpeg, with OpenCV as a fallback: 3 frames per video (start, middle, end) in the API modes, 3, 5, 7 or 9 in Fast CLIP depending on the accuracy tier.
- **Five tag modes.** "Стандартный" (Standard) sorts into a fixed list of 25 built-in categories: humans, animals, vehicles, screenshots and memes, landscapes, tech, hobbies and others. "Авто" (Auto) lets the model propose folders and merges synonyms and caps the depth. "Свободно" (Free) takes the model's hierarchical tag as it is. "Свой список" (Custom list) uses only your tags, each with an optional description. "Быстрая CLIP" (Fast CLIP) is the hybrid mode below.
- **Fast CLIP.** OpenCLIP scores every file against your tags locally. Four accuracy tiers, from ViT-B-32 at 384 px without crops to the default Ultra: ViT-L-14 at 576 px with 9 crops. The large models need a GPU; on CPU the tiers fall back to ViT-B-16 or ViT-B-32. Reference photos in `data/refs/<tag>/` raise the score of the tag they belong to. Heuristics look at file names only and cover screenshots, receipts and documents. Files CLIP is unsure of go to review or, if you enable it, to a vision model through the API.
- **Any OpenAI-compatible API** for the vision model: `GET /v1/models` and `POST /v1/chat/completions`. The author uses it with LM Studio; any server that speaks the same API should work. Model profiles `classifier`, `duplicate_verifier`, `screenshot_ocr` and `fast_preview` keep API base, model, workers, timeout, max tokens, temperature and a prompt addition per role.
- **Review first and resume.** "Только отчёт" (report only) classifies without copying and writes `_review_runs/sort-YYYYMMDD-HHMMSS/manifest.jsonl`: source path, SHA-256, category, candidates, confidence, short reason, review flag. A stopped or crashed sort resumes from the local SQLite database; a hash cache skips files that are already sorted.
- **Duplicates.** Exact copies (by size, then hash), perceptual signatures for similar photos and video frames, four levels from "Только полные копии (быстро)" to "Максимум", and an optional check of unclear pairs by the vision model. The review window shows groups with keep and delete selection. Deleting goes to the recycle bin through `send2trash`; permanent deletion is a separate button with its own confirmation.
- **Category aliases.** A JSON editor for the auto mode: `{"auto": "vehicles", "screen": "screenshots"}`. A larger starter map is in [examples/category_aliases.example.json](examples/category_aliases.example.json).

## What is not here

- **Telemetry.** There is none. The app talks to the API server you set, and the first run downloads pip packages and, for Fast CLIP, the CLIP weights from OpenAI (up to about 900 MB for `ViT-L-14`) into `data/clip_weights/`.
- **Your data in git.** `.env.local`, `context_tags.json`, `category_aliases.json`, `gui_settings.json`, `tmp/`, `data/refs/`, `data/clip_weights/`, SQLite databases, review runs, duplicate journals and `ffmpeg-runtime` are in `.gitignore`: they can hold private photos and paths. Publish from git, not from a zip of the working folder.
- **Sample photos.** `examples/` holds JSON files only, with neutral tags.

## Quick start

Needs Python 3.10 or newer and internet on first run (pip and the CLIP weights).

| OS | What to run |
|----|-------------|
| Windows | double-click [`Photo AI Sorter.cmd`](Photo%20AI%20Sorter.cmd) |
| Linux (macOS: the same script, not tried) | `chmod +x run.sh && ./run.sh` |

The launcher creates `.venv`, installs `requirements.txt`, installs CUDA PyTorch (`requirements-gpu.txt`) on an NVIDIA GPU when needed and starts the GUI. On Windows it also puts a "Photo AI Sorter" shortcut on the desktop at the first start. The first launch can take several minutes. `run.bat` and `run.sh` take `gui` and `test` (`run.bat test`, `./run.sh test`).

By hand:

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt   # Linux and macOS: .venv/bin/python
.venv/Scripts/python main.py
```

### Fast CLIP in the GUI

1. Tag mode "Быстрая CLIP".
2. Panel "Локальный CLIP": "Точность" (Быстро, Баланс, Макс, Ультра), "CLIP" (Авто, GPU, CPU), "VLM fallback" for uncertain files, "Скачать веса CLIP" to fetch the weights before a long run.
3. Your tags in "Теги…" and reference photos in "Эталоны…" (`data/refs/<tag>/`). The tag sets live in `tmp/app_state/context_tags.json`; an example is [examples/context_tags.example.json](examples/context_tags.example.json).

Thresholds are in `gui_settings.json` under `fast_classify` (`confidence_threshold`, `min_margin`, `exemplar_boost`). Fine labels can fold into a parent folder: see [examples/hybrid_virtual_aliases.example.json](examples/hybrid_virtual_aliases.example.json) and put the same pattern into your local `category_aliases.json`. More on getting accuracy: [docs/ACCURACY_RU.md](docs/ACCURACY_RU.md) (Russian).

### API access

No key is committed. For a server that wants a bearer token:

```bash
PHOTO_AI_SORTER_API_BASE=http://127.0.0.1:1234
PHOTO_AI_SORTER_API_KEY=your-local-key
PHOTO_AI_SORTER_MODEL=local-model
```

The same variables can go into a `.env.local` next to `run.bat` (ignored by git). The GUI also has an API key field; its value is stored in plain text in `tmp/app_state/secrets.json` (ignored by git), never in the tracked files.

Setup with LM Studio: start its server, load a vision-capable model, set the base URL in the GUI, press "Обновить список моделей", then "Проверить API" (the vision self-test). Keep the number of simultaneous LM requests at 1 (the default): files are prepared, hashed and copied in parallel, calls to the model are serialised. More: [docs/LM_STUDIO.md](docs/LM_STUDIO.md).

## Duplicate search speed

- "Только полные копии (быстро)" groups files by size, skips the ones with a unique size and hashes the rest; it decodes no images and no video frames.
- The other levels compute visual signatures. Video and animated GIFs need frames, so FFmpeg usually makes them faster and more reliable.
- The scan has a "Потоки" (workers) setting. More workers help on SSDs and many cores; very large videos stay disk-bound.
- The model check of unclear pairs is slow by design.

For large video libraries start with exact copies, then run a deeper level only on folders where near-duplicates matter.

## Repository layout

```
app/                     the application: GUI, workers, classifier, duplicates, LM client
app/fast_classify/       Fast CLIP: embedder, scoring, exemplars, weights download
tests/                   pytest suite
examples/                sample JSON configs (not read at runtime)
docs/                    LM Studio, project layout, accuracy guide, release checklist
scripts/                 accuracy evaluation and self-check, CUDA PyTorch helper
Photo AI Sorter.cmd, run.bat, run.sh    launchers
```

## Checks

```bash
python -m pip install -r requirements-dev.txt
python -m compileall -q app tests main.py
python -m ruff check app tests main.py scripts
python -m pytest -q                        # 212 tests
```

With reference photos under `data/refs/<tag>/`, `scripts/eval_accuracy.py` measures accuracy by leave-one-out. The Dockerfile only repeats the compile and test checks (`docker build -t photo-ai-sorter:test .`); it does not run the GUI. [CI](.github/workflows/tests.yml) runs them on Ubuntu and Windows with Python 3.10 to 3.12, and a second workflow runs gitleaks. Changes: [CHANGELOG.md](CHANGELOG.md). State of the project: [docs/STATUS.md](docs/STATUS.md).

## Licence

[PolyForm Noncommercial License 1.0.0](LICENSE). The source is available, but this is not an open-source licence.

In plain words:

- You may run, read, change, fork and share it for any noncommercial purpose: personal use, study, hobby projects, research, and use by charities, schools, public research bodies and government institutions.
- Keep the licence text and the notice from [NOTICE](NOTICE) with every copy and with the changes you share: `Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)`.
- Commercial use needs the author's written permission: selling it, putting it into a paid product or service, using it for a company's business.

[LICENSE](LICENSE) is the text that counts; this summary is not legal advice. Third-party components and the CLIP weights keep their own licences: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Contributions: [CONTRIBUTING.md](CONTRIBUTING.md).

## Security

See [SECURITY.md](SECURITY.md).
