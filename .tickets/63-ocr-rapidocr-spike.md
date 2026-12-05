---
id: "63"
title: "Compare RapidOCR (PP-OCRv6) with EasyOCR and Tesseract on held-out code frames"
status: in_progress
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

- [ ] `docs/architecture/spikes/ocr-rapidocr-results.md` records fixture, environment, per-engine CER (crop and full frame), speed and VRAM.
- [ ] The report states adopt, retain or reject, and which worker project (or the app env) RapidOCR would live in.
