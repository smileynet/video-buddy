---
id: "59"
title: "Reuse an existing transcript instead of re-transcribing on ingest"
status: done
blocked_by: []
priority: medium
validation_criteria:
  - "ingest after digest transcribe leaves transcript_<id>.json unchanged"
  - "tkt validate exits 0"
tags: ["pipeline"]
---
# Reuse an existing transcript instead of re-transcribing on ingest

## Problem

`ingest` re-transcribed videos whose `transcript_<id>.json` already existed from `digest transcribe`, overwriting the digest transcripts and causing CUDA out-of-memory when several ingests ran in parallel on the 8 GB GPU.

Found during: building the four animation guides on 2026-12-02 (`docs/guides/ai-2d-dialogue-scenes/`, `ai-animation-ready-stills/`, `animation-principles-for-ai/`, `blender-2-5d-projection/`); all four builders hit this. Intent source: user request on 2026-12-02 to file the pipeline fixes as tickets.

## What to build

`ingest` (including the enrichment path) reuses a valid existing transcript by default, with an explicit flag to force re-transcription.

## Acceptance criteria

- [x] A test covers ingest with an existing transcript: no transcription call, file unchanged.
- [x] A force flag re-transcribes, documented in the CLI help.
- [x] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).

## Resolution (2026-12-02)

ingest now reuses a readable transcript_<id>.json (step marked reused:true) on both normal and enrichment paths; --force-transcribe re-transcribes; an unreadable file is re-transcribed. Commit 103d762. Full suite 120 passed; pre-commit clean on cli.py and test_cli.py.

### Verification
1. ✓ ingest after digest transcribe leaves transcript_<id>.json unchanged — "Real run: uv run --frozen --with 'yt-dlp[default]>=2026.11' video-buddy --json ingest https://www.youtube.com/watch?v=G2EGrci6E6A --no-frames -> transcribe step reused:true, enrichment:true; transcript sha256 e9db17f9...57be identical before and after"
2. ✓ tkt validate exits 0 — "tkt validate -> status pass, exit 0 (warnings only: pre-existing dangling external refs)"
