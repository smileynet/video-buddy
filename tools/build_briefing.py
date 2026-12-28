"""Build a dark-mode neon HTML video briefing from a durable items JSON store.

Supports incremental additions by passing ``--merge`` JSON files to fold into
``--items`` before optimizing key-moment images and regenerating HTML,
``provenance.json``, and ``README.md``.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ITEMS = ROOT / "vb-workspace" / "briefings" / "2026-12-28" / "items.json"
DEFAULT_OUT_DIR = ROOT / "docs" / "guides" / "video-briefing-2026-12-28"

THEMES: list[dict[str, str]] = [
    {
        "key": "ai-coding",
        "short": "AI & Coding",
        "title": "AI models, coding, and tooling",
        "desc": (
            "Practical benchmarks, coding habits, memory ideas, and the bigger shift "
            "in how AI systems are built and used."
        ),
    },
    {
        "key": "3d-games",
        "short": "3D & Games",
        "title": "3D worlds, games, and animation",
        "desc": (
            "Game engines, self-building worlds, motion repos, and what modern AI can "
            "actually build in three dimensions."
        ),
    },
    {
        "key": "security",
        "short": "Security",
        "title": "Security and hardware hacking",
        "desc": (
            "Inside real-world hacking tradeoffs, hardware tinkering, and how "
            "autonomous security tools stack up."
        ),
    },
    {
        "key": "craft-cinema",
        "short": "Craft & Cinema",
        "title": "Visual craft, design, and cinema",
        "desc": (
            "Animation illusion, product artistry, lighting intuition, and how great "
            "filmmakers build meaning visually."
        ),
    },
    {
        "key": "work-writing",
        "short": "Work & Writing",
        "title": "Work habits and writing voice",
        "desc": (
            "Spotting counterproductive AI habits, building durable consistency, and "
            "protecting your own voice on the page."
        ),
    },
    {
        "key": "big-picture",
        "short": "Big Picture",
        "title": "Health, society, and the economy",
        "desc": (
            "Rethinking attention and daily fitness alongside shifts in generations, "
            "markets, and the years ahead."
        ),
    },
]

THEME_KEYS = {t["key"] for t in THEMES}
VERDICT_META = {
    "watch": ("Watch full", "bf-badge-watch"),
    "skim": ("Core ideas here", "bf-badge-skim"),
    "reference": ("Follow-along", "bf-badge-reference"),
}

DEFAULT_SKIPPED_NOTE = (
    "Skipped links (5): Music for Focus & Flow, Tom Cardy (Spotify), "
    "California — Jesse Welles, DJ Shadow & BBC Symphony — Organ Donor "
    "(music links). Plus 10-Minute Full-Body Home Workout (Allblanc TV), "
    "which was blocked by a YouTube bot-verification check."
)


def esc(text: str | None) -> str:
    return html.escape(str(text or ""), quote=True)


def fmt_runtime(total_sec: int) -> str:
    mins = round(total_sec / 60)
    if mins < 60:
        return f"{mins}m"
    hrs = mins // 60
    rem = mins % 60
    return f"{hrs}h {rem}m" if rem else f"{hrs}h"


def yt_timestamp_url(url: str, sec: int) -> str:
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}t={max(0, int(sec))}s"


def optimize_frame(src_rel: str, dest_dir: Path, dest_name: str, quality: int) -> str:
    src = Path(src_rel)
    if not src.is_absolute():
        src = (ROOT / src_rel).resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Missing curated frame: {src}")
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / dest_name
    with Image.open(src) as im:
        rgb = im.convert("RGB")
        if rgb.width > 800:
            new_h = round(rgb.height * (800 / rgb.width))
            rgb = rgb.resize((800, new_h), Image.Resampling.LANCZOS)
        rgb.save(dest, format="JPEG", quality=quality, optimize=True)
    return f"media/{dest_name}"


def load_and_merge_items(
    items_path: Path, merge_paths: list[Path]
) -> list[dict[str, Any]]:
    by_id: dict[str, dict[str, Any]] = {}
    if items_path.is_file():
        existing = json.loads(items_path.read_text(encoding="utf-8"))
        for entry in existing:
            by_id[entry["video_id"]] = entry

    merged_any = False
    for mpath in merge_paths:
        batch = json.loads(mpath.read_text(encoding="utf-8"))
        for entry in batch:
            vid = entry["video_id"]
            if entry.get("theme") not in THEME_KEYS:
                entry["theme"] = "big-picture"
            if entry.get("watch_verdict") not in VERDICT_META:
                entry["watch_verdict"] = "skim"
            by_id[vid] = entry
            merged_any = True

    items = list(by_id.values())
    if merged_any:
        items_path.parent.mkdir(parents=True, exist_ok=True)
        items_path.write_text(
            json.dumps(items, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    return items


def build_card(
    item: dict[str, Any], theme: dict[str, str], rel_frames: list[dict[str, Any]]
) -> str:
    vid = item["video_id"]
    verdict = item["watch_verdict"]
    vlabel, vclass = VERDICT_META[verdict]
    url = item["url"]

    ideas = item.get("key_ideas") or []
    ideas_text = " ".join(
        f"{ki.get('heading', '')} {ki.get('paragraph', '')} "
        + " ".join(
            f"{b.get('lead', '')} {b.get('text', '')}"
            for b in (ki.get("bullets") or [])
        )
        for ki in ideas
    )
    search_blob = f"{item['clean_title']} {item['channel']} {item['high_level_summary']} {ideas_text}"

    fcount_cls = (
        f"frames-{min(3, max(1, len(rel_frames)))}" if rel_frames else "frames-1"
    )
    frames_html = []
    for fr in rel_frames:
        ts_sec = int(fr.get("timestamp_sec") or 0)
        ts_lbl = fr.get("timestamp_label") or "0:00"
        jurl = yt_timestamp_url(url, ts_sec)
        alt_text = fr.get("alt") or fr.get("caption")
        frames_html.append(
            '<figure class="frame-card">'
            '<button type="button" class="frame-thumb" '
            f'data-lightbox-src="{esc(fr["rel_src"])}" '
            f'data-lightbox-alt="{esc(alt_text)}" '
            f'data-lightbox-title="{esc(item["clean_title"])}" '
            f'data-lightbox-cap="{esc(fr.get("caption"))}" '
            f'data-lightbox-url="{esc(jurl)}" '
            f'data-lightbox-ts="{esc(ts_lbl)}" '
            f'aria-label="Open moment at {esc(ts_lbl)} from {esc(item["clean_title"])}">'
            f'<img src="{esc(fr["rel_src"])}" alt="{esc(alt_text)}" loading="lazy">'
            f'<span class="frame-ts">{esc(ts_lbl)}</span>'
            "</button>"
            f'<figcaption class="frame-cap">{esc(fr.get("caption"))}</figcaption>'
            "</figure>"
        )
    strip_html = (
        f'<div class="frame-strip {fcount_cls}">{"".join(frames_html)}</div>'
        if frames_html
        else ""
    )

    ideas_cls = "bf-ideas ideas-1" if len(ideas) == 1 else "bf-ideas"
    ideas_html = []
    for ki in ideas:
        callout_html = ""
        co = ki.get("callout")
        if co and co.get("value"):
            callout_html = (
                '<div class="idea-callout">'
                f'<span class="idea-callout-val">{esc(co["value"])}</span>'
                f'<span class="idea-callout-lbl">{esc(co.get("label") or "")}</span>'
                "</div>"
            )
        bullets = ki.get("bullets") or []
        bullets_html = ""
        if bullets:
            bli = [
                f"<li><strong>{esc(b.get('lead'))}:</strong> {esc(b.get('text'))}</li>"
                if b.get("lead")
                else f"<li>{esc(b.get('text'))}</li>"
                for b in bullets
            ]
            bullets_html = f'<ul class="idea-bullets">{"".join(bli)}</ul>'
        ideas_html.append(
            '<div class="idea-panel">'
            f'<div class="idea-head"><h4>{esc(ki.get("heading"))}</h4>{callout_html}</div>'
            f"<p>{esc(ki.get('paragraph'))}</p>"
            f"{bullets_html}"
            "</div>"
        )

    caveat_html = (
        f'<p class="bf-caveat"><strong>Good to know:</strong> {esc(item["caveat"])}</p>'
        if item.get("caveat")
        else ""
    )

    return (
        f'<article class="bf-card theme-{theme["key"]}" id="vid-{esc(vid)}" '
        f'data-group="{theme["key"]}" data-verdict="{verdict}" data-video-id="{esc(vid)}" '
        f'data-title="{esc(item["clean_title"])}" data-url="{esc(url)}" '
        f'data-duration-sec="{int(item.get("duration_sec") or 0)}" '
        f'data-search="{esc(search_blob)}">'
        '<div class="bf-card-top">'
        '<div class="bf-badges">'
        f'<span class="bf-badge bf-badge-theme">{esc(theme["short"])}</span>'
        f'<span class="bf-badge {vclass}">{esc(vlabel)}</span>'
        f'<span class="bf-dur">{esc(item["duration_label"])}</span>'
        "</div>"
        '<div class="bf-card-actions">'
        f'<button type="button" class="bf-rtoggle" data-read-id="{esc(vid)}" aria-pressed="false">Mark read</button>'
        f'<button type="button" class="bf-qtoggle" data-queue-id="{esc(vid)}" aria-pressed="false">+ Watch later</button>'
        "</div>"
        "</div>"
        f'<h3 class="bf-title">{esc(item["clean_title"])}</h3>'
        f'<div class="bf-byline"><span>{esc(item["channel"])}</span>'
        f'<a class="bf-yt-link" href="{esc(url)}" target="_blank" rel="noopener noreferrer">Watch on YouTube &#8599;</a></div>'
        f"{strip_html}"
        '<div class="bf-summary-box">'
        '<p class="bf-summary-kicker">At a glance</p>'
        f'<p class="bf-summary-text">{esc(item["high_level_summary"])}</p>'
        f'<p class="bf-watch-reason"><strong>Should you watch?</strong> {esc(item["watch_reason"])}</p>'
        "</div>"
        f'<div class="{ideas_cls}">{"".join(ideas_html)}</div>'
        f"{caveat_html}"
        "</article>"
    )


def build_briefing(
    items_path: Path,
    merge_paths: list[Path],
    out_dir: Path,
    date_label: str,
    skipped_note: str,
    quality: int,
) -> Path:
    items = load_and_merge_items(items_path, merge_paths)
    if not items:
        raise RuntimeError(f"No briefing items found in {items_path}")

    media_dir = out_dir / "media"
    optimized_frames: dict[str, list[dict[str, Any]]] = {}
    for item in items:
        vid = item["video_id"]
        rel_list = []
        for idx, fr in enumerate(item.get("frames") or [], 1):
            rel_src = optimize_frame(
                fr["source_path"], media_dir, f"{vid}_{idx}.jpg", quality
            )
            rel_list.append({**fr, "rel_src": rel_src})
        optimized_frames[vid] = rel_list

    grouped: dict[str, list[dict[str, Any]]] = {}
    order = {"watch": 0, "reference": 1, "skim": 2}
    for theme in THEMES:
        members = [it for it in items if it.get("theme") == theme["key"]]
        members.sort(
            key=lambda x: (order.get(x["watch_verdict"], 3), int(x["duration_sec"]))
        )
        if members:
            grouped[theme["key"]] = members

    active_themes = [t for t in THEMES if t["key"] in grouped]
    total_videos = len(items)
    watch_count = sum(1 for it in items if it["watch_verdict"] == "watch")
    skim_count = sum(1 for it in items if it["watch_verdict"] == "skim")
    ref_count = sum(1 for it in items if it["watch_verdict"] == "reference")
    total_sec = sum(int(it.get("duration_sec") or 0) for it in items)
    watch_sec = sum(
        int(it.get("duration_sec") or 0)
        for it in items
        if it["watch_verdict"] == "watch"
    )
    saved_sec = max(0, total_sec - watch_sec)

    theme_pills_html = [
        '<button type="button" class="bf-pill active" data-hub-filter="all" aria-pressed="true">All</button>'
    ]
    for t in active_themes:
        theme_pills_html.append(
            f'<button type="button" class="bf-pill theme-{t["key"]}" data-hub-filter="{t["key"]}" aria-pressed="false">'
            f'<span class="bf-dot" aria-hidden="true"></span>{esc(t["short"])}</button>'
        )

    wl_rail_html = (
        '<div class="bf-rail-group bf-rail-wl" id="rail-watch-later" hidden>'
        '<a class="bf-rail-theme" href="#watch-later-section">'
        '<span class="bf-dot" aria-hidden="true"></span><span>Watch later (<span class="bf-rail-wl-count">0</span>)</span></a>'
        '<ul class="bf-rail-list" id="rail-watch-later-list"></ul>'
        "</div>"
    )

    rail_groups_html = [wl_rail_html]
    for t in active_themes:
        members = grouped[t["key"]]
        links_html = [
            f'<li class="bf-rail-item" data-rail-id="{esc(it["video_id"])}">'
            f'<a class="bf-rail-link" href="#vid-{esc(it["video_id"])}">'
            f'<span class="bf-vdot v-{it["watch_verdict"]}" aria-hidden="true"></span>'
            f"<span>{esc(it['clean_title'])}</span></a></li>"
            for it in members
        ]
        rail_groups_html.append(
            f'<div class="bf-rail-group theme-{t["key"]}" data-rail-theme="{t["key"]}">'
            f'<a class="bf-rail-theme" href="#theme-{t["key"]}">'
            f'<span class="bf-dot" aria-hidden="true"></span>{esc(t["short"])} ({len(members)})</a>'
            f'<ul class="bf-rail-list">{"".join(links_html)}</ul></div>'
        )

    sections_html = []
    for t in active_themes:
        members = grouped[t["key"]]
        sec_watch = sum(1 for m in members if m["watch_verdict"] == "watch")
        cards_html = [
            build_card(it, t, optimized_frames[it["video_id"]]) for it in members
        ]
        sec_meta = (
            f"{len(members)} videos · {sec_watch} worth watching full"
            if sec_watch
            else f"{len(members)} videos"
        )
        sections_html.append(
            f'<section class="bf-section theme-{t["key"]}" id="theme-{t["key"]}" data-section-theme="{t["key"]}">'
            '<div class="bf-sec-head">'
            f'<div class="bf-sec-title"><span class="bf-sec-bar" aria-hidden="true"></span><h2>{esc(t["title"])}</h2></div>'
            f'<span class="bf-sec-meta">{esc(sec_meta)}</span>'
            "</div>"
            f'<p class="bf-sec-desc">{esc(t["desc"])}</p>'
            f'<div class="bf-card-list">{"".join(cards_html)}</div>'
            "</section>"
        )

    watch_later_section = (
        '<section class="bf-section bf-watch-later" id="watch-later-section" hidden>'
        '<div class="bf-sec-head">'
        '<div class="bf-sec-title"><span class="bf-sec-bar" aria-hidden="true"></span><h2>Watch later</h2></div>'
        '<span class="bf-sec-meta" id="wl-meta">0 videos</span>'
        "</div>"
        '<p class="bf-sec-desc">Videos saved from your unreviewed list so they stay easy to find. '
        "Mark a video read when finished to clear it out.</p>"
        '<div class="bf-card-list" id="watch-later-list"></div>'
        "</section>"
    )

    page_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Video briefing and watch guide · Video Buddy</title>
<link rel="icon" href="../assets/vb-mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="../assets/theme.css">
<link rel="stylesheet" href="../assets/vb-bar.css">
<link rel="stylesheet" href="../assets/guide-visual.css">
<link rel="stylesheet" href="browse.css">
<script defer src="browse.js"></script>
</head>
<body class="gd-page bf-page" data-density="read">
<div class="vb-bar"><a href="../index.html" aria-label="Video Buddy guides home"><span>Video <b>Buddy</b></span></a></div>

<div class="gd-subbar">
  <div class="bf-subbar-inner">
    <nav class="bf-theme-nav" aria-label="Filter by theme">
      {"".join(theme_pills_html)}
    </nav>
    <div class="bf-bar-tools">
      <input type="search" id="briefing-search" class="bf-search" placeholder="Search titles or ideas..." aria-label="Search briefing videos">
      <div class="bf-seg" role="group" aria-label="Reading density">
        <button type="button" class="bf-seg-btn active" data-density-btn="read" aria-pressed="true">Read</button>
        <button type="button" class="bf-seg-btn" data-density-btn="scan" aria-pressed="false">Scan</button>
      </div>
      <button type="button" class="bf-queue-btn" id="queue-open-btn" aria-label="Open saved Watch later queue">
        Queue <span class="bf-queue-count" id="queue-count">0</span>
      </button>
    </div>
  </div>
</div>

<main class="bf-main" id="top">
  <section class="gd-hero" aria-labelledby="hero-title">
    <div class="eyebrow-pill">VIDEO BRIEFING · {esc(date_label.upper())}</div>
    <h1 id="hero-title">Your watch list, distilled</h1>
    <p class="hero-lead">Key visual moments, plain-English takeaways, and honest watch-or-skip guidance across {total_videos} videos so you can grasp the big ideas fast and save your time for the ones worth watching in full.</p>

    <div class="bf-stats">
      <div class="bf-stat stat-cyan">
        <span class="bf-stat-val">{total_videos}</span>
        <span class="bf-stat-label">Videos briefed</span>
        <span class="bf-stat-sub">{fmt_runtime(total_sec)} total runtime</span>
      </div>
      <div class="bf-stat stat-mint">
        <span class="bf-stat-val">{watch_count}</span>
        <span class="bf-stat-label">Watch full picks</span>
        <span class="bf-stat-sub">{fmt_runtime(watch_sec)} of highlights</span>
      </div>
      <div class="bf-stat stat-violet">
        <span class="bf-stat-val">{fmt_runtime(saved_sec)}</span>
        <span class="bf-stat-label">Time saved</span>
        <span class="bf-stat-sub">If you skip straight to highlights</span>
      </div>
      <div class="bf-stat stat-amber">
        <span class="bf-stat-val">{ref_count}</span>
        <span class="bf-stat-label">Follow-along picks</span>
        <span class="bf-stat-sub">{skim_count} core-idea summaries</span>
      </div>
    </div>

    <div class="bf-verdict-row">
      <div class="bf-verdict-pills" role="group" aria-label="Filter by recommendation">
        <button type="button" class="bf-vbtn active" data-verdict-filter="all" aria-pressed="true">All verdicts ({total_videos})</button>
        <button type="button" class="bf-vbtn" data-verdict-filter="watch" aria-pressed="false">Watch full ({watch_count})</button>
        <button type="button" class="bf-vbtn" data-verdict-filter="skim" aria-pressed="false">Core ideas here ({skim_count})</button>
        <button type="button" class="bf-vbtn" data-verdict-filter="reference" aria-pressed="false">Follow-along ({ref_count})</button>
        <button type="button" class="bf-vbtn" data-verdict-filter="queued" aria-pressed="false"><span>Watch later (<span id="wl-pill-count">0</span>)</span></button>
        <button type="button" class="bf-vbtn" data-verdict-filter="read" aria-pressed="false"><span>Reviewed (<span id="reviewed-count">0</span>)</span></button>
      </div>
      <div class="bf-verdict-right">
        <button type="button" class="bf-vbtn bf-hide-read active" id="hide-read-toggle" aria-pressed="true">Hide read (0)</button>
        <button type="button" class="bf-vbtn bf-sync-btn" id="sync-open-btn">Sync</button>
        <button type="button" class="bf-reset-read" id="reset-read-btn" hidden>Reset read</button>
        <p class="bf-status" id="filter-status" role="status">Showing {total_videos} unreviewed</p>
      </div>
    </div>
  </section>

  <div class="bf-shell">
    <aside class="bf-rail" aria-label="Quick jump navigation">
      <div class="bf-rail-head">Jump to video</div>
      <nav aria-label="Videos by theme">
        {"".join(rail_groups_html)}
      </nav>
    </aside>

    <div class="bf-feed">
      {"".join(sections_html)}
      {watch_later_section}
      <div class="bf-empty" id="bf-empty" hidden>
        <p id="bf-empty-msg">No videos match your current filters.</p>
        <div class="bf-empty-actions">
          <button type="button" class="bf-btn-primary" id="bf-reset-filters">Reset filters</button>
          <button type="button" class="bf-btn-ghost" id="bf-show-reviewed" hidden>Show reviewed</button>
        </div>
      </div>
    </div>
  </div>

  <p class="bf-skipped-note"><strong>Note:</strong> {esc(skipped_note)}</p>

  <footer class="bf-footer">
    <a href="../index.html">&#8592; All Video Buddy guides</a>
    <a href="#top">Back to top &#8593;</a>
  </footer>
</main>

<dialog class="bf-dialog" id="frame-lightbox" aria-labelledby="lb-title">
  <div class="bf-dlg-head">
    <h3 id="lb-title">Key moment</h3>
    <button type="button" class="bf-dlg-close" data-dialog-close>Close</button>
  </div>
  <div class="bf-dlg-body">
    <img class="bf-lightbox-img" id="lb-img" alt="" hidden>
    <div class="bf-lightbox-meta">
      <p class="bf-lightbox-cap" id="lb-cap"></p>
      <a class="bf-btn-primary" id="lb-jump" href="#top" target="_blank" rel="noopener noreferrer">Jump on YouTube &#8599;</a>
    </div>
  </div>
</dialog>

<dialog class="bf-dialog" id="queue-dialog" aria-labelledby="q-title">
  <div class="bf-dlg-head">
    <h3 id="q-title">Watch later</h3>
    <button type="button" class="bf-dlg-close" data-dialog-close>Close</button>
  </div>
  <div class="bf-dlg-body">
    <p class="bf-queue-summary" id="queue-summary">No videos in Watch later yet.</p>
    <ul class="bf-queue-list" id="queue-list"></ul>
    <div class="bf-queue-jump">
      <button type="button" class="bf-btn-primary" id="queue-jump-btn" hidden>Open Watch later section</button>
    </div>
  </div>
</dialog>

<dialog class="bf-dialog" id="sync-dialog" aria-labelledby="sync-title">
  <div class="bf-dlg-head">
    <h3 id="sync-title">Sync picks across devices</h3>
    <button type="button" class="bf-dlg-close" data-dialog-close>Close</button>
  </div>
  <div class="bf-dlg-body">
    <div class="bf-sync-badge" id="sync-mode-label">Saved in this browser</div>
    <div class="bf-sync-block">
      <h4>One-click sync link</h4>
      <p>Copy this link and open it on another machine or phone to load your current Mark read and Watch later picks there.</p>
      <div class="bf-sync-row">
        <input type="text" id="sync-link-input" class="bf-sync-input" readonly aria-label="Sync link URL">
        <button type="button" class="bf-btn-primary" id="sync-copy-btn">Copy link</button>
      </div>
    </div>
    <div class="bf-sync-block">
      <h4>Backup or restore JSON</h4>
      <p>Download your picks as a tiny JSON file, or paste a saved backup below to restore them.</p>
      <textarea id="sync-json-box" class="bf-sync-textarea" aria-label="Backup JSON for read and Watch later picks"></textarea>
      <div class="bf-sync-row">
        <button type="button" class="bf-btn-ghost" id="sync-export-btn">Export JSON</button>
        <button type="button" class="bf-btn-primary" id="sync-import-btn">Import JSON</button>
      </div>
      <p class="bf-sync-feedback" id="sync-feedback" role="status"></p>
    </div>
  </div>
</dialog>
</body>
</html>
"""

    out_dir.mkdir(parents=True, exist_ok=True)
    guide_path = out_dir / "guide.html"
    guide_path.write_text(page_html, encoding="utf-8")

    files_meta = []
    for rel in ["guide.html", "browse.css", "browse.js"]:
        fpath = out_dir / rel
        if fpath.is_file():
            raw = fpath.read_bytes()
            files_meta.append(
                {
                    "path": rel,
                    "bytes": len(raw),
                    "sha256": hashlib.sha256(raw).hexdigest(),
                }
            )
    for img_path in sorted(media_dir.glob("*.jpg")):
        raw = img_path.read_bytes()
        files_meta.append(
            {
                "path": f"media/{img_path.name}",
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            }
        )

    prov = {
        "guide": out_dir.name,
        "checked_date": date_label,
        "sources": [
            {"video_id": it["video_id"], "channel": it["channel"], "role": "primary"}
            for it in items
        ],
        "files": files_meta,
    }
    (out_dir / "provenance.json").write_text(
        json.dumps(prov, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"Built {guide_path} ({total_videos} videos, {len(list(media_dir.glob('*.jpg')))} images)"
    )
    return guide_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--items",
        type=Path,
        default=DEFAULT_ITEMS,
        help="Path to the durable briefing items JSON store.",
    )
    parser.add_argument(
        "--merge",
        nargs="*",
        type=Path,
        default=[],
        help="Optional new batch JSON files to merge into --items before building.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Output briefing directory (contains browse.css and browse.js).",
    )
    parser.add_argument(
        "--date-label",
        default="December 28, 2026",
        help="Display date label shown in the hero eyebrow.",
    )
    parser.add_argument(
        "--skipped-note",
        default=DEFAULT_SKIPPED_NOTE,
        help="Plain-English footer note summarizing skipped links.",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=80,
        help="JPEG quality for resized key-moment stills (default: 80).",
    )
    args = parser.parse_args()
    build_briefing(
        args.items,
        list(args.merge),
        args.out_dir,
        args.date_label,
        args.skipped_note,
        args.quality,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
