# ML engine alternatives: word timestamps, diarization, code OCR

Retrieved 2026-12-02. Research only: nothing was installed, nothing was run on real audio or frames, and no repository file other than this one was changed. Dependency claims come from `uv 0.13.10 pip compile` dry runs (Python 3.12, `x86_64-unknown-linux-gnu`) in the session scratchpad. Each run combined the candidate with a stand-in for the current lock: `torch==2.12.0`, `huggingface-hub>=1.0`, `faster-whisper>=1.2.1` and `easyocr>=1.7`. A successful resolution is not runtime evidence. CUDA 13 torch 2.12 on the RTX 3070 is still unverified, and ticket 57 tracks it.

Prior conclusions this file builds on. It does not repeat them.

- [S3 OCR spike](../../architecture/spikes/s3-ocr-results.md) measured Tesseract 5.4, EasyOCR 1.7.2 and PaddleOCR 3.7 (PP-OCRv5 mobile) on 20 held-out real-video regions. Paddle led on full frames (16/20 exact lines, 2.00% CER). Tesseract led on supplied crops (14/20, 3.71% CER). EasyOCR stays the baseline until review 28.
- The [S4 speech spike](../../architecture/spikes/s4-speech-results.md) measured faster-whisper word timestamps plus VAD (base/small/turbo, CPU int8). Mean envelope boundary error was 0.24–0.47 s. It found that "no observed human evidence-lookup failure establishes a need for forced alignment".
- The [audio model reference review](audio-model-reference-review.md) chose sherpa-onnx with SenseVoice as a model-reviewed reference. It left Parakeet "not fully qualified".
- The [image elements research](image-elements-and-frame-seeking.md) and the [open questions register](open-questions.md) cover Florence-2, PaddleOCR detection and the WhisperX and sherpa diarization license rows.
- [Ticket 57](../../../.tickets/57-bump-yt-dlp.md) records the WhisperX lock conflict.

## Bottom line (inference from the findings below)

1. **The conflict comes from WhisperX's own pins, not from its components.** Of the candidates tested, only `whisperx==3.8.6` and the `qwen-asr` package fail to co-resolve with the current stack. `pyannote-audio==4.1.1` on its own, `transformers==5.25.0` (which natively ships Qwen3-ASR/ForcedAligner and Parakeet TDT), NeMo 3.0, docTR, RapidOCR, PaddleOCR, sherpa-onnx and onnx-asr all resolved alongside torch 2.12 and huggingface-hub 2.5. Replacing WhisperX with direct pyannote plus a separate aligner would remove the `[tool.uv] conflicts` workaround. This is high confidence for resolution and unverified at runtime.
2. **Word timestamps:** keep faster-whisper `word_timestamps=True` + VAD as the baseline (already measured in S4). Spike **Qwen3-ForcedAligner-0.6B** (Apache-2.0) as the WhisperX alignment replacement. Spike **Parakeet TDT 0.6B v3 via ONNX** (onnx-asr or sherpa-onnx) as a torch-free second recognizer with timestamps.
3. **Diarization:** spike **pyannote.audio 4.1.1 + community-1 directly**, without WhisperX. Keep **sherpa-onnx diarization** as the torch-free fallback. NeMo Sortformer and DiariZen are conditional: Sortformer has heavy dependencies and a 4-speaker cap, and DiariZen's weights are CC BY-NC.
4. **Code OCR:** spike **RapidOCR 3.10 with its default PP-OCRv6 ONNX models**. This keeps the Paddle model lineage that led S3's full-frame test, but on ONNX Runtime with no paddle or torch. Keep **Tesseract 5.5.5** for supplied crops. EasyOCR's last release is 2024-09-24.

## Credibility table

Sources: `gh api repos/<repo>` (stars, open issues, license), `gh api repos/<repo>/commits?per_page=1` (last default-branch commit), `gh api repos/<repo>/releases/latest`, and `https://pypi.org/pypi/<pkg>/json`. All were retrieved 2026-12-02. GitHub's "open issues" count includes pull requests.

| Candidate | Stars | Last commit | Last GitHub release | Last PyPI release | License (repo) | Runtime | Key pins (PyPI `requires_dist`) | Co-resolves with current stack? |
|---|---:|---|---|---|---|---|---|---|
| m-bain/whisperX | 26,417 | 2026-11-21 | v3.8.6, 2026-05-25 | 3.8.6, 2026-05-25 | BSD-2-Clause | torch + CT2 | `torch~=2.8.0`, `huggingface-hub<1.0.0`, `transformers>=4.48.0`, `pyannote-audio>=4.0.0`, Python `<3.14,>=3.10` | **No** (torch) |
| SYSTRAN/faster-whisper | 27,183 | 2026-11-12 | v1.2.1, 2025-10-31 | 1.2.1, 2025-10-31 | MIT | CTranslate2 | `ctranslate2<5,>=4.0`, `onnxruntime<2,>=1.14`, `tokenizers<1` | Yes (baseline) |
| jianfch/stable-ts | 2,290 | 2026-05-30 | 2.0.0, 2023-03-17 | 2.19.1, 2025-08-16 | MIT | torch (openai-whisper) | `openai-whisper<=20250625`, `transformers<=4.47.1` (hf extra) | Yes, but **archived** |
| linto-ai/whisper-timestamped | 2,861 | 2026-09-28 | v1.15.9, 2025-09-09 | 1.15.9, 2025-09-09 | AGPL-3.0 (PyPI says GPLv3) | torch (openai-whisper) | `openai-whisper` | Yes |
| NVIDIA-NeMo/Speech (NeMo) | 18,808 | 2026-12-02 | v3.0.0, 2026-08-07 | nemo-toolkit 3.0.0, 2026-08-07 | Apache-2.0 | torch + Lightning | `torch>=2.6.0`, `lightning<=2.4.0,>2.2.1` (asr extra); 174 packages resolved | Yes (heavy) |
| k2-fsa/sherpa-onnx | 16,396 | 2026-12-02 | v2.0.3, 2026-11-22 | 2.0.3, 2026-11-22 | Apache-2.0 | ONNX Runtime (C++) | `sherpa-onnx-core==2.0.3` only | Yes |
| istupakov/onnx-asr | 394 | 2026-12-02 | v0.12.0, 2026-07-15 | 0.12.0, 2026-07-15 | MIT | ONNX Runtime | `numpy`, `onnxruntime[-gpu]>=1.18.1` (extras) | Yes (see onnxruntime note) |
| ggml-org/whisper.cpp | 55,786 | 2026-12-01 | v1.9.6, 2026-11-23 | pywhispercpp 1.5.1 (third-party binding), 2026-08-22 | MIT | C++/ggml (CUDA build) | binding: `numpy` | Not tested (binary) |
| QwenLM/Qwen3-ASR | 3,969 | 2026-06-26 | none | qwen-asr 0.0.6, 2026-01-30 | Apache-2.0 | torch (transformers / vLLM) | `transformers==4.57.6`, `accelerate==1.12.0` | **No** via `qwen-asr`; **yes** via `transformers==5.25.0` |
| MahmoudAshraf97/ctc-forced-aligner | 581 | 2026-11-24 | v0.2, 2024-06-03 | 1.0.2, 2025-02-09 | BSD-2-Clause | ONNX Runtime (torch optional) | `onnxruntime`, `numpy` | Yes |
| nyrahealth/CrisperWhisper (current) | 1,510 | 2026-11-10 | v2.1.0, 2026-11-10 | 2.1.0, 2026-11-10 | NOASSERTION (PyPI says MIT) | CT2 fork / transformers | `ctranslate2-crisperwhisper<5,>=4.7.1.post4` (ct2 extra) | Resolves, but installs **both** `ctranslate2` and `ctranslate2-crisperwhisper` |
| pyannote/pyannote-audio | 10,863 | 2026-11-30 | 4.1.1, 2026-11-19 | 4.1.1, 2026-11-19 | MIT | torch + Lightning | `torch>=2.8.0`, `torchaudio>=2.8.0`, `torchcodec>=0.7.0`, `huggingface-hub>=0.28.1`, Python `>=3.11` | Yes |
| BUTSpeechFIT/DiariZen | 580 | 2026-08-04 | none | not on PyPI | MIT code; CC BY-NC 4.0 weights | torch (pyannote 3.1 fork) | README installs `torch==2.1.1` (cu121) | Not tested |
| narcotic-sh/senko (found in search) | 315 | (pushed 2026-08-27) | not checked | 0.2.2, 2026-10-25 | MIT | torch | `torch<3,>=2.8`, Python `<3.14` | Yes |
| JaidedAI/EasyOCR (current) | 30,189 | 2026-11-13 | v1.7.2, 2024-09-24 | 1.7.2, 2024-09-24 | Apache-2.0 | torch | `torch`, `torchvision>=0.5` (unpinned) | Yes (baseline) |
| PaddlePaddle/PaddleOCR | 93,622 | 2026-09-16 | v3.7.0, 2026-06-11 | 3.7.0, 2026-06-11 | Apache-2.0 | PaddlePaddle (installed separately) | `paddlex[ocr-core]<3.8.0,>=3.7.0`; paddlex pins `opencv-contrib-python==4.10.0.84`, `numpy<2.4` | Yes (105 packages, excluding paddle itself) |
| RapidAI/RapidOCR | 8,693 | 2026-11-29 | v3.10.0, 2026-10-08 | 3.10.0, 2026-10-08 | Apache-2.0 | ONNX Runtime / OpenVINO / Paddle / torch / MNN / TensorRT (user picks) | `opencv-python-headless`, `numpy<3`, no inference runtime pinned | Yes |
| mindee/doctr | 6,447 | 2026-12-01 | v1.2.0, 2026-11-24 | python-doctr 1.2.0, 2026-11-24 | Apache-2.0 | torch | `torch<3.0.0,>=2.11.0`, `huggingface-hub<3.0.0,>=1.0.0`, Python `>=3.11` | Yes |
| felixdittrich92/OnnxTR (docTR ONNX port) | 203 | (pushed 2026-11-30) | not checked | onnxtr 0.10.0, 2026-11-23 | Apache-2.0 | ONNX Runtime | `onnxruntime[-gpu]>=1.18.0` (extras), Python `>=3.11` | Not tested |
| datalab-to/surya | 21,636 | 2026-12-02 | v0.24.0, 2026-11-13 | surya-ocr 0.24.0, 2026-11-13 | Apache-2.0 code; modified OpenRAIL-M weights | Client to vLLM (Docker) / llama-server | `openai<3`, `httpx`, `huggingface-hub<2`; torch only in `build` extra | Yes (client only) |
| tesseract-ocr/tesseract | 77,752 | 2026-11-30 | 5.5.5, 2026-11-26 | pytesseract 0.3.13, 2024-08-16 | Apache-2.0 | C++ binary, CPU | none | n/a (system binary) |

Hugging Face model metadata (`https://huggingface.co/api/models/<id>`, 2026-12-02):

| Model | License tag | Gated | Last modified | Downloads (API) |
|---|---|---|---|---|
| nvidia/parakeet-tdt-0.6b-v3 | cc-by-4.0 | no | 2026-08-05 | 552,789 |
| istupakov/parakeet-tdt-0.6b-v3-onnx | cc-by-4.0 | no | 2026-02-17 | 74,275 |
| nvidia/canary-1b-v2 | cc-by-4.0 | no | 2026-08-31 | 232,392 |
| Qwen/Qwen3-ForcedAligner-0.6B | apache-2.0 | no | 2026-01-30 | 403,469 |
| Qwen/Qwen3-ForcedAligner-0.6B-hf | apache-2.0 | no | 2026-06-26 | 80,540 |
| pyannote/speaker-diarization-community-1 | cc-by-4.0 | **auto** (accept terms + HF token) | 2025-09-29 | 4,767,945 |
| nvidia/diar_streaming_sortformer_4spk-v2 | cc-by-4.0 | no | 2026-09-23 | 30,494 |
| nvidia/diar_streaming_sortformer_4spk-v2.1 | other (NVIDIA Open Model License) | no | 2026-09-23 | 19,496 |
| nvidia/diar_sortformer_4spk-v1 | cc-by-nc-4.0 | no | 2026-09-23 | 65,879 |
| BUT-FIT/diarizen-wavlm-large-s80-md-v2 | cc-by-nc-4.0 | no | 2026-08-31 | 2,049 |
| PaddlePaddle/PP-OCRv5_server_rec | apache-2.0 | no | 2025-07-22 | 159,521 |
| PaddlePaddle/PaddleOCR-VL | apache-2.0 | no | 2026-11-06 | 39,760 |
| microsoft/Florence-2-base-ft | mit | no | 2025-08-04 | 219,899 |

## Dependency resolution evidence

**High confidence (observed dry runs, 2026-12-02).** Input: the four-line stand-in for the current lock plus one candidate. Output, verbatim:

- `whisperx==3.8.6`: "Because whisperx==3.8.6 depends on torch>=2.8.0,<2.9.dev0 and you require torch==2.12.0, we can conclude that your requirements and whisperx==3.8.6 are incompatible."
- `qwen-asr==0.0.6`: "Because transformers==4.57.6 depends on huggingface-hub>=0.34.0,<1.0 and qwen-asr>=0.0.6 depends on transformers==4.57.6, we can conclude that qwen-asr>=0.0.6 depends on huggingface-hub>=0.34.0,<1.0."
- These all resolved: `pyannote-audio==4.1.1` (torch 2.12.0, lightning 2.6.6, huggingface-hub 2.5.0); `nemo-toolkit[asr]==3.0.0` (torch 2.12.0, lightning 2.4.0, transformers 5.25.0, 174 packages); `transformers==5.25.0`; `python-doctr==1.2.0`; `surya-ocr==0.24.0`; `rapidocr==3.10.0` + `onnxruntime-gpu`; `sherpa-onnx==2.0.3`; `onnx-asr[gpu,hub]==0.12.0`; `stable-ts==2.19.1`; `paddleocr==3.7.0`; `whisper-timestamped==1.15.9`; `ctc-forced-aligner==1.0.2`; `crisperwhisper[ct2]==2.1.0`; `senko==0.2.2`.

**Version mismatch with the brief.** The brief says WhisperX pins transformers 4.57. Observed `whisperx` 3.8.6 metadata declares `'transformers>=4.48.0'` and `'huggingface-hub<1.0.0'`. Ticket 57 attributes 4.57 to resolution under the hub cap: "whisperx's pins (torch 2.8, transformers 4.57 → huggingface-hub 0.36, tokenizers 0.22)". So the hard constraints are `torch~=2.8.0` and `huggingface-hub<1.0.0`, and transformers 4.57 follows from them. High confidence.

**Medium confidence (inference).** onnx-asr GPU, RapidOCR GPU and OnnxTR GPU install `onnxruntime-gpu`. faster-whisper already depends on `onnxruntime` (for Silero VAD), and both resolved together (`onnxruntime==1.32.0` and `onnxruntime-gpu==1.32.0`). Both wheels provide the same `onnxruntime` import package, so co-installing them is a known source of provider confusion. Put ONNX-GPU engines in a separate worker environment, or run them on CPU. This was not observed at runtime here. Also, `onnxruntime` 1.32.0 declares `py: >=3.11` while the repo allows `>=3.10`. Resolvers then fall back to older onnxruntime on 3.10.

**High confidence.** The CrisperWhisper `ct2` extra resolved with both `ctranslate2==4.9.1` (from faster-whisper) and `ctranslate2-crisperwhisper==4.7.1.post4`. The current remote-worker isolation for CrisperWhisper should stay. Whether both wheels install the same `ctranslate2` module was not checked.

## (a) Word-level timestamps and alignment

### faster-whisper native word timestamps + Silero VAD (current baseline)

- **High.** [README, master](https://github.com/SYSTRAN/faster-whisper/blob/master/README.md): "`segments, _ = model.transcribe("audio.mp3", word_timestamps=True)`" and "The library integrates the [Silero VAD](https://github.com/snakers4/silero-vad) model to filter out parts of the audio without speech". Batched mode: "Vad filter is enabled by default for batched transcription."
- **High.** Maintenance: commits continue (last 2026-11-12, "Accept one full window in batched transcription without VAD (#1701)"), but the last release is v1.2.1 from 2025-10-31, more than 13 months ago. Fixes reach PyPI slowly.
- **Medium (third-party preprint).** [FA-Bench, arXiv 2609.32396 v2, 2026-10-08](https://arxiv.org/abs/2609.32396), as extracted from the abstract page: "We discovered systematic bias in how current systems time words, with Whisper about 150 ms early". The authors are independent of the Whisper vendors. The exact Whisper variant was not confirmed.
- Project evidence: S4 measured 0.24–0.47 s mean envelope error and did not find a lookup failure requiring alignment. Implication: no new dependency.

### Qwen3-ForcedAligner-0.6B (new; strongest alignment candidate)

- **High.** [Qwen3-ASR README, main](https://github.com/QwenLM/Qwen3-ASR/blob/main/README.md): "We introduce Qwen3-ForcedAligner-0.6B, which supports timestamp prediction for arbitrary units within up to 5 minutes of speech in 11 languages. Evaluations show its timestamp accuracy surpasses E2E based forced-alignment models." Release date: "2026.1.29: … released the Qwen3-ASR series (0.6B/1.7B) and the Qwen3-ForcedAligner-0.6B model".
- **Medium (vendor-run benchmark).** The same README has a "Forced Alignment Benchmarks (AAS ms ↓)" table on MFA-labeled raw data. The English row reads: NFA 107.5, WhisperX 92.1, Qwen3-ForcedAligner-0.6B 37.5. Qwen ran this benchmark, and it is not independent.
- **High.** Native transformers: README "2026.6.26: Native Transformers support is now available!", listing `Qwen/Qwen3-ForcedAligner-0.6B-hf`. The `transformers` tag v5.25.0 contains `src/transformers/models/qwen3_asr/modeling_qwen3_asr.py` with `class Qwen3ASRForTokenClassification(GenericForTokenClassification, Qwen3ASRPreTrainedModel):`, and `processing_qwen3_asr.py` has `def decode_forced_alignment(` at line 712. (Checked with `gh api repos/huggingface/transformers/contents/...?ref=v5.25.0`.)
- **Version mismatch, flagged.** The [model card (-hf)](https://huggingface.co/Qwen/Qwen3-ForcedAligner-0.6B-hf) still says "Until Qwen3-ForcedAligner is part of an official Transformers release, install from source: pip install git+https://github.com/huggingface/transformers". Release 5.25.0 (PyPI, 2026-12-01) appears to include the classes, so the card is probably stale. This was not run, so it is medium confidence.
- **Dependency implication (high):** do not use the `qwen-asr` package, because it pins `transformers==4.57.6` and conflicts as shown above. `transformers==5.25.0` co-resolved with the current stack.
- **8 GB VRAM (low, inference):** 0.6B parameters, about 1.2 GB in bf16 weights, so it plausibly fits next to a faster-whisper model. The 5-minute window means alignment has to run per faster-whisper segment chunk. English is supported. Not measured.

### NVIDIA Parakeet TDT 0.6B v3 / Canary 1B v2 (NeMo), and ONNX ports

- **High.** [Model card](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3/blob/main/README.md): "Accurate **word-level** and **segment-level** timestamps" and "Long audio transcription, supporting audio up to 24 minutes long with full attention (on A100 80GB) or up to 3 hours with local attention." Languages: "expanding language support from English to 25 European languages". License tag cc-by-4.0.
- **High.** [NeMo Speech README](https://github.com/NVIDIA-NeMo/Speech/blob/main/README.md): "2025-08: Parakeet V3 … and Canary V2 … have been released". "2026-04: Parakeet-unified-en-0.6b has been released" (license tag `other`). The repo moved: `gh api repos/NVIDIA/NeMo` resolves to `NVIDIA-NeMo/Speech`.
- **High.** Native transformers: v5.25.0 has `models/parakeet/` with `ParakeetTDTConfig` and `ParakeetTDTGenerationMixin`, and its processing code says "post-process the timestamps (if provided for TDT)". Whether word-level grouping matches NeMo's was not verified.
- **High.** [onnx-asr README](https://github.com/istupakov/onnx-asr/blob/main/README.md): "Supports **Parakeet v2 (En) / v3 (Multilingual)**, **Canary v1/v2 (Multilingual)**", "Can return token-level timestamps and log probabilities", "support for CUDA, TensorRT, CoreML, DirectML, ROCm, and WebGPU". Self-reported speed: "NeMo Parakeet v2/v3 | 36 | 1.0 | 57 | 320" RTFx (9800X3D CPU / Cortex A53 / T4 CUDA / RTX 5070 Ti TensorRT). The maintainer ran this. Note that these are **token**-level timestamps, not words.
- **High.** [sherpa-onnx README](https://github.com/k2-fsa/sherpa-onnx/blob/master/README.md) lists `sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8`, "converted from https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2", and a Parakeet TDT 0.6B v3 example. It also lists "Forced alignment (i.e., computing word-level timestamps given an audio and its transcript)".
- **Implication (medium):** ONNX ports give a second, non-Whisper recognizer with timestamps and no torch. This fits the existing "model-reviewed reference" pattern. NeMo itself pulls 174 packages including `lightning<=2.4.0`, so use it only in an isolated worker.

### whisper.cpp

- **High.** [README, master](https://github.com/ggml-org/whisper.cpp/blob/master/README.md): "## Word-level timestamp (experimental)" and "The `--max-len` argument can be used to obtain word-level timestamps. Simply use `-ml 1`". It has Silero VAD (`--vad`), CUDA builds (`cmake -B build -DGGML_CUDA=1`), and "## Speaker segmentation via tinydiarize (experimental)", which emits `[SPEAKER_TURN]` markers, not speaker labels.
- **Implication (medium):** a standalone binary with zero Python ML dependencies. It is a sideways move from faster-whisper rather than an alignment upgrade, since word timing is marked experimental. It is not on the shortlist.

### stable-ts, whisper-timestamped, ctc-forced-aligner

- **High: stable-ts is archived.** The API returns `"archived":true`. [README](https://github.com/jianfch/stable-ts/blob/main/README.md): "**Development on this repository is indefinitely paused.**" Its hf extra pins `transformers<=4.47.1,>=4.23.0`. Drop it.
- **High: whisper-timestamped** uses "Dynamic Time Warping (DTW) applied to cross-attention weights" ([README](https://github.com/linto-ai/whisper-timestamped/blob/master/README.md)). It depends on `openai-whisper` (torch) and is licensed AGPL-3.0 on GitHub but "GPLv3" on PyPI, a license mismatch. Copyleft plus a second Whisper runtime makes it a poor fit. Drop it.
- **Medium: ctc-forced-aligner** is a wav2vec2/MMS-style CTC aligner with an ONNX Runtime default (`'onnxruntime'`, torch optional). Its maintenance signals are mixed: last commit 2026-11-24, but the last GitHub release is v0.2 from 2024-06-03 and the last PyPI release is 1.0.2 from 2025-02-09. It is a lightweight replacement for WhisperX's alignment step that does not need torch. It inherits the WhisperX limitation that "Transcript words which do not contain characters in the alignment models dictionary e.g. "2014." or "£13.60" cannot be aligned" ([WhisperX README](https://github.com/m-bain/whisperX/blob/main/README.md)). That limitation matters for code and numbers, though this is inferred for this tool.
- **Low (single-author preprint).** [Where Words Begin and End, arXiv 2610.17782 v2](https://arxiv.org/abs/2610.17782), from the extracted abstract: "The Montreal Forced Aligner (MFA) is the most precise, while CTC aligners consistently start words late". Not reproduced.

## (b) Diarization

### pyannote.audio 4.1.1 + community-1, directly (no WhisperX)

- **High.** [README, main](https://github.com/pyannote/pyannote-audio/blob/main/README.md): "Accept `pyannote/speaker-diarization-community-1` user conditions" and "Create Huggingface access token". The HF API shows `gated: auto` and license cc-by-4.0. WhisperX already uses this model: "Speaker diarization powered by the speaker-diarization-community-1 model, licensed under CC-BY-4.0 by pyannoteAI".
- **Medium (vendor benchmark, "last updated in 2025-09").** DER %, legacy 3.1 → community-1: "AMI (IHM) | 18.8 | 17.0", "AMI (SDM) | 22.7 | 19.9", "VoxConverse (v0.3) | 11.2 | 11.2". Speed: "31s per hour of audio" for community-1, measured on "a NVIDIA H100 80GB HBM3". That says nothing about an 8 GB 3070. `precision-2` is a paid pyannoteAI service and is out of scope.
- **High (resolution).** `pyannote-audio==4.1.1` requires `torch>=2.8.0` with no upper bound, and `huggingface-hub>=0.28.1`. Python must be `>=3.11`, which is stricter than the repo's `>=3.10`. It co-resolved with torch 2.12.0 and huggingface-hub 2.5.0. It needs ffmpeg for `torchcodec`.
- **Implication:** calling pyannote directly keeps WhisperX's diarization model and drops WhisperX's torch and hub caps.

### sherpa-onnx speaker diarization (torch-free)

- **High.** [Models page](https://k2-fsa.github.io/sherpa/onnx/speaker-diarization/models.html) shows `OfflineSpeakerSegmentationPyannoteModelConfig` with `sherpa-onnx-pyannote-segmentation-3-0`. The release `speaker-segmentation-models` has the assets `sherpa-onnx-pyannote-segmentation-3-0.tar.bz2`, `sherpa-onnx-reverb-diarization-v1.tar.bz2` and `sherpa-onnx-reverb-diarization-v2.tar.bz2`. Embeddings come from models such as `3dspeaker_speech_eres2net_base_sv_zh-cn_3dspeaker_16k`.
- **Low (inference).** It uses segmentation-3.0, not community-1's improved pipeline, so accuracy is probably at or below pyannote 3.1. No published DER comparison was found. It is the fallback when torch must stay out of the environment. The open questions register already lists it as a "Conditional consequential-attribution experiment".

### NVIDIA Streaming Sortformer (NeMo)

- **High.** [v2.1 card](https://huggingface.co/nvidia/diar_streaming_sortformer_4spk-v2.1): `license_name: nvidia-open-model-license`, "Params-117M", "It can detect a maximum of 4 speakers; performance degrades on recordings with 5 and more speakers." Install: "pip install git+https://github.com/NVIDIA/NeMo.git@main#egg=nemo_toolkit[asr]". RTF is measured "on an NVIDIA RTX 6000 Ada Generation GPU". v2 is cc-by-4.0 and v1 is cc-by-nc-4.0.
- **Implication (medium):** a 117M model should fit 8 GB, but this is inferred and unmeasured. NeMo is a heavy dependency, and the card recommends installing from the main branch rather than a release. The 4-speaker cap is fine for tutorials. It would need an isolated worker.

### DiariZen

- **Medium (vendor/academic self-report).** [README](https://github.com/BUTSpeechFIT/DiariZen/blob/main/README.md) DER table without a collar: "AMI-SDM | 22.4 | 15.8 | 14.0 | 13.9" (pyannote 3.1 vs DiariZen Base / Large / Large-v2) and "VoxConverse | 11.3 | 9.7 | 9.2 | 9.1". These are the best published numbers here, but they compare against pyannote 3.1, not community-1.
- **High (license and installation).** "The **pre-trained model weights** are released under the CC BY-NC 4.0 license." Installation: "pip install torch==2.1.1 torchvision==0.16.1 torchaudio==2.1.1" and a vendored pyannote-audio. It has no PyPI package and no GitHub releases. It is only an option for strictly non-commercial personal use, in its own environment.

### Others noted

`senko` 0.2.2 (MIT, torch `<3,>=2.8`, 315 stars) co-resolves, but it has a small user base and no benchmark was checked. Low confidence, not shortlisted.

## (c) OCR for code, terminal and UI text

### Published code-OCR evidence (independent of the tool vendors)

- **High (peer-reviewed, but old engines).** Khormi, Alahmadi, Haiduc, "A Study on the Accuracy of OCR Engines for Source Code Transcription from Programming Screencasts", MSR '20 ([NSF PAR PDF](https://par.nsf.gov/servlets/purl/10220037)). On video frames: "Google Drive API and ABBYY FineReader had the best overall accuracy, 95%, and 93%, respectively. GOCR and Tesseract followed, with accuracies of 67% and 57%". The study used Tesseract "version 4.0", so it does not describe Tesseract 5.5 or any neural engine shortlisted here.
- **Medium (preprint, third party).** Nagaonkar et al., "Benchmarking Vision-Language Models on Optical Character Recognition in Dynamic Video Environments", [arXiv 2502.06445 v1](https://arxiv.org/html/2502.06445v1), 2025-02-10. The dataset is 1,477 frames, including "Code editors". Overall CER: "EasyOCR | 0.5070", "RapidOCR | 0.4302", GPT-4o 0.2378. No engine versions are given and there is no code-only breakdown. On this broad video set it ranks RapidOCR above EasyOCR. The VLMs compared are paid hosted APIs, which are out of scope.
- Project evidence remains the most relevant: S3 (PP-OCRv5 full-frame CER 2.00%, EasyOCR 4.29%, Tesseract crop CER 3.71%).

### RapidOCR 3.10 (PP-OCRv6 on ONNX Runtime)

- **High.** [README](https://github.com/RapidAI/RapidOCR/blob/main/README.md): "we innovatively converted the models in PaddleOCR into the highly compatible ONNX format"; install "`pip install rapidocr onnxruntime`"; engines "onnxruntime-gpu, tensorrt, paddle, openvino, pytorch, mnn". [v3.9.0 release, 2026-06-23](https://github.com/RapidAI/RapidOCR/releases/tag/v3.9.0): "This release sets the PP-OCRv6 det small detection model and rec small recognition model as the default models." The release also states "This version currently supports inference with only two engines: ONNXRuntime and OpenVINO". v3.10.0 adds "multilingual model routing and licensing metadata".
- **High.** The PyPI `rapidocr` 3.10.0 metadata declares no inference runtime, so the user picks one. It co-resolved.
- **Implication (medium):** this is the same model family that led S3 on full frames, without paddle or torch. PP-OCRv6 is untested on the project's held-out set. Whether ONNX conversion preserves accuracy is the maintainers' claim. A TensorRT accuracy check appears in the v3.9.2 notes, but that is not code-specific.

### PaddleOCR 3.7 (PP-OCRv6, native)

- **Medium (vendor claim).** [README](https://github.com/PaddlePaddle/PaddleOCR/blob/main/README.md): "PP-OCRv6 achieves **+4.6% detection** and **+5.1% recognition** accuracy over PP-OCRv5, surpassing mainstream Vision-Language Models. 5.2× CPU inference speedup end-to-end." The 3.7.0 notes say "Medium tier achieves +4.6% detection and +5.1% recognition over PP-OCRv5_server". Paddle ran these numbers. The prior research notes that its generation benchmarks use different evaluation sets.
- **High (dependency).** `paddleocr` pins `paddlex[ocr-core]<3.8.0,>=3.7.0`, and paddlex pins `opencv-contrib-python==4.10.0.84` and `numpy<2.4`. PyPI `paddlepaddle` is 3.3.1 (2026-03-26), but PyPI `paddlepaddle-gpu` is 2.6.2 (2024-09-13), a stale version. GPU Paddle presumably comes from Paddle's own index (inference). S3 ran it on CPU only.
- **Implication:** heavier than RapidOCR (the paddle runtime vs ONNX Runtime). Speed is unmeasured: S3's Paddle CPU 16.89 s vs EasyOCR GPU 1.74 s is "not a speed ranking" by S3's own note, and RapidOCR was not timed (corrected after audit). Keep it as the reference implementation that RapidOCR's output can be checked against.

### Tesseract 5.5.5

- **High.** Release 5.5.5 was published 2026-11-26 and the last commit was 2026-11-30. It is a CPU C++ binary under Apache-2.0. `pytesseract` was last released 2024-08-16, but it only wraps the binary. S3 found it best on supplied crops and worst on full frames (22.00% CER). It has no ML dependency footprint.

### docTR / OnnxTR

- **High.** `python-doctr` 1.2.0 (2026-11-24) requires `torch<3.0.0,>=2.11.0`, `huggingface-hub<3.0.0,>=1.0.0` and Python `>=3.11.0`. It co-resolved. OnnxTR 0.10.0 (2026-11-23) is the ONNX Runtime-only port. No code or terminal benchmark was found. **Medium:** a credible, maintained alternative, but there is no evidence it beats PP-OCRv5/v6 on code. It is a second-tier spike.

### Surya 0.24, VLM OCR (Florence-2, PaddleOCR-VL)

- **High.** [Surya README](https://github.com/datalab-to/surya/blob/master/README.md): "`surya-ocr` is a lightweight client/orchestrator that talks to `vllm` (Docker / Podman), `llama-server` (llama.cpp)". "The model weights use a modified AI Pubs Open Rail-M license (free for research, personal use, and startups under $5M funding/revenue)". It is "a 689M param document OCR and layout VLM". Its throughput was measured on a "single H100 80 GB". It targets documents and needs Docker plus the NVIDIA Container Toolkit. **Low** fit for frame-level code OCR on 8 GB, which was not measured.
- **High.** transformers v5.25.0 natively includes `florence2`, `got_ocr2` and `paddleocr_vl`, so no `trust_remote_code` is needed. That changes the caveat in the earlier research about repository-supplied code. Florence-2 was already judged "Fine UI/OCR fit weak in smoke run" ([open questions](open-questions.md)). VLM OCR risks hallucinated "corrections" of literal code. The VideoDB preprint also names "hallucinations" as a VLM limitation. Treat it only as a complement for UI labels, not literal code.

### EasyOCR (current) maintenance signal

- **High.** Last release v1.7.2 on 2024-09-24, 546 open issues and PRs, and recent commits are small merges (2026-11-13, "Merge pull request #1464 … fix/readme-dead-link"). Its torch dependency is unpinned, so it does not cause the WhisperX conflict. Ticket 57 nonetheless records that whisperx and gpu-ocr "cannot share one environment" under the current lock workaround.

## Shortlist: worth spiking

| Job | Candidate | Why | Dependency-isolation implication |
|---|---|---|---|
| Word timestamps | 1. faster-whisper `word_timestamps` + VAD (control) | Already measured (S4); zero new dependencies | None |
| | 2. Qwen3-ForcedAligner-0.6B via `transformers==5.25.0` | Apache-2.0; vendor AAS 37.5 ms vs WhisperX 92.1 ms (English); aligns any transcript, so faster-whisper text can be aligned | Co-resolves with torch 2.12 / hub 2.x. Avoid the `qwen-asr` package (hub<1 conflict). Start in a disposable env, because the card still says to install from source |
| | 3. Parakeet TDT 0.6B v3 via onnx-asr or sherpa-onnx | Second recognizer family with timestamps and no torch; CC-BY-4.0 | ONNX Runtime only. Use a separate env or CPU to avoid an `onnxruntime` / `onnxruntime-gpu` clash with faster-whisper |
| Diarization | 1. pyannote.audio 4.1.1 + community-1 (direct) | Same model WhisperX uses; vendor DER better than 3.1 | Co-resolves with the current stack. Needs Python ≥3.11, ffmpeg and an HF token with terms accepted. Removes the reason for the whisperx extra |
| | 2. sherpa-onnx diarization | Torch-free fallback; same runtime as candidate 3 above | ONNX only; no DER evidence |
| | (conditional) Sortformer v2 | Small (117M), streaming; cap of 4 speakers | NeMo is heavy and installed from main. Isolated worker only |
| Code OCR | 1. RapidOCR 3.10 (PP-OCRv6 ONNX) | Paddle lineage led S3 full-frame; no paddle or torch | ONNX Runtime. Could replace EasyOCR's torch in gpu-ocr, which would end the whisperx/gpu-ocr conflict |
| | 2. PaddleOCR 3.7 PP-OCRv6 (reference) | Checks RapidOCR conversion fidelity; vendor +5.1% rec over v5 | Paddle runtime plus paddlex pins (`numpy<2.4`, opencv 4.10). Isolated env |
| | 3. Tesseract 5.5.5 (crop path) | S3 crop leader; binary | System package only |

Deciding observation for every spike: rerun the frozen S3 held-out set and the S4 references. For timestamps, measure boundary error against the S4 envelope references. Do not adopt anything on vendor benchmarks alone.

## Couldn't verify

- **Runtime behaviour of any candidate on the RTX 3070** (VRAM, speed, CUDA 13 wheel compatibility). Nothing was installed or run, by design. VRAM fit statements above are inferences from parameter counts.
- **The pyannote community-1 model card text.** `https://huggingface.co/pyannote/speaker-diarization-community-1/raw/main/README.md` returned 148 bytes because the repo is gated. Its license was taken from the HF API tag (`license:cc-by-4.0`) and the WhisperX and pyannote READMEs.
- **FA-Bench system list and per-system numbers** for WhisperX, stable-ts, Parakeet and Qwen. The abstract page does not name the 21 open models evaluated, and the full paper and repository were not read.
- **"Where Words Begin and End" figures.** A search snippet claimed specific TIMIT numbers (Whisper ~41 ms, stable-ts ~97 ms, MFA ~19 ms). The abstract page fetched did not show them, so they are excluded.
- **CrisperWhisper paper vs WhisperX noise claim.** It appeared only in a search snippet for arXiv 2408.16589 and was not fetched.
- **The `nyrahealth/CrisperWhisper` HF model API** returned non-JSON (likely gated or redirected), so it was not used.
- **Whether `onnxruntime` and `onnxruntime-gpu` actually collide** in one environment here. This is inferred from shared import-package naming and was not tested.
- **The source of PaddlePaddle GPU wheels for CUDA 13 / RTX 3070.** Only the stale PyPI `paddlepaddle-gpu` 2.6.2 was observed. The Paddle install docs were not fetched.
- **Whether Parakeet in transformers produces word-level, not token-level, timestamps.** Only the token/TDT timestamp code paths were seen.
- **Accuracy of PP-OCRv6 (native or ONNX), docTR, Surya or Qwen3-ASR on code or terminal text.** No independent benchmark was found. The VideoDB preprint gives no engine versions and no code-only split.
- **Star counts for `NVIDIA/parakeet`, `sooftware/senko`, `microsoft/Florence-2` and `mistralai/voxtral-mini`.** `gh api` returned 404 for these guessed repo names. Voxtral and Moonshine were not evaluated.

## Method

Commands: `gh api repos/<r>`, `gh api repos/<r>/commits?per_page=1`, `gh api repos/<r>/releases/latest`, `curl https://pypi.org/pypi/<pkg>/json`, `curl https://huggingface.co/api/models/<id>`, raw README and model-card downloads, `gh api repos/huggingface/transformers/contents/...?ref=v5.25.0`, and `uv pip compile --python-version 3.12 --python-platform x86_64-unknown-linux-gnu` per candidate. Two web searches located the MSR '20, VideoDB, FA-Bench and "Where Words Begin and End" papers. Fetched text was treated as data. Scratch inputs and resolutions are in the session scratchpad (`research-alt/`) and are not retained in the repo.
