---
id: "63"
title: "Compare RapidOCR (PP-OCRv6) with EasyOCR and Tesseract on held-out code frames"
status: done
blocked_by: []
spec: "apply-build"
priority: medium
validation_criteria:
  - "docs/architecture/spikes/ocr-rapidocr-results.md exists with a disposition"
  - "tkt validate exits 0"
tags: ["engine-spikes"]
---
# Compare RapidOCR (PP-OCRv6) with EasyOCR and Tesseract on held-out code frames

## Problem

EasyOCR's last release was 2024-09-24. In S3 (`docs/architecture/spikes/s3-ocr-results.md`), PP-OCRv5 led on full frames (CER 2.00% vs EasyOCR 4.29%) and Tesseract led on crops. RapidOCR 3.10 runs PP-OCRv6 on ONNX Runtime with no torch or Paddle. Intent source: environment proposal accepted 2026-12-03 (§2).

## What to build

A throwaway spike: run RapidOCR (default PP-OCRv6, CPU and, if it co-installs cleanly, onnxruntime-gpu) on the frozen S3 held-out set, with the same scoring as S3, next to the recorded EasyOCR and Tesseract results. Record VRAM, speed on the RTX 3070, licence and whether `onnxruntime` and `onnxruntime-gpu` clash in one env.

## Acceptance criteria

- [x] `docs/architecture/spikes/ocr-rapidocr-results.md` records fixture, environment, per-engine CER (crop and full frame), speed and VRAM.
- [x] The report states adopt, retain or reject, and which worker project (or the app env) RapidOCR would live in.

## Resolution (2026-12-05)

Disposition: adopt RapidOCR 3.10 PP-OCRv6 small as the full-frame OCR candidate (CPU onnxruntime in the app env; GPU only via a separate onnxruntime-gpu worker, ticket 62); retain Tesseract for crops; retire EasyOCR as default after review 28. Report: docs/architecture/spikes/ocr-rapidocr-results.md.

### Verification
1. ✓ docs/architecture/spikes/ocr-rapidocr-results.md exists with a disposition — "Report records fixture (S3 4df4a8d, hashes verified), environment (RTX 3070, driver 580.196.07, onnxruntime 1.32, torch 2.12/cuDNN 9.29), per-engine held-out results (RapidOCR crop 12/20 53 edits 15.14%, full 17/20 8 edits 2.29%; EasyOCR rerun 9/20 25, 13/20 15 matching S3), speed (CPU 4.2 s / GPU 1.2 s per 4 frames) and VRAM (RapidOCR 2.3 GB device, EasyOCR 2.0 GB); onnxruntime vs onnxruntime-gpu clash confirmed."
2. ✓ tkt validate exits 0 — "tkt validate pass."
