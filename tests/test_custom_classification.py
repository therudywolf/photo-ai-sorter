# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""Custom tag mode: sample presets, expert prompt, JSON parsing."""

from __future__ import annotations

from pathlib import Path
from queue import Queue

from app.category_aliases import load_category_aliases, resolve_storage_category
from app.classification_result import parse_classification_result
from app.constants import MediaScanMode
from app.context_tags import Tag, TagSet, TagStore
from app.db import Database
from app.lm_studio import CUSTOM_CLASSIFICATION_GUIDANCE, build_system_prompt
from app.tag_config import TagMode, resolve_tag_config
from app.worker import SortWorker

SAMPLE_WL = frozenset(
    {
        "my_cat",
        "my_cat_closeup",
        "my_dog",
        "my_dog_closeup",
        "cat",
        "uncategorized",
    }
)


def test_parse_custom_expert_json_format() -> None:
    raw = (
        '{"best_folder_name": "my_cat_closeup", "confidence": 0.88, '
        '"top_candidates": [{"folder_name": "my_cat", "confidence": 0.4}], '
        '"reasoning": "close-up of the cat"}'
    )
    result = parse_classification_result(raw, mode="custom", whitelist=SAMPLE_WL)
    assert result.category == "my_cat_closeup"
    assert result.confidence == 0.88
    assert "my_cat" in result.candidates
    assert "close-up" in result.reason_short.lower()


def test_build_system_prompt_custom_includes_expert_guidance() -> None:
    from app.tag_config import ResolvedTagConfig

    cfg = ResolvedTagConfig(
        mode=TagMode.CUSTOM,
        categories=("my_cat", "my_dog"),
        prompts={"my_cat": "photo of my cat", "my_dog": "small dog"},
        whitelist=frozenset({"my_cat", "my_dog"}),
    )
    prompt = build_system_prompt(cfg, structured_output=True)
    assert CUSTOM_CLASSIFICATION_GUIDANCE.splitlines()[0] in prompt
    assert "CLASSES (folder_name: description):" in prompt
    assert "my_cat: photo of my cat" in prompt
    assert "best_folder_name" in prompt
    assert "more specific class" in prompt


def test_resolve_tag_config_hybrid_same_as_custom() -> None:
    store = TagStore(
        active_set="demo",
        sets=[TagSet(name="demo", tags=[Tag("my_cat", "my cat")])],
    )
    cfg = resolve_tag_config(TagMode.HYBRID, tag_store=store)
    assert cfg.mode == TagMode.HYBRID
    assert "my_cat" in cfg.categories


def test_resolve_tag_config_custom_skips_duplicate_user_context() -> None:
    store = TagStore(
        active_set="demo",
        sets=[
            TagSet(
                name="demo",
                tags=[Tag("my_cat", "my cat"), Tag("my_dog", "pet")],
            )
        ],
    )
    cfg = resolve_tag_config(TagMode.CUSTOM, tag_store=store)
    assert cfg.user_context == ""
    assert cfg.categories == ("my_cat", "my_dog", "uncategorized")
    assert cfg.prompts["my_cat"] == "my cat"


def test_sample_preset_resolves_with_whitelist() -> None:
    """A multi-tag custom preset resolves to a strict whitelist plus uncategorized.

    Hermetic: builds its own store instead of reading the user's local
    context_tags.json, which is gitignored personal data.
    """
    store = TagStore(
        active_set="demo",
        sets=[
            TagSet(
                name="demo",
                tags=[
                    Tag("my_cat", "my cat"),
                    Tag("my_dog", "pet dog"),
                    Tag("forest", "trees"),
                    Tag("car", "vehicles"),
                ],
            )
        ],
    )
    cfg = resolve_tag_config(TagMode.CUSTOM, tag_store=store)
    assert "my_cat" in cfg.categories
    assert "forest" in cfg.categories
    assert "uncategorized" in cfg.categories
    assert cfg.whitelist is not None
    assert cfg.whitelist == frozenset(cfg.categories)


def test_virtual_tag_aliases_map_to_parent_folder() -> None:
    aliases = load_category_aliases()
    assert resolve_storage_category("my_cat_closeup", aliases) == "my_cat"
    assert resolve_storage_category("my_dog_closeup", aliases) == "my_dog"


def test_sort_worker_custom_virtual_tag_uses_parent_folder(
    tmp_path: Path, monkeypatch: object
) -> None:
    src = tmp_path / "src"
    dst = tmp_path / "dst"
    src.mkdir()
    dst.mkdir()
    (src / "a.jpg").write_bytes(b"fake")

    from app.tag_config import ResolvedTagConfig

    wl = frozenset({"my_cat", "my_cat_closeup", "uncategorized"})
    cfg = ResolvedTagConfig(
        mode=TagMode.CUSTOM,
        categories=tuple(wl),
        prompts={"my_cat": "my cat", "my_cat_closeup": "close-up of my cat", "uncategorized": "fallback"},
        whitelist=wl,
    )
    payload = (
        '{"best_folder_name": "my_cat_closeup", "confidence": 0.91, '
        '"top_candidates": [], "reasoning": "close-up portrait"}'
    )

    monkeypatch.setattr("app.worker.image_to_jpeg_base64_data_uri", lambda _p: "data:image/jpeg;base64,AA==")
    monkeypatch.setattr("app.worker.chat_completion_cfg", lambda *_a, **_k: payload)

    db = Database(tmp_path / "state.sqlite3")
    q: Queue = Queue()
    w = SortWorker(
        db,
        q,
        api_base="http://x",
        model="m",
        workers=1,
        tag_config=cfg,
        category_aliases={"my_cat_closeup": "my_cat"},
    )
    w.run_batch(src, dst, "", media_mode=MediaScanMode.PHOTOS_ONLY)

    assert (dst / "my_cat" / "a.jpg").exists()
    assert not (dst / "my_cat_closeup").exists()
    db.close()
