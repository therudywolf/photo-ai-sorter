# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project aims to follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Fixed

- Duplicate search no longer splits files into size buckets when "same dimensions" is off: a downscaled copy (1920x1080 and 1280x720) or a pair on either side of a 32-pixel bucket edge (width 1023 and 1025) is now compared. Candidates come from one pHash BK-tree over the whole library (no O(n^2) scan) and are then filtered by area and aspect-ratio tolerance. With `meta_require_same_dimensions` the behaviour is unchanged (exact width x height only).
- New options `max_area_ratio` (default 3.5, the old hard-coded limit) and `max_aspect_ratio` (default 1.25; it was a hard-coded 2.0 that bucketing used to make stricter in practice). Pairs of very different size, such as a 480x270 thumbnail of a 1920x1080 photo, are still skipped unless `max_area_ratio` is raised.
- Russian plural forms in the window and the log: "3 файла", "5 файлов", "21 файл" (new `plural_ru` and `files_ru` in `app/text_utils.py`); before, the duplicate viewer showed "Группа 2 — 3 файлов" and the delete counter "файл(ов)".
- The log no longer prints a raw Python dict at the end of a run: `[metrics:sort_summary] {...}` is now one line, for example "Итог: скопировано 64, уже обработаны ранее 2, на проверку 4, запросов к модели 72, 3,6 с". The dict goes to the Python logger (`INFO`, `metrics ...`).
- The "Контекст для ИИ" box no longer cuts its last line in half: its height is a whole number of lines.
- Duplicate viewer: under each file name the folder relative to the scanned one is shown, so same-named files in different folders no longer look identical.

### Changed

- The window speaks one language: "О программе" instead of "About / License", "Ключ API", "LM Studio: запросов …, в среднем …, на проверку …" instead of "LM health: … avg … review", Russian log lines ("пропуск (уже обработан)", "повтор классификации … (попытка 2 из 3)", errors, statuses) and a Russian About text. Identifiers (profile names, category folders, `USER_CONTEXT`) stay as they are.
- Sort tab: the settings scroll on top, the run buttons, progress and log stay in view below and the log takes the remaining height, so a run can be watched at 1280x800 without scrolling. The "LM Studio / OpenAI-совместимый API" and "Дополнительные инструкции" blocks have a fold toggle in the header; the state is saved in `gui_settings.json` (`collapsed_sections`), default expanded.
- README: duplicate review picture first, "What you get" with the Sort tab and the result tree; `tools/make_screenshots.py` also writes `docs/sort-example.txt`.

- Licence: PolyForm Noncommercial 1.0.0 (`LICENSE`, `NOTICE`, source headers, `pyproject.toml`, About window).
- One built-in category list (`DEFAULT_CATEGORIES`, 25 categories) and one tag mode, `preset` ("Стандартный"); tag modes saved by older versions are migrated to it.
- `pick_tag` ranks the scores only (highest first, `uncategorized` loses ties, then alphabetical order); the `apply_preset_rules` argument is gone.
- The default reference folders are `my_dog`, `my_cat` and their `_closeup` variants.
- README in English and Russian, `docs/STATUS.md` with the publication checklist, `THIRD_PARTY_NOTICES.md` with the dependency licences, English and Russian `SECURITY.md`.
- Config files cleaned (`.gitignore`, `.gitleaks.toml`); pre-commit hooks updated.
- The Docker test image installs CPU-only PyTorch: the `docker` job of the workflow had stopped finishing, most likely because the default Linux wheel pulls gigabytes of CUDA libraries. The secret-scan workflow gets `pull-requests: read`, without which its action failed with a 403.

## Earlier changes

### Fixed — sorting accuracy
- **Removed aspect-ratio and brightness heuristics** that mislabelled photos.
  The old `aspect_ui_like` rule tagged any image with a phone-like aspect ratio
  (9:16, 3:4, 16:9) as a screenshot, and `bright_paper_like` tagged any bright
  photo as a document. Vertical phone photos share those exact ratios, so
  ordinary photos of people and pets were routed into `screenshot`/`document`.
  Leave-one-out evaluation on the author's own reference photos (not in the
  repository) went from **15 % to 100 %** once these rules were dropped.
  Filename-based detection
  (`screenshot`, `receipt`, `document`) is kept; CLIP decides the rest.
- **English-only CLIP prompts.** OpenAI CLIP is English-trained; the prompt
  builder previously mixed in Russian templates and raw tag ids
  (`vehicles_and_racing` is not a word), producing noisy class prototypes.
  Prompts are now English-only and built from the human-readable label plus the
  user description.
- **Idempotent file copy.** A hard crash mid-run could leave a copied file with
  no committed database record; on resume the file was duplicated as
  `name_1.ext`. `unique_dest_path` now reuses a byte-identical existing file
  (compared by SHA-256), so resume no longer duplicates output.

### Fixed — UI / UX
- Routed all remaining hard-coded dialog strings through `ui_texts`
  (LM Studio panel, cache dialog, profile manager, folder pickers, exemplars).
- Added a minimum window size so panels stop clipping on small screens.
- Hardened `Toplevel` dialog setup: `grab_set` is deferred and guarded, fixing
  a Windows crash when a dialog was not yet viewable.
- Worker-thread UI callbacks now route through a guarded helper, so closing the
  app mid-probe no longer prints teardown tracebacks.
- Fixed a thumbnail generation bug in the duplicate-groups viewer where a
  deferred callback captured the wrong loop variable, defeating the
  stale-generation check after a redraw.

### Changed — repository hygiene
- Legacy `*_alt` tags fold back into their canonical folders via
  `BUILTIN_STORAGE_ALIASES`.
- `data/refs/` no longer un-ignores reference photos — only its
  `README.txt` is tracked.
- Added `ruff` to CI with the `B` (bugbear) ruleset enabled.
- Synced `pyproject.toml` version with the `VERSION` file.

### Added
- `scripts/eval_accuracy.py` — leave-one-out accuracy evaluation over
  `data/refs/<tag>/`, reporting per-tag and overall accuracy.
- Regression tests: filename heuristics, CLIP prompts, alias resolution, and
  `unique_dest_path` crash-recovery idempotency.
