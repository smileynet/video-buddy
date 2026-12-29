from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from video_buddy import cli, models, progress
from video_buddy.transcribe.pipeline import transcribe_audio

GIB = 1024**3


def only_record(directory: Path) -> dict:
    (path,) = directory.glob("*.json")
    return json.loads(path.read_text())


def write_run(directory: Path, name: str = "1", **changes) -> None:
    record = {
        "verb": "transcribe",
        "pid": os.getpid(),
        "state": "running",
        "started_at": 1000.0,
        "heartbeat_at": 1240.0,
        "ended_at": None,
        "item": None,
        "error": None,
        "step": {
            "name": "Transcribing",
            "started_at": 1000.0,
            "progress_at": 1240.0,
            "done": 1100,
            "total": 2200,
            "unit": "seconds",
        },
    }
    record.update(changes)
    directory.mkdir(exist_ok=True)
    (directory / f"{name}.json").write_text(json.dumps(record))


@pytest.fixture
def clock(monkeypatch):
    now = SimpleNamespace(value=1240.0)
    monkeypatch.setattr(progress.time, "time", lambda: now.value)
    return now


def test_reporting_without_a_run_is_a_no_op():
    progress.step("Transcribing", unit="seconds")
    progress.advance(1, 2)
    progress.item(1, 1, "abc")


def test_transcription_reports_audio_position_but_not_words(tmp_path):
    seen = []
    model = Mock()

    def segments():
        yield SimpleNamespace(text="private words", start=0.0, end=30.0)
        seen.append(progress._active.record["step"].copy())

    model.transcribe.return_value = (segments(), SimpleNamespace(duration=60.0))
    with progress.track_run(tmp_path, "transcribe"):
        transcribe_audio(Path("audio.wav"), model)
    assert (seen[0]["done"], seen[0]["total"]) == (30.0, 60.0)
    assert only_record(tmp_path)["state"] == "done"
    assert "private" not in json.dumps(only_record(tmp_path))


@pytest.mark.parametrize(
    ("error", "state"),
    [(RuntimeError("boom"), "failed"), (KeyboardInterrupt(), "cancelled")],
)
def test_run_records_how_it_ended(tmp_path, error, state):
    with pytest.raises(type(error)):
        with progress.track_run(tmp_path, "transcribe"):
            raise error
    assert only_record(tmp_path)["state"] == state
    assert progress._active is None


def test_unwritable_status_does_not_break_the_run(tmp_path, capsys):
    blocked = tmp_path / "file"
    blocked.touch()
    with progress.track_run(blocked / "runs", "transcribe"):
        progress.step("Transcribing", unit="seconds")
        progress.advance(1, 2)
    assert capsys.readouterr().err.count("run status unavailable") == 1


def test_running_status_shows_amount_and_time_left(tmp_path, clock):
    write_run(tmp_path, item={"index": 2, "total": 3, "scope": "abc"})
    text = progress.format_status(
        progress.load_runs(tmp_path, limit=3), {"free_bytes": 17 * GIB, "low": True}
    )
    assert "transcribe · abc (2 of 3) · Transcribing" in text
    assert "18:20 of 36:40 (50%)" in text
    assert "Elapsed 4:00 · about 4:00 left in this step" in text
    assert "Disk: 17 GB free (low)" in text


def test_alive_but_stuck_is_stalled(tmp_path, clock):
    clock.value = 1400.0
    write_run(tmp_path, heartbeat_at=1399.0)
    (run,) = progress.load_runs(tmp_path, limit=3)
    assert run["health"] == "stalled"
    assert run["remaining_s"] is None
    assert "STALLED: no progress for 2:40" in progress._format_run(run)


def test_quiet_live_process_is_running_until_silent_for_half_an_hour(tmp_path, clock):
    step = {"name": "Separating speakers", "started_at": 1000.0, "done": 0}
    step |= {"progress_at": 1000.0, "total": None, "unit": "chunks"}
    write_run(tmp_path, step=step)
    clock.value = 1240.0 + 600
    assert progress.load_runs(tmp_path, limit=3)[0]["health"] == "running"
    clock.value = 1240.0 + 1801
    assert progress.load_runs(tmp_path, limit=3)[0]["health"] == "not responding"


def test_dead_process_is_reported_at_once(tmp_path, clock):
    child = subprocess.Popen([sys.executable, "-c", ""])
    child.wait()
    write_run(tmp_path, pid=child.pid)
    (run,) = progress.load_runs(tmp_path, limit=3)
    assert run["health"] == "ended unexpectedly"


@pytest.mark.parametrize("unit", [None, "chunks"])
def test_step_that_never_reported_is_not_called_stalled(tmp_path, clock, unit):
    clock.value = 9000.0
    step = {
        "name": "Transcribing on gpu",
        "started_at": 1000.0,
        "progress_at": 1000.0,
        "done": 0,
        "total": None,
        "unit": unit,
    }
    write_run(tmp_path, heartbeat_at=8999.0, step=step)
    (run,) = progress.load_runs(tmp_path, limit=3)
    assert run["health"] == "running"
    assert "no measurable progress yet" in progress._format_run(run)


def test_unfinished_runs_are_listed_beyond_the_limit(tmp_path, clock):
    write_run(tmp_path, "1")
    for name in ("2", "3"):
        write_run(tmp_path, name, state="done", ended_at=1240.0)
    states = [run["state"] for run in progress.load_runs(tmp_path, limit=1)]
    assert states == ["done", "running"]


def test_prune_keeps_live_runs(tmp_path, clock):
    write_run(tmp_path, "00")
    for number in range(1, 30):
        write_run(tmp_path, f"{number:02d}", state="done", ended_at=1240.0)
    progress._prune(tmp_path)
    names = {path.stem for path in tmp_path.glob("*.json")}
    assert "00" in names
    assert len(names) == progress._KEEP_RUNS


def test_model_download_is_measured_from_disk(tmp_path, monkeypatch):
    monkeypatch.setattr(progress, "_HEARTBEAT_S", 0.01)
    monkeypatch.setattr(progress, "_WRITE_INTERVAL_S", 0)
    seen = []

    def download(name, output_dir):
        Path(output_dir).mkdir(parents=True)
        (Path(output_dir) / "model.bin").write_bytes(b"x" * 500)
        for _ in range(200):
            if progress._active.record["step"]["done"] == 500:
                break
            progress._active._stop.wait(0.01)
        seen.append(progress._active.record["step"]["done"])

    monkeypatch.setattr("faster_whisper.utils.download_model", download)
    with progress.track_run(tmp_path / "runs", "models install"):
        models._download_whisper_model("base", tmp_path / "base")
    assert seen == [500]


def test_status_command_reports_a_failed_command(tmp_path, capsys):
    workspace = ["--workspace", str(tmp_path / "ws")]
    assert cli.main(["transcribe", "missing", *workspace]) == 1
    capsys.readouterr()
    assert cli.main(["--json", "status", *workspace]) == 0
    (run,) = json.loads(capsys.readouterr().out)["runs"]
    assert (run["verb"], run["state"]) == ("transcribe", "failed")
    assert cli.main(["status", *workspace]) == 0
    assert "transcribe · missing (1 of 1) · failed" in capsys.readouterr().out
