# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""Structured classification parsing."""

from app.classification_result import parse_classification_result
from app.constants import UNCATEGORIZED


def test_parse_json_classification_auto_alias() -> None:
    raw = '{"primary_category": "auto/bmw", "candidates": ["car"], "confidence": 0.91, "reason_short": "vehicle"}'
    result = parse_classification_result(raw, mode="auto", aliases={"auto/bmw": "vehicles/bmw"})
    assert result.category == "vehicles/bmw"
    assert result.confidence == 0.91
    assert result.needs_review is False


def test_parse_json_low_confidence_needs_review() -> None:
    raw = '{"primary_category": "nature/forest", "confidence": 0.4}'
    result = parse_classification_result(raw, mode="auto")
    assert result.category == "nature/forest"
    assert result.needs_review is True


def test_parse_legacy_tag_fallback() -> None:
    result = parse_classification_result("vehicles_and_racing", mode="preset")
    assert result.category == "vehicles_and_racing"
    assert result.needs_review is False


def test_parse_general_preset_tag() -> None:
    result = parse_classification_result('{"primary_category": "coding_ide_and_terminal", "confidence": 0.8}', mode="preset")
    assert result.category == "coding_ide_and_terminal"
    assert result.needs_review is False


def test_parse_preset_rejects_unknown_tag() -> None:
    result = parse_classification_result("not_a_category", mode="preset")
    assert result.category == UNCATEGORIZED
    assert result.needs_review is True


def test_parse_empty_falls_back_uncategorized() -> None:
    result = parse_classification_result("", mode="preset")
    assert result.category == UNCATEGORIZED
    assert result.needs_review is True


def test_parse_custom_mode_with_whitelist() -> None:
    custom_wl = frozenset({"portraits", "events", "uncategorized"})
    raw = '{"primary_category": "portraits", "confidence": 0.85}'
    result = parse_classification_result(raw, mode="custom", whitelist=custom_wl)
    assert result.category == "portraits"
    assert result.needs_review is False


def test_parse_custom_mode_rejects_unknown_tag() -> None:
    custom_wl = frozenset({"portraits", "events", "uncategorized"})
    raw = "vehicles_and_racing"
    result = parse_classification_result(raw, mode="custom", whitelist=custom_wl)
    assert result.category == UNCATEGORIZED


def test_parse_hybrid_mode_with_whitelist() -> None:
    wl = frozenset({"my_cat", "dog", "uncategorized"})
    raw = '{"best_folder_name": "my_cat", "confidence": 0.77, "top_candidates": [], "reasoning": "close-up"}'
    result = parse_classification_result(raw, mode="hybrid", whitelist=wl)
    assert result.category == "my_cat"


def test_parse_custom_primary_category_alias_for_best_folder_name() -> None:
    custom_wl = frozenset({"my_dog", "dog", "uncategorized"})
    raw = (
        '{"primary_category": "my_dog", "confidence": 0.8, '
        '"candidates": ["dog"], "reason_short": "small dog"}'
    )
    result = parse_classification_result(raw, mode="custom", whitelist=custom_wl)
    assert result.category == "my_dog"
    assert "dog" in result.candidates


def test_parse_preset_mode_accepts_extended_tag() -> None:
    from app.constants import CATEGORY_WHITELIST
    raw = '{"primary_category": "tech_desk_setup", "confidence": 0.9}'
    result = parse_classification_result(raw, mode="preset", whitelist=CATEGORY_WHITELIST)
    assert result.category == "tech_desk_setup"
    assert result.needs_review is False
