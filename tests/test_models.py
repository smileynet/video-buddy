from __future__ import annotations

from pathlib import Path

from video_buddy.models import (
    gpu_path_available,
    inspect_cache,
    install_selectors,
    parse_selector_args,
    remove_selectors,
)


def test_parse_selector_args_splits_commas() -> None:
    assert parse_selector_args(["recommended-cpu,large-v3-turbo", "base"]) == [
        "recommended-cpu",
        "large-v3-turbo",
        "base",
    ]


def test_install_selectors_expands_default_cpu_bundle(
    tmp_path: Path, monkeypatch
) -> None:
    installed: list[tuple[str, Path]] = []

    monkeypatch.setattr(
        "video_buddy.models._download_whisper_model",
        lambda model, path: installed.append((model, path)),
    )

    report = install_selectors(None, model_cache=tmp_path, gpu_path=False)

    assert report.whisper_models == ("base", "small")
    assert installed == [
        ("base", tmp_path / "whisper" / "base"),
        ("small", tmp_path / "whisper" / "small"),
    ]


def test_install_selectors_default_gpu_bundle(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("video_buddy.models._download_whisper_model", lambda *_: None)

    report = install_selectors(None, model_cache=tmp_path, gpu_path=True)

    assert report.whisper_models == ("base", "small", "large-v3-turbo")


def test_install_selectors_tracks_tesseract(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("video_buddy.models._download_whisper_model", lambda *_: None)

    report = install_selectors(["cpu-only"], model_cache=tmp_path, gpu_path=False)

    assert report.whisper_models == ("base", "small")
    assert report.tesseract_required is True


def test_remove_selectors_deletes_cached_paths(tmp_path: Path) -> None:
    (tmp_path / "whisper" / "base").mkdir(parents=True)

    report = remove_selectors(["base"], model_cache=tmp_path, gpu_path=False)

    assert report.whisper_models == ("base",)
    assert not (tmp_path / "whisper" / "base").exists()


def test_inspect_cache_reports_present_entries(tmp_path: Path) -> None:
    (tmp_path / "whisper" / "small").mkdir(parents=True)
    (tmp_path / "whisper" / "base").mkdir(parents=True)

    report = inspect_cache(tmp_path)

    assert report.whisper_models == ("base", "small")


def test_gpu_path_follows_whisper_device(monkeypatch) -> None:
    monkeypatch.setattr("video_buddy.models.detect_device", lambda: "cpu")
    assert gpu_path_available() is False
    monkeypatch.setattr("video_buddy.models.detect_device", lambda: "cuda")
    assert gpu_path_available() is True
