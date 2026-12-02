---
id: "57"
title: "Restore YouTube downloads by bumping the locked yt-dlp"
status: in_progress
blocked_by: []
priority: high
validation_criteria:
  - "real ingest of one YouTube URL succeeds without --with"
  - "tkt validate exits 0"
tags: ["pipeline"]
---
# Restore YouTube downloads by bumping the locked yt-dlp

## Problem

The locked yt-dlp (2026.03.17 in `uv.lock`) now gets HTTP 403 from YouTube. `uv run` without `--frozen` under uv 0.13.10 also re-resolves the whole lock (revision 3 → 5), so builders used `uv run --frozen --with "yt-dlp[default]>=2026.11"` as a per-run override. AGENTS.md notes 403s usually mean yt-dlp needs updating.

Found during: building the four animation guides on 2026-12-02 (`docs/guides/ai-2d-dialogue-scenes/`, `ai-animation-ready-stills/`, `animation-principles-for-ai/`, `blender-2-5d-projection/`); all four builders hit this. Intent source: user request on 2026-12-02 to file the pipeline fixes as tickets.

## What to build

`uv run video-buddy ingest <youtube-url>` downloads audio/video with the project lock alone, with no per-run `--with` override.

## Acceptance criteria

- [ ] `uv.lock` pins a yt-dlp release that downloads a current YouTube video (record version and test URL).
- [ ] Only the yt-dlp entry (and its required deps) changes in the lock diff; no unrelated re-resolution.
- [ ] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).
