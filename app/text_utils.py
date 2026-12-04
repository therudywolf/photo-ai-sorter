# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""Shared text processing utilities for model output."""

from __future__ import annotations

import re
from pathlib import Path


def plural_ru(n: int, one: str, few: str, many: str) -> str:
    """Pick the Russian noun form for a count: 1 файл, 2 файла, 5 файлов, 11-14 файлов, 21 файл.

    The forms are (one, few, many) = (1, 2-4, 5-20 and 0). For a count after
    "из" (genitive: из 21 файла) pass the genitive forms.
    """
    n = abs(int(n))
    if 11 <= n % 100 <= 14:
        return many
    last = n % 10
    if last == 1:
        return one
    if 2 <= last <= 4:
        return few
    return many


def _sec_ru(value: object) -> str:
    """Seconds with a decimal comma: 3.59 -> "3,59"."""
    try:
        return f"{float(value):g}".replace(".", ",")
    except (TypeError, ValueError):
        return "0"


def format_metrics_line(name: str, payload: dict) -> str:
    """One readable Russian line for a worker summary; unknown names fall back to key=value pairs."""

    def g(key: str) -> int:
        try:
            return int(payload.get(key, 0) or 0)
        except (TypeError, ValueError):
            return 0

    secs = f"{_sec_ru(round(float(payload.get('elapsed_sec', 0) or 0), 1))} с"
    if name == "sort_summary":
        parts = [f"скопировано {g('copied')}"]
        if g("cache_skip"):
            parts.append(f"уже обработаны ранее {g('cache_skip')}")
        parts.append(f"на проверку {g('needs_review')}")
        parts.append(f"запросов к модели {g('api_calls')}")
        if g("fast_classify"):
            parts.append(f"быстрой CLIP {g('fast_classify')}")
        if g("vlm_fallback"):
            parts.append(f"через VLM {g('vlm_fallback')}")
        for key, label in (("api_errors", "ошибок запросов"), ("copy_errors", "ошибок копирования"), ("no_space", "не хватило места")):
            if g(key):
                parts.append(f"{label} {g(key)}")
        parts.append(secs)
        return "Итог: " + ", ".join(parts)
    if name == "duplicate_summary":
        parts = [
            f"подписей посчитано {g('sig_computed')}",
            f"взято из кеша {g('cache_hits')}",
        ]
        if g("llm_pairs"):
            parts.append(f"пар проверено моделью {g('llm_pairs')}")
        parts.append(secs)
        return "Итог поиска дубликатов: " + ", ".join(parts)
    return f"{name}: " + ", ".join(f"{k}={v}" for k, v in payload.items())


def files_ru(n: int) -> str:
    """"3 файла" for a count of files (nominative)."""
    return f"{n} {plural_ru(n, 'файл', 'файла', 'файлов')}"


def relative_folder_label(path: Path, root: Path) -> str:
    """Folder of ``path`` relative to the scanned ``root``, for the card under the file name."""
    from app.ui_texts import t as ui_t

    parent = path.parent
    try:
        rel = parent.relative_to(root)
    except ValueError:
        return str(parent)
    return str(rel) if str(rel) != "." else ui_t("dup.card.in_root")


def strip_thinking_sections(text: str) -> str:
    """Remove known LLM reasoning wrappers before downstream parsing.

    Supported forms:
    - <think> ... </think>
    - <|channel>thought ... <channel|>
    - <|channel|> ... final ... (extract only final answer)
    """
    if not text:
        return ""
    cleaned = text
    final_match = re.search(r"(?is)<\|channel\|>\s*final\b(.*)$", cleaned)
    if final_match:
        cleaned = final_match.group(1)
    cleaned = re.sub(r"(?is)<think>.*?</think>", " ", cleaned)
    cleaned = re.sub(r"(?is)<think>.*$", " ", cleaned)
    cleaned = re.sub(r"(?is)<\|channel\>\s*thought\b.*?<channel\|>", " ", cleaned)
    cleaned = re.sub(r"(?is)<\|channel\|>\s*(?:analysis|thought)\b.*?<\|channel\|>\s*final\b", " ", cleaned)
    cleaned = re.sub(r"(?im)^\s*<think>\s*$", " ", cleaned)
    cleaned = re.sub(r"(?im)^\s*</think>\s*$", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()
