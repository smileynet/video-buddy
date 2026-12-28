"""Batch intake orchestrator for 5+ YouTube URLs using the video-buddy CLI.

Features:
- Extracts canonical ``https://www.youtube.com/watch?v=<id>`` URLs (strips playlist params).
- Deduplicates against existing workspace intermediates and optional briefing ``items.json``.
- Optionally skips videos whose YouTube metadata reports ``Music`` category.
- Overlaps sequential GPU transcription with parallel CPU frame extraction + OCR.
- Records bot-gated or unavailable videos cleanly without bypassing access controls.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
INTERMEDIATES = ROOT / "vb-workspace" / "intermediates"
_YT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def extract_video_id(raw_url: str) -> str | None:
    """Return an 11-character YouTube video ID from a URL or bare ID."""
    text = raw_url.strip()
    if not text or text.startswith("#"):
        return None
    if _YT_ID_RE.match(text):
        return text
    parsed = urlparse(text)
    host = (parsed.hostname or "").lower()
    if host in {"youtu.be", "www.youtu.be"}:
        vid = parsed.path.lstrip("/").split("/")[0]
        return vid if _YT_ID_RE.match(vid) else None
    if "youtube.com" in host:
        qs = parse_qs(parsed.query)
        vid = (qs.get("v") or [""])[0]
        if _YT_ID_RE.match(vid):
            return vid
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) >= 2 and parts[0] in {"shorts", "live", "embed"}:
            return parts[1] if _YT_ID_RE.match(parts[1]) else None
    return None


def canonical_url(vid: str) -> str:
    return f"https://www.youtube.com/watch?v={vid}"


def run_cli(args: list[str], timeout: int) -> tuple[int, dict[str, Any] | None, str]:
    cmd = ["uv", "run", "--no-sync", "video-buddy", "--json", *args]
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return -1, None, f"timeout after {timeout}s"

    payload = None
    out = (proc.stdout or "").strip()
    if out:
        try:
            payload = json.loads(out)
        except json.JSONDecodeError:
            for line in reversed(out.splitlines()):
                line = line.strip()
                if line.startswith("{"):
                    try:
                        payload = json.loads(line)
                        break
                    except json.JSONDecodeError:
                        pass
    err = (proc.stderr or "").strip()
    if proc.returncode != 0 and not err and out:
        err = out[-500:]
    return proc.returncode, payload, err[-600:]


def probe_music_category(vid: str) -> bool:
    """Return True if yt-dlp reports Music as the primary YouTube category."""
    try:
        out = subprocess.check_output(
            [
                "uv",
                "run",
                "--no-sync",
                "yt-dlp",
                "--dump-json",
                "--no-download",
                canonical_url(vid),
            ],
            cwd=str(ROOT),
            text=True,
            encoding="utf-8",
            stderr=subprocess.DEVNULL,
            timeout=60,
        )
        data = json.loads(out)
        cats = [c.lower() for c in (data.get("categories") or [])]
        return cats == ["music"]
    except Exception:  # noqa: BLE001
        return False


def collect_ids(
    urls: list[str], urls_file: Path | None, existing_items: Path | None
) -> tuple[list[str], list[str]]:
    raw_lines = list(urls)
    if urls_file and urls_file.is_file():
        raw_lines.extend(urls_file.read_text(encoding="utf-8").splitlines())

    known_ids: set[str] = set()
    if existing_items and existing_items.is_file():
        for entry in json.loads(existing_items.read_text(encoding="utf-8")):
            if vid := entry.get("video_id"):
                known_ids.add(str(vid))

    seen: set[str] = set()
    todo: list[str] = []
    skipped_dupes: list[str] = []
    for line in raw_lines:
        vid = extract_video_id(line)
        if not vid or vid in seen:
            continue
        seen.add(vid)
        if vid in known_ids:
            skipped_dupes.append(vid)
        else:
            todo.append(vid)
    return todo, skipped_dupes


def fetch_one(vid: str) -> tuple[str, dict[str, Any]]:
    vjson = INTERMEDIATES / f"video_{vid}.json"
    if vjson.is_file():
        data = json.loads(vjson.read_text(encoding="utf-8"))
        return vid, {
            "url": canonical_url(vid),
            "fetch": "reused",
            "title": data.get("title"),
            "duration": data.get("duration"),
            "has_captions": bool(data.get("has_captions") and data.get("captions")),
        }

    t0 = time.monotonic()
    rc, payload, err = run_cli(["fetch", canonical_url(vid)], timeout=240)
    dt = round(time.monotonic() - t0, 1)
    if rc == 0 and vjson.is_file():
        data = json.loads(vjson.read_text(encoding="utf-8"))
        return vid, {
            "url": canonical_url(vid),
            "fetch": "ok",
            "fetch_sec": dt,
            "title": data.get("title"),
            "duration": data.get("duration"),
            "has_captions": bool(data.get("has_captions") and data.get("captions")),
        }
    return vid, {
        "url": canonical_url(vid),
        "fetch": "failed",
        "fetch_sec": dt,
        "fetch_error": err
        or (payload.get("error") if isinstance(payload, dict) else f"rc={rc}"),
    }


def frames_one(vid: str) -> tuple[str, dict[str, Any]]:
    fmeta = INTERMEDIATES / f"frames_{vid}" / "frames_meta.json"
    if fmeta.is_file():
        count = len(json.loads(fmeta.read_text(encoding="utf-8")).get("frames") or [])
        return vid, {"frames": "reused", "frame_count": count}
    t0 = time.monotonic()
    rc, _payload, err = run_cli(["frames", vid], timeout=900)
    dt = round(time.monotonic() - t0, 1)
    count = 0
    if fmeta.is_file():
        count = len(json.loads(fmeta.read_text(encoding="utf-8")).get("frames") or [])
    if rc == 0 and fmeta.is_file():
        return vid, {"frames": "ok", "frame_count": count, "frames_sec": dt}
    return vid, {
        "frames": "failed",
        "frame_count": count,
        "frames_sec": dt,
        "frames_error": err,
    }


def save_ledger(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("urls", nargs="*", help="YouTube URLs or 11-char video IDs.")
    parser.add_argument(
        "--urls-file", type=Path, help="Text file with one URL or ID per line."
    )
    parser.add_argument(
        "--existing-items",
        type=Path,
        default=None,
        help="Optional briefing items.json to deduplicate against.",
    )
    parser.add_argument(
        "--skip-music",
        action="store_true",
        help="Check yt-dlp categories and skip pure Music videos before fetching.",
    )
    parser.add_argument(
        "--ledger",
        type=Path,
        default=ROOT / ".scratch" / "batch_intake_ledger.json",
        help="Output JSON status ledger path.",
    )
    parser.add_argument("--fetch-workers", type=int, default=4)
    parser.add_argument("--frame-workers", type=int, default=3)
    args = parser.parse_args()

    todo, skipped_dupes = collect_ids(args.urls, args.urls_file, args.existing_items)
    ledger: dict[str, Any] = {
        "skipped_duplicates": skipped_dupes,
        "skipped_music": [],
        "videos": {},
    }

    if args.skip_music and todo:
        filtered: list[str] = []
        for vid in todo:
            if probe_music_category(vid):
                ledger["skipped_music"].append(vid)
                print(f"SKIP music: {vid}", flush=True)
            else:
                filtered.append(vid)
        todo = filtered

    print(
        f"Processing {len(todo)} video(s) ({len(skipped_dupes)} dupes skipped).",
        flush=True,
    )
    save_ledger(args.ledger, ledger)
    if not todo:
        return 0

    # Stage A: parallel fetch
    with ThreadPoolExecutor(max_workers=max(1, args.fetch_workers)) as ex:
        futs = {ex.submit(fetch_one, vid): vid for vid in todo}
        for i, fut in enumerate(as_completed(futs), 1):
            vid, info = fut.result()
            ledger["videos"][vid] = info
            print(f"[fetch {i}/{len(todo)}] {vid} {info['fetch']}", flush=True)
            save_ledger(args.ledger, ledger)

    fetched = [
        v for v in todo if ledger["videos"].get(v, {}).get("fetch") in {"ok", "reused"}
    ]
    need_tx = [
        v
        for v in fetched
        if not ledger["videos"][v].get("has_captions")
        and not (INTERMEDIATES / f"transcript_{v}.json").is_file()
    ]

    # Stage B + C overlapped: CPU frames pool runs while GPU Whisper transcribes sequentially.
    def transcribe_loop() -> dict[str, dict[str, Any]]:
        out: dict[str, dict[str, Any]] = {}
        for i, vid in enumerate(need_tx, 1):
            t0 = time.monotonic()
            rc, _p, err = run_cli(["transcribe", vid], timeout=1800)
            dt = round(time.monotonic() - t0, 1)
            ok = rc == 0 and (INTERMEDIATES / f"transcript_{vid}.json").is_file()
            out[vid] = {
                "transcribe": "ok" if ok else "failed",
                "transcribe_sec": dt,
                **({} if ok else {"transcribe_error": err}),
            }
            print(
                f"[transcribe {i}/{len(need_tx)}] {vid} {out[vid]['transcribe']} ({dt}s)",
                flush=True,
            )
        return out

    with (
        ThreadPoolExecutor(max_workers=1) as gpu_ex,
        ThreadPoolExecutor(max_workers=max(1, args.frame_workers)) as cpu_ex,
    ):
        tx_future = gpu_ex.submit(transcribe_loop)
        fr_futs = {cpu_ex.submit(frames_one, vid): vid for vid in fetched}
        for i, fut in enumerate(as_completed(fr_futs), 1):
            vid, info = fut.result()
            ledger["videos"][vid].update(info)
            print(
                f"[frames {i}/{len(fetched)}] {vid} {info['frames']} count={info.get('frame_count', 0)}",
                flush=True,
            )
            save_ledger(args.ledger, ledger)
        for vid, tinfo in tx_future.result().items():
            ledger["videos"][vid].update(tinfo)
            save_ledger(args.ledger, ledger)

    # Stage D: correlate + render draft notes
    for i, vid in enumerate(fetched, 1):
        if (INTERMEDIATES / f"note_{vid}.md").is_file():
            ledger["videos"][vid]["render"] = "reused"
            continue
        if (INTERMEDIATES / f"frames_{vid}" / "frames_meta.json").is_file():
            run_cli(["correlate", vid], timeout=180)
        rc, _p, err = run_cli(["render", vid], timeout=120)
        ok = rc == 0 and (INTERMEDIATES / f"note_{vid}.md").is_file()
        ledger["videos"][vid]["render"] = "ok" if ok else "failed"
        if not ok:
            ledger["videos"][vid]["render_error"] = err
        print(
            f"[render {i}/{len(fetched)}] {vid} {ledger['videos'][vid]['render']}",
            flush=True,
        )
        save_ledger(args.ledger, ledger)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
