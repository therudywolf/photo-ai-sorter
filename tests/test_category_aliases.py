# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""Category alias storage and normalization."""

from pathlib import Path

from app.category_aliases import load_category_aliases, resolve_storage_category, save_category_aliases


def test_category_aliases_roundtrip(tmp_path: Path) -> None:
    p = tmp_path / "aliases.json"
    save_category_aliases({"Auto / BMW": "Vehicles / BMW", "###": "bad"}, p)
    assert load_category_aliases(p) == {"auto/bmw": "vehicles/bmw"}


def test_resolve_storage_category_maps_virtual_tags() -> None:
    aliases = {"my_cat_closeup": "my_cat", "my_dog_closeup": "my_dog"}
    assert resolve_storage_category("my_cat_closeup", aliases) == "my_cat"
    assert resolve_storage_category("my_dog", aliases) == "my_dog"
    assert resolve_storage_category("car", aliases) == "car"


def test_builtin_alt_aliases_merge_into_canonical_folder() -> None:
    """Legacy *_alt tags fold back into their canonical folder with no user aliases."""
    assert resolve_storage_category("my_dog_alt", {}) == "my_dog"
    assert resolve_storage_category("my_cat_alt", {}) == "my_cat"
    assert resolve_storage_category("uncategorized_alt", {}) == "uncategorized"


def test_user_alias_overrides_builtin() -> None:
    assert resolve_storage_category("my_cat_closeup", {"my_cat_closeup": "portraits"}) == "portraits"


def test_clean_alias_tag_normalizes_separators_and_case() -> None:
    from app.category_aliases import clean_alias_tag

    assert clean_alias_tag("  BMW / Cars  ") == "bmw/cars"
    assert clean_alias_tag("a — b") == "a_b"
    assert clean_alias_tag("///x///") == "x"
    assert clean_alias_tag("") == ""


def test_unknown_tag_passes_through_unchanged() -> None:
    assert resolve_storage_category("forest", {}) == "forest"
