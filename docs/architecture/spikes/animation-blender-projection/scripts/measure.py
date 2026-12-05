"""Locked-camera match and coverage per move. Usage: measure.py PAINTING OUTDIR"""

import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image

paint = np.asarray(Image.open(sys.argv[1]).convert("RGB"), float)
out = Path(sys.argv[2])
locked = np.asarray(Image.open(out / "beauty_locked.png").convert("RGB"), float)
d = np.abs(locked - paint).mean(2)
res = {
    "locked_vs_painting": {
        "mean_abs_255": round(float(d.mean()), 3),
        "p99_abs_255": round(float(np.percentile(d, 99)), 2),
        "max_abs_255": round(float(d.max()), 1),
        "pixels_over_10": round(float((d > 10).mean() * 100), 3),
    }
}
Image.fromarray(np.clip(d * 8, 0, 255).astype(np.uint8)).save(
    out / "locked_diff_x8.png"
)
cov = {}
for f in sorted(out.glob("cover_*.png")):
    c = np.asarray(Image.open(f).convert("RGB"), float) / 255
    hole = c[..., 2] < 0.05
    smear = (c[..., 0] > 0.5) & ~hole
    fill = (c[..., 1] > 0.5) & ~hole & ~smear
    cov[f.stem[6:]] = {
        "smear_pct": round(smear.mean() * 100, 2),
        "revealed_fill_pct": round(fill.mean() * 100, 2),
        "hole_pct": round(hole.mean() * 100, 2),
    }
res["coverage"] = cov
(out / "metrics.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
