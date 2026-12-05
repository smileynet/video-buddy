from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from video_buddy.cli import main
from video_buddy.transcribe import diarization
from video_buddy.transcribe.pipeline import read_transcript


TURNS = [
    {"start": 0.0, "end": 2.0, "speaker": "SPEAKER_00"},
    {"start": 2.0, "end": 5.0, "speaker": "SPEAKER_01"},
]


def test_labels_preserve_text_and_flag_mixed_segments_and_gaps():
    original = [
        {"start": 0, "duration": 1, "text": "Host"},
        {
            "start": 1,
            "duration": 4,
            "text": "Both",
            "words": [
                {"start": 1, "end": 1.5, "text": "hello"},
                {"start": 3, "end": 4, "text": "there"},
            ],
        },
        {"start": 6, "duration": 1, "text": "Unmatched"},
    ]
    before = deepcopy(original)
    result = diarization.label_transcript(original, TURNS)
    assert original == before
    assert [s["text"] for s in result["segments"]] == [s["text"] for s in original]
    assert result["segments"][0]["speaker"] == "SPEAKER_00"
    mixed = result["segments"][1]
    assert mixed["speaker"] == "SPEAKER_01"
    assert mixed["speakers"] == ["SPEAKER_01", "SPEAKER_00"]
    assert [w["speaker"] for w in mixed["words"]] == ["SPEAKER_00", "SPEAKER_01"]
    assert result["segments"][2]["speaker"] == "UNKNOWN"
    assert result["segments"][2]["speakers"] == []
    assert result["speaker_turns"] == TURNS


def test_assignment_sums_all_turns_for_each_speaker_and_preserves_v2_metadata():
    source = {
        "schema_version": "2.0",
        "metadata": {"engine": "whisperx"},
        "segments": [{"start": 0, "duration": 5, "text": "hi"}],
    }
    turns = [
        {"start": 0, "end": 1.5, "speaker": "A"},
        {"start": 1.5, "end": 3.5, "speaker": "B"},
        {"start": 3.5, "end": 5, "speaker": "A"},
    ]
    result = diarization.label_transcript(source, turns)
    assert result["segments"][0]["speaker"] == "A"
    assert result["metadata"]["engine"] == "whisperx"
    assert result["metadata"]["diarization"]["speaker_count"] == 2
    assert "diarization" not in source["metadata"]


def test_reuses_retained_video_without_downloading(tmp_path, monkeypatch):
    source = tmp_path / "video_example.json"
    source.write_text(json.dumps({"video_id": "example"}))
    video = tmp_path / "example.mp4"
    video.touch()
    detect = Mock(return_value=TURNS)
    monkeypatch.setattr(diarization, "detect_speakers", detect)
    download = Mock(side_effect=AssertionError("must reuse media"))
    monkeypatch.setattr(diarization, "download_audio", download)
    diarization.diarize_video(source, [], media_dir=tmp_path, model_cache=tmp_path)
    assert detect.call_args.args == (video,)
    download.assert_not_called()


def test_diarize_cli_reuses_existing_transcript_and_writes_v2(
    tmp_path, monkeypatch, capsys
):
    intermediates = tmp_path / "intermediates"
    intermediates.mkdir()
    path = intermediates / "transcript_example.json"
    path.write_text(json.dumps([{"start": 0, "duration": 1, "text": "Hello"}]))
    detect = Mock(return_value=TURNS)
    monkeypatch.setattr(diarization, "detect_speakers", detect)
    media = tmp_path / "video.mp4"
    media.touch()
    assert (
        main(
            [
                "--json",
                "diarize",
                "example",
                "--workspace",
                str(tmp_path),
                "--media-file",
                str(media),
                "--num-speakers",
                "2",
            ]
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out)["verb"] == "diarize"
    assert read_transcript(path)[0]["speaker"] == "SPEAKER_00"
    assert json.loads(path.read_text())["speaker_turns"] == TURNS
    assert detect.call_args.kwargs["num_speakers"] == 2


def test_diarize_cli_failure_preserves_original_transcript(
    tmp_path, monkeypatch, capsys
):
    intermediates = tmp_path / "intermediates"
    intermediates.mkdir()
    path = intermediates / "transcript_example.json"
    original = '[{"start": 0, "duration": 1, "text": "Hello"}]'
    path.write_text(original)
    monkeypatch.setattr(
        diarization, "diarize_video", Mock(side_effect=RuntimeError("no speech"))
    )
    assert main(["--json", "diarize", "example", "--workspace", str(tmp_path)]) == 1
    assert path.read_text() == original
    assert "no speech" in json.loads(capsys.readouterr().out)["error"]


def test_transcribe_can_add_diarization(tmp_path, monkeypatch):
    import video_buddy.cli as cli

    segments = [{"start": 0, "duration": 1, "text": "Hello"}]
    monkeypatch.setattr(cli, "_transcribe_path", Mock(return_value=segments))
    add_labels = Mock(
        side_effect=lambda *a, **kw: diarization.label_transcript(a[1], TURNS)
    )
    monkeypatch.setattr(diarization, "diarize_video", add_labels)
    (tmp_path / "intermediates").mkdir()
    assert (
        main(["transcribe", "example", "--workspace", str(tmp_path), "--diarize"]) == 0
    )
    path = tmp_path / "intermediates" / "transcript_example.json"
    assert read_transcript(path)[0]["speaker"] == "SPEAKER_00"


@pytest.mark.parametrize(
    "option,value",
    [
        ("--num-speakers", "0"),
        ("--speaker-threshold", "0"),
        ("--diarization-threads", "0"),
    ],
)
def test_invalid_options_fail_before_processing(tmp_path, option, value, monkeypatch):
    run = Mock(side_effect=AssertionError("must validate first"))
    monkeypatch.setattr(diarization, "diarize_video", run)
    assert (
        main(["diarize", "example", "--workspace", str(tmp_path), option, value]) == 1
    )
    run.assert_not_called()


def test_detect_speakers_decodes_audio_and_normalizes_cluster_ids(
    tmp_path, monkeypatch
):
    import sys
    import numpy as np

    media = tmp_path / "video.mp4"
    media.touch()
    monkeypatch.setattr(
        diarization, "ensure_models", lambda *a: (Path("seg.onnx"), Path("emb.onnx"))
    )
    decoder = Mock(
        return_value=SimpleNamespace(
            returncode=0, stdout=np.zeros(16000, dtype="<f4").tobytes()
        )
    )
    monkeypatch.setattr(diarization.subprocess, "run", decoder)
    engine = Mock(sample_rate=16000)
    engine.process.return_value.sort_by_start_time.return_value = [
        SimpleNamespace(start=0, end=1, speaker=7),
        SimpleNamespace(start=1, end=2, speaker=3),
        SimpleNamespace(start=2, end=3, speaker=7),
    ]
    config = Mock()
    config.validate.return_value = True
    api = Mock()
    api.OfflineSpeakerDiarizationConfig.return_value = config
    api.OfflineSpeakerDiarization.return_value = engine
    monkeypatch.setitem(sys.modules, "sherpa_onnx", api)
    result = diarization.detect_speakers(media, model_cache=tmp_path, num_speakers=2)
    assert [turn["speaker"] for turn in result] == [
        "SPEAKER_00",
        "SPEAKER_01",
        "SPEAKER_00",
    ]
    assert decoder.call_args.args[0][0] == "ffmpeg"
    api.FastClusteringConfig.assert_called_once_with(num_clusters=2, threshold=0.5)


def test_render_keeps_speaker_labels_and_mixed_warning():
    from video_buddy.render.note import _build_transcript

    transcript = diarization.label_transcript(
        [
            {"start": 0, "duration": 1, "text": "Hi"},
            {"start": 1, "duration": 4, "text": "Hello"},
        ],
        TURNS,
    )
    rendered = _build_transcript(transcript["segments"])
    assert "**SPEAKER_00:** Hi" in rendered
    assert "mixed segment: SPEAKER_01, SPEAKER_00" in rendered


def test_missing_optional_dependency_has_install_guidance(tmp_path, monkeypatch):
    import sys

    media = tmp_path / "video.mp4"
    media.touch()
    monkeypatch.setitem(sys.modules, "sherpa_onnx", None)
    with pytest.raises(RuntimeError, match="uv sync --extra diarization"):
        diarization.detect_speakers(media, model_cache=tmp_path)


def test_missing_transcript_fails_without_diarization(tmp_path, monkeypatch, capsys):
    detect = Mock(side_effect=AssertionError("must not run"))
    monkeypatch.setattr(diarization, "diarize_video", detect)
    assert main(["--json", "diarize", "example", "--workspace", str(tmp_path)]) == 1
    assert "Run transcribe first" in json.loads(capsys.readouterr().out)["error"]
    detect.assert_not_called()
