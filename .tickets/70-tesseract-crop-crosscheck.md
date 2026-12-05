---
id: "70"
title: "Spike: Tesseract crop cross-check for exact on-screen text"
status: open
blocked_by: []
spec: "apply-build"
priority: low
validation_criteria:
  - "A spike report records agreement precision, error catch rate, time cost and a verdict"
  - "tkt validate exits 0"
tags: ["pipeline"]
---
# Spike: Tesseract crop cross-check for exact on-screen text

## Problem

Full-frame OCR is CPU RapidOCR (ADR 0012). When a guide asks the reader to copy exact screen text (a command, file path, flag or version), a single engine's reading is unverified. A second, independent reading of just those regions could confirm the text or flag it for human review. EasyOCR is the wrong second engine: on the wide check it won only 2 of 72 labelled regions (`H`, `No`) and would bring torch back. Tesseract is already the app's fallback, needs no GPU, and led on tight crops in ticket 63 (14/20 against RapidOCR's weaker crop results and EasyOCR's 9/20).

Intent source: user asked on 2026-12-05 to add this spike after discussing whether to run two OCR engines. Build nothing in the app until the spike says it is worth it.

## What to try

- Select candidate regions from RapidOCR boxes: low score, or text that looks like a command, path, flag, URL or version.
- Crop each with a small margin and read it with Tesseract (S3/ticket 63 crop settings, PSM 13 or 7).
- Compare readings: agree, differ, Tesseract empty.
- Label a sample against the frames (reuse `docs/architecture/spikes/ocr-rapidocr/wide/` frames and labels where they fit; add command-heavy frames from code tutorials).

## Questions to answer

- When the two agree, how often is the text right? When they differ, which is right, and how often does flagging catch a real RapidOCR error?
- How many regions per frame get selected, and what is the added time?
- Would agreement or a flag be useful in the note or guide, and in what form?

## Blocker

The `tesseract` binary is not installed on this machine (installing it needs sudo). Ask the user before installing.

## Acceptance criteria

- [ ] A spike report under `docs/architecture/spikes/` records the selection rule, sample, labels, agreement precision, error catch rate, time cost and a verdict (adopt, reject or unresolved).
- [ ] tkt validate exits 0.

## Note — 2026-12-05

By: anonymous

<!-- tkt-note:v1 1036408-1796481080592745569 -->
2026-12-05: blocker cleared. tesseract-ocr 5.5.0 (leptonica 1.86.0, eng + osd data) installed with apt on the user's instruction; pytesseract 0.3.13 finds it and video_buddy.frames.ocr.tesseract_available() returns True.
