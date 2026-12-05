"""Wider OCR comparison: run one engine over real workspace frames.

EasyOCR mirrors the app (src/video_buddy/frames/ocr.py): English, GPU, default
readtext, detections with confidence <= 0.3 dropped. RapidOCR uses PP-OCRv6
small det+rec on onnxruntime CPU at native resolution, orientation classifier
off, its default text_score 0.5.

Usage: run_frames.py {easyocr,rapidocr} MEDIA_ROOT OUT_JSON VIDEO_ID...
"""

import json
import sys
import time
from pathlib import Path


def boxes_from(raw):
    out = []
    for b, t, c in raw:
        out.append(
            {
                "box": [
                    float(min(p[0] for p in b)),
                    float(min(p[1] for p in b)),
                    float(max(p[0] for p in b)),
                    float(max(p[1] for p in b)),
                ],
                "text": t,
                "confidence": float(c),
            }
        )
    return out


def main():
    engine, media, out_path, ids = (
        sys.argv[1],
        Path(sys.argv[2]),
        Path(sys.argv[3]),
        sys.argv[4:],
    )
    began = time.perf_counter()
    if engine == "easyocr":
        from easyocr import Reader

        reader = Reader(["en"], gpu=True, verbose=False)

        def recognize(path):
            return [d for d in reader.readtext(str(path)) if d[2] > 0.3]
    else:
        from rapidocr import EngineType, ModelType, OCRVersion, RapidOCR

        params = {"Global.use_cls": False, "Global.log_level": "error"}
        for part in ("Det", "Rec"):
            params[f"{part}.engine_type"] = EngineType.ONNXRUNTIME
            params[f"{part}.ocr_version"] = OCRVersion.PPOCRV6
            params[f"{part}.model_type"] = ModelType.SMALL
        model = RapidOCR(params=params)

        def recognize(path):
            r = model(str(path))
            if r.boxes is None:
                return []
            return list(zip(r.boxes.tolist(), r.txts, r.scores, strict=True))

    load = time.perf_counter() - began
    frames = {}
    began = time.perf_counter()
    for vid in ids:
        for path in sorted((media / vid).glob("*.jpg")):
            frames[f"{vid}/{path.name}"] = boxes_from(recognize(path))
    run = time.perf_counter() - began
    out_path.write_text(
        json.dumps(
            {
                "engine": engine,
                "load_seconds": load,
                "run_seconds": run,
                "frames": frames,
            },
            indent=1,
        )
        + "\n"
    )
    print(engine, len(frames), "frames", f"load {load:.1f}s run {run:.1f}s")


main()
