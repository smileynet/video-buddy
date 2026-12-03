---
id: "62"
title: "Run heavy engines as local uv worker projects, starting with GPU OCR"
status: open
blocked_by: ["57"]
priority: medium
validation_criteria:
  - "frames with OCR runs EasyOCR through the local worker on a real video"
  - "tkt validate exits 0"
tags: ["pipeline"]
requires: ["gpu"]
---
# Run heavy engines as local uv worker projects, starting with GPU OCR

## Problem

All ML engines share the app's one lock, so their torch and Hugging Face pins collide (EasyOCR wants torch 2.12 / cu13, WhisperX torch 2.8 and huggingface-hub < 1). Upgrading one engine re-resolves the others. Intent source: environment proposal accepted by the user on 2026-12-03 (`docs/agents/research/ml-environment-proposal-2026-12.md` §1).

## What to build

- A `[[compute]] type = "local"` backend that runs `uv run --frozen --project workers/<engine> python workers/<engine>/worker.py …`, speaking the JSON contract the SSH workers already use (`workers/*_worker.py`). Capabilities and priority come from config, never source (AGENTS.md "Compute backends").
- `workers/ocr-gpu/` as the first worker project (own `pyproject.toml`, `uv.lock`, `worker.py`), moving EasyOCR out of the app. Remove the `gpu-ocr` extra.
- The SSH backend deploys the same project directory and runs the same command, so remote interpreter paths stop being configuration.
- One process per batch (one frame directory), so VRAM is freed on exit.

## Acceptance criteria

- [ ] `uv run video-buddy --json frames <id>` with OCR on runs EasyOCR through the local worker on the 8 GB GPU, recorded on a real video.
- [ ] The app lock no longer contains torch; `uv lock --check` passes for the app and the worker.
- [ ] `backends list` shows the local worker with its capabilities from config.
- [ ] ADR recorded for per-engine worker projects; AGENTS.md updated.
- [ ] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).
