# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""TagMode.HYBRID resolution."""

from __future__ import annotations

from app.context_tags import Tag, TagSet, TagStore
from app.tag_config import TagMode, resolve_tag_config


def test_resolve_hybrid_uses_active_tag_set() -> None:
    store = TagStore(
        active_set="demo",
        sets=[TagSet(name="demo", tags=[Tag("my_cat", "cat"), Tag("my_dog", "dog")])],
    )
    cfg = resolve_tag_config(TagMode.HYBRID, tag_store=store)
    assert cfg.mode == TagMode.HYBRID
    assert cfg.categories == ("my_cat", "my_dog", "uncategorized")
    assert cfg.is_strict_whitelist
    assert cfg.whitelist == frozenset({"my_cat", "my_dog", "uncategorized"})
