# photo-ai-sorter

[English](README.md) · **Русский**

[![License: PolyForm Noncommercial 1.0.0](https://img.shields.io/badge/license-PolyForm%20Noncommercial%201.0.0-orange)](LICENSE)
[![tests](https://github.com/therudywolf/photo-ai-sorter/actions/workflows/tests.yml/badge.svg)](https://github.com/therudywolf/photo-ai-sorter/actions/workflows/tests.yml)
![platform: Windows, Linux](https://img.shields.io/badge/platform-Windows%20%7C%20Linux-blue)

Десктопное приложение: раскладывает смешанную медиатеку (фото, видео, GIF) по папкам с помощью vision-модели, ищет дубликаты и показывает их на проверку, пока ничего не удалено. Модель работает у вас (OpenCLIP) или за любым OpenAI-совместимым API, например LM Studio. Python и CustomTkinter, интерфейс на русском.

![Окно просмотра дубликатов: группа из трёх одинаковых файлов, два с именем IMG_1001.jpg в разных папках](docs/img/duplicates.png)

*Окно просмотра дубликатов на выдуманной библиотеке: 66 картинок, нарисованных через Pillow, фотографий нет. Найдено пять групп; в открытой три одинаковых файла. Под именем показана папка относительно просканированной, поэтому два файла `IMG_1001.jpg` не спутать. Снимок пересобирает [tools/make_screenshots.py](tools/make_screenshots.py).*

## Как запустить

Готовой сборки нет: релизов на GitHub пока не было, приложение запускается из исходников. Три шага:

1. Поставьте Python 3.10 или новее (на Windows отметьте «Add python.exe to PATH»).
2. Скачайте исходники: `git clone https://github.com/therudywolf/photo-ai-sorter.git` или «Code → Download ZIP» на GitHub.
3. Запустите. Windows: двойной щелчок по [`Photo AI Sorter.cmd`](Photo%20AI%20Sorter.cmd). Linux: `chmod +x run.sh && ./run.sh` (macOS: тот же скрипт, не пробовал).

Лаунчер создаёт `.venv`, ставит `requirements.txt` (PyTorch тяжёлый, первый старт может занять несколько минут), при NVIDIA GPU ставит сборку PyTorch с CUDA, открывает окно и на Windows кладёт ярлык на рабочий стол. Дальше выберите папку с файлами и папку для результата и нажмите «Старт». `run.bat` и `run.sh` принимают ещё `gui` и `test`. Подробнее: [docs/USAGE_RU.md](docs/USAGE_RU.md).

## Что умеет

- **Сканирование.** Фото (jpg, png, webp, heic, avif и другие), видео (mp4, mov, mkv и другие) и GIF. Кадры видео берутся через FFmpeg, запасной путь — OpenCV.
- **Пять режимов тегов.** «Стандартный»: 25 встроенных категорий. «Авто»: папки предлагает модель. «Свободно»: тег модели как есть. «Свой список»: только ваши теги. «Быстрая CLIP».
- **Быстрая CLIP.** OpenCLIP считает сходство каждого файла с вашими тегами локально, четыре уровня точности, старший — ViT-L-14 на 576 px. Эталонные фото в `data/refs/<тег>/` повышают оценку своего тега. Файлы, в которых CLIP не уверена, идут в review или, если включено, к vision-модели.
- **Vision-модель по API.** `GET /v1/models` и `POST /v1/chat/completions`; автор работает с LM Studio. Четыре профиля (`classifier`, `duplicate_verifier`, `screenshot_ocr`, `fast_preview`) хранят свою модель, таймаут и добавку к промпту.
- **Сначала отчёт, потом продолжение.** «Только отчёт» классифицирует без копирования и пишет `_review_runs/sort-YYYYMMDD-HHMMSS/manifest.jsonl`. Остановленный прогон продолжается из локальной базы SQLite; кеш хэшей пропускает уже разложенные файлы.
- **Дубликаты.** Точные копии по размеру и SHA-256, перцептивные подписи для похожих фото и кадров видео (умеренно уменьшенная копия тоже находится; пределы по площади и пропорциям — опции `max_area_ratio` и `max_aspect_ratio`), четыре уровня поиска и необязательная проверка спорных пар vision-моделью. Удаление идёт в корзину; безвозвратное — отдельная кнопка со своим подтверждением. О скорости: [docs/DUPLICATE_SPEED_RU.md](docs/DUPLICATE_SPEED_RU.md).
- **Алиасы категорий.** JSON-редактор для режима «Авто», например `{"auto": "vehicles", "screen": "screenshots"}`. Большая карта: [examples/category_aliases.example.json](examples/category_aliases.example.json).

## Что получается

![Вкладка «Сортировка» после прогона: режим тегов, свёрнутый блок LM Studio, прогресс 66 / 66, итоговая строка в логе](docs/img/main.png)

*Вкладка «Сортировка» 1280x800 после прогона на той же библиотеке, блок «LM Studio / OpenAI-совместимый API» свёрнут. Классификатор здесь заглушка из скрипта, а не модель.*

Папка результата этого прогона (`docs/sort-example.txt`, его пишет скрипт; числа — файлы в папке, две точные копии пропущены как уже обработанные):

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

## Чего здесь нет

- **Телеметрии.** Её нет. Приложение говорит только с API-сервером, который вы указали. Если сервер локальный, файлы остаются у вас; если удалённый, картинки и кадры видео, которые классифицируются, уходят на него.
- **Загрузок, которых вы не ждёте.** При первом запуске ставятся пакеты pip. Быстрая CLIP скачивает веса CLIP от OpenAI (до 900 МБ для `ViT-L-14`) в `data/clip_weights/`.
- **Ваших данных в git.** `.env.local`, `context_tags.json`, `category_aliases.json`, `gui_settings.json`, `tmp/`, `data/refs/`, `data/clip_weights/`, базы SQLite, `_review_runs`, журналы дубликатов и `ffmpeg-runtime` лежат в `.gitignore`: в них могут быть личные фото и пути. Публикуйте из git, а не архивом рабочей папки.
- **Примеров фото.** В `examples/` только JSON с нейтральными тегами. Картинки выше нарисованы скриптом.

## Проверки

```bash
python -m pip install -r requirements-dev.txt
python -m compileall -q app tests main.py
python -m ruff check app tests main.py scripts
python -m pytest -q                        # 240 тестов
```

[CI](.github/workflows/tests.yml) гоняет их на Ubuntu и Windows с Python 3.10–3.12, второй workflow запускает gitleaks. Dockerfile повторяет только компиляцию и тесты (`docker build -t photo-ai-sorter:test .`), окно в нём не запускается. Карта папок: [docs/PROJECT_LAYOUT.md](docs/PROJECT_LAYOUT.md). Изменения: [CHANGELOG.md](CHANGELOG.md). Состояние проекта: [docs/STATUS_RU.md](docs/STATUS_RU.md).

## Лицензия

[PolyForm Noncommercial License 1.0.0](LICENSE): исходники доступны, для некоммерческого использования бесплатно, это не open source. Решает текст в [LICENSE](LICENSE); пересказ ниже не юридическая консультация.

- Запускать, читать, менять, форкать и передавать дальше можно для любых некоммерческих целей: личное использование, учёба, хобби-проекты, исследования, а также использование благотворительными организациями, школами, государственными исследовательскими и государственными учреждениями.
- С каждой копией и с вашими изменениями, если вы ими делитесь, сохраняйте текст лицензии и уведомление из [NOTICE](NOTICE): `Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)`.
- Для коммерческого использования нужно письменное разрешение автора: продавать, встраивать в платный продукт или сервис, использовать в бизнесе компании.

Сторонние компоненты и веса CLIP остаются под своими лицензиями: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Раньше проект назывался PhotoAISorter. Вклад в проект: [CONTRIBUTING.md](CONTRIBUTING.md).

## Безопасность

См. [SECURITY.md](SECURITY.md).
