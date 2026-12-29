"""Live status for long runs: one small JSON file per run, read by `status`.

Pipeline code reports to the ambient run, so signatures stay free of progress
plumbing and library callers without a run pay nothing. Records hold steps,
counts and times only, never titles or transcript text.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import sys
import threading
import time
from typing import Any
import uuid

_HEARTBEAT_S = 5
_WRITE_INTERVAL_S = 1
_SILENT_AFTER_S = 1800
_STALLED_AFTER_S = 120
_KEEP_RUNS = 20
_LOW_DISK_BYTES = 20 * 1024**3

_active: _Run | None = None


class _Run:
    def __init__(self, directory: Path, verb: str) -> None:
        now = time.time()
        self.path = directory / f"{int(now * 1000)}-{uuid.uuid4().hex[:6]}.json"
        self.record: dict[str, Any] = {
            "schema_version": "1.0",
            "verb": verb,
            "pid": os.getpid(),
            "state": "running",
            "started_at": now,
            "heartbeat_at": now,
            "ended_at": None,
            "item": None,
            "step": None,
            "error": None,
        }
        self.measure: Callable[[], float] | None = None
        self._lock = threading.Lock()
        self._written = 0.0
        self._warned = False
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._beat, daemon=True)

    def start(self) -> None:
        self.write()
        self._thread.start()

    def finish(self, state: str, error: str | None) -> None:
        self._stop.set()
        self._thread.join()
        self.record.update(state=state, error=error, ended_at=time.time())
        self.write()

    def set_step(
        self,
        name: str,
        total: float | None,
        unit: str | None,
        measure: Callable[[], float] | None,
    ) -> None:
        now = time.time()
        with self._lock:
            self.measure = measure
            self.record["step"] = {
                "name": name,
                "started_at": now,
                "progress_at": now,
                "done": 0,
                "total": total,
                "unit": unit,
            }
        self.write()

    def advance(self, done: float, total: float | None) -> None:
        with self._lock:
            step = self.record["step"]
            if done != step["done"]:
                step.update(done=done, progress_at=time.time())
            if total:
                step["total"] = total
        if time.time() - self._written >= _WRITE_INTERVAL_S:
            self.write()

    def write(self) -> None:
        with self._lock:
            self._written = self.record["heartbeat_at"] = time.time()
            temporary = self.path.with_suffix(".tmp")
            try:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                temporary.write_text(json.dumps(self.record), encoding="utf-8")
                temporary.replace(self.path)
            except OSError as error:
                # Losing the status display must not lose the transcription.
                if not self._warned:
                    print(f"Warning: run status unavailable: {error}", file=sys.stderr)
                    self._warned = True

    def _beat(self) -> None:
        while not self._stop.wait(_HEARTBEAT_S):
            measure = self.measure
            if measure is not None:
                self.advance(measure(), None)
            self.write()


@contextmanager
def track_run(directory: Path, verb: str) -> Iterator[None]:
    global _active
    _prune(directory)
    current = _active = _Run(directory, verb)
    current.start()
    try:
        yield
    except KeyboardInterrupt:
        current.finish("cancelled", None)
        raise
    except BaseException as error:
        current.finish("failed", str(error))
        raise
    else:
        current.finish("done", None)
    finally:
        _active = None


def step(
    name: str,
    *,
    total: float | None = None,
    unit: str | None = None,
    measure: Callable[[], float] | None = None,
) -> None:
    """Begin a step. `measure` is polled when the work itself has no callback."""
    if _active is not None:
        _active.set_step(name, total, unit, measure)


def advance(done: float, total: float | None = None) -> None:
    if _active is not None:
        _active.advance(done, total)


def item(index: int, total: int, scope: str) -> None:
    if _active is not None:
        _active.record["item"] = {"index": index, "total": total, "scope": scope}


def directory_bytes(path: Path) -> int:
    total = 0
    for root, _, names in os.walk(path):
        for name in names:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except FileNotFoundError:
                continue  # Downloads rename partial files while we look.
    return total


def _prune(directory: Path) -> None:
    for old in sorted(directory.glob("*.json"), reverse=True)[_KEEP_RUNS - 1 :]:
        record = _read(old)
        if record is None or _health(record, time.time()) != "running":
            old.unlink(missing_ok=True)


def _read(path: Path) -> dict[str, Any] | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _process_alive(pid: int) -> bool:
    if sys.platform == "win32":
        # os.kill(pid, 0) would terminate the process on Windows.
        import ctypes

        kernel32 = ctypes.windll.kernel32
        kernel32.OpenProcess.restype = ctypes.c_void_p
        synchronize, wait_timeout = 0x00100000, 0x102
        handle = ctypes.c_void_p(kernel32.OpenProcess(synchronize, False, pid))
        if not handle:
            return False
        try:
            return kernel32.WaitForSingleObject(handle, 0) == wait_timeout
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _health(record: dict[str, Any], now: float) -> str:
    if record["state"] != "running":
        return record["state"]
    if not _process_alive(record["pid"]):
        return "ended unexpectedly"
    # Native speaker separation holds the GIL, freezing the heartbeat for minutes
    # in a healthy run. A long silence still catches hangs and reused pids.
    if now - record["heartbeat_at"] > _SILENT_AFTER_S:
        return "not responding"
    current = record["step"]
    # Some steps are quiet for minutes before their first report, so only a step
    # that has reported something can be judged stalled.
    if current and current["done"] and now - current["progress_at"] > _STALLED_AFTER_S:
        return "stalled"
    return "running"


def load_runs(directory: Path, *, limit: int) -> list[dict[str, Any]]:
    """Newest first: every unfinished run, plus finished ones up to `limit`."""
    now = time.time()
    runs = []
    for path in sorted(directory.glob("*.json"), reverse=True):
        record = _read(path)
        if record is None:
            continue
        if record["state"] != "running" and len(runs) >= limit:
            continue
        record["health"] = _health(record, now)
        record["elapsed_s"] = round((record["ended_at"] or now) - record["started_at"])
        record["remaining_s"] = _remaining(record, now)
        runs.append(record)
    return runs


def _remaining(record: dict[str, Any], now: float) -> int | None:
    current = record["step"]
    if record["health"] != "running" or not current:
        return None
    done, total = current["done"], current["total"]
    if not done or not total:
        return None
    return round((now - current["started_at"]) * max(total - done, 0) / done)


def disk_report(path: Path) -> dict[str, Any]:
    existing = next(p for p in (path, *path.parents) if p.exists())
    free = shutil.disk_usage(existing).free
    return {"free_bytes": free, "low": free < _LOW_DISK_BYTES}


def format_status(runs: list[dict[str, Any]], disk: dict[str, Any]) -> str:
    blocks = [_format_run(run) for run in runs] or ["No runs recorded yet."]
    low = " (low)" if disk["low"] else ""
    blocks.append(f"Disk: {disk['free_bytes'] / 1024**3:.0f} GB free{low}")
    return "\n\n".join(blocks)


def _format_run(run: dict[str, Any]) -> str:
    title = [run["verb"]]
    if run["item"]:
        entry = run["item"]
        title.append(f"{entry['scope']} ({entry['index']} of {entry['total']})")
    current = run["step"]
    if run["state"] != "running":
        title.append(f"{run['health']} in {_clock(run['elapsed_s'])}")
        if run["state"] != "done" and current:
            title.append(f"during: {current['name']}")
        lines = [" · ".join(title)]
        if run["error"]:
            lines.append(f"Error: {run['error']}")
        return "\n".join(lines)
    title.append(current["name"] if current else "Starting")
    lines = [" · ".join(title)]
    if current:
        lines.append(_format_amount(current))
    timing = [f"Elapsed {_clock(run['elapsed_s'])}"]
    if run["remaining_s"] is not None:
        timing.append(f"about {_clock(run['remaining_s'])} left in this step")
    lines.append(" · ".join(timing))
    now = time.time()
    if run["health"] == "stalled":
        quiet = _clock(now - current["progress_at"])
        lines.append(f"STALLED: no progress for {quiet}")
    elif run["health"] == "not responding":
        quiet = _clock(now - run["heartbeat_at"])
        lines.append(f"NOT RESPONDING: last heard from {quiet} ago")
    elif run["health"] == "ended unexpectedly":
        lines.append("ENDED UNEXPECTEDLY: the process is gone and left no result")
    return "\n".join(lines)


def _format_amount(current: dict[str, Any]) -> str:
    done, total, unit = current["done"], current["total"], current["unit"]
    if not unit or not (done or total):
        return "Working (no measurable progress yet)"
    show = {
        "seconds": _clock,
        "bytes": lambda value: f"{value / 1e6:.0f} MB",
        "chunks": lambda value: f"{value:.0f}",
    }[unit]
    if not total:
        return f"{show(done)} so far"
    fraction = min(done / total, 1)
    filled = int(fraction * 20)
    bar = "█" * filled + "░" * (20 - filled)
    return f"{bar}  {show(done)} of {show(total)} ({fraction:.0%})"


def _clock(seconds: float) -> str:
    minutes, rest = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{rest:02d}" if hours else f"{minutes}:{rest:02d}"
