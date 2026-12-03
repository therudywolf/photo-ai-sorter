# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""Custom tag lists are ranked by their raw CLIP scores."""

from __future__ import annotations

from app.fast_classify.priority import pick_tag


def test_pick_tag_uses_raw_scores() -> None:
    scores = {"cat": 0.4, "dog": 0.35, "uncategorized": 0.1}
    wl = frozenset(scores)
    tag, conf, _ = pick_tag(scores, whitelist=wl)
    assert tag == "cat"
    assert conf == 0.4
