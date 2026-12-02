# Audit: ML engine alternatives (2026-12)

Audited file: [ml-engine-alternatives-2026-12.md](ml-engine-alternatives-2026-12.md). Audited 2026-12-02 by an independent agent that did not write the findings. Every source was fetched again: `gh api` for repo metadata, latest commits, releases and file contents at tags; PyPI JSON; the Hugging Face model API; raw READMEs and model cards; arXiv abstract pages; the NSF PAR PDF (text extracted with pypdf); and repo spike files. Ten of the dependency dry runs were run again with `uv 0.13.10 pip compile --python-version 3.12 --python-platform x86_64-unknown-linux-gnu`, using the same four-line stand-in for the current lock. No torch was installed.

## Score

**Trust: 52 of 57 audited claims supported (91%). Weak: 4, plus one weak shortlist inference that is not counted. Unsupported: 1. Pass.**

Summary: every star count, commit date, release date, licence, PyPI pin, HF metadata row and dependency resolution I re-checked matches, give or take one star. Every claim the shortlist depends on reproduces: the WhisperX and qwen-asr conflicts, the pyannote, transformers and RapidOCR co-resolutions, the Qwen3-ForcedAligner AAS numbers, RapidOCR's default PP-OCRv6 models, EasyOCR's 2024-09-24 release, stable-ts being archived, the whisper-timestamped licence mismatch and DiariZen's CC BY-NC weights. The one failure is a speed comparison that misuses S3 numbers.

## Per-claim verdicts

### Credibility table and metadata (primary: GitHub API, PyPI JSON, HF API)

| # | Claim | Verdict | Note |
|---|---|---|---|
| 1 | Stars, last commit, latest GitHub release and repo licence for all 21 repos | supported | All match. whisperX shows 26,418 against 26,417 (normal drift). stable-ts latest release is 2.0.0 (2023-03-17), and `archived: true` |
| 2 | Last PyPI release and date for all 20 PyPI rows; DiariZen not on PyPI | supported | `diarizen` returns 404 |
| 3 | whisper-timestamped: AGPL-3.0 on GitHub, "GPLv3" on PyPI | supported | |
| 4 | CrisperWhisper: repo NOASSERTION, PyPI MIT | supported | |
| 5 | Key pins (whisperx, faster-whisper, stable-ts hf extra, NeMo asr extra, sherpa-onnx, onnx-asr, qwen-asr, ctc-forced-aligner, crisperwhisper ct2, pyannote 4.1.1 with Python ≥3.11, senko, EasyOCR, paddleocr→paddlex 3.7 pins, rapidocr, doctr, onnxtr, surya) | supported | All match `requires_dist`/`requires_python` |
| 6 | Qwen3-ASR and DiariZen have no GitHub releases | supported | `releases/latest` returns 404 |
| 7 | 13 HF model rows (licence tag, gated, last modified, downloads) | supported | Exact match, including community-1 `gated: auto` and the v2.1 Sortformer licence `other` |
| 8 | `paddlepaddle` 3.3.1 (2026-03-26); `paddlepaddle-gpu` 2.6.2 (2024-09-13) | supported | |
| 9 | `onnxruntime` 1.32.0 requires Python ≥3.11 | supported | |
| 10 | `NVIDIA/NeMo` resolves to `NVIDIA-NeMo/Speech`; Parakeet-unified licence `other` | supported | |

### Dependency resolution (observed again)

| # | Claim | Verdict | Note |
|---|---|---|---|
| 11 | `whisperx==3.8.6` fails on `torch>=2.8.0,<2.9.dev0` vs `torch==2.12.0` | supported | Same error text, word for word |
| 12 | `qwen-asr==0.0.6` fails because transformers 4.57.6 caps hub `<1.0` | supported | Same error text, word for word |
| 13 | transformers 5.25.0, pyannote 4.1.1 (lightning 2.6.6, hub 2.5.0), NeMo asr (174 packages, lightning 2.4.0, transformers 5.25.0), PaddleOCR (105), doctr and stable-ts co-resolve | supported | Reproduced 10 of the 15 named; the counts match |
| 14 | `rapidocr` + `onnxruntime-gpu` resolve with both `onnxruntime==1.32.0` and `onnxruntime-gpu==1.32.0` | supported | |
| 15 | `crisperwhisper[ct2]` installs both `ctranslate2==4.9.1` and `ctranslate2-crisperwhisper==4.7.1.post4` | supported | |
| 16 | transformers 4.57 is a resolver outcome, not a whisperx pin; ticket 57 quote | supported | |
| 17 | `onnxruntime` and `onnxruntime-gpu` co-installed cause provider confusion | **weak** | Inference, labelled medium and untested |

### (a) Word timestamps

| # | Claim | Source (rating) | Verdict | Note |
|---|---|---|---|---|
| 18 | faster-whisper README quotes (`word_timestamps=True`, Silero VAD, batched VAD default) | README (primary) | supported | |
| 19 | faster-whisper last commit 2026-11-12, "#1701"; last release 2025-10-31 | GitHub (primary) | supported | |
| 20 | FA-Bench v2 (2026-10-08) quote "Whisper about 150 ms early" | arXiv abstract (secondary preprint) | supported | v1 2026-09-26, v2 2026-10-08 |
| 21 | FA-Bench "authors are independent of the Whisper vendors" | not shown on the abstract page | **weak** | Affiliations were not checked |
| 22 | S4 mean envelope error 0.24–0.47 s and the "no observed … need for forced alignment" quote | repo spike (primary) | supported | .243 / .302 / .473 s |
| 23 | Qwen3-ForcedAligner: 5 min, 11 languages, "surpasses E2E…", released 2026.1.29 | Qwen README (primary, vendor) | supported | |
| 24 | AAS ms, English, MFA-labelled raw: NFA 107.5, WhisperX 92.1, Qwen 37.5; vendor-run | Qwen README (vendor) | supported | Correctly rated medium |
| 25 | transformers v5.25.0 has `Qwen3ASRForTokenClassification` and `decode_forced_alignment` at l.712 | source @ tag (primary) | supported | Class at l.697 |
| 26 | The -hf model card still says to install transformers from source, so the card is probably stale | model card + PyPI (primary) | supported | Both halves verified; the staleness is an inference, labelled medium |
| 27 | 0.6B fits 8 GB beside faster-whisper | inference | **weak** | Labelled low; no measurement |
| 28 | Parakeet v3 card quotes (word/segment timestamps, 24 min / 3 h, 25 languages) | HF card (primary) | supported | |
| 29 | NeMo README 2025-08 Parakeet V3/Canary V2; 2026-04 Parakeet-unified | README (primary) | supported | |
| 30 | transformers v5.25.0 `ParakeetTDTConfig`, `ParakeetTDTGenerationMixin`, the TDT timestamps comment | source @ tag (primary) | supported | |
| 31 | onnx-asr: Parakeet v2/v3 and Canary v1/v2, token-level timestamps, providers, RTFx row 36/1.0/57/320 | README (primary, maintainer) | supported | The quote leaves out inline links |
| 32 | sherpa-onnx lists parakeet v2 int8, a v3 example and forced alignment | README (primary) | supported | The quote spans a line wrap |
| 33 | whisper.cpp word timestamps experimental, `-ml 1`, `GGML_CUDA=1`, tinydiarize `[SPEAKER_TURN]` | README (primary) | supported | |
| 34 | stable-ts archived, "indefinitely paused", hf extra `transformers<=4.47.1` | API + README (primary) | supported | |
| 35 | whisper-timestamped uses DTW on cross-attention | README (primary) | supported | |
| 36 | ctc-forced-aligner: wav2vec2/MMS, onnxruntime default, torch optional; release dates | README + PyPI (primary) | supported | ONNX default comes from PyPI `requires_dist`, not the README |
| 37 | WhisperX README: unalignable words ("2014.", "£13.60") | README (primary) | supported | |
| 38 | "Where Words Begin and End" v2, single author, MFA most precise, CTC starts late | arXiv abstract (secondary) | supported | Correctly rated low |

### (b) Diarization

| # | Claim | Source (rating) | Verdict | Note |
|---|---|---|---|---|
| 39 | pyannote README: accept conditions, HF token; WhisperX uses community-1 under CC-BY-4.0 | READMEs (primary) | supported | |
| 40 | DER 18.8→17.0, 22.7→19.9, 11.2→11.2; "31s per hour" on H100; "last updated in 2025-09" | pyannote README (vendor) | supported | |
| 41 | pyannote needs ffmpeg for torchcodec | README (primary) | supported | |
| 42 | sherpa-onnx segmentation-3.0 config, release assets, 3dspeaker embedding | docs + release (primary) | supported | |
| 43 | sherpa diarization accuracy is probably at or below pyannote 3.1 | inference | **weak** | Labelled low |
| 44 | Sortformer v2.1: NVIDIA Open Model License, 117M, 4-speaker cap, NeMo installed from main, RTX 6000 Ada | HF card (primary) | supported | |
| 45 | DiariZen DER rows (AMI-SDM 22.4/15.8/14.0/13.9, VoxConverse 11.3/9.7/9.2/9.1) | README (academic self-report) | supported | Correctly rated medium |
| 46 | DiariZen weights CC BY-NC 4.0; installs torch 2.1.1 (cu121); code MIT | README + API (primary) | supported | |

### (c) Code OCR

| # | Claim | Source (rating) | Verdict | Note |
|---|---|---|---|---|
| 47 | MSR '20: Google Drive 95%, ABBYY 93%, GOCR 67%, Tesseract 57%; Tesseract "version 4.0" | NSF PAR PDF (primary, peer-reviewed) | supported | |
| 48 | Nagaonkar et al.: 1,477 frames including code editors; CER EasyOCR 0.5070, RapidOCR 0.4302, GPT-4o 0.2378; hallucinations | arXiv HTML v1 (secondary preprint) | supported | |
| 49 | S3: Paddle 16/20 at 2.00% CER full-frame; Tesseract crops 14/20 at 3.71%; EasyOCR 4.29%; Tesseract full-frame 22.00% | repo spike (primary) | supported | |
| 50 | RapidOCR README quotes; v3.9.0 (2026-06-23) sets PP-OCRv6 det/rec small as default, "only two engines"; v3.10.0 adds "multilingual model routing and licensing metadata"; v3.9.2 TensorRT accuracy check | README + releases (primary) | supported | `config.yaml` at tag v3.10.0 has det/rec `PP-OCRv6` `small` on onnxruntime (cls stays PP-OCRv4 mobile) |
| 51 | PaddleOCR PP-OCRv6 +4.6% det / +5.1% rec, 5.2× CPU; the 3.7.0 "Medium tier" quote | README + release (vendor) | supported | Correctly rated medium |
| 52 | Paddle is "heavier and slower than RapidOCR (S3 measured Paddle CPU full-frame at 16.89 s vs EasyOCR GPU 1.74 s)" | S3 spike | **unsupported** | See findings |
| 53 | Tesseract 5.5.5 (2026-11-26), last commit 2026-11-30, pytesseract 2024-08-16 | GitHub + PyPI (primary) | supported | |
| 54 | doctr / OnnxTR pins and dates | PyPI (primary) | supported | |
| 55 | Surya: client/orchestrator, Rail-M weights (startups under $5M), 689M, H100 | README (primary) | supported | |
| 56 | transformers v5.25.0 includes `florence2`, `got_ocr2` and `paddleocr_vl`; Florence-2 judged weak in the open-questions register | source @ tag + repo (primary) | supported | |
| 57 | EasyOCR: last release 2024-09-24, 546 open issues/PRs, last commit is the #1464 readme-dead-link merge | GitHub (primary) | supported | |

Shortlist claim (not counted separately, but **weak**): RapidOCR "could replace EasyOCR's torch in gpu-ocr, which would end the whisperx/gpu-ocr conflict". See finding 3.

## Findings for the producer

1. **Unsupported: "heavier and slower than RapidOCR (S3 measured Paddle CPU full-frame at 16.89 s vs EasyOCR GPU 1.74 s)".** The figures compare Paddle on **CPU** against EasyOCR on **GPU**, not against RapidOCR, which S3 never ran. S3 also disclaims this use: "Engines ran concurrently, cold/warm behavior and configurations differ; these are observations, not a speed ranking." **Fix:** drop the speed comparison, or say "S3 recorded Paddle CPU 16.89 s vs EasyOCR GPU 1.74 s for four full frames, explicitly not a speed ranking; RapidOCR speed is unmeasured". The recommendation (Paddle as the reference implementation) does not depend on this claim.
2. **Weak: FA-Bench "authors are independent of the Whisper vendors".** The abstract page lists names only (Wei Chu et al.). **Fix:** check the affiliations in the PDF, or drop the independence claim and call it a third-party preprint.
3. **Weak and internally inconsistent: RapidOCR "could replace EasyOCR's torch in gpu-ocr … would end the whisperx/gpu-ocr conflict".** The same file advises putting ONNX-GPU engines "in a separate worker environment, or run them on CPU" because of the `onnxruntime`/`onnxruntime-gpu` overlap with faster-whisper. Nothing tests whether whisperx would then co-resolve with the base lock (its `huggingface-hub<1.0.0` cap still conflicts with any hub ≥1 requirement). **Fix:** run `uv pip compile` on base + `whisperx==3.8.6` + `rapidocr` + `onnxruntime-gpu` without easyocr, and make the shortlist cell agree with the onnxruntime note.
4. **Weak (labelled, untested):** `onnxruntime`/`onnxruntime-gpu` provider confusion (#17), Qwen3-ForcedAligner fitting in 8 GB (#27), and sherpa diarization accuracy relative to pyannote 3.1 (#43). The author labelled each one correctly. They become supported only after a spike measures them.
5. **Currency note (not scored):** PyPI `paddlex` 3.8.0 was published 2026-12-02, the day of the research. `paddleocr` 3.7.0 pins `paddlex<3.8.0`, so the cited pins still hold, but a PaddleOCR 3.8 is probably close. Check again before the Paddle spike.

## Currency

Metadata was fetched again the same day (2026-12-02) and matches. Vendor benchmarks carry their own dates (pyannote "last updated in 2025-09"; Qwen README of 2026-01/06) and are correctly rated medium. The MSR '20 study is correctly flagged as describing Tesseract 4.0 only.
