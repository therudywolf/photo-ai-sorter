# Использование

English: [USAGE.md](USAGE.md).

## Запуск вручную

Лаунчеры (`Photo AI Sorter.cmd`, `run.bat`, `run.sh`) делают это сами:

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt   # Linux и macOS: .venv/bin/python
.venv/Scripts/python main.py
```

Нужны Python 3.10+ и интернет при первом запуске (pip и, для быстрой CLIP, веса CLIP). `run.bat` и `run.sh` принимают `gui` и `test` (`run.bat test`, `./run.sh test`).

## Сканирование

Кадры видео берутся через FFmpeg, запасной путь — OpenCV: в режимах с API 3 кадра на видео (начало, середина, конец), в быстрой CLIP 3, 5, 7 или 9 в зависимости от уровня точности.

## Быстрая CLIP в окне

1. Режим тегов «Быстрая CLIP».
2. Панель «Локальный CLIP»: «Точность» (Быстро, Баланс, Макс, Ультра), «CLIP» (Авто, GPU, CPU), «VLM fallback» для неуверенных файлов, «Скачать веса CLIP» — скачать веса до долгого прогона.
3. Ваши теги в «Теги…» и эталонные фото в «Эталоны…» (`data/refs/<тег>/`). Наборы тегов лежат в `tmp/app_state/context_tags.json`; пример — [examples/context_tags.example.json](../examples/context_tags.example.json).

Уровни идут от ViT-B-32 на 384 px без кропов до «Ультра» (по умолчанию): ViT-L-14, 576 px, 9 кропов. Большим моделям нужен GPU; на CPU уровни откатываются на ViT-B-16 или ViT-B-32. Эвристики смотрят только на имя файла и покрывают скриншоты, чеки и документы.

Пороги лежат в `gui_settings.json` в разделе `fast_classify` (`confidence_threshold`, `min_margin`, `exemplar_boost`). Мелкие метки можно сворачивать в родительскую папку: см. [examples/hybrid_virtual_aliases.example.json](../examples/hybrid_virtual_aliases.example.json), тот же шаблон кладите в свой локальный `category_aliases.json`. Как добиться точности: [ACCURACY_RU.md](ACCURACY_RU.md).

## Доступ к API

Ключ в репозитории не лежит. Для сервера, который требует bearer-токен:

```bash
PHOTO_AI_SORTER_API_BASE=http://127.0.0.1:1234
PHOTO_AI_SORTER_API_KEY=your-local-key
PHOTO_AI_SORTER_MODEL=local-model
```

Те же переменные можно положить в `.env.local` рядом с `run.bat` (git его игнорирует). В окне есть и поле «API key»: его значение хранится открытым текстом в `tmp/app_state/secrets.json` (git его игнорирует), а не в отслеживаемых файлах.

Настройка LM Studio: запустите её сервер, загрузите модель с поддержкой изображений, укажите адрес в окне, нажмите «Обновить список моделей», затем «Проверить API» (самотест vision). Число одновременных запросов к LM держите равным 1 (по умолчанию): файлы готовятся, хэшируются и копируются параллельно, обращения к модели идут по очереди. Подробнее: [LM_STUDIO.md](LM_STUDIO.md) (на английском).

## Снимки для README

`python tools/make_screenshots.py` (Windows) открывает настоящее окно на библиотеке, которую рисует сам, и пишет `docs/img/main.png`, `docs/img/duplicates.png` и дерево результата `docs/sort-example.txt`. Модель зрения заменена заглушкой: LM Studio не нужна, ничего не скачивается. Состояние приложения уходит во временную папку, поэтому ваши настройки и пути на снимки не попадают.
