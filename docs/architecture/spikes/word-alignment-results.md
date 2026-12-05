# Word-timestamp spike: faster-whisper, WhisperX, Qwen3-ForcedAligner and Parakeet

Date: 2026-12-05. Ticket 64. **Verdict: keep faster-whisper's own word timestamps as the default. Do not build `workers/whisperx/`. If tighter word boundaries are ever needed, use Qwen3-ForcedAligner in its own worker environment. Reject Parakeet for timing.** This spike changes no production code.

## Why a synthetic reference

The ticket planned to measure error against S4's reviewed speech references. Those references hold no word boundaries: S4 measured only model-to-model timing disagreement and recorded "no verified word ends" ([s4-model-reviewed-results.md](s4-model-reviewed-results.md)). This spike instead builds references whose word timing is known by construction.

- **Generator:** [make_fixture.py](word-alignment/make_fixture.py) runs Kokoro 0.9.4 TTS, which reports each word's start and end from its own duration predictor. Those intervals are exact for the audio it produces.
- **Content:** 12 tutorial-style sentences about commands and numbers (git, ports, timeouts, versions, percentages, Blender), alternating two voices (`af_heart`, `am_michael`), with 0.5 s of silence at each end. That gives 74.9 s and **159 reference words**.
- **Files:** [reference.json](word-alignment/reference.json) holds the reference; WAV hashes are in [fixture-sha256.txt](word-alignment/fixture-sha256.txt).
- **Unvoiced words:** Kokoro's espeak-ng fallback for unknown words wouldn't start here (see *Environment findings*), so it was disabled. Four words (`venv`, `html`, and `npm` in two places) plus `test` were not voiced, and they appear in neither the audio nor the reference.
- **Limit:** this is clean synthetic speech. It qualifies timing on easy audio, not on real tutorial recordings, and Kokoro's duration boundaries are a model convention, not phonetic ground truth. Words next to pauses and at the ends of sentences (`called`, `PNG`) produced the largest errors for every engine, which partly reflects where Kokoro places those boundaries.

## Conditions

All runs were on the RTX 3070 (driver 580.196.07), one at a time.

| Condition | Environment | Text given |
|---|---|---|
| `fw-small`, `fw-turbo`: faster-whisper 1.2.1 `word_timestamps`, beam 5, VAD, float16 | project `.venv` (torch 2.12 not used; CTranslate2) | none (end-to-end ASR) |
| `wx-align-ref`: WhisperX 3.8.6 wav2vec2 alignment | own venv: torch 2.8, transformers 4.57.6, huggingface-hub 0.36 | reference words |
| `wx-e2e-small`: WhisperX small transcription + alignment | same | none |
| `qwen-align-ref`: Qwen3-ForcedAligner-0.6B (bf16) via `qwen-asr` 0.0.6 | own venv: torch 2.15, transformers 4.57.6 | reference words |
| `parakeet`: Parakeet TDT 0.6B v3 via `onnx-asr` 0.12.0 | own venv: onnxruntime-gpu 1.32, **ran on CPU** (see below) | none |

- **Scoring:** [score.py](word-alignment/score.py) matches words per clip on normalised text. ASR engines are scored only on the words they recognised correctly, with recall shown as "matched". Errors are absolute differences in milliseconds.
- **Parakeet word ends:** TDT reports token start times only, so a word's end is taken as the next token's start.
- **Files:** raw outputs are in [results/](word-alignment/results/) and the scores in [results/scores.json](word-alignment/results/scores.json).

## Results

| Condition | Matched / 159 | Start median | Start p90 | Starts ≤ 100 ms | Starts ≤ 200 ms | Starts > 200 ms | End median | End p90 | Start bias (signed median) |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3-ForcedAligner (ref text) | 159 | **30 ms** | **60 ms** | **98%** | **100%** | **0** | 32 ms | **200 ms** | +20 ms |
| WhisperX align (ref text) | 159 | 72 ms | 100 ms | 89% | 99% | 2 | 32 ms | 266 ms | +72 ms |
| WhisperX end-to-end (small) | 155 | 73 ms | 98 ms | 92% | 98% | 3 | 34 ms | 244 ms | +73 ms |
| faster-whisper turbo | 155 | 35 ms | 295 ms | 77% | 87% | 20 | 35 ms | 325 ms | −25 ms |
| faster-whisper small | 153 | 42 ms | 315 ms | 77% | 88% | 19 | 45 ms | 340 ms | −32 ms |
| Parakeet TDT v3 | 153 | 88 ms | 260 ms | 54% | 83% | 26 | 98 ms | 253 ms | +22 ms |

- **faster-whisper:** most words are close (median 35–45 ms), but about one word in eight starts more than 200 ms off. The worst misses are 0.5–0.6 s, on words near pauses or at sentence ends.
- **WhisperX:** removes those large misses, but places word starts about 70 ms late across the board.
- **Qwen3-ForcedAligner:** the best on every start measure and on end p90, with almost no bias. It needs the transcript, so in practice it would align faster-whisper's text.
- **Parakeet:** the weakest timing here. The derived word ends are approximate, but its start times alone are also the worst.

## Cost

| Condition | Model load | 75 s of audio | Peak device memory |
|---|---|---|---|
| faster-whisper small / turbo | 14.2 s (first download) / 3.2 s | 2.6 s / 3.6 s | 1.0 GB / 2.5 GB |
| WhisperX align / end-to-end | 16.6 s / 7.6 s | 2.3 s / 2.9 s | 1.0 GB / 1.6 GB |
| Qwen3-ForcedAligner | 40.5 s (includes first download) | 3.6 s | 2.1 GB (1.9 GB torch allocator) |
| Parakeet (CPU) | 17.4 s (includes download) | 3.8 s | none |

## What this means for video-buddy

- **Current use is covered:** the pipeline uses word timestamps to find evidence moments and pick frames, which are sampled at second-level spacing. faster-whisper's timestamps, already in the app with no extra environment, are adequate for that; a 0.5 s miss rarely changes which frame is chosen.
- **No WhisperX worker:** WhisperX offers no timing advantage over Qwen3-ForcedAligner and carries the torch 2.8 / huggingface-hub < 1 pins. `workers/whisperx/` should not be built.
- **If word-exact boundaries are needed later** (for example, word-level clip cutting or subtitle timing), add Qwen3-ForcedAligner as a worker project. It can't join the app environment: `qwen-asr` 0.0.6 pins `transformers==4.57.6` (so huggingface-hub < 1) and pulls in gradio and flask. That corrects the environment proposal's claim that it would co-resolve with transformers 5 and huggingface-hub 1.x.
- **Credibility** (2026-12-05): QwenLM/Qwen3-ASR has 3,984 stars, last pushed 2026-06-26, Apache-2.0. The model is Apache-2.0 with 408k downloads. `qwen-asr` 0.0.6 was released 2026-01-30. onnx-asr has 395 stars and is active; Parakeet weights are CC-BY-4.0.

## Environment findings

- **espeak-ng in Kokoro:** the bundled espeak-ng from `espeakng-loader` 0.2.4 ignores the data path that phonemizer passes and, when it can't find its data, calls `exit()` without a Python error. misaki's fallback was disabled as a workaround.
- **spaCy model download:** spaCy's automatic download of `en_core_web_sm` shells out to `uv` through the mise shim, which fails when there is no global uv version. Installing the model wheel directly avoids it.
- **ONNX Runtime and the Hugging Face cache:** onnxruntime 1.32 refuses external weight files reached through Hugging Face cache blob symlinks ("External data path escapes model directory"). Parakeet had to be downloaded to a plain directory.
- **Parakeet ran on the CPU:** `onnx-asr[gpu]` installs `onnxruntime-gpu` but not the CUDA 13 runtime libraries, so the CUDA provider failed and Parakeet ran on the CPU. It was still 20× faster than real time.
- **Scratch space:** the scratch area is RAM-backed tmpfs (31 GB). Six ML venvs filled it until the environments from finished runs were removed.

## Limits

- One synthetic fixture: two TTS voices and 159 words, with no noise, music, overlapping speech or real tutorial audio.
- Single runs, so no confidence intervals.
- Reference boundaries are Kokoro's duration predictions, not phonetic labels.
- Parakeet's word ends are derived from token starts.
- Qwen and WhisperX were given the exact reference text. With ASR text containing errors, their alignment would degrade on misrecognised words. WhisperX end-to-end shows only a small effect here.
