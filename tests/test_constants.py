# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""The built-in category list."""

from __future__ import annotations

from app.constants import (
    BASE_CATEGORIES,
    CATEGORY_PROMPTS,
    CATEGORY_WHITELIST,
    DEFAULT_CATEGORIES,
    EXTENDED_CATEGORIES,
    TAG_MERGE_PRIORITY,
    UNCATEGORIZED,
)
from app.tag_config import TagMode, resolve_tag_config


def test_default_categories_are_base_then_extended_then_uncategorized() -> None:
    assert DEFAULT_CATEGORIES == (*BASE_CATEGORIES[:-1], *EXTENDED_CATEGORIES, UNCATEGORIZED)
    assert DEFAULT_CATEGORIES[-1] == UNCATEGORIZED


def test_default_categories_have_no_duplicates() -> None:
    assert len(DEFAULT_CATEGORIES) == len(set(DEFAULT_CATEGORIES))
    assert CATEGORY_WHITELIST == frozenset(DEFAULT_CATEGORIES)


def test_every_category_has_a_prompt_and_a_merge_rank() -> None:
    assert set(DEFAULT_CATEGORIES) <= set(CATEGORY_PROMPTS)
    assert set(DEFAULT_CATEGORIES) <= set(TAG_MERGE_PRIORITY)
    assert len(TAG_MERGE_PRIORITY) == len(set(TAG_MERGE_PRIORITY))


def test_preset_mode_resolves_to_the_default_list() -> None:
    cfg = resolve_tag_config(TagMode.PRESET)
    assert cfg.categories == DEFAULT_CATEGORIES
    assert cfg.whitelist == CATEGORY_WHITELIST
    assert cfg.is_strict_whitelist
