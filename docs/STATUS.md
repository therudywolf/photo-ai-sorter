# Status

Stage: **alpha**, version `0.4.0-alpha.1`. There is no release build; the app runs from source on Windows (main platform) and Linux (`run.sh`). macOS has not been tried. There is no server part: everything runs locally, and the only network traffic goes to the vision-model API you configure.

Licence: PolyForm Noncommercial 1.0.0 (source-available, not open source). Russian version: [STATUS_RU.md](STATUS_RU.md).

## What works

- Sorting photos, videos and GIFs into folders in five tag modes (Standard with 25 built-in categories, Auto, Free, Custom list, Fast CLIP).
- Fast CLIP scoring with OpenCLIP on your machine, with optional reference photos per tag.
- Classification through any OpenAI-compatible vision API (developed against LM Studio).
- Report-only runs, resuming a stopped sort, a hash cache for already sorted files.
- Duplicate search (exact, perceptual, optional model check) with a review window; deleting goes to the recycle bin, permanent deletion is a separate button.

The README describes each of these in detail.

## What is verified, and how

| Check | Result |
|---|---|
| `python -m pytest -q`, Windows 11, Python 3.12, CPU-only PyTorch and the packages from `requirements-dev.txt` | 240 passed, 34 s |
| `python -m ruff check app tests main.py scripts` and `python -m compileall -q app tests main.py` | clean |
| CI (`tests.yml`) | pytest on Ubuntu and Windows with Python 3.10, 3.11 and 3.12; Docker image build plus the tests inside it; gitleaks in a separate workflow |
| `scripts/verify_accuracy.py` | self-check of the reference, threshold, merge and alias logic passes (it does not measure model accuracy) |
| Duplicate search on 20,000 synthetic files with random perceptual hashes (worst case for the search tree) | 141 s; real photos hash into denser groups and are expected to be faster, which is not measured |
| gitleaks 8.30.1 on the tree and the full history | no findings |

## Known limits

- Fast CLIP has been tested with a stub in the unit tests, not with real downloaded weights on a real library.
- A session against a live LM Studio server has not been run for this release.
- Linux is covered by CI only (Ubuntu), not by manual use; macOS is untried.
- Duplicate search without the "same dimensions" option compares across size buckets and is slower on very large libraries (see [DUPLICATE_SPEED.md](DUPLICATE_SPEED.md)).
- The interface is in Russian only.
- Installing pulls PyTorch, so the first start can take several minutes.

## Not done

- No packaged release or installer.
- No telemetry (by design).
- No translation of the interface.

## Data kept outside git

Local settings, the SQLite database, reference photos, CLIP weights, review runs and duplicate journals are listed in `.gitignore`; see the README section "What is not here".
