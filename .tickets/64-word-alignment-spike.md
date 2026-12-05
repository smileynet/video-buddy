---
id: "64"
title: "Compare word-timestamp engines on the S4 speech pack"
status: in_progress
blocked_by: []
spec: "apply-build"
priority: medium
validation_criteria:
  - "docs/architecture/spikes/word-alignment-results.md exists with a disposition"
  - "tkt validate exits 0"
tags: ["engine-spikes"]
---
# Compare word-timestamp engines on the S4 speech pack

## Problem

WhisperX pins torch 2.8 and huggingface-hub < 1, which is why it can't share an environment. Newer options may make it unnecessary: faster-whisper's own `word_timestamps` + VAD (already in the app), Qwen3-ForcedAligner-0.6B (Apache-2.0, vendor benchmark 37.5 ms vs WhisperX 92.1 ms on English, not independent) and Parakeet TDT 0.6B v3 via onnx-asr or sherpa-onnx (no torch). Intent source: environment proposal accepted 2026-12-03 (§2).

## What to build

A throwaway spike on the S4 speech pack (`docs/architecture/spikes/s4-speech-results.md` and its reviewed references): word boundary error against the reviewed references, speed and VRAM on the RTX 3070, and which environment each engine needs. Include WhisperX in its own throwaway venv as the reference if practical.

## Acceptance criteria

- [ ] `docs/architecture/spikes/word-alignment-results.md` records fixture, environment, per-engine boundary error, speed and VRAM.
- [ ] The report decides whether `workers/whisperx/` is ever built, and which engine becomes the word-timestamp default.
