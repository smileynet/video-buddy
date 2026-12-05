---
id: "64"
title: "Compare word-timestamp engines on the S4 speech pack"
status: done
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

- [x] `docs/architecture/spikes/word-alignment-results.md` records fixture, environment, per-engine boundary error, speed and VRAM.
- [x] The report decides whether `workers/whisperx/` is ever built, and which engine becomes the word-timestamp default.

## Resolution (2026-12-05)

Decision: keep faster-whisper word timestamps as default; do not build workers/whisperx (no timing advantage over Qwen3-ForcedAligner, torch 2.8 / HF<1 pins); Qwen3-ForcedAligner in its own worker if word-exact boundaries are ever needed (qwen-asr pins transformers==4.57.6). Premise correction: S4 holds no word boundaries, so references were built by construction with Kokoro TTS (synthetic; limits in report). Report: docs/architecture/spikes/word-alignment-results.md.

### Verification
1. ✓ docs/architecture/spikes/word-alignment-results.md exists with a disposition — "Report records fixture (12 Kokoro clips, 74.9 s, 159 words, WAV hashes), environments per engine, per-engine boundary error (start median/p90: Qwen 30/60 ms, WhisperX align 72/100, WhisperX e2e 73/98, fw-turbo 35/295, fw-small 42/315, Parakeet 88/260), speed (2.3-3.8 s per 75 s audio) and peak device memory (1.0-2.5 GB)."
2. ✓ tkt validate exits 0 — "tkt validate pass."
