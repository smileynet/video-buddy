# Proposal: one environment per ML engine, and which engines to spike next

Date: 2026-12-02. Status: proposal for the owner to accept or reject. Nothing in it is implemented.

Inputs:
- [ml-tool-environment-isolation.md](ml-tool-environment-isolation.md): isolation approaches. Its [audit](ml-tool-environment-isolation-audit.md) supported 37 of 42 claims.
- [ml-engine-alternatives-2026-12.md](ml-engine-alternatives-2026-12.md): engine alternatives and their credibility. Its [audit](ml-engine-alternatives-2026-12-audit.md) supported 52 of 57 claims.
- Ticket 57's two adversarial reviews.

The one load-bearing claim each audit rejected has been corrected in its note.

## Problem

uv resolves one universal lock for the app. WhisperX 3.8.6 pins `torch~=2.8.0` and `huggingface-hub<1.0.0`. EasyOCR (gpu-ocr) resolves to torch 2.12 cu13 with huggingface-hub 1.x. The two stacks can't share a resolution without:
- downgrading everyone to WhisperX's pins, or
- making the extras mutually exclusive in one venv (ticket 57's conflicts option).

The owner wants each tool to run with its own correct, current dependencies.

## Recommendation

### 1. A slim app environment plus one uv project per heavy engine

**App lock** (`pyproject.toml` / `uv.lock`) keeps only what the CLI imports itself:
- yt-dlp (a library import, so it can't be a separate tool environment);
- faster-whisper (CTranslate2, no torch);
- requests, scenedetect, Pillow and similar;
- pytesseract (a thin wrapper over the Tesseract binary).

**Worker projects:** each GPU or torch engine becomes its own uv project under `workers/<engine>/`, with its own `pyproject.toml`, `uv.lock` and `worker.py`. Each speaks the JSON contract the SSH workers already use (`workers/*_worker.py`):

| Engine | Worker project | Why separate |
|---|---|---|
| EasyOCR (or its successor, §2) | `workers/ocr-gpu/` | torch 2.12 / cu13 |
| WhisperX (or its successor, §2) | `workers/whisperx/` | torch 2.8, HF < 1 |
| CrisperWhisper | `workers/crisperwhisper/` | already isolated remotely; this gives it a lock |
| pyannote diarization, if adopted | `workers/diarize/` | gated HF model, torch |

**How the CLI calls them:**
- A new `[[compute]] type = "local"` backend runs `uv run --frozen --project workers/<engine> python workers/<engine>/worker.py …`. Its capabilities and priority come from config, per AGENTS.md.
- The SSH backend deploys the same directory and runs the same command, so the remote interpreter paths stop being configuration.
- Each call handles one audio file or one frame directory. The model loads once per batch, and VRAM is freed when the process exits, which suits the 8 GB card.

**Why this approach:**
- It is the only approach researched where conflicting stacks coexist and each engine is bumped independently (`uv lock --project workers/x --upgrade-package y`).
- It needs no second toolchain.
- It extends a pattern the repo already ships.

**Disk:** uv hardlinks wheels from its cache, which was observed on this machine. The same torch build used in several venvs costs one copy; each distinct build (cu12, cu13) costs about 6 GB.

**Rejected:**
- *uv workspace:* the uv docs say it is "not suited" for conflicting members; it shares one venv and cross-member conflicts are experimental in 0.13.10.
- *One lock with extras `conflicts`:* one shared venv and resolution, so engines can't be installed together and switching reinstalls torch.
- *pixi/conda:* whisperx, faster-whisper and ctranslate2 are not on conda-forge.
- *Containers:* too heavy for an 8 GB desktop and the Windows remotes.
- *yt-dlp as a uv or mise tool:* it is imported as a library.

### 2. Engines worth spiking, with credibility checked

Each spike is measured on this project's existing held-out evidence (the S3 OCR set and the S4 speech pack) before any default changes.

| Job | Spike | Credibility (primary sources, 2026-12) | Isolation effect |
|---|---|---|---|
| Code/UI OCR | RapidOCR 3.10 (PP-OCRv6 on ONNX Runtime) | Active; v3.9.0 made PP-OCRv6 the default; same model family that led S3 (PP-OCRv5 full-frame CER 2.00% vs EasyOCR 4.29%) | No torch or paddle; needs its own env if onnxruntime-gpu is used |
| Code/UI OCR | Keep Tesseract 5.5.5 for crops | 5.5.5 released 2026-11-26; best on S3's crops | Binary only |
| Word timestamps | faster-whisper `word_timestamps` + VAD as the baseline; spike Qwen3-ForcedAligner-0.6B via transformers 5.25 | Apache-2.0. Qwen's own benchmark gives 37.5 ms alignment error on English vs WhisperX 92.1 ms (vendor-run, not independent); 5-minute window per call | Could replace WhisperX; transformers 5 co-resolves with HF 1.x |
| Word timestamps (no torch) | Parakeet TDT 0.6B v3 via onnx-asr or sherpa-onnx | Co-resolves; ONNX | Could live in the app env |
| Diarization | pyannote-audio 4.1.1 + community-1 directly | Same model WhisperX uses; gated HF terms | `workers/diarize/` |
| Drop | EasyOCR (last release 2024-09-24), stable-ts (archived), whisper-timestamped (AGPL/GPL mismatch), DiariZen (non-commercial weights) | | |

**If the spikes succeed,** WhisperX's role shrinks to nothing. faster-whisper (or Parakeet) handles transcription, Qwen3-ForcedAligner handles alignment and pyannote handles diarization. Each sits on current transformers and HF 1.x, with no torch 2.8 pin anywhere.

### 3. Ticket 57 gets simpler under this plan

**Measured** (scratch copy of origin/main, uv 0.13.10): remove the unused `whisperx` extra from the app's `pyproject.toml`, then run `uv lock --upgrade-package yt-dlp`.
- The lock diff is 201 lines; the `conflicts` route was about 3.9k.
- Base, gpu-ocr+dev and ocr-cpu exports change only yt-dlp (2026.3.17 → 2026.11.23) on Python 3.11 and later.
- The other changes are Python 3.10-only markers: onnxruntime 1.24.3 → 1.23.2, plus coloredlogs, humanfriendly and pyreadline3.
- `uv lock --check` passes.

**What it costs:** today `transcribe --whisper-engine whisperx` has no install route until `workers/whisperx/` exists. It already falls back to faster-whisper, because whisperx isn't installed anywhere. ADR 0010 and the AGENTS.md extras guidance need updating in the same change.

This replaces the `conflicts` recommendation recorded on ticket 57 earlier today. The separate-venv GPU smoke test from that recommendation still applies before the real `.venv` is re-synced: the local venv's torch 2.8 does not match the lock's torch 2.12.

## Suggested order (tickets to create on acceptance)

1. **57 (revised):** drop the whisperx extra, bump yt-dlp, update ADR 0010 and AGENTS.md, then run the real fetch with no `--with` and the separate-venv EasyOCR smoke test.
2. **Local worker backend:** `type = "local"` running `uv run --frozen --project`, plus `workers/ocr-gpu/` moving EasyOCR out of the app. The gpu-ocr extra goes away.
3. **OCR spike:** RapidOCR (PP-OCRv6) vs EasyOCR vs Tesseract on the S3 held-out set.
4. **Alignment spike:** faster-whisper word timestamps vs Qwen3-ForcedAligner vs Parakeet on the S4 pack. Decide whether `workers/whisperx/` is ever built.
5. **Diarization worker:** only if a guide or digest needs speaker labels.
6. **Follow-ups:** raise `requires-python` to ≥ 3.11 (yt-dlp has dropped 3.10, which removes the 3.10 lock noise); document `uv tool run pre-commit` (ticket 60).

## Not verified

- VRAM and speed of any candidate on the RTX 3070.
- CUDA 13 wheels for EasyOCR's torch 2.12 on this driver (inferred to work).
- Whether `onnxruntime` and `onnxruntime-gpu` clash in one env.
- Accuracy of any alternative on code text. Vendor benchmarks only.
