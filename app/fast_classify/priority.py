# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""Score post-processing: choose the final tag from per-tag scores."""

from __future__ import annotations

from app.constants import UNCATEGORIZED

# Higher wins ties at equal score; tags that are not listed count as 1.
TAG_SPECIFICITY: dict[str, int] = {
    UNCATEGORIZED: 0,
}


def pick_tag(
    scores: dict[str, float],
    *,
    whitelist: frozenset[str],
) -> tuple[str, float, list[str]]:
    """Choose the final tag; return (tag, score, ranked candidates).

    Only tags in ``whitelist`` compete. The highest score wins; at equal scores a
    tag other than ``uncategorized`` wins, then the alphabetically first one.
    """
    filtered = {k: float(v) for k, v in scores.items() if k in whitelist and float(v) > -1e9}
    if not filtered:
        return UNCATEGORIZED, 0.0, []

    ranked = sorted(
        filtered.items(),
        key=lambda kv: (-kv[1], -TAG_SPECIFICITY.get(kv[0], 1), kv[0]),
    )
    tag, score = ranked[0]
    candidates = [t for t, _ in ranked[:5] if t != UNCATEGORIZED]
    return tag, score, candidates
