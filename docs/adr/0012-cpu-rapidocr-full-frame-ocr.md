# 0012 — Full-frame OCR is CPU RapidOCR in the base install

**Context.** ADR 0010 kept EasyOCR behind the `[gpu-ocr]` extra, with remote EasyOCR and local Tesseract as fallbacks. EasyOCR needed a CUDA GPU, pulled torch and cuDNN into the lock (ticket 67 needed a cuDNN override just for it), and in two spikes missed most small on-screen UI text:

- Ticket 63, 20 hand-labelled lines: RapidOCR (PP-OCRv6 small, ONNX Runtime) 17/20 exact, 2.29% CER; EasyOCR 13/20, 4.29% ([ocr-rapidocr-results.md](../architecture/spikes/ocr-rapidocr-results.md)).
- 262 frames from ten workspace videos: on the 70% of text regions where the engines disagree, RapidOCR was right on about 5,400 of 8,005 and EasyOCR on about 2,300; EasyOCR missed about 3,670 real text regions ([ocr-rapidocr-wide-results.md](../architecture/spikes/ocr-rapidocr-wide-results.md)).

Alternatives:
1. **Keep EasyOCR, move it into its own GPU worker project** (the original ticket 62 plan).
2. **RapidOCR on the CPU in the base install, EasyOCR removed.**
3. **RapidOCR on the GPU** through `onnxruntime-gpu` in a worker project.

**Decision.** Option 2, decided by the user on 2026-12-05 (ticket 62).

**Why.**
- RapidOCR reads more text more accurately than EasyOCR on these videos.
- It needs no GPU, no torch and no cuDNN, so OCR works on every install and the app lock loses its whole torch stack.
- Its PP-OCRv6 small models ship inside the `rapidocr` wheel, so there is no model download step.
- CPU cost is acceptable: about 1.2 s per frame, against 0.64 s for EasyOCR on an RTX 3070, or 25–50 s for a typical 20–40 frame video.
- Option 1 keeps the weaker engine and adds a worker environment to maintain. Option 3 adds a separate environment for a speedup the frame counts don't need; `onnxruntime` and `onnxruntime-gpu` can't share an environment.

**Implications.**
- `rapidocr` and `onnxruntime` are base dependencies. The `[gpu-ocr]` extra, the `easyocr-en` model selector and the cuDNN override are gone.
- `--engine` takes `rapidocr` or `tesseract`. Tesseract (`[ocr-cpu]`) stays as the fallback and for the blank-frame retry; ticket 63 found RapidOCR weak on tight crops.
- RapidOCR's boxes scoring under 0.6 or with no letter or digit are dropped. On the labelled sample this cleared 5 of 6 junk regions, emptied none of 49 real-text regions and removed 1 of 32,757 characters that both engines agreed on. The threshold was chosen on that same sample, with no held-out check.
- Remote OCR is retired: SSH backends no longer take an `easyocr` capability, `backends deploy` no longer copies an OCR worker, and `frames` has no `--backend` option. A remote GPU running the weaker engine had nothing to offer over local RapidOCR.
- faster-whisper's GPU detection uses CTranslate2, not torch. GPU transcription was checked on the RTX 3070 after torch was removed.
- This supersedes ADR 0010's OCR half. Whisper stays in the base install.
