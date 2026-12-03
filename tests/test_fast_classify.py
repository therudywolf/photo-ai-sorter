# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""Fast CLIP pipeline helpers (no GPU required)."""

from __future__ import annotations

from pathlib import Path

from app.fast_classify.heuristics import heuristic_tag
from app.fast_classify.priority import pick_tag
from PIL import Image


def test_pick_tag_highest_score_wins() -> None:
    scores = {"dog": 0.35, "my_dog": 0.28, "uncategorized": 0.1}
    wl = frozenset(scores.keys())
    tag, conf, _cands = pick_tag(scores, whitelist=wl)
    assert tag == "dog"
    assert conf > 0.2


def test_heuristic_screenshot_filename() -> None:
    im = Image.new("RGB", (1080, 1920), (40, 40, 40))
    path = Path("screen_shot_2024.png")
    hit = heuristic_tag(path, im, whitelist=frozenset({"screenshot", "uncategorized"}))
    assert hit is not None
    assert hit[0] == "screenshot"
