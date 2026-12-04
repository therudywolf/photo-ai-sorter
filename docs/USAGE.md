# Usage

Русская версия: [USAGE_RU.md](USAGE_RU.md).

## Start by hand

The launchers (`Photo AI Sorter.cmd`, `run.bat`, `run.sh`) do this for you:

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt   # Linux and macOS: .venv/bin/python
.venv/Scripts/python main.py
```

Needs Python 3.10 or newer and internet on the first run (pip and, for Fast CLIP, the CLIP weights). `run.bat` and `run.sh` take `gui` and `test` (`run.bat test`, `./run.sh test`).

## Scanning

Video frames come from FFmpeg, with OpenCV as a fallback: 3 frames per video (start, middle, end) in the API modes; 3, 5, 7 or 9 in Fast CLIP, depending on the accuracy tier.

## Fast CLIP in the GUI

1. Tag mode "Быстрая CLIP".
2. Panel "Локальный CLIP": "Точность" (Быстро, Баланс, Макс, Ультра), "CLIP" (Авто, GPU, CPU), "VLM fallback" for uncertain files, "Скачать веса CLIP" to fetch the weights before a long run.
3. Your tags in "Теги…" and reference photos in "Эталоны…" (`data/refs/<tag>/`). The tag sets live in `tmp/app_state/context_tags.json`; an example is [examples/context_tags.example.json](../examples/context_tags.example.json).

The tiers run from ViT-B-32 at 384 px without crops to the default "Ультра": ViT-L-14 at 576 px with 9 crops. The large models need a GPU; on CPU the tiers fall back to ViT-B-16 or ViT-B-32. Heuristics look at file names only and cover screenshots, receipts and documents.

Thresholds are in `gui_settings.json` under `fast_classify` (`confidence_threshold`, `min_margin`, `exemplar_boost`). Fine labels can fold into a parent folder: see [examples/hybrid_virtual_aliases.example.json](../examples/hybrid_virtual_aliases.example.json) and put the same pattern into your local `category_aliases.json`. More on getting accuracy: [ACCURACY_RU.md](ACCURACY_RU.md) (Russian).

## API access

No key is committed. For a server that wants a bearer token:

```bash
PHOTO_AI_SORTER_API_BASE=http://127.0.0.1:1234
PHOTO_AI_SORTER_API_KEY=your-local-key
PHOTO_AI_SORTER_MODEL=local-model
```

The same variables can go into a `.env.local` next to `run.bat` (ignored by git). The GUI also has an API key field; its value is stored in plain text in `tmp/app_state/secrets.json` (ignored by git), never in the tracked files.

Setup with LM Studio: start its server, load a vision-capable model, set the base URL in the GUI, press "Обновить список моделей", then "Проверить API" (the vision self-test). Keep the number of simultaneous LM requests at 1 (the default): files are prepared, hashed and copied in parallel, calls to the model are serialised. More: [LM_STUDIO.md](LM_STUDIO.md).

## Screenshots for the README

`python tools/make_screenshots.py` (Windows) opens the real window on a library it draws itself and writes `docs/img/main.png`, `docs/img/duplicates.png` and the result tree `docs/sort-example.txt`. It replaces the vision model with a stub, needs no LM Studio and downloads nothing. Application state goes to a temporary folder, so your own settings and paths never reach a picture.
