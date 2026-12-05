import sys
import json
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

src, out = sys.argv[1], sys.argv[2]
g = np.asarray(Image.open(src).convert("L").filter(ImageFilter.GaussianBlur(2)), float)
# seed lines: two hand-read points each (x,y) on dark plank seams
seeds = {
    "A": [(250, 1080), (315, 880)],
    "B": [(650, 900), (740, 1090)],
    "C": [(760, 945), (850, 1080)],
    "D": [(525, 900), (550, 1060)],
}
fits = {}
for k, ((x0, y0), (x1, y1)) in seeds.items():
    pts = []
    for y in range(min(y0, y1), max(y0, y1) + 1, 4):
        xe = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
        lo, hi = int(xe - 10), int(xe + 11)
        row = g[y, lo:hi]
        pts.append((lo + int(row.argmin()), y))
    p = np.array(pts, float)
    a, b = np.polyfit(p[:, 1], p[:, 0], 1)  # x = a*y + b
    # one pass of outlier rejection
    r = p[:, 0] - (a * p[:, 1] + b)
    keep = abs(r) < 2.5 * r.std() + 1e-9
    a, b = np.polyfit(p[keep, 1], p[keep, 0], 1)
    fits[k] = {
        "a": a,
        "b": b,
        "n": int(keep.sum()),
        "rms": float(np.sqrt(np.mean((p[keep, 0] - (a * p[keep, 1] + b)) ** 2))),
        "y_range": [min(y0, y1), max(y0, y1)],
    }
# least-squares VP: minimise sum of squared horizontal residuals x - (a y + b)
A = np.array([[1, -f["a"]] for f in fits.values()])
B = np.array([f["b"] for f in fits.values()])
vp, *_ = np.linalg.lstsq(A, B, rcond=None)
res = {k: float(vp[0] - (f["a"] * vp[1] + f["b"])) for k, f in fits.items()}
print(json.dumps({"vp": vp.tolist(), "fits": fits, "x_miss_at_vp": res}, indent=1))
im = Image.open(src).convert("RGB")
d = ImageDraw.Draw(im)
for k, f in fits.items():
    y1 = f["y_range"][1]
    d.line([(f["a"] * y1 + f["b"], y1), (vp[0], vp[1])], fill=(255, 60, 60), width=2)
    d.text((f["a"] * y1 + f["b"] + 4, y1 - 14), k, fill=(255, 255, 0))
d.ellipse([vp[0] - 6, vp[1] - 6, vp[0] + 6, vp[1] + 6], outline=(0, 255, 0), width=2)
im.save(out)
json.dump(
    {"vp": vp.tolist(), "fits": fits},
    open(out.rsplit(".", 1)[0] + ".json", "w"),
    indent=1,
)
