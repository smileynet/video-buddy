---
id: "67"
title: "Fix EasyOCR GPU failure with the locked torch 2.12 cuDNN on this machine"
status: in_progress
blocked_by: []
priority: medium
validation_criteria:
  - "frames with GPU OCR completes on the local GPU from a locked environment"
  - "tkt validate exits 0"
tags: ["pipeline"]
requires: ["gpu"]
---
# Fix EasyOCR GPU failure with the locked torch 2.12 cuDNN on this machine

## Problem

Observed 2026-12-03 during ticket 57's smoke test. A scratch venv from `uv sync --frozen --extra gpu-ocr --extra dev` (torch 2.12.0+cu130, nvidia-cudnn-cu13 9.20.0.48, Python 3.13) fails any cuDNN convolution on the RTX 3070 (driver 580.178.04) with `CUDNN_STATUS_SUBLIBRARY_VERSION_MISMATCH`. `video-buddy frames --engine easyocr` fails the same way, alone or inside ingest.

Cause, from `/proc/self/maps`: the cuDNN 9.20 wheel ships no `libcudnn_engines_tensor_ir.so.9`, so cuDNN loads the system copy, `/usr/lib/x86_64-linux-gnu/libcudnn_engines_tensor_ir.so.9.28.1` (apt package `libcudnn9-cuda-12`), which mismatches the wheel's other sublibraries.

The working local `.venv` is off-lock (torch 2.8.0+cu128, cuDNN 9.10). An exact `uv sync --extra gpu-ocr` into it would install the failing stack, so do not re-sync it until this is fixed.

Intent source: user decision on 2026-12-03 to commit 57 and file this separately.

## What to build

A gpu-ocr environment where EasyOCR runs on this GPU. Options to measure:
- pin a torch/cuDNN combination whose wheel ships every sublibrary it loads (or whose version matches the system 9.28);
- the ocr-gpu worker project from ticket 62 with its own pin;
- RapidOCR from ticket 63 if it replaces EasyOCR.
Do not depend on removing the system cuDNN package or on `LD_LIBRARY_PATH` tweaks without the user's OK.

## Acceptance criteria

- [ ] `video-buddy --json frames G2EGrci6E6A --engine easyocr` (or its replacement) completes on the local GPU from a locked environment, recorded.
- [ ] The local `.venv` matches a lock again, or the docs say which environment runs GPU OCR.
- [ ] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).
