from __future__ import annotations

import json
import subprocess
import sys
import types
from pathlib import Path

import pytest

from video_buddy.cli import main
from video_buddy.frames.capture import (
    build_contact_sheet,
    capture_video_frames,
    extract_frames,
    format_timestamp_human,
    is_low_speech_transcript,
    parse_timestamp_ms,
    select_frames,
)
from video_buddy.frames.ocr import apply_ocr_to_metadata, run_rapidocr


def test_parse_and_format_timestamp() -> None:
    assert parse_timestamp_ms(Path("frame_00001234.jpg")) == 1234
    assert format_timestamp_human(1234) == "0:01"


def test_select_frames_returns_chronological_subset(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    frames = []
    for ts in (1000, 2000, 3000):
        path = tmp_path / f"frame_{ts:08d}.jpg"
        path.write_bytes(b"jpg")
        frames.append(path)

    scores = {
        frames[0].name: {
            "edge_density": 5.0,
            "face_area_ratio": 0.0,
            "brightness": 120.0,
            "hash": "0" * 16,
            "should_ocr": True,
            "should_include": True,
        },
        frames[1].name: {
            "edge_density": 4.0,
            "face_area_ratio": 0.0,
            "brightness": 120.0,
            "hash": "f" * 16,
            "should_ocr": True,
            "should_include": True,
        },
        frames[2].name: {
            "edge_density": 1.0,
            "face_area_ratio": 0.0,
            "brightness": 120.0,
            "hash": "a" * 16,
            "should_ocr": False,
            "should_include": False,
        },
    }

    monkeypatch.setattr(
        "video_buddy.frames.capture.score_frame", lambda path: scores[path.name]
    )
    monkeypatch.setattr(
        "video_buddy.frames.capture.hash_distance", lambda left, right: 99
    )

    selected = select_frames(frames, video_id="abc123def45", max_frames=2)

    assert [frame["timestamp_ms"] for frame in selected] == [1000, 2000]
    assert all(frame["video_id"] == "abc123def45" for frame in selected)


def test_select_frames_falls_back_to_low_detail_frames(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Soft-focus interview footage never clears the edge-density gate; it must
    # still yield frames rather than an empty selection.
    frames = []
    for ts in range(1000, 9000, 1000):
        path = tmp_path / f"frame_{ts:08d}.jpg"
        path.write_bytes(b"jpg")
        frames.append(path)
    low_detail = {
        "edge_density": 1.0,
        "face_area_ratio": 0.0,
        "brightness": 120.0,
        "hash": "0" * 16,
        "should_ocr": True,
        "should_include": False,
    }
    monkeypatch.setattr(
        "video_buddy.frames.capture.score_frame", lambda path: low_detail
    )
    monkeypatch.setattr(
        "video_buddy.frames.capture.hash_distance", lambda left, right: 99
    )

    selected = select_frames(frames, video_id="abc123def45", max_frames=8)

    assert len(selected) == 8


def test_select_frames_fills_budget_when_few_frames_pass_include_gate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Light, low-contrast slide decks mostly fail the edge-density gate; the
    # selector must still fill the budget instead of returning only the few
    # passing frames (4gMB2isuRVs: 200 candidates, 2 selected).
    frames = []
    scores = {}
    for i in range(20):
        ts = 1000 * (i + 1)
        path = tmp_path / f"frame_{ts:08d}.jpg"
        path.write_bytes(b"jpg")
        frames.append(path)
        included = ts in (5000, 15000)
        scores[path.name] = {
            "edge_density": 3.0 if included else 1.0,
            "face_area_ratio": 0.0,
            "brightness": 120.0,
            # Frames 2 and 3 repeat frame 1's slide; dedup must drop them.
            "hash": "dup" if i in (1, 2, 3) else f"h{i}",
            "should_ocr": True,
            "should_include": included,
        }
    monkeypatch.setattr(
        "video_buddy.frames.capture.score_frame", lambda path: scores[path.name]
    )
    monkeypatch.setattr(
        "video_buddy.frames.capture.hash_distance",
        lambda left, right: 0 if left == right else 99,
    )

    max_frames = 8
    selected = select_frames(frames, video_id="abc123def45", max_frames=max_frames)

    timestamps = [frame["timestamp_ms"] for frame in selected]
    assert len(selected) == max_frames
    assert {5000, 15000} <= set(timestamps)
    assert timestamps == sorted(timestamps)
    hashes = [frame["hash"] for frame in selected]
    assert len(hashes) == len(set(hashes))
    bucket_width = (20000 - 1000) // max_frames
    buckets = [(ts - 1000) // bucket_width for ts in timestamps]
    assert max(buckets.count(b) for b in set(buckets)) <= max(1, max_frames // 4)


def test_select_frames_fill_pass_skips_blank_frames(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Fade-to-white and black transition frames fail both gates; filling the
    # budget with them adds nothing readable.
    frames = []
    scores = {}
    for i in range(16):
        ts = 1000 * (i + 1)
        path = tmp_path / f"frame_{ts:08d}.jpg"
        path.write_bytes(b"jpg")
        frames.append(path)
        blank = i >= 6
        scores[path.name] = {
            "edge_density": 0.0 if blank else (3.0 if i < 2 else 1.0),
            "face_area_ratio": 0.0,
            "brightness": 252.0 if blank else 120.0,
            "hash": f"h{i}",
            "should_ocr": not blank,
            "should_include": i < 2,
        }
    monkeypatch.setattr(
        "video_buddy.frames.capture.score_frame", lambda path: scores[path.name]
    )
    monkeypatch.setattr(
        "video_buddy.frames.capture.hash_distance", lambda left, right: 99
    )

    selected = select_frames(frames, video_id="abc123def45", max_frames=8)

    assert len(selected) == 6
    assert all(frame["should_ocr"] for frame in selected)


def test_apply_ocr_to_metadata_off_leaves_frames_untouched() -> None:
    metadata = {
        "frames": [
            {"filename": "frame_00001000.jpg", "should_ocr": True},
        ]
    }

    updated = apply_ocr_to_metadata(Path("."), metadata, ocr_mode="off")

    assert updated["frames"][0] == {
        "filename": "frame_00001000.jpg",
        "should_ocr": True,
    }


def test_apply_ocr_to_metadata_auto_prefers_tesseract_when_rapidocr_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    metadata = {
        "frames": [
            {"filename": "frame_00001000.jpg", "should_ocr": True},
        ]
    }
    monkeypatch.setattr("video_buddy.frames.ocr.rapidocr_available", lambda: False)
    monkeypatch.setattr(
        "video_buddy.frames.ocr.tesseract_available",
        lambda tesseract_cmd=None: True,
    )
    monkeypatch.setattr(
        "video_buddy.frames.ocr.run_tesseract",
        lambda media_dir, frames, tesseract_cmd=None: {
            "frame_00001000.jpg": {"text": "hello", "confidence": 0.8}
        },
    )

    updated = apply_ocr_to_metadata(tmp_path, metadata, ocr_mode="auto")

    assert updated["frames"][0]["ocr_text"] == "hello"
    assert updated["frames"][0]["ocr_engine"] == "tesseract"


def test_run_rapidocr_drops_low_score_and_letterless_boxes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    class FakeOutput:
        txts = ("Grease Pencil", "nnNntnAtA", "\u53e3", "4", "W82")
        scores = (0.98, 0.53, 0.86, 1.0, 0.85)

    class FakeEngine:
        def __init__(self, params):
            self.params = params

        def __call__(self, path):
            return FakeOutput()

    fake = types.ModuleType("rapidocr")
    fake.RapidOCR = FakeEngine
    fake.EngineType = types.SimpleNamespace(ONNXRUNTIME="onnxruntime")
    fake.ModelType = types.SimpleNamespace(SMALL="small")
    fake.OCRVersion = types.SimpleNamespace(PPOCRV6="PP-OCRv6")
    monkeypatch.setitem(sys.modules, "rapidocr", fake)

    results = run_rapidocr(tmp_path, [{"filename": "frame.jpg"}])

    assert results["frame.jpg"]["text"] == "Grease Pencil 4 W82"
    assert results["frame.jpg"]["confidence"] == round((0.98 + 1.0 + 0.85) / 3, 3)


def test_run_rapidocr_reads_rendered_text(tmp_path: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    image = Image.new("RGB", (640, 160), "white")
    ImageDraw.Draw(image).text(
        (20, 50), "Set Camera", fill="black", font=ImageFont.load_default(size=48)
    )
    image.save(tmp_path / "frame.jpg")

    results = run_rapidocr(tmp_path, [{"filename": "frame.jpg"}])

    assert results["frame.jpg"]["text"].replace(" ", "") == "SetCamera"


def test_frames_command_writes_metadata(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    workspace = tmp_path / "workspace"
    intermediate = workspace / "intermediates"
    intermediate.mkdir(parents=True)
    (intermediate / "video_abc123def45.json").write_text(
        json.dumps({"video_id": "abc123def45", "cookies_from_browser": ""}),
        encoding="utf-8",
    )

    monkeypatch.setattr(
        "video_buddy.cli.capture_video_frames",
        lambda video_id, media_dir, max_frames, url=None, cookies_from_browser=None, ffmpeg_bin=None, scene_detection_max_duration_s=600, contact_sheet=False: {
            "video_id": video_id,
            "total_extracted": 2,
            "total_selected": 1,
            "frames": [
                {
                    "video_id": video_id,
                    "filename": "frame_00001000.jpg",
                    "timestamp_ms": 1000,
                    "timestamp_human": "0:01",
                    "edge_density": 1.0,
                    "face_area_ratio": 0.0,
                    "brightness": 120.0,
                    "hash": "abc",
                    "should_ocr": True,
                    "should_include": True,
                }
            ],
        },
    )
    monkeypatch.setattr(
        "video_buddy.cli.apply_ocr_to_metadata",
        lambda media_dir, metadata, ocr_mode, engine=None, model_dir=None, tesseract_cmd=None: (
            metadata
        ),
    )

    exit_code = main(
        ["frames", "abc123def45", "--workspace", str(workspace), "--ocr", "off"]
    )

    assert exit_code == 0
    assert (intermediate / "frames_abc123def45" / "frames_meta.json").is_file()


def test_extract_frames_spreads_candidates_across_many_scenes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fake_ffmpeg(args: list[str]) -> None:
        duration = float(args[args.index("-t") + 1])
        fps = float(args[args.index("-vf") + 1].removeprefix("fps="))
        pattern = args[-1]
        if int(duration * fps) == 0:
            raise subprocess.CalledProcessError(234, args)
        for i in range(int(duration * fps)):
            Path(pattern % (i + 1)).write_bytes(b"jpg")

    monkeypatch.setattr("video_buddy.frames.capture._run_ffmpeg", fake_ffmpeg)
    monkeypatch.setattr(
        "video_buddy.frames.capture._extract_single_frame",
        lambda video, ts, out, **_: (out.write_bytes(b"jpg"), out)[1],
    )
    scenes = [(i * 5.0, (i + 1) * 5.0) for i in range(100)]
    scenes.append((500.0, 500.8))

    frames = extract_frames(tmp_path / "v.mp4", scenes, tmp_path / "out")

    timestamps = [parse_timestamp_ms(frame) for frame in frames]
    assert max(timestamps) > 450_000
    assert len(frames) <= 200


def test_is_low_speech_transcript_detects_silent_and_hallucinated_clips() -> None:
    assert is_low_speech_transcript([], 90) is True
    assert (
        is_low_speech_transcript(
            [
                {"text": "¶¶"},
                {"text": "[Music]"},
                {"text": "Transcribed by ESO, translated by"},
                {"text": "I"},
            ],
            90,
        )
        is True
    )
    assert is_low_speech_transcript([{"text": "hello world"}], 5) is False
    assert (
        is_low_speech_transcript(
            [{"text": " ".join(["word"] * 40)}],
            60,
        )
        is False
    )


def test_build_contact_sheet_writes_timestamped_jpeg(tmp_path: Path) -> None:
    from PIL import Image

    frames = []
    for i in range(20):
        path = tmp_path / f"frame_{(i + 1) * 5000:08d}.jpg"
        Image.new("RGB", (320, 180), color=(i * 10, 40, 80)).save(path)
        frames.append(path)
    out = tmp_path / "contact_sheet.jpg"
    timestamps = build_contact_sheet(frames, out, cols=4, rows=4, tile_width=160)
    assert out.is_file()
    assert len(timestamps) == 16
    assert timestamps[0] == "0:05"
    assert timestamps[-1] == "1:40"
    with Image.open(out) as sheet:
        assert sheet.size == (640, 360)


def test_capture_video_frames_writes_contact_sheet_when_enabled(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from PIL import Image

    media_dir = tmp_path / "media"
    dummy_video = tmp_path / "clip.mp4"
    dummy_video.write_bytes(b"mp4")

    def fake_extract(video_path, scenes, output_dir, **kwargs):
        output_dir.mkdir(parents=True, exist_ok=True)
        paths = []
        for ts in (1000, 30000, 60000):
            p = output_dir / f"frame_{ts:08d}.jpg"
            Image.new("RGB", (160, 90), color=(20, 50, 90)).save(p)
            paths.append(p)
        return paths

    monkeypatch.setattr(
        "video_buddy.frames.capture.download_video", lambda *a, **kw: dummy_video
    )
    monkeypatch.setattr(
        "video_buddy.frames.capture.detect_scenes", lambda *a, **kw: [(0.0, 60.0)]
    )
    monkeypatch.setattr("video_buddy.frames.capture.extract_frames", fake_extract)
    meta = capture_video_frames(
        "abc123def45",
        media_dir=media_dir,
        max_frames=2,
        contact_sheet=True,
    )
    assert meta["contact_sheet"] == "contact_sheet.jpg"
    assert meta["contact_sheet_timestamps"] == ["0:01", "0:30", "1:00"]
    assert (media_dir / "contact_sheet.jpg").is_file()


def test_capture_video_frames_forwards_explicit_url(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    media_dir = tmp_path / "media"
    dummy_video = tmp_path / "clip.mp4"
    dummy_video.write_bytes(b"mp4")
    captured_urls: list[str] = []

    def fake_download(url, output_dir, **kwargs):
        captured_urls.append(url)
        return dummy_video

    monkeypatch.setattr("video_buddy.frames.capture.download_video", fake_download)
    monkeypatch.setattr(
        "video_buddy.frames.capture.detect_scenes", lambda *a, **kw: [(0.0, 10.0)]
    )
    monkeypatch.setattr(
        "video_buddy.frames.capture.extract_frames", lambda *a, **kw: []
    )
    reel_url = "https://www.instagram.com/reels/DhjJsqVzuMD/"
    capture_video_frames("DhjJsqVzuMD", media_dir=media_dir, url=reel_url)
    assert captured_urls == [reel_url]
