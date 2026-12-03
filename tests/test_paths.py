# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""Persistent data directory layout."""

from __future__ import annotations

from app import paths


def test_refs_under_project_data() -> None:
    refs = paths.refs_dir()
    assert refs.name == "refs"
    assert refs.parent.name == "data"
    assert refs.parent.parent == paths.project_root()


def test_tmp_cache_under_project() -> None:
    tmp = paths.project_tmp_dir()
    assert tmp.name == "tmp"
    assert tmp.parent == paths.project_root()
    assert paths.clip_embedding_cache_path().parent == tmp
