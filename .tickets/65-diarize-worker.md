---
id: "65"
title: "Add a pyannote diarization worker when speaker labels are needed"
status: open
blocked_by: []
priority: low
validation_criteria:
  - "a real multi-speaker video gets speaker turns through the worker"
  - "tkt validate exits 0"
tags: ["pipeline"]
---
# Add a pyannote diarization worker when speaker labels are needed

## Problem

No current guide or digest needs speaker labels, but WhisperX's diarization is pyannote community-1 underneath. Calling pyannote-audio 4.1.1 directly avoids WhisperX's torch 2.8 pin. The model is gated on Hugging Face (accept terms; credentials per AGENTS.md "Credentials"). Intent source: environment proposal accepted 2026-12-03 (§2, order item 5).

## What to build

Only when a guide or digest needs speaker labels:

- **Local worker backend (moved here from ticket 62 on 2026-12-05):** a `[[compute]] type = "local"` backend that runs `uv run --frozen --project workers/<engine> python workers/<engine>/worker.py …`, speaking the JSON contract the SSH workers already use. Capabilities and priority come from config, never source (AGENTS.md "Compute backends"). One process per batch so VRAM is freed on exit. Record an ADR for per-engine worker projects.
- `workers/diarize/` as the first uv worker project on that backend (own `pyproject.toml`, `uv.lock`), returning speaker turns that the transcript can merge.

## Acceptance criteria

- [ ] A real multi-speaker video gets speaker-labelled turns through the worker, recorded with model revision and licence terms.
- [ ] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).
