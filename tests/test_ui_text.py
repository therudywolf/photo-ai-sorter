# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""Russian plural forms and the readable run summary."""

from __future__ import annotations

from pathlib import Path

import pytest
from app.text_utils import files_ru, format_metrics_line, plural_ru, relative_folder_label
from app.ui_texts import t


@pytest.mark.parametrize(
    ("n", "word"),
    [
        (0, "файлов"),
        (1, "файл"),
        (2, "файла"),
        (3, "файла"),
        (4, "файла"),
        (5, "файлов"),
        (11, "файлов"),
        (12, "файлов"),
        (14, "файлов"),
        (20, "файлов"),
        (21, "файл"),
        (22, "файла"),
        (25, "файлов"),
        (101, "файл"),
        (111, "файлов"),
        (112, "файлов"),
        (1000, "файлов"),
    ],
)
def test_plural_ru_files(n: int, word: str) -> None:
    assert plural_ru(n, "файл", "файла", "файлов") == word
    assert files_ru(n) == f"{n} {word}"


def test_group_title_uses_plural() -> None:
    assert t("dup.card.group_title", n=2, files=files_ru(3)) == "Группа 2 — 3 файла"
    assert t("dup.card.group_title", n=1, files=files_ru(2)).endswith("2 файла")
    assert t("dup.delete.count", files=files_ru(1)) == "К удалению: 1 файл"


def test_sort_summary_is_one_readable_line() -> None:
    payload = {
        "elapsed_sec": 3.59,
        "files_per_sec": 18.4,
        "cache_skip": 2,
        "api_errors": 0,
        "copied": 64,
        "copy_errors": 0,
        "no_space": 0,
        "api_calls": 72,
        "avg_api_sec": 0.12,
        "needs_review": 4,
        "review_written": 0,
        "fast_classify": 0,
        "vlm_fallback": 0,
    }
    line = format_metrics_line("sort_summary", payload)
    assert line == (
        "Итог: скопировано 64, уже обработаны ранее 2, на проверку 4, запросов к модели 72, 3,6 с"
    )
    assert "{" not in line


def test_sort_summary_mentions_errors_only_when_present() -> None:
    line = format_metrics_line("sort_summary", {"copied": 1, "api_errors": 3, "elapsed_sec": 1})
    assert "ошибок запросов 3" in line
    assert "ошибок копирования" not in line


def test_duplicate_summary_line() -> None:
    line = format_metrics_line(
        "duplicate_summary", {"elapsed_sec": 2.0, "cache_hits": 5, "sig_computed": 60, "llm_pairs": 0}
    )
    assert line == "Итог поиска дубликатов: подписей посчитано 60, взято из кеша 5, 2 с"


def test_health_line_is_russian() -> None:
    line = t("health.api", calls=72, avg="0,12", errors=0, review=3)
    assert line == "LM Studio: запросов 72, в среднем 0,12 с, ошибок 0, на проверку 3"


def test_relative_folder_label() -> None:
    root = Path("lib")
    assert relative_folder_label(root / "phone" / "a.jpg", root) == str(Path("phone"))
    assert relative_folder_label(root / "a.jpg", root) == t("dup.card.in_root")
