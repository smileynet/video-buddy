# OCR spike: RapidOCR (PP-OCRv6) against EasyOCR and Tesseract

Date: 2026-12-05. Ticket 63. **Verdict: adopt RapidOCR as the full-frame OCR candidate to replace EasyOCR, CPU first. Retain Tesseract for supplied crops. Reject RapidOCR for tight crops.** Integration itself belongs to ticket 62 (worker layout) and ticket 28 (integration review). This spike changes no production code.

## Fixture and protocol

- **Fixture:** the frozen S3 set from [s3-ocr-results.md](s3-ocr-results.md), extracted unchanged from commit `4df4a8d` (`docs/architecture/spikes/real-video-ocr`). It has 30 hand-labelled single-line regions from two real videos: 10 for tuning and 20 held out (350 normalised reference characters), across four held-out frames.
- **Fixture check:** all 39 image hashes in `frozen-hashes.json` match. `cases.json` matches once its line endings are converted back to CRLF; it was hashed on a Windows checkout.
- **Protocol (S3's, unchanged):**
  - Pick a configuration on the tuning split only, then freeze it in [rapidocr-selection.json](ocr-rapidocr/rapidocr-selection.json) before any held-out run.
  - Score held-out crops and full frames by exact lines and Levenshtein edits, with whitespace collapsed.
  - Full-frame association: a detected box belongs to a region when its centre falls inside the region, and boxes are sorted left to right.
- **RapidOCR configuration:**
  - RapidOCR 3.10.0 (Apache-2.0; model weights are Apache-2.0 from Baidu/PaddleOCR) with PP-OCRv6 detection and recognition on ONNX Runtime 1.32.0, text-line orientation classifier off.
  - Tuning grid: crop scale 1 or 2 × model size small or medium.
  - Selected: **small, scale 2**, with 5/10 exact and 20 edits. Medium did much worse on tuning (0–1 exact, 76–81 edits) and was about ten times slower on the CPU.
- **Scripts:**
  - [bench_rapidocr.py](ocr-rapidocr/bench_rapidocr.py) runs RapidOCR.
  - EasyOCR was rerun with S3's own `bench.py` and frozen selection in the project `.venv` (torch 2.12 + cu130, cuDNN 9.29).
- **Machine:** Ubuntu, RTX 3070 8 GB, driver 580.196.07, 12 CPU threads.

## Results (held-out, 20 lines)

| Engine | Crop exact | Crop edits / CER | Full-frame exact | Full-frame edits / CER | Empty full-frame | Source |
|---|---|---|---|---|---|---|
| RapidOCR PP-OCRv6 small | 12/20 | 53 / 15.14% | **17/20** | 8 / 2.29% | 0 | this spike |
| EasyOCR 1.7.2 (GPU) | 9/20 | 25 / 7.14% | 13/20 | 15 / 4.29% | 0 | this spike; identical to S3 |
| PaddleOCR 3.7 PP-OCRv5 mobile | 11/20 | 24 / 6.86% | 16/20 | **7 / 2.00%** | 0 | S3 only (Windows) |
| Tesseract 5.4 | **14/20** | **13 / 3.71%** | 10/20 | 77 / 22.00% | 2 | S3 only (Windows) |

**Full frames, the path `frames` actually uses:**
- RapidOCR's three misses:
  - `AUDIO SOURCES` read as `AUDIO SOURCES (×18)`, an adjacent badge inside the region.
  - `print(i)` read as `brint(i)`, the cursor-obstructed case that every engine in S3 also missed.
  - `def __init__` read as `def _init__`.
- RapidOCR and PP-OCRv5 are level within this sample: one line and one edit apart on 20 lines. Both clearly beat EasyOCR.

**Crops:** RapidOCR's detector fails on tight single-line crops.
- Two crops came back empty, `class Reptile:` came back as `•`, and short lines lost characters.
- Tesseract stays the crop engine. It was not rerun here, because it isn't installed on this machine and installing it needs `sudo apt`.

**Harness correction:** the first crop pass sorted boxes by line position first, which reversed fragments within a line (`var audioContext` came out as `audioContext… var`). [rescore_crops.py](ocr-rapidocr/rescore_crops.py) rescored the crops from the saved boxes using S3's left-to-right rule, without rerunning OCR. That moved crops from 10/20 and 69 edits to 12/20 and 53 edits. The first pass is kept in [attempts/](ocr-rapidocr/attempts/). Full-frame scores used the left-to-right rule from the start.

## Cost on this machine

Each figure is from a single run. All engines were run one at a time, never concurrently.

| Engine | 20 crops | 4 full frames | Model load | Peak memory |
|---|---|---|---|---|
| RapidOCR, CPU `onnxruntime` | 20.6 s | 4.2 s | 0.01 s constructor (first-call cost not separated) | 0.79 GB RSS, no GPU |
| RapidOCR, `onnxruntime-gpu` CUDA | 4.9 s | 1.2 s | 0.01 s constructor | 2.3 GB device |
| EasyOCR, torch GPU | 1.1 s | 1.8 s | 3.8 s | 2.0 GB device (1.7 GB allocator) |

- RapidOCR's crop time is dominated by small, varying input shapes (the CUDA provider defaults to an exhaustive cuDNN algorithm search).
- Full frames are the relevant case: about 1 s per 1080p frame on the CPU.

## Environment findings

- **No torch:** RapidOCR doesn't depend on any ONNX Runtime package and uses whichever one is installed. The app lock already has `onnxruntime` 1.26 (through faster-whisper and pymupdf-layout). The CPU path could therefore live in the app environment and drop torch from OCR entirely. Installing that into the app lock wasn't tested here.
- **CPU and GPU runtimes clash:** `onnxruntime` and `onnxruntime-gpu` install into the same `onnxruntime` module folder. With both installed, uninstalling either breaks the import. A GPU path therefore needs its own environment, such as `workers/ocr-gpu/` from ticket 62.
- **Silent CPU fallback:** with pip-installed CUDA libraries, `onnxruntime-gpu` only loads the CUDA provider after `onnxruntime.preload_dlls()`. Without that call, RapidOCR logs a warning and quietly runs on the CPU.
- **Model downloads:** on first use, models are fetched from ModelScope (`modelscope.cn`), pinned to the RapidOCR v3.10.0 tag. Integration should pre-install and hash them, in line with ADR 0004. Files used (first 16 hex characters of SHA-256):
  - `PP-OCRv6_det_small.onnx` `090f04abcd9d9a74`
  - `PP-OCRv6_rec_small.onnx` `6f327246b50388f3`
  - `ch_ppocr_mobile_v2.0_cls_mobile.onnx` `e47acedf663230f8` (downloaded but unused)
- **Project activity** (GitHub, 2026-12-05): RapidAI/RapidOCR has 8,715 stars and was last pushed the same day; Apache-2.0.

## Disposition

- **Adopt** RapidOCR PP-OCRv6 small as the full-frame engine candidate.
  - On the CPU in the app environment, it removes the reason torch is in the app lock.
  - An optional `onnxruntime-gpu` worker (ticket 62) only matters if CPU speed becomes the bottleneck.
- **Retain** Tesseract for supplied crops.
- **Retire** EasyOCR as the default once integration passes review 28. It is less accurate on full frames here and its last release was in 2024.

**Limits** (carried over from S3, plus new ones):
- 20 held-out lines from two English videos and one annotator.
- No motion, blur or occlusion population.
- The RapidOCR vs PP-OCRv5 gap is within noise.
- Tesseract and PaddleOCR figures are from S3's Windows run, not this machine.
- No human correction-time measurement.
