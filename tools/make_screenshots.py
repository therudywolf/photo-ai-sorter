# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""Regenerate the README screenshots: docs/img/main.png and docs/img/duplicates.png.

The script opens the real GUI (``app.gui.App``) on a synthetic library that it
draws itself with Pillow: abstract scenes in five categories, a few noise
pictures and a few near-duplicates. No photographs, no downloads.

What is real and what is stubbed:

* real: the window, the sort worker, the SQLite state, the duplicate finder
  and the duplicate review window;
* stubbed: the vision model. ``chat_completion_cfg`` in ``app.worker`` is
  replaced by a function that answers from a table built while the pictures
  are drawn. LM Studio is not needed and nothing is downloaded.

The application state (``PHOTO_AI_SORTER_TMP``, ``APPDATA``) lives in a
temporary folder, so your own settings, databases and paths never reach a
picture. On Windows the folder is mapped to a free drive letter with
``subst`` and the library is shown as ``X:\\Photos\\demo``.

Windows only: the pixels come from ``PrintWindow`` with the
``PW_RENDERFULLCONTENT`` flag (2), so only the app window is captured.

Usage (needs the runtime packages from requirements.txt except torch)::

    python tools/make_screenshots.py [--out docs/img] [--width 1280]
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from ctypes import wintypes
from pathlib import Path

if sys.platform != "win32":
    sys.exit("make_screenshots.py works on Windows only (PrintWindow).")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# DPI awareness must be set before the first Tk window exists, so that window
# sizes and captured pixels are physical pixels.
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    ctypes.windll.user32.SetProcessDPIAware()

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

W, H = 640, 480

# (folder name, description shown in the tag list)
CATEGORIES: list[tuple[str, str]] = [
    ("sunset", "sun low over dark hills, orange and purple sky"),
    ("sea", "blue water with waves and a small boat"),
    ("forest", "green trees on a pale sky"),
    ("night", "dark sky with stars and a moon"),
    ("city", "rows of buildings with lit windows"),
]
N_PER_CATEGORY = 11
N_NOISE = 4

MAIN_HEIGHT = 800
SCROLL_TO_MODE = 0.2  # fraction of the settings area scrolled away in main.png
LIB_NAME = "demo"
DEST_NAME = "sorted"


# ---------------------------------------------------------------- pictures

def _lerp(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))  # type: ignore[return-value]


def _gradient(top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=_lerp(top, bottom, y / (H - 1)))
    return img


def _jit(rng: random.Random, c: tuple[int, int, int], amount: int = 18) -> tuple[int, int, int]:
    return tuple(max(0, min(255, v + rng.randint(-amount, amount))) for v in c)  # type: ignore[return-value]


def draw_sunset(rng: random.Random) -> Image.Image:
    img = _gradient(_jit(rng, (70, 40, 110)), _jit(rng, (250, 150, 60)))
    d = ImageDraw.Draw(img)
    cx, cy, r = rng.randint(120, 520), rng.randint(230, 320), rng.randint(38, 62)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 226, 150))
    for base, col in ((330, (60, 30, 70)), (390, (30, 18, 40))):
        pts = [(0, H)]
        x = 0
        while x <= W + 80:
            pts.append((x, base + rng.randint(-45, 25)))
            x += rng.randint(60, 110)
        pts.append((W, H))
        d.polygon(pts, fill=_jit(rng, col, 8))
    return img


def draw_sea(rng: random.Random) -> Image.Image:
    img = _gradient(_jit(rng, (130, 190, 235)), _jit(rng, (215, 235, 250)))
    d = ImageDraw.Draw(img)
    horizon = rng.randint(190, 240)
    for y in range(horizon, H):
        d.line([(0, y), (W, y)], fill=_lerp((40, 110, 180), (10, 50, 110), (y - horizon) / (H - horizon)))
    for _ in range(26):
        x, y = rng.randint(0, W - 70), rng.randint(horizon + 12, H - 12)
        d.arc([x, y, x + rng.randint(30, 70), y + 14], 200, 340, fill=(220, 238, 250), width=2)
    bx, by = rng.randint(110, 480), rng.randint(horizon + 30, horizon + 120)
    d.polygon([(bx, by), (bx + 90, by), (bx + 70, by + 22), (bx + 14, by + 22)], fill=(120, 60, 40))
    d.line([(bx + 45, by), (bx + 45, by - 70)], fill=(70, 40, 30), width=3)
    d.polygon([(bx + 48, by - 68), (bx + 48, by - 6), (bx + 86, by - 6)], fill=(245, 245, 235))
    return img


def draw_forest(rng: random.Random) -> Image.Image:
    img = _gradient(_jit(rng, (190, 220, 235)), _jit(rng, (235, 240, 225)))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 340, W, H], fill=_jit(rng, (60, 120, 50), 10))
    for _ in range(rng.randint(9, 14)):
        x = rng.randint(10, W - 10)
        base = rng.randint(330, 450)
        h = rng.randint(120, 230)
        w = int(h * 0.42)
        shade = rng.randint(-20, 20)
        d.rectangle([x - 6, base - 20, x + 6, base + 14], fill=(90, 60, 40))
        for k in range(3):
            top = base - h + k * h // 4
            d.polygon(
                [(x, top), (x - w + k * 6, top + h // 2), (x + w - k * 6, top + h // 2)],
                fill=(30 + shade, 110 + shade + k * 12, 50 + shade),
            )
    return img


def draw_night(rng: random.Random) -> Image.Image:
    img = _gradient(_jit(rng, rng.choice(((8, 12, 40), (30, 10, 50), (6, 30, 40))), 6),
                    _jit(rng, rng.choice(((40, 50, 100), (90, 50, 110), (30, 90, 100))), 10))
    d = ImageDraw.Draw(img)
    for _ in range(rng.randint(70, 140)):
        x, y = rng.randint(0, W), rng.randint(0, H - 120)
        s = rng.choice((1, 1, 1, 2, 2, 3))
        d.ellipse([x, y, x + s, y + s], fill=(255, 255, rng.randint(200, 255)))
    mx, my, r = rng.randint(100, 540), rng.randint(70, 190), rng.randint(28, 60)
    d.ellipse([mx - r, my - r, mx + r, my + r], fill=(245, 240, 210))
    d.ellipse([mx - r + 14, my - r - 4, mx + r + 14, my + r - 4], fill=_lerp((8, 12, 40), (40, 50, 100), my / H))
    pts = [(0, H)]
    x = 0
    while x <= W + 60:
        pts.append((x, rng.randint(300, 440)))
        x += rng.randint(50, 130)
    pts.append((W, H))
    d.polygon(pts, fill=(10, 10, 22))
    return img


def draw_city(rng: random.Random) -> Image.Image:
    img = _gradient(_jit(rng, (40, 60, 120)), _jit(rng, (235, 150, 120)))
    d = ImageDraw.Draw(img)
    x = -10
    while x < W:
        bw = rng.randint(50, 110)
        bh = rng.randint(130, 360)
        col = _jit(rng, (28, 34, 55), 8)
        d.rectangle([x, H - bh, x + bw, H], fill=col)
        for wy in range(H - bh + 14, H - 16, 22):
            for wx in range(x + 10, x + bw - 14, 18):
                if rng.random() < 0.55:
                    d.rectangle([wx, wy, wx + 8, wy + 11], fill=(255, 215, 120))
        x += bw + rng.randint(2, 12)
    return img


def draw_noise(rng: random.Random) -> Image.Image:
    gen = np.random.default_rng(rng.randint(0, 2**31))
    small = gen.integers(0, 256, size=(24, 32, 3), dtype=np.uint8)
    return Image.fromarray(small).resize((W, H), Image.Resampling.NEAREST)


DRAWERS = {
    "sunset": draw_sunset,
    "sea": draw_sea,
    "forest": draw_forest,
    "night": draw_night,
    "city": draw_city,
}


def build_library(lib: Path) -> dict[str, str]:
    """Draw the library into ``lib``. Returns {absolute path: category} for the stub."""
    rng = random.Random(20260412)
    lib.mkdir(parents=True, exist_ok=True)
    truth: dict[str, str] = {}
    plan: list[tuple[str, Image.Image]] = []
    for cat, _desc in CATEGORIES:
        for _ in range(N_PER_CATEGORY):
            plan.append((cat, DRAWERS[cat](rng)))
    for _ in range(N_NOISE):
        plan.append(("uncategorized", draw_noise(rng)))
    rng.shuffle(plan)

    paths: list[tuple[Path, str, Image.Image]] = []
    for i, (cat, img) in enumerate(plan):
        p = lib / f"IMG_{1001 + i:04d}.jpg"
        img.save(p, quality=92)
        truth[str(p)] = cat
        paths.append((p, cat, img))

    # Near-duplicates of a few pictures, named after their source: exact copies
    # (one in a subfolder), brightened re-saves, crops.
    by_cat: dict[str, list[tuple[Path, Image.Image]]] = {}
    for p, cat, img in paths:
        by_cat.setdefault(cat, []).append((p, img))
    sub = lib / "phone-backup"
    sub.mkdir(exist_ok=True)
    variants: list[tuple[Path, str]] = []

    src, _ = by_cat["sunset"][0]  # two exact copies
    for dup in (src.with_name(f"{src.stem} (copy).jpg"), sub / src.name):
        shutil.copyfile(src, dup)
        variants.append((dup, "sunset"))

    src, img = by_cat["sea"][0]  # a brightened re-save and a crop
    dup = src.with_name(f"{src.stem}_edit.jpg")
    Image.eval(img, lambda v: min(255, int(v * 1.12) + 4)).save(dup, quality=88)
    variants.append((dup, "sea"))
    dup = src.with_name(f"{src.stem}_crop.jpg")
    img.crop((16, 12, W - 16, H - 12)).resize((W, H), Image.Resampling.LANCZOS).save(dup, quality=90)
    variants.append((dup, "sea"))

    src, img = by_cat["forest"][0]  # a brightened re-save
    dup = src.with_name(f"{src.stem}_edit.jpg")
    Image.eval(img, lambda v: min(255, int(v * 1.12) + 4)).save(dup, quality=88)
    variants.append((dup, "forest"))

    src, img = by_cat["city"][0]  # a crop
    dup = src.with_name(f"{src.stem}_crop.jpg")
    img.crop((16, 12, W - 16, H - 12)).resize((W, H), Image.Resampling.LANCZOS).save(dup, quality=90)
    variants.append((dup, "city"))

    src, _ = by_cat["night"][0]  # one exact copy in the subfolder
    dup = sub / src.name
    shutil.copyfile(src, dup)
    variants.append((dup, "night"))

    for p, cat in variants:
        truth[str(p)] = cat
    return truth


# ------------------------------------------------------------ Win32 capture

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
dwmapi = ctypes.windll.dwmapi

user32.GetDC.restype = wintypes.HDC
user32.GetDC.argtypes = [wintypes.HWND]
user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
user32.PrintWindow.argtypes = [wintypes.HWND, wintypes.HDC, wintypes.UINT]
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetParent.restype = wintypes.HWND
user32.GetParent.argtypes = [wintypes.HWND]
gdi32.CreateCompatibleDC.restype = wintypes.HDC
gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
gdi32.CreateCompatibleBitmap.restype = wintypes.HBITMAP
gdi32.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
gdi32.SelectObject.restype = wintypes.HGDIOBJ
gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
gdi32.DeleteDC.argtypes = [wintypes.HDC]
gdi32.GetDIBits.argtypes = [
    wintypes.HDC, wintypes.HBITMAP, wintypes.UINT, wintypes.UINT,
    ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT,
]
dwmapi.DwmGetWindowAttribute.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]

PW_RENDERFULLCONTENT = 2
DWMWA_EXTENDED_FRAME_BOUNDS = 9


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD), ("biClrImportant", wintypes.DWORD),
    ]


def top_hwnd(widget) -> int:
    """Top-level window handle of a Tk/CustomTkinter window."""
    inner = widget.winfo_id()
    return user32.GetParent(inner) or inner


def frame_bounds(hwnd: int) -> tuple[int, int, int, int]:
    """Visible frame without the invisible resize border, in window-rect coordinates."""
    outer = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(outer))
    vis = wintypes.RECT()
    if dwmapi.DwmGetWindowAttribute(hwnd, DWMWA_EXTENDED_FRAME_BOUNDS, ctypes.byref(vis), ctypes.sizeof(vis)) != 0:
        vis = outer
    return (vis.left - outer.left, vis.top - outer.top, vis.right - outer.left, vis.bottom - outer.top)


def capture_window(hwnd: int) -> Image.Image:
    """Pixels of the window itself (PrintWindow, flag 2), not of the screen."""
    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    w, h = rect.right - rect.left, rect.bottom - rect.top
    screen_dc = user32.GetDC(None)
    mem_dc = gdi32.CreateCompatibleDC(screen_dc)
    bmp = gdi32.CreateCompatibleBitmap(screen_dc, w, h)
    old = gdi32.SelectObject(mem_dc, bmp)
    try:
        if not user32.PrintWindow(hwnd, mem_dc, PW_RENDERFULLCONTENT):
            raise RuntimeError("PrintWindow failed")
        bi = BITMAPINFOHEADER()
        bi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bi.biWidth, bi.biHeight = w, -h  # top-down
        bi.biPlanes, bi.biBitCount, bi.biCompression = 1, 32, 0
        buf = ctypes.create_string_buffer(w * h * 4)
        if not gdi32.GetDIBits(mem_dc, bmp, 0, h, buf, ctypes.byref(bi), 0):
            raise RuntimeError("GetDIBits failed")
    finally:
        gdi32.SelectObject(mem_dc, old)
        gdi32.DeleteObject(bmp)
        gdi32.DeleteDC(mem_dc)
        user32.ReleaseDC(None, screen_dc)
    img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
    return img.crop(frame_bounds(hwnd))


# ------------------------------------------------------------------ helpers

def pump(app, seconds: float) -> None:
    """Run the Tk main loop for a while. Worker threads hand results to the
    GUI with ``after``, which needs a real mainloop, not only ``update()``."""
    app.after(max(1, int(seconds * 1000)), app.quit)
    app.mainloop()


def wait_for(app, cond, timeout: float, what: str) -> None:
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        pump(app, 0.1)
        if cond():
            return
    raise TimeoutError(what)


def _walk(widget):
    yield widget
    for child in widget.winfo_children():
        yield from _walk(child)


def thumbs_loading(window) -> bool:
    """True while any label of the window still says "loading"."""
    for w in _walk(window):
        try:
            if "Загрузка" in str(w.cget("text")):
                return True
        except Exception:
            continue
    return False


def size_window(app, win, target_w: int, target_h: int) -> None:
    """Resize so the visible frame is target_w x target_h physical pixels."""
    win.update()
    hwnd = top_hwnd(win)
    l, t, r, b = frame_bounds(hwnd)
    frame_w, frame_h = r - l, b - t
    dw, dh = frame_w - win.winfo_width(), frame_h - win.winfo_height()
    win.geometry(f"{target_w - dw}x{target_h - dh}+40+20")
    pump(app, 0.6)


def free_drive_letter() -> str:
    for c in "ZYXWVUTSRQP":
        if not Path(f"{c}:\\").exists():
            return c
    raise RuntimeError("no free drive letter for subst")


def write_tree(dest: Path, out: Path) -> None:
    """Text tree of the result folder: category folders with file counts."""
    rows = []
    for d in sorted(p for p in dest.iterdir() if p.is_dir() and not p.name.startswith("_")):
        rows.append((d.name + "/", sum(1 for f in d.rglob("*") if f.is_file())))
    total = sum(n for _, n in rows)
    width = max(len(name) for name, _ in rows) + 2
    lines = [f"sorted/  ({total} files in {len(rows)} folders)"]
    for name, n in rows:
        lines.append(f"|-- {name.ljust(width)}{n:>3}")
    lines.append("`-- _review_runs/sort-YYYYMMDD-HHMMSS/  manifest.jsonl, meta.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def save_png(img: Image.Image, path: Path, width: int) -> None:
    if img.width != width:
        img = img.resize((width, round(img.height * width / img.width)), Image.Resampling.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, optimize=True)
    print(f"saved {path}  {img.width}x{img.height}  {path.stat().st_size // 1024} KB")


# --------------------------------------------------------------------- main

def run(out_dir: Path, width: int, text_out: Path) -> None:
    base = Path(tempfile.mkdtemp(prefix="pas_shots_"))
    letter = free_drive_letter()
    subprocess.run(["subst", f"{letter}:", str(base)], check=True)
    drive = Path(f"{letter}:\\")
    try:
        state = drive / "state"
        state.mkdir()
        (drive / "appdata").mkdir()
        os.environ["PHOTO_AI_SORTER_TMP"] = str(state)
        os.environ["APPDATA"] = str(drive / "appdata")  # no import of the real legacy state
        os.environ.pop("PHOTO_AI_SORTER_API_KEY", None)

        lib = drive / "Photos" / LIB_NAME
        dest = drive / "Photos" / DEST_NAME
        truth = build_library(lib)
        n_files = len(truth)
        print(f"library: {n_files} pictures in {lib}")

        # Tag set the "Свой список" mode reads from tmp/app_state/context_tags.json.
        tags_path = state / "app_state" / "context_tags.json"
        tags_path.parent.mkdir(parents=True, exist_ok=True)
        tags_path.write_text(
            json.dumps(
                {
                    "sets": [{"name": "Demo scenes", "tags": [{"key": k, "description": d} for k, d in CATEGORIES]}],
                    "active_set": "Demo scenes",
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        # Path.resolve() follows a subst drive to its real folder, which would
        # put the temporary path into the log. Keep the demo drive as it is.
        Path.resolve = lambda self, strict=False: Path(os.path.abspath(self))  # type: ignore[method-assign]

        import customtkinter as ctk

        # We are DPI-aware already (see the top of the file); keep CustomTkinter
        # from multiplying everything by the monitor scale on top of that.
        ctk.deactivate_automatic_dpi_awareness()
        ctk.set_widget_scaling(1.0)
        ctk.set_window_scaling(1.0)

        import app.gui as gui
        import app.worker as worker_mod
        from app.ui_texts import t

        # --- stub vision model: answers from the table built above -----------
        def fake_uri(path):  # worker passes the "data URI" straight to the stub
            return str(path)

        def fake_completion(data_uri, cfg, **_kw):
            time.sleep(0.04)
            cat = truth.get(data_uri, "uncategorized")
            conf = 0.93 if cat != "uncategorized" else 0.2
            return json.dumps(
                {"primary_category": cat, "confidence": conf, "reasoning": "stub classifier"},
                ensure_ascii=False,
            )

        worker_mod.image_to_jpeg_base64_data_uri = fake_uri
        worker_mod.chat_completion_cfg = fake_completion
        gui.App._resolve_lm_model_for_sort = lambda self, api_base: ("stub-classifier", "")

        app = gui.App()
        try:
            size_window(app, app, width, MAIN_HEIGHT)
            app._in_var.set(str(lib))
            app._out_var.set(str(dest))
            app._set_tag_mode("custom")
            app._profile_workers_var.set("4")
            pump(app, 0.5)

            # ---- main.png: a finished sort run --------------------------------
            app._on_start()
            wait_for(app, lambda: not app._running, 90, "sort did not finish")
            pump(app, 0.8)
            write_tree(dest, text_out)
            # A user can fold the two long settings blocks; do the same, by clicking.
            for w in list(_walk(app)):
                if isinstance(w, ctk.CTkButton) and str(w.cget("text")).startswith("▾"):
                    w.invoke()
            pump(app, 0.6)
            # Scroll the settings so that the tag mode row is in view.
            for w in _walk(app):
                if isinstance(w, ctk.CTkScrollableFrame):
                    w._parent_canvas.yview_moveto(SCROLL_TO_MODE)
                    break
            app.focus_force()
            pump(app, 0.6)
            save_png(capture_window(top_hwnd(app)), out_dir / "main.png", width)

            # ---- duplicates.png: scan the same library, open the review window
            app._tabs.set(t("tabs.duplicates"))
            pane = app._dup_pane
            pane._dir_var.set(str(lib))
            pump(app, 0.4)
            pane._on_scan()
            wait_for(app, lambda: not pane._running and bool(pane._group_records), 90, "duplicate scan did not finish")
            pump(app, 0.8)
            print(f"duplicate groups: {len(pane._group_records)}")
            pane._open_groups_viewer()
            viewer = pane._viewer_window
            size_window(app, viewer, width, 760)
            # Show the group of three identical files, two of them with the same name in different folders.
            for pos, gi in enumerate(pane._filtered_indices):
                paths_in_group = pane._group_path_lists[gi]
                if len(paths_in_group) == 3 and any("phone-backup" in p for p in paths_in_group):
                    viewer._fp = pos
                    break
            viewer._redraw()
            viewer.focus_force()
            pump(app, 0.5)
            wait_for(app, lambda: not thumbs_loading(viewer), 30, "thumbnails did not load")
            pump(app, 0.5)
            save_png(capture_window(top_hwnd(viewer)), out_dir / "duplicates.png", width)
            viewer.destroy()
            pump(app, 0.3)
        finally:
            try:
                app.on_close()
            except Exception:
                try:
                    app.destroy()
                except Exception:
                    pass
    finally:
        subprocess.run(["subst", f"{letter}:", "/d"], check=False)
        shutil.rmtree(base, ignore_errors=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, default=ROOT / "docs" / "img", help="output folder (default docs/img)")
    ap.add_argument("--text-out", type=Path, default=ROOT / "docs" / "sort-example.txt", help="result tree (default docs/sort-example.txt)")
    ap.add_argument("--width", type=int, default=1280, help="picture width in pixels (default 1280)")
    args = ap.parse_args()
    run(args.out, args.width, args.text_out)


if __name__ == "__main__":
    main()
