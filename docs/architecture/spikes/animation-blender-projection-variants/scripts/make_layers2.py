"""Ticket 71 layers: doors (as ticket 54) plus the chair, with fills.
Usage: make_layers2.py PAINTING OUTDIR"""

import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

src, out = sys.argv[1], Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
im = Image.open(src).convert("RGB")
W, H = im.size
a = np.asarray(im, float)
lum = np.asarray(im.convert("L"), float)
POLYS = {
    "door_r": [(691, 275), (960, 270), (960, 935), (686, 929)],
    "door_l": [(259, 277), (319, 300), (319, 822), (266, 897)],
}
WALL_BASE_Y = 810  # image row where the back wall meets the floor near the chair


def poly_mask(poly):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    return np.asarray(m) > 0


def grow(m, px):
    return (
        np.asarray(
            Image.fromarray((m * 255).astype(np.uint8)).filter(
                ImageFilter.MaxFilter(2 * px + 1)
            )
        )
        > 0
    )


def shrink(m, px):
    return (
        np.asarray(
            Image.fromarray((m * 255).astype(np.uint8)).filter(
                ImageFilter.MinFilter(2 * px + 1)
            )
        )
        > 0
    )


# chair: dark against the light wall above the base line, darker than the floor below it
chair = np.zeros((H, W), bool)
ys, xs = slice(620, 872), slice(0, 128)
region = lum[ys, xs]
rows = np.arange(620, 872)[:, None]
chair[ys, xs] = np.where(rows < WALL_BASE_Y, region < 115, region < 50)
# below the wall base only the four leg ends count; elsewhere it is floor and shadow
legs = np.zeros(W, bool)
for x0, x1 in ((22, 42), (84, 104), (106, 124)):
    legs[x0:x1] = True
chair[WALL_BASE_Y:, ~legs] = False
chair = shrink(grow(chair, 2), 2)  # close pinholes
chair = grow(shrink(chair, 1), 1)  # drop specks


def fill(base, hole, inside, direction):
    """Row-wise ping-pong mirror of the 40 px beside each hole run (left or right)."""
    L, outp = 40, base.copy()
    for y in range(H):
        xs_ = np.flatnonzero(hole[y])
        if not len(xs_):
            continue
        for r in np.split(xs_, np.flatnonzero(np.diff(xs_) > 1) + 1):
            for x in r:
                if direction == "left":
                    k = (x - r[0]) % (2 * L)
                    sx = r[0] - 1 - (k if k < L else 2 * L - 1 - k)
                else:
                    k = (r[-1] - x) % (2 * L)
                    sx = r[-1] + 1 + (k if k < L else 2 * L - 1 - k)
                outp[y, x] = base[y, min(max(sx, 0), W - 1)]
    return np.where(inside[..., None], outp, base)


masks = {k: poly_mask(p) for k, p in POLYS.items()}
masks["chair"] = chair
for k, m in masks.items():
    Image.fromarray(np.dstack([a, m * 255.0]).astype(np.uint8), "RGBA").save(
        out / f"{k}.png"
    )
doors_in = grow(masks["door_r"] | masks["door_l"], 1)
bg = fill(a, grow(masks["door_r"] | masks["door_l"], 8), doors_in, "left")
Image.fromarray(bg.astype(np.uint8)).save(out / "bg_base.png")
Image.fromarray((doors_in * 255).astype(np.uint8)).save(out / "fill_base.png")
chair_in = grow(chair, 2)
bgc = fill(bg, grow(chair, 10), chair_in, "right")
Image.fromarray(bgc.astype(np.uint8)).save(out / "bg_chair.png")
Image.fromarray(((doors_in | chair_in) * 255).astype(np.uint8)).save(
    out / "fill_chair.png"
)
reveal = np.median(a[400:700, 523:532].reshape(-1, 3), axis=0)
json.dump(
    {
        "polys": POLYS,
        "chair_px": int(chair.sum()),
        "reveal_rgb": reveal.tolist(),
        "wall_base_y": WALL_BASE_Y,
    },
    open(out / "layers.json", "w"),
    indent=1,
)
print("chair px", int(chair.sum()), "reveal rgb", reveal)
