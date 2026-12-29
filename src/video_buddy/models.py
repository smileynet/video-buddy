from __future__ import annotations

import importlib.util
import shutil
from dataclasses import dataclass
from pathlib import Path

from . import progress
from .model_catalog import default_bundle, resolve_model_selection
from .transcribe.pipeline import detect_device


@dataclass(frozen=True, slots=True)
class InstallReport:
    whisper_models: tuple[str, ...]
    tesseract_required: bool


@dataclass(frozen=True, slots=True)
class CacheReport:
    whisper_models: tuple[str, ...]


def gpu_path_available() -> bool:
    return detect_device() == "cuda"


def install_selectors(
    selectors: list[str] | tuple[str, ...] | None,
    *,
    model_cache: Path,
    gpu_path: bool | None = None,
) -> InstallReport:
    resolved_gpu_path = gpu_path if gpu_path is not None else gpu_path_available()
    selection = resolve_model_selection(
        _default_selectors(selectors, gpu_path_available=resolved_gpu_path),
        gpu_path_available=resolved_gpu_path,
    )
    whisper_root = model_cache / "whisper"
    whisper_root.mkdir(parents=True, exist_ok=True)
    model_cache.mkdir(parents=True, exist_ok=True)

    for model_name in selection.whisper_models:
        _download_whisper_model(model_name, whisper_root / model_name)

    return InstallReport(
        whisper_models=selection.whisper_models,
        tesseract_required=selection.needs_tesseract,
    )


def remove_selectors(
    selectors: list[str] | tuple[str, ...],
    *,
    model_cache: Path,
    gpu_path: bool | None = None,
) -> InstallReport:
    resolved_gpu_path = gpu_path if gpu_path is not None else gpu_path_available()
    selection = resolve_model_selection(
        selectors,
        gpu_path_available=resolved_gpu_path,
    )
    whisper_root = model_cache / "whisper"

    for model_name in selection.whisper_models:
        shutil.rmtree(whisper_root / model_name, ignore_errors=True)

    return InstallReport(
        whisper_models=selection.whisper_models,
        tesseract_required=selection.needs_tesseract,
    )


def inspect_cache(model_cache: Path) -> CacheReport:
    whisper_root = model_cache / "whisper"
    whisper_models = (
        tuple(sorted(path.name for path in whisper_root.iterdir() if path.is_dir()))
        if whisper_root.exists()
        else ()
    )
    return CacheReport(whisper_models=whisper_models)


def parse_selector_args(values: list[str] | None) -> list[str] | None:
    if not values:
        return None
    selectors: list[str] = []
    for value in values:
        selectors.extend(token.strip() for token in value.split(",") if token.strip())
    return selectors or None


def _default_selectors(
    selectors: list[str] | tuple[str, ...] | None,
    *,
    gpu_path_available: bool,
) -> list[str] | tuple[str, ...]:
    if selectors:
        return selectors
    return [default_bundle(gpu_path_available=gpu_path_available)]


def _download_whisper_model(model_name: str, output_dir: Path) -> None:
    if importlib.util.find_spec("faster_whisper") is None:
        raise SystemExit(
            "Whisper support is unavailable in this environment. Reinstall the repo dependencies and retry."
        )

    from faster_whisper.utils import download_model

    output_dir.parent.mkdir(parents=True, exist_ok=True)
    # snapshot_download is called with progress disabled, so watch the folder grow.
    progress.step(
        f"Downloading speech model {model_name}",
        unit="bytes",
        measure=lambda: progress.directory_bytes(output_dir),
    )
    download_model(model_name, output_dir=str(output_dir))
