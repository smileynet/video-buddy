"""Ticket 63: RapidOCR (PP-OCRv6, ONNX Runtime) on the frozen S3 OCR fixture.

Same protocol and scoring as S3's bench.py (commit 4df4a8d,
docs/architecture/spikes/real-video-ocr): choose a configuration on the tune
split only, freeze it, then score held-out crops and full frames. Full-frame
association: detected-box centre inside the labelled ROI, then ascending x.

Usage: bench_rapidocr.py FIXTURE_DIR OUT_DIR {tune,heldout} [--cuda]
FIXTURE_DIR is an extracted copy of the S3 real-video-ocr directory.
"""

import argparse
import json
import re
import time
from pathlib import Path

import numpy as np
from PIL import Image
from rapidocr import EngineType, ModelType, OCRVersion, RapidOCR


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, char in enumerate(a):
        nxt = [i + 1]
        for j, other in enumerate(b):
            nxt.append(min(nxt[-1] + 1, row[j + 1] + 1, row[j] + (char != other)))
        row = nxt
    return row[-1]


def score(case, text, **extra):
    expected, text = norm(case["expected"]), norm(text)
    edits = distance(expected, text)
    return {
        "id": case["id"],
        "kind": case["kind"],
        "expected": expected,
        "text": text,
        "exact": expected == text,
        "edits": edits,
        "cer": edits / len(expected),
        "empty": not text,
        **extra,
    }


parser = argparse.ArgumentParser()
parser.add_argument("fixture", type=Path)
parser.add_argument("out", type=Path)
parser.add_argument("phase", choices=["tune", "heldout"])
parser.add_argument("--cuda", action="store_true")
args = parser.parse_args()
cases = json.loads((args.fixture / "cases.json").read_text())
tag = "rapidocr-cuda" if args.cuda else "rapidocr"
if args.cuda:
    import onnxruntime

    # The pip CUDA/cuDNN wheels are not on the loader path; without this the
    # CUDA provider fails to load and RapidOCR silently falls back to CPU.
    onnxruntime.preload_dlls()
selection = args.out / "rapidocr-selection.json"

engines = {}


def engine(size):
    if size not in engines:
        began = time.perf_counter()
        model_type = ModelType(size)
        engines[size] = (
            RapidOCR(
                params={
                    "Global.use_cls": False,
                    "Global.log_level": "warning",
                    "Det.engine_type": EngineType.ONNXRUNTIME,
                    "Det.ocr_version": OCRVersion.PPOCRV6,
                    "Det.model_type": model_type,
                    "Rec.engine_type": EngineType.ONNXRUNTIME,
                    "Rec.ocr_version": OCRVersion.PPOCRV6,
                    "Rec.model_type": model_type,
                    "EngineConfig.onnxruntime.use_cuda": args.cuda,
                }
            ),
            time.perf_counter() - began,
        )
    return engines[size][0]


def recognize(im, size):
    result = engine(size)(np.array(im))
    boxes = []
    if result.boxes is not None:
        for b, t, c in zip(result.boxes, result.txts, result.scores, strict=True):
            boxes.append(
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
    boxes.sort(key=lambda x: (x["box"][1], x["box"][0]))
    return " ".join(x["text"] for x in boxes), boxes


report = {"engine": tag, "phase": args.phase, "cases": [], "frames": []}
choices = [{"scale": s, "model_type": m} for m in ["small", "medium"] for s in [1, 2]]
if args.phase == "heldout":
    choices = [json.loads(selection.read_text())["selected"]]
began = time.perf_counter()
for config in choices:
    engine(config["model_type"])
    for case in cases:
        if case["split"] != args.phase:
            continue
        start = time.perf_counter()
        im = Image.open(args.fixture / case["path"]).convert("RGB")
        if config["scale"] == 2:
            im = im.resize((im.width * 2, im.height * 2), Image.Resampling.LANCZOS)
        prep = time.perf_counter() - start
        start = time.perf_counter()
        text, raw = recognize(im, config["model_type"])
        report["cases"].append(
            score(
                case,
                text,
                config=config,
                preprocessing_seconds=prep,
                ocr_seconds=time.perf_counter() - start,
                raw=raw,
            )
        )
if args.phase == "tune":
    ranked = []
    for config in choices:
        rows = [x for x in report["cases"] if x["config"] == config]
        ranked.append(
            {
                "config": config,
                "exact": sum(x["exact"] for x in rows),
                "edits": sum(x["edits"] for x in rows),
            }
        )
    # Ties go to the smaller scale, then the smaller model.
    ranked.sort(
        key=lambda x: (
            -x["exact"],
            x["edits"],
            x["config"]["scale"],
            x["config"]["model_type"] != "small",
        )
    )
    selection.write_text(
        json.dumps({"selected": ranked[0]["config"], "tuning_rank": ranked}, indent=2)
        + "\n"
    )
else:
    size = choices[0]["model_type"]
    for frame in sorted({x["frame"] for x in cases if x["split"] == "heldout"}):
        im = Image.open(args.fixture / frame).convert("RGB")
        start = time.perf_counter()
        _, raw = recognize(im, size)
        observation = {
            "frame": frame,
            "ocr_seconds": time.perf_counter() - start,
            "raw": raw,
            "regions": [],
        }
        for case in cases:
            if case["frame"] != frame or case["split"] != "heldout":
                continue
            x0, y0, x1, y1 = case["box"]
            selected = [
                x
                for x in raw
                if x0 <= (x["box"][0] + x["box"][2]) / 2 <= x1
                and y0 <= (x["box"][1] + x["box"][3]) / 2 <= y1
            ]
            selected.sort(key=lambda x: x["box"][0])
            observation["regions"].append(
                score(
                    case,
                    " ".join(x["text"] for x in selected),
                    detections=len(selected),
                )
            )
        report["frames"].append(observation)
report["load_seconds"] = {k: v[1] for k, v in engines.items()}
report["run_seconds"] = time.perf_counter() - began
(args.out / f"{tag}-{args.phase}.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({k: v for k, v in report.items() if k not in ["cases", "frames"]}))
