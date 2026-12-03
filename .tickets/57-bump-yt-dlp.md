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

The locked yt-dlp (2026.03.17 in `uv.lock`) gets HTTP 403 from YouTube. The lock has also been stale since 943f0dd: the `whisperx` extra was never locked, so `uv lock --upgrade-package yt-dlp` resolves whisperx too and pushes its pins (torch 2.8, huggingface-hub 0.36, tokenizers 0.22) onto every install. Builders worked around it with `uv run --frozen --with "yt-dlp[default]>=2026.11"`.

Found during: building the four animation guides on 2026-12-02. Intent source: user request on 2026-12-02 to file the pipeline fixes; the user accepted the environment proposal on 2026-12-03 (`docs/agents/research/ml-environment-proposal-2026-12.md` §3).

## What to build

Remove the unused `whisperx` extra from the app's `pyproject.toml` (WhisperX moves to its own `workers/whisperx/` uv project later, if the alignment spike says it is still needed), then `uv lock --upgrade-package yt-dlp`. Measured in a scratch copy: a 201-line lock diff; base, gpu-ocr+dev and ocr-cpu exports change only yt-dlp (2026.3.17 → 2026.11.23) on Python 3.11+; the rest are Python 3.10-only markers; `uv lock --check` passes.

Update in the same change: ADR 0010 (`docs/adr/0010-whisper-core-gpu-ocr-optional.md`, which also names a non-existent `--extra whisper`), AGENTS.md and README extras guidance. `transcribe --whisper-engine whisperx` keeps its existing fallback to faster-whisper.

Verify in a separate venv before touching the real `.venv` (its torch 2.8 / cu12 stack is off-lock, and an exact sync replaces it with the lock's torch 2.12 / cu13): `UV_PROJECT_ENVIRONMENT=<scratch>/venv uv sync --frozen --extra gpu-ocr --extra dev`, then pytest, a real `fetch` of G2EGrci6E6A without `--with`, `frames` with EasyOCR on, and a short `transcribe`. If cu13 fails on this machine, stop and report before committing.

## Acceptance criteria

- [ ] `uv.lock` pins a yt-dlp release that downloads a current YouTube video (record version and test URL).
- [ ] The lock diff changes only yt-dlp on Python 3.11+ (3.10-only markers allowed and listed); `uv lock --check` passes.
- [ ] The whisperx extra is gone and ADR 0010, AGENTS.md and README describe the remaining extras.
- [ ] Separate-venv smoke test (pytest, fetch, EasyOCR frames, transcribe) recorded.
- [ ] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).

## History

The earlier `[tool.uv] conflicts` recommendation (two adversarial review passes, 2026-12-02) is in this file's git history; it was superseded because it kept whisperx in the app lock (about 3.9k lock lines) and stopped engines being installed together.
