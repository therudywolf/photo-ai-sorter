# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""Behavioural tests for pick_tag: whitelist filtering, ranking and tie-breaks."""

from __future__ import annotations

from app.constants import UNCATEGORIZED
from app.fast_classify.priority import pick_tag


def _wl(*tags: str) -> frozenset[str]:
    return frozenset(tags)


def test_empty_whitelist_returns_uncategorized() -> None:
    tag, conf, cands = pick_tag({"dog": 0.9}, whitelist=_wl())
    assert tag == UNCATEGORIZED
    assert conf == 0.0
    assert cands == []


def test_scores_outside_whitelist_are_ignored() -> None:
    tag, _conf, _ = pick_tag({"dog": 0.9, "cat": 0.1}, whitelist=_wl("cat"))
    assert tag == "cat"


def test_highest_score_wins() -> None:
    tag, conf, cands = pick_tag({"dog": 0.5, "my_dog": 0.3, "cat": 0.2}, whitelist=_wl("dog", "my_dog", "cat"))
    assert tag == "dog"
    assert conf == 0.5
    assert cands == ["dog", "my_dog", "cat"]


def test_candidates_exclude_uncategorized_and_cap_at_five() -> None:
    scores = {f"tag{i}": 0.5 - i * 0.01 for i in range(8)}
    scores[UNCATEGORIZED] = 0.49
    _tag, _conf, cands = pick_tag(scores, whitelist=frozenset(scores))
    assert UNCATEGORIZED not in cands
    assert len(cands) <= 5


def test_uncategorized_loses_a_tie() -> None:
    tag, _conf, _ = pick_tag({UNCATEGORIZED: 0.3, "dog": 0.3}, whitelist=_wl(UNCATEGORIZED, "dog"))
    assert tag == "dog"


def test_equal_scores_fall_back_to_alphabetical_order() -> None:
    tag, _conf, _ = pick_tag({"cat": 0.3, "dog": 0.3}, whitelist=_wl("cat", "dog"))
    assert tag == "cat"


def test_scores_at_the_masking_floor_are_dropped() -> None:
    tag, conf, cands = pick_tag({"dog": -1e9, "cat": -2e9}, whitelist=_wl("dog", "cat"))
    assert tag == UNCATEGORIZED
    assert conf == 0.0
    assert cands == []
