# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)

"""Tag mode labels, hints, and hybrid readiness (testable without GUI)."""

from __future__ import annotations

from app.fast_classify import clip_available, missing_clip_message
from app.ui_texts import t

TAG_MODE_LABELS: dict[str, str] = {
    "preset": "Стандартный",
    "auto": "Авто",
    "free": "Свободно",
    "custom": "Свой список",
    "hybrid": "Быстрая CLIP",
}

TAG_MODE_VALUES: dict[str, str] = {v: k for k, v in TAG_MODE_LABELS.items()}

PRESET_TAG_MODES: tuple[str, ...] = ("preset",)

FLEXIBLE_TAG_MODES: tuple[str, ...] = ("auto", "free", "custom", "hybrid")

MODES_USING_CUSTOM_LIST: frozenset[str] = frozenset({"custom", "hybrid"})

CLIP_DEVICE_LABELS: dict[str, str] = {
    "auto": "Авто",
    "cuda": "GPU",
    "cpu": "CPU",
}
CLIP_DEVICE_VALUES: dict[str, str] = {v: k for k, v in CLIP_DEVICE_LABELS.items()}

CLIP_QUALITY_LABELS: dict[str, str] = {
    "fast": "Быстро",
    "balanced": "Баланс",
    "max": "Макс",
    "ultra": "Ультра",
}
CLIP_QUALITY_VALUES: dict[str, str] = {v: k for k, v in CLIP_QUALITY_LABELS.items()}

CLIP_QUALITY_ORDER: tuple[str, ...] = ("fast", "balanced", "max", "ultra")

CLIP_QUALITY_HINTS: dict[str, str] = {
    "fast": "ViT-B-32, без кропов — максимальная скорость.",
    "balanced": "ViT-B-16, 3 кропа — компромисс скорость/точность.",
    "max": "ViT-L-14, 5 кропов — высокая точность.",
    "ultra": "ViT-L-14, 576px, 9 кропов — максимальная точность (медленнее).",
}


def label_for_mode(mode: str) -> str:
    return TAG_MODE_LABELS.get(mode, TAG_MODE_LABELS["preset"])


def migrate_tag_mode(mode: str) -> str:
    """Map a saved tag mode to a current one: every older fixed-list mode became "preset"."""
    mode = (mode or "").strip()
    if mode in TAG_MODE_LABELS:
        return mode
    if mode.startswith("preset") or mode in ("strict", "general"):
        return "preset"
    return mode


def mode_from_label(label: str) -> str | None:
    return TAG_MODE_VALUES.get(label)


def clip_device_status_line() -> str:
    """Short CUDA / CPU PyTorch status for hybrid hints."""
    try:
        import torch

        ver = getattr(torch, "__version__", "?")
        if torch.cuda.is_available():
            name = torch.cuda.get_device_name(0)
            return f"PyTorch {ver}: GPU {name}"
        if "+cpu" in str(ver):
            return f"PyTorch {ver}: только CPU (для NVIDIA: requirements-gpu.txt)"
        return f"PyTorch {ver}: CUDA недоступна"
    except Exception:
        return ""


def build_tag_mode_hint(
    mode: str,
    *,
    clip_ready: bool | None = None,
    clip_device: str = "auto",
    clip_quality: str = "ultra",
) -> str:
    if mode == "free":
        return t("folders.tag_mode.hint_free")
    if mode == "auto":
        return t("folders.tag_mode.hint_auto")
    if mode == "custom":
        return t("folders.tag_mode.hint_custom")
    if mode == "hybrid":
        base = t("folders.tag_mode.hint_hybrid")
        ready = clip_available() if clip_ready is None else clip_ready
        status = t("folders.tag_mode.hybrid_clip_ok" if ready else "folders.tag_mode.hybrid_clip_missing")
        dev_lbl = CLIP_DEVICE_LABELS.get(clip_device, CLIP_DEVICE_LABELS["auto"])
        q_lbl = CLIP_QUALITY_LABELS.get(clip_quality, CLIP_QUALITY_LABELS["ultra"])
        cuda_line = clip_device_status_line()
        model_line = ""
        try:
            from app.fast_classify.clip_setup import describe_clip_settings, resolve_gui_fast_classify_settings

            fc = resolve_gui_fast_classify_settings(
                None,
                quality_key=clip_quality,
                device_key=clip_device,
            )
            hint = CLIP_QUALITY_HINTS.get(clip_quality, "")
            model_line = f"{describe_clip_settings(fc)} {hint}".strip()
        except Exception:
            model_line = f"Профиль качества: {q_lbl}."
        try:
            from app.paths import project_tmp_dir

            cache_line = f"Кеш: {project_tmp_dir()}"
        except Exception:
            cache_line = ""
        extra = f"Устройство CLIP: {dev_lbl}. {model_line}"
        if cuda_line:
            extra = f"{extra} {cuda_line}"
        if cache_line:
            extra = f"{extra} {cache_line}"
        return f"{base}\n{status}\n{extra}"
    return t("folders.tag_mode.hint_preset")


def hybrid_start_blockers(*, categories_count: int, clip_ready: bool | None = None) -> list[str]:
    """Human-readable reasons sort cannot start in hybrid mode."""
    blockers: list[str] = []
    if categories_count <= 0:
        blockers.append(t("folders.tag_mode.hybrid_error_no_tags"))
    ready = clip_available() if clip_ready is None else clip_ready
    if not ready:
        blockers.append(missing_clip_message())
    return blockers


def refs_button_enabled(mode: str) -> bool:
    return mode in MODES_USING_CUSTOM_LIST
