# Security / Безопасность

**[English](#english) | [Русский](#русский)**

<a name="english"></a>
## English

Report security issues privately, not in a public issue: a GitHub security advisory for this repository, or e-mail itsrudywolf@gmail.com, or Telegram t.me/rudy_wolf. Say what and where (file, version) and how to reproduce. No real API tokens, private media or personal presets in the report; redact local paths.

Only the latest commit on `main` gets fixes.

What the app keeps on your machine: GUI settings, optional API credentials, caches and run state under the project `tmp/` and `data/` folders (all in `.gitignore`). Files such as `.env.local`, `tmp/app_state/context_tags.json`, SQLite databases, review manifests and duplicate journals must not be committed or attached to an issue. A legacy `local_presets.json` in the repository root is migrated into `tmp/app_state/` on startup and must not be committed either.

The repository holds no secrets. `.gitleaks.toml` and a pre-commit hook scan every commit, and a workflow scans every push.

<a name="русский"></a>
## Русский

О проблемах безопасности пишите лично, не в открытый issue: security advisory этого репозитория, почта itsrudywolf@gmail.com или Telegram t.me/rudy_wolf. Укажите что и где (файл, версия) и как воспроизвести. Реальные токены API, личные медиафайлы и личные пресеты в сообщение не вкладывайте; локальные пути замаскируйте.

Исправления выходят только для последнего коммита в `main`.

Что приложение хранит у вас: настройки окна, необязательные учётные данные API, кеши и состояние прогонов в папках проекта `tmp/` и `data/` (все в `.gitignore`). Файлы вроде `.env.local`, `tmp/app_state/context_tags.json`, базы SQLite, review-манифесты и журналы дубликатов нельзя коммитить и прикладывать к issue. Старый `local_presets.json` в корне репозитория при запуске переносится в `tmp/app_state/`, его тоже нельзя коммитить.

В репозитории нет секретов. `.gitleaks.toml` и pre-commit-хук проверяют каждый коммит, workflow проверяет каждый push.
