---
id: "59"
title: "Reuse an existing transcript instead of re-transcribing on ingest"
status: in_progress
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

- [ ] A test covers ingest with an existing transcript: no transcription call, file unchanged.
- [ ] A force flag re-transcribes, documented in the CLI help.
- [ ] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).
