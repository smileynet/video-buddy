"""Step 1 adaptation: cut the two doors to transparent layers and roughly fill
the background behind them (push-pull fill, not a paint-over).
Usage: make_layers.py PAINTING OUTDIR"""

import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

src, out = sys.argv[1], Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
im = Image.open(src).convert("RGB")
W, H = im.size
POLYS = {  # hand-read corners in painting pixels
    "door_r": [(691, 275), (960, 270), (960, 935), (686, 929)],
    "door_l": [(259, 277), (319, 300), (319, 822), (266, 897)],
}


def mask(poly, grow=0):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    if grow:
        m = m.filter(ImageFilter.MaxFilter(2 * grow + 1))
    return np.asarray(m) > 0


a = np.asarray(im, float)
hole = np.zeros((H, W), bool)
inside = np.zeros((H, W), bool)
for k, p in POLYS.items():
    m = mask(p)
    Image.fromarray(np.dstack([a, m * 255.0]).astype(np.uint8), "RGBA").save(
        out / f"{k}.png"
    )
    hole |= mask(p, grow=8)  # mirror source starts clear of the door's edge
    inside |= mask(p, grow=1)  # but only pixels under the door are replaced
# row-wise ping-pong mirror of the 40 px just left of each hole run: keeps the
# wall's and floor's horizontal structure; a rough stand-in for painting in.
L = 40
bg = a.copy()
for y in range(H):
    xs = np.flatnonzero(hole[y])
    if not len(xs):
        continue
    runs = np.split(xs, np.flatnonzero(np.diff(xs) > 1) + 1)
    for r in runs:
        x0 = r[0]
        for x in r:
            k = (x - x0) % (2 * L)
            src_x = x0 - 1 - (k if k < L else 2 * L - 1 - k)
            bg[y, x] = a[y, max(src_x, 0)]
bg = np.where(inside[..., None], bg, a)
Image.fromarray(bg.astype(np.uint8)).save(out / "bg.png")
Image.fromarray((inside * 255).astype(np.uint8)).save(out / "fillmask.png")
json.dump(
    {"polys": POLYS, "fill_px": int(inside.sum()), "image": [W, H]},
    open(out / "layers.json", "w"),
    indent=1,
)
print("fill pixels", int(inside.sum()), "of", W * H)
