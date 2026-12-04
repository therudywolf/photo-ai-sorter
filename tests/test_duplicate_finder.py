# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""Duplicate finder: grouping, signature cache, regroup."""

from __future__ import annotations

from pathlib import Path

import imagehash
import pytest
from app.duplicate_finder import (
    DuplicateFinderOptions,
    FileDupInfo,
    build_groups_from_records,
    compute_one_signature,
    load_records_from_db,
    regroup_from_cached_records,
)
from app.signature_db import SIG_CACHE_VERSION, SignatureDatabase
from PIL import Image


def _solid_png(path: Path, rgb: tuple[int, int, int] = (200, 100, 50)) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (80, 60), rgb).save(path, format="PNG")


def test_exact_duplicate_group(tmp_path: Path) -> None:
    a = tmp_path / "a.png"
    b = tmp_path / "b.png"
    _solid_png(a)
    b.write_bytes(a.read_bytes())

    db = SignatureDatabase(tmp_path / "s.sqlite3")
    opts = DuplicateFinderOptions(
        include_exact=True,
        include_perceptual=False,
        parallel_workers=2,
    )

    def log(_: str) -> None:
        pass

    ra = compute_one_signature(a, db, opts, force_recompute=True, on_log=log)
    rb = compute_one_signature(b, db, opts, force_recompute=True, on_log=log)
    assert ra is not None and rb is not None
    assert ra.sha256 == rb.sha256

    groups = build_groups_from_records([ra, rb], opts)
    assert len(groups) == 1
    assert len(groups[0].paths) == 2
    assert groups[0].is_exact is True


def test_exact_only_signature_does_not_decode_visual_hashes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    a = tmp_path / "a.bin"
    b = tmp_path / "b.bin"
    payload = b"same exact bytes" * 64
    a.write_bytes(payload)
    b.write_bytes(payload)

    def fail_decode(*_args: object, **_kwargs: object) -> object:
        raise AssertionError("exact-only scan must not decode image or video frames")

    monkeypatch.setattr("app.duplicate_finder._load_frames_for_signature", fail_decode)

    db = SignatureDatabase(tmp_path / "exact.sqlite3")
    opts = DuplicateFinderOptions(include_exact=True, include_perceptual=False, include_semantic=False, use_llm_pairs=False)

    ra = compute_one_signature(a, db, opts, force_recompute=True, on_log=lambda _m: None)
    rb = compute_one_signature(b, db, opts, force_recompute=True, on_log=lambda _m: None)

    assert ra is not None and rb is not None
    assert ra.sha256 == rb.sha256
    assert ra.phash is None and rb.phash is None
    assert build_groups_from_records([ra, rb], opts)[0].is_exact is True

    cached = load_records_from_db([a, b], db, opts)
    assert len(cached) == 2
    assert {r.sha256 for r in cached} == {ra.sha256}


def test_perceptual_similar_group(tmp_path: Path) -> None:
    a = tmp_path / "a.jpg"
    b = tmp_path / "b.jpg"
    im = Image.new("RGB", (120, 90), (10, 140, 200))
    im.save(a, format="JPEG", quality=95)
    im.save(b, format="JPEG", quality=40)

    db = SignatureDatabase(tmp_path / "s2.sqlite3")
    opts = DuplicateFinderOptions(
        include_exact=False,
        include_perceptual=True,
        phash_max_hamming=14,
        hash_max_side=256,
        parallel_workers=2,
    )

    def log(_: str) -> None:
        pass

    ra = compute_one_signature(a, db, opts, force_recompute=True, on_log=log)
    rb = compute_one_signature(b, db, opts, force_recompute=True, on_log=log)
    assert ra is not None and rb is not None
    groups = build_groups_from_records([ra, rb], opts)
    assert len(groups) >= 1
    assert any(len(g.paths) == 2 for g in groups)


def test_signature_cache_hit_and_force_recompute(tmp_path: Path) -> None:
    p = tmp_path / "x.png"
    _solid_png(p, (1, 2, 3))
    db = SignatureDatabase(tmp_path / "s3.sqlite3")
    opts = DuplicateFinderOptions(include_exact=True, include_perceptual=True, parallel_workers=1)

    def log(_: str) -> None:
        pass

    compute_one_signature(p, db, opts, force_recompute=False, on_log=log)
    row1 = db.get_row(str(p.resolve()))
    assert row1 is not None
    assert row1["sig_version"] == SIG_CACHE_VERSION
    assert row1["colorhash_hex"]
    sha1 = row1["sha256"]

    compute_one_signature(p, db, opts, force_recompute=False, on_log=log)
    row2 = db.get_row(str(p.resolve()))
    assert row2 is not None
    assert row2["sha256"] == sha1

    _solid_png(p, (200, 200, 200))
    compute_one_signature(p, db, opts, force_recompute=True, on_log=log)
    row3 = db.get_row(str(p.resolve()))
    assert row3 is not None
    assert row3["sha256"] != sha1


def test_load_records_from_db_and_regroup(tmp_path: Path) -> None:
    a = tmp_path / "a.png"
    b = tmp_path / "b.png"
    _solid_png(a)
    b.write_bytes(a.read_bytes())

    db = SignatureDatabase(tmp_path / "s4.sqlite3")
    opts = DuplicateFinderOptions(include_exact=True, include_perceptual=True, parallel_workers=2)

    def log(_: str) -> None:
        pass

    compute_one_signature(a, db, opts, force_recompute=True, on_log=log)
    compute_one_signature(b, db, opts, force_recompute=True, on_log=log)

    recs = load_records_from_db([a, b], db, opts)
    assert len(recs) == 2

    opts_loose = DuplicateFinderOptions(
        include_exact=True,
        include_perceptual=True,
        phash_max_hamming=20,
        parallel_workers=2,
    )
    groups = regroup_from_cached_records(recs, opts_loose)
    assert len(groups) == 1


def test_build_groups_no_false_positive_different_images(tmp_path: Path) -> None:
    a = tmp_path / "a.png"
    b = tmp_path / "b.png"
    _solid_png(a, (255, 0, 0))
    _solid_png(b, (0, 0, 255))

    ra = FileDupInfo(
        path=a,
        path_norm=str(a.resolve()),
        size_bytes=a.stat().st_size,
        mtime_ns=int(a.stat().st_mtime_ns),
        width=80,
        height=60,
        sha256="x",
        phash=None,
        dhash=None,
    )
    rb = FileDupInfo(
        path=b,
        path_norm=str(b.resolve()),
        size_bytes=b.stat().st_size,
        mtime_ns=int(b.stat().st_mtime_ns),
        width=80,
        height=60,
        sha256="y",
        phash=None,
        dhash=None,
    )
    opts = DuplicateFinderOptions(include_exact=False, include_perceptual=True, phash_max_hamming=4)
    groups = build_groups_from_records([ra, rb], opts)
    assert groups == []


def test_perceptual_grouping_uses_hamming_radius(tmp_path: Path) -> None:
    a = tmp_path / "a.png"
    b = tmp_path / "b.png"
    a.write_bytes(b"a")
    b.write_bytes(b"b")
    ph_a = imagehash.hex_to_hash("0000000000000000")
    ph_b = imagehash.hex_to_hash("0000000000000001")

    ra = FileDupInfo(
        path=a,
        path_norm=str(a.resolve()),
        size_bytes=1,
        mtime_ns=1,
        width=80,
        height=60,
        sha256="x",
        phash=ph_a,
        dhash=ph_a,
    )
    rb = FileDupInfo(
        path=b,
        path_norm=str(b.resolve()),
        size_bytes=1,
        mtime_ns=1,
        width=80,
        height=60,
        sha256="y",
        phash=ph_b,
        dhash=ph_b,
    )
    opts = DuplicateFinderOptions(include_exact=False, include_perceptual=True, phash_max_hamming=1, dhash_max_hamming=1)
    groups = build_groups_from_records([ra, rb], opts)
    assert len(groups) == 1


def test_video_multiframe_grouping_finds_shifted_frame_match(tmp_path: Path) -> None:
    a = tmp_path / "a.mp4"
    b = tmp_path / "b.mp4"
    a.write_bytes(b"a")
    b.write_bytes(b"b")
    h0 = imagehash.hex_to_hash("0000000000000000")
    h1 = imagehash.hex_to_hash("ffffffffffffffff")

    ra = FileDupInfo(
        path=a,
        path_norm=str(a.resolve()),
        size_bytes=1,
        mtime_ns=1,
        width=1280,
        height=720,
        sha256="x",
        phash=h0,
        dhash=h0,
        phash_frames=[h0, h1],
    )
    rb = FileDupInfo(
        path=b,
        path_norm=str(b.resolve()),
        size_bytes=1,
        mtime_ns=1,
        width=1280,
        height=720,
        sha256="y",
        phash=h1,
        dhash=h1,
        phash_frames=[h1, h0],
    )
    opts = DuplicateFinderOptions(
        include_exact=False,
        include_perceptual=True,
        phash_max_hamming=4,
        phash_video_mean_max=1,
    )

    groups = build_groups_from_records([ra, rb], opts)

    assert len(groups) == 1
    assert groups[0].paths == [a, b]


def _scene(width: int, height: int) -> Image.Image:
    """A synthetic picture with structure, drawn at any size (no files in the repo)."""
    from PIL import ImageDraw

    base = Image.new("RGB", (1920, 1080), (30, 40, 90))
    d = ImageDraw.Draw(base)
    d.ellipse((200, 150, 900, 800), fill=(220, 60, 40))
    d.rectangle((1000, 100, 1700, 500), fill=(240, 220, 60))
    d.polygon([(900, 1000), (1500, 600), (1850, 1050)], fill=(40, 200, 120))
    d.line((0, 0, 1920, 1080), fill=(255, 255, 255), width=40)
    return base.resize((width, height), Image.Resampling.LANCZOS)


def _sig(tmp_path: Path, name: str, size: tuple[int, int], opts: DuplicateFinderOptions) -> FileDupInfo:
    path = tmp_path / name
    _scene(*size).save(path, format="PNG")
    db = SignatureDatabase(tmp_path / f"{name}.sqlite3")
    rec = compute_one_signature(path, db, opts, force_recompute=True, on_log=lambda _: None)
    assert rec is not None
    assert (rec.width, rec.height) == size
    return rec


def _perceptual_opts(**kw: object) -> DuplicateFinderOptions:
    return DuplicateFinderOptions(include_exact=False, include_perceptual=True, parallel_workers=1, **kw)  # type: ignore[arg-type]


def test_near_duplicates_across_size_bucket_edge_are_grouped(tmp_path: Path) -> None:
    # 1023 // 32 == 31 and 1025 // 32 == 32: used to land in different buckets and never meet.
    opts = _perceptual_opts()
    ra = _sig(tmp_path, "a.png", (1023, 575), opts)
    rb = _sig(tmp_path, "b.png", (1025, 576), opts)
    groups = build_groups_from_records([ra, rb], opts)
    assert len(groups) == 1
    assert len(groups[0].paths) == 2


def test_downscaled_copy_is_grouped(tmp_path: Path) -> None:
    opts = _perceptual_opts()
    big = _sig(tmp_path, "big.png", (1920, 1080), opts)
    small = _sig(tmp_path, "small.png", (1280, 720), opts)
    groups = build_groups_from_records([big, small], opts)
    assert len(groups) == 1
    assert groups[0].suggested_keep == big.path


def test_same_dimensions_option_keeps_exact_size_rule(tmp_path: Path) -> None:
    opts = _perceptual_opts(meta_require_same_dimensions=True)
    big = _sig(tmp_path, "big.png", (1920, 1080), opts)
    small = _sig(tmp_path, "small.png", (1280, 720), opts)
    edge_a = _sig(tmp_path, "ea.png", (1023, 575), opts)
    edge_b = _sig(tmp_path, "eb.png", (1025, 576), opts)
    twin = _sig(tmp_path, "twin.png", (1920, 1080), opts)
    groups = build_groups_from_records([big, small, edge_a, edge_b, twin], opts)
    assert [sorted(p.name for p in g.paths) for g in groups] == [["big.png", "twin.png"]]


def test_different_aspect_ratio_is_not_grouped_across_sizes(tmp_path: Path) -> None:
    opts = _perceptual_opts()
    wide = _sig(tmp_path, "wide.png", (1920, 1080), opts)
    square = _sig(tmp_path, "square.png", (1080, 1080), opts)
    assert build_groups_from_records([wide, square], opts) == []


def test_area_ratio_limit_is_an_option(tmp_path: Path) -> None:
    default = _perceptual_opts()
    big = _sig(tmp_path, "big.png", (1920, 1080), default)
    thumb = _sig(tmp_path, "thumb.png", (480, 270), default)  # area ratio 16
    assert build_groups_from_records([big, thumb], default) == []
    relaxed = _perceptual_opts(max_area_ratio=20.0)
    assert len(build_groups_from_records([big, thumb], relaxed)) == 1
