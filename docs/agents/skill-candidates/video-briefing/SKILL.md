---
name: video-briefing
description: Turn a link list, playlist, or incremental batch of videos into a dark-mode visual watch-list briefing with key-moment stills, plain-English summaries, watch-or-skip verdicts, Mark read hiding, and a Watch later section. Use when triaging 5+ videos for comprehension and viewing decisions rather than writing a single-video learning guide.
---

# Video briefing

Turn a batch of videos into a calm, visual HTML briefing that helps a reader grasp each video's 1–2 big ideas fast and decide what deserves a full watch. Keep all pipeline receipts, hashes, and skipped-link logs in `README.md` and `provenance.json` so the reading page stays free of jargon.

Read [`references/briefing-schema.md`](references/briefing-schema.md) for the item JSON schema, theme keys, verdict calibration, and interactive state contract before authoring batch JSONs.

## Workflow

1. **Acquire sources and drafts.** For 5+ links or playlists, follow `video-batch-intake` using `tools/batch_intake.py --existing-items <items.json> --skip-music`. Reuse existing workspace notes and frames before re-fetching.
2. **Curate frames and prose.** Shard videos into batches of 4–6 across parallel subagents. Each batch follows `visual-moment-curation` to inspect actual keyframe pixels (`read_file`), fills the draft note in `vb-workspace/intermediates/note_<id>.md`, runs `uv run --no-sync video-buddy --json finalize <id>`, and writes a schema-valid batch JSON.
3. **Merge and build.** Keep the durable item store in `vb-workspace/briefings/<date>/items.json`. Run:
   `uv run --no-sync python tools/build_briefing.py --items vb-workspace/briefings/<date>/items.json --merge <batch*.json> --out-dir docs/guides/video-briefing-<date>`
   This optimizes curated stills to `800 px` wide JPEG (`quality=80`), preserves exact `16:9` aspect ratios, updates `guide.html`, and refreshes `provenance.json`.
4. **Update the guides index.** Add or update the briefing's card and count in `docs/guides/index.html`.
5. **Verify before publishing.**
   - Static & provenance: `uv run --no-sync python tools/validate_guides.py --strict-depot --pages docs/guides/video-briefing-<date>/guide.html --provenance docs/guides/video-briefing-<date>/provenance.json`
   - Browser & strict CSP: `node tools/review_guides_pw.mjs --round 1 --only video-briefing-<date>__guide` — inspect captured desktop (`1440×900`) and mobile (`375×812`) PNGs via `read_file`. Fix layout defects and bump `--round` until clean.
   - Stateful UX check: verify `Mark read` hides a card and clears it from Watch later, `+ Watch later` moves a card out of its unreviewed theme list into `#watch-later-section`, removing restores it in original order, `Reviewed (N)` reveals cleared cards, and persistence works without errors under both normal origin and strict sandbox CSP.
   - Pre-commit: `uv run --no-sync pre-commit run --files <changed-files>`.
6. **Publish and report.** Commit and push tracked guide/tool files, resolve LAN (mDNS) and Tailscale links via `serve-hub.mjs` (or launch `tools/serve_briefing.py` for automatic cross-device sync), lead with outcomes and top **Watch full** picks, and report skipped music, duplicate, or gated links plainly.

## Completion criteria

- Every ready video is finalized in `vb-workspace/notes/` and represented once in `items.json`.
- Zero pipeline jargon, frame filenames, or `?` characters appear in `guide.html` `<h1>`–`<h2>` headings.
- Strict-depot validation, Playwright visual/interactive pass, and pre-commit all exit `0`.
