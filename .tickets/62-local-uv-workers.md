---
id: "62"
title: "Replace EasyOCR with CPU RapidOCR for full-frame OCR"
status: in_progress
blocked_by: ["57"]
priority: medium
validation_criteria:
  - "frames with OCR runs RapidOCR on the CPU on a real video and the note shows its text"
  - "the app lock no longer contains torch or easyocr"
  - "tkt validate exits 0"
tags: ["pipeline"]
---

# Replace EasyOCR with CPU RapidOCR for full-frame OCR

## Problem

EasyOCR is the app's full-frame OCR engine when the `gpu-ocr` extra and CUDA are present. It drags torch and cuDNN into the app lock (ticket 67's cuDNN override exists only for it), needs the GPU, and misses most small UI text. Two spikes found RapidOCR (PP-OCRv6 small on ONNX Runtime CPU) better:

- Ticket 63, 20 hand-labelled lines: RapidOCR 17/20 exact, 2.29% CER; EasyOCR 13/20, 4.29% (`docs/architecture/spikes/ocr-rapidocr-results.md`).
- Wider check, 262 frames from 10 videos: on the regions where the engines disagree, RapidOCR is right on about 5,400 of 8,005 against EasyOCR's 2,300; EasyOCR misses about 3,670 real text regions. RapidOCR emits more junk text (about 900 against 510). CPU cost is 1.2 s/frame against EasyOCR's 0.64 s on the GPU (`docs/architecture/spikes/ocr-rapidocr-wide-results.md`).

Intent source: user decision 2026-12-05 ("Yes, rescope 62") after the wider check. This replaces the earlier scope (a local uv worker backend with `workers/ocr-gpu/` running EasyOCR, from the environment proposal accepted 2026-12-03). The local worker backend moves to ticket 65, the first engine that still needs its own environment.

## What to build

- **Engine:** add `rapidocr` (3.10+) and `onnxruntime` (CPU) as core dependencies. Configure PP-OCRv6 small detection and recognition, orientation classifier off, as frozen in `docs/architecture/spikes/ocr-rapidocr/rapidocr-selection.json`.
- **Selection in `src/video_buddy/frames/ocr.py`:** RapidOCR for full frames by default; keep the Tesseract path (crops, and the blank-frame retry) unchanged. Ticket 63 found RapidOCR weak on tight crops.
- **Junk filter:** RapidOCR reads icons and textures as text, including long runs like `nnNntnAtA`. Tune a score threshold and/or a non-word filter against the wider check's labelled sample (`docs/architecture/spikes/ocr-rapidocr/wide/`), and record the chosen rule and its effect.
- **Remove EasyOCR:** drop the `gpu-ocr` extra, EasyOCR from `models.py`/`model_catalog.py`, the `--engine easyocr` choice in `cli.py`, and the cuDNN `override-dependencies` from ticket 67 if nothing else needs torch. Model install/list should cover the RapidOCR models instead (or say they ship in the wheel).
- **Remote OCR:** the SSH OCR path (`compute/ssh.py`, `workers/ocr_worker.py`) runs EasyOCR. Retire the remote OCR capability unless a measured case shows the remote GPU beats local CPU RapidOCR end to end; record the choice.
- **Docs:** ADR amending 0010 (OCR is CPU RapidOCR, no GPU extra); update AGENTS.md, README.md and `docs/user-guide-notes.md`.

## Acceptance criteria

- [ ] `uv run video-buddy --json frames <id>` with OCR on runs RapidOCR on the CPU on a real video, and the finished note or breakdown shows the OCR text; time per frame recorded.
- [ ] The junk filter's rule and its effect on the labelled sample are recorded.
- [ ] The app lock no longer contains torch or easyocr; `uv lock --check` passes.
- [ ] Remote OCR is either retired or switched to RapidOCR, with the reason recorded.
- [ ] ADR amendment, AGENTS.md, README.md and user guide notes updated.
- [ ] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).

## Note — 2026-12-05

By: anonymous

<!-- tkt-note:v1 897520-1796477533534340905 -->
2026-12-05: wider OCR check (docs/architecture/spikes/ocr-rapidocr-wide-results.md, commit ddde6ba). 262 frames from 10 videos; engines disagree on 8,005 of 11,409 regions. On an 80-region blind sample (agent-labelled), RapidOCR CPU is right on ~5,400 of the disagreements vs EasyOCR ~2,300; EasyOCR misses ~3,670 real text regions. RapidOCR emits more junk (~900 vs ~510). Supports rescoping 62 to swap EasyOCR for CPU RapidOCR; awaiting user decision.
