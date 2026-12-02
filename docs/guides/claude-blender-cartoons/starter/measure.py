"""Measure stills (mean RGB, mean luma, 99th-percentile luma) and compare with a reference range.

    blender -b -P measure.py -- --save-reference ref.json  good_1.png good_2.png ...
    blender -b -P measure.py -- --reference ref.json       out/shot_*.png
Without either flag it only prints the numbers. Exit status 1 when a still falls outside the range.
"""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cartoon

args = cartoon.script_args()
mode, ref_path = None, None
if args and args[0] in ("--reference", "--save-reference"):
    mode, ref_path, args = args[0], Path(args[1]), args[2:]
if not args:
    sys.exit("give one or more image paths")


def stats(path):
    rgb = cartoon.read_rgb(path)
    luma = rgb[:, :, 0] * 0.299 + rgb[:, :, 1] * 0.587 + rgb[:, :, 2] * 0.114
    return {
        "mean_r": float(rgb[:, :, 0].mean()),
        "mean_g": float(rgb[:, :, 1].mean()),
        "mean_b": float(rgb[:, :, 2].mean()),
        "mean_luma": float(luma.mean()),
        "p99_luma": float(np.percentile(luma, 99)),
    }


results = {p: stats(p) for p in args}
for p, s in results.items():
    print(f"STATS {p}: " + ", ".join(f"{k} {v:.1f}" for k, v in s.items()))

if mode == "--save-reference":
    keys = next(iter(results.values())).keys()
    ref = {
        k: [min(r[k] for r in results.values()), max(r[k] for r in results.values())]
        for k in keys
    }
    ref_path.write_text(json.dumps(ref, indent=2) + "\n")
    print(f"REFERENCE {ref_path} from {len(results)} stills")
elif mode == "--reference":
    ref, tolerance, failed = json.loads(ref_path.read_text()), 0.05, 0
    for p, s in results.items():
        out = []
        for k, (lo, hi) in ref.items():
            pad = (
                hi - lo
            ) * tolerance + 2.0  # small absolute margin for tiny reference sets
            if not lo - pad <= s[k] <= hi + pad:
                out.append(f"{k} {s[k]:.1f} outside {lo:.1f}-{hi:.1f}")
        failed += bool(out)
        print(f"RANGE {p}: {'; '.join(out) or 'ok'}")
    sys.exit(1 if failed else 0)
