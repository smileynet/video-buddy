"""Ticket 71: extended textures for the floor and walls.

For each background layer (bg_base: doors cut; bg_chair: doors and chair cut):
  pad_*   canvas padded by mirror reflection (naive outpainting)
  lama_*  canvas padded by LaMa ONNX, progressively in 512 px windows at half resolution
  floor_*, wall_*  unwarped (rectified) flats of the floor and back wall, extended
                   procedurally: floorboards repeat by their measured period, the wall
                   mirrors about the painting's edges
Class images: G = rough fill behind a cut-out, B = synthesized (not from the painting).
Usage: build_surfaces.py LAYERS_DIR LAMA_ONNX OUT_DIR
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

LAY, LAMA, OUT = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
# Camera from the imported .fspy (continuous pixel coords, y down): eye at (0,0,EYE)
# looking along +Y; values from the ticket 54 import log.
F, CX, CY, EYE = 575 / np.tan(np.radians(25)), 457.8279, 483.0877, 1.6
W, H = 960, 1150
D = (
    EYE * F / (815 + 0.5 - CY)
)  # back-wall base row 815 -> depth (matches Blender's 5.935)
ZCEIL = EYE + CY * D / F  # wall height covered by the painting's top edge
PAD_X, PAD_Y = 480, 360
FLOOR = dict(x0=-6.0, x1=6.0, y0=0.2, y1=D, texel=0.004)
WALL = dict(x0=-6.0, x1=6.0, z0=0.0, z1=ZCEIL, texel=0.004)


def bilinear(img, x, y):
    """Sample img (H,W,C) at continuous coords; returns values and an inside mask."""
    xi, yi = x - 0.5, y - 0.5
    inside = (xi >= 0) & (yi >= 0) & (xi <= img.shape[1] - 1) & (yi <= img.shape[0] - 1)
    xi = np.clip(xi, 0, img.shape[1] - 1.001)
    yi = np.clip(yi, 0, img.shape[0] - 1.001)
    x0, y0 = np.floor(xi).astype(int), np.floor(yi).astype(int)
    fx, fy = (xi - x0)[..., None], (yi - y0)[..., None]
    v = (
        img[y0, x0] * (1 - fx) * (1 - fy)
        + img[y0, x0 + 1] * fx * (1 - fy)
        + img[y0 + 1, x0] * (1 - fx) * fy
        + img[y0 + 1, x0 + 1] * fx * fy
    )
    return v, inside


def save(arr, name):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(OUT / name)


def cls_image(fill, synth):
    c = np.zeros(fill.shape + (3,))
    c[..., 1] = fill * 255
    c[..., 2] = synth * 255
    return c


def pingpong(i, lo, hi):
    """Reflect integer index i into [lo, hi] (inclusive) repeatedly."""
    n = hi - lo
    k = np.mod(i - lo, 2 * n)
    return lo + np.where(k <= n, k, 2 * n - k)


def pingpong_f(x, lo, hi):
    """Reflect float coordinate x into [lo, hi] repeatedly."""
    n = hi - lo
    k = np.mod(x - lo, 2 * n)
    return lo + np.where(k <= n, k, 2 * n - k)


def run_lama(sess, img, known, scale=2):
    """Progressive outpainting at 1/scale resolution in 512 px windows."""
    small = np.asarray(
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize(
            (img.shape[1] // scale, img.shape[0] // scale), Image.LANCZOS
        ),
        float,
    )
    k = (
        np.asarray(
            Image.fromarray((known * 255).astype(np.uint8)).resize(
                (small.shape[1], small.shape[0]), Image.NEAREST
            )
        )
        > 127
    )
    h, w = k.shape
    step = 192

    def starts(n):
        return sorted(set(list(range(0, n - 512, step)) + [n - 512]))

    wins = [(y, x) for y in starts(h) for x in starts(w)]
    for _ in range(8):
        todo = [(y, x) for y, x in wins if not k[y : y + 512, x : x + 512].all()]
        if not todo:
            break
        # most-known windows first, so fills grow outward from the painting
        todo.sort(key=lambda yx: -k[yx[0] : yx[0] + 512, yx[1] : yx[1] + 512].mean())
        for y, x in todo:
            kw = k[y : y + 512, x : x + 512]
            if kw.all() or kw.mean() < 0.25:
                continue
            im = small[y : y + 512, x : x + 512] / 255.0
            m = (~kw).astype(np.float32)
            inp = (im * (1 - m[..., None])).transpose(2, 0, 1)[None].astype(np.float32)
            out = sess.run(None, {"image": inp, "mask": m[None, None]})[0][0].transpose(
                1, 2, 0
            )
            out = out if out.max() > 2 else out * 255
            small[y : y + 512, x : x + 512] = np.where(
                kw[..., None], small[y : y + 512, x : x + 512], out
            )
            k[y : y + 512, x : x + 512] = True
    up = np.asarray(
        Image.fromarray(np.clip(small, 0, 255).astype(np.uint8)).resize(
            (img.shape[1], img.shape[0]), Image.BICUBIC
        ),
        float,
    )
    return np.where(known[..., None], img, up), bool(k.all())


meta = {
    "D": D,
    "ZCEIL": ZCEIL,
    "F": F,
    "CX": CX,
    "CY": CY,
    "PAD": [PAD_X, PAD_Y],
    "FLOOR": FLOOR,
    "WALL": WALL,
}
import onnxruntime as ort  # noqa: E402

sess = ort.InferenceSession(LAMA, providers=["CPUExecutionProvider"])
for v in ("base", "chair"):
    bg = np.asarray(Image.open(LAY / f"bg_{v}.png").convert("RGB"), float)
    fill = np.asarray(Image.open(LAY / f"fill_{v}.png")) > 127
    # padded canvases
    pad = np.pad(bg, ((PAD_Y, PAD_Y), (PAD_X, PAD_X), (0, 0)), mode="reflect")
    known = np.zeros(pad.shape[:2], bool)
    known[PAD_Y : PAD_Y + H, PAD_X : PAD_X + W] = True
    pfill = np.zeros_like(known)
    pfill[PAD_Y : PAD_Y + H, PAD_X : PAD_X + W] = fill
    save(pad, f"pad_{v}.png")
    save(cls_image(pfill, ~known), f"padcls_{v}.png")
    lama, complete = run_lama(sess, pad * known[..., None], known)
    save(lama, f"lama_{v}.png")
    meta[f"lama_complete_{v}"] = complete

    # floor flat
    nx = int(round((FLOOR["x1"] - FLOOR["x0"]) / FLOOR["texel"]))
    ny = int(round((FLOOR["y1"] - FLOOR["y0"]) / FLOOR["texel"]))
    X = FLOOR["x0"] + (np.arange(nx) + 0.5) * FLOOR["texel"]
    Y = FLOOR["y0"] + (np.arange(ny) + 0.5) * FLOOR["texel"]
    XX, YY = np.meshgrid(X, Y[::-1])  # row 0 = far edge (texture top = +Y)
    px, py = CX + F * XX / YY, CY + F * EYE / YY
    tex, ok = bilinear(bg, px, py)
    ff, _ = bilinear(fill[..., None].astype(float), px, py)
    ffill = (ff[..., 0] > 0.5) & ok
    src_r, src_c = np.indices(ok.shape)
    # 1) along the boards (+Y) for the near floor the painting never shows
    for c in range(ok.shape[1]):
        col = np.flatnonzero(ok[:, c])
        if len(col):
            lo, hi = col.min(), col.max()
            band_lo = max(
                lo, hi - int(0.6 / FLOOR["texel"])
            )  # nearest 60 cm the painting shows
            rows = np.arange(ok.shape[0])
            bad = rows > hi
            src_r[bad, c] = pingpong(rows[bad], band_lo, hi) if hi > band_lo else hi
    ok1 = ok.copy()
    for c in range(ok.shape[1]):
        col = np.flatnonzero(ok[:, c])
        if len(col):
            ok1[col.max() :, c] = True
    # 2) across the boards (X) by whole plank periods
    for r in range(ok.shape[0]):
        valid = np.flatnonzero(ok1[r])
        if not len(valid):
            continue
        lo, hi = valid.min(), valid.max()
        cols = np.arange(ok.shape[1])
        bad = ~ok1[r]
        band = int(1.0 / FLOOR["texel"])  # mirror the outermost metre of visible floor
        target = np.where(
            cols < lo,
            pingpong(cols, lo, min(hi, lo + band)),
            pingpong(cols, max(lo, hi - band), hi),
        )
        src_c[r, bad] = target[bad]
        src_r[r, bad] = src_r[r, target[bad]]
    ftex = tex[src_r, src_c]
    fcls = cls_image(ffill[src_r, src_c], ~ok)
    save(ftex, f"floor_{v}.png")
    save(fcls, f"floorcls_{v}.png")
    flama, done = run_lama(sess, tex * ok[..., None], ok, scale=2)
    save(flama, f"floorlama_{v}.png")
    save(cls_image(ffill, ~ok), f"floorlamacls_{v}.png")
    meta[f"floorlama_complete_{v}"] = done

    # back wall flat
    nx = int(round((WALL["x1"] - WALL["x0"]) / WALL["texel"]))
    nz = int(round((WALL["z1"] - WALL["z0"]) / WALL["texel"]))
    X = WALL["x0"] + (np.arange(nx) + 0.5) * WALL["texel"]
    Z = WALL["z0"] + (np.arange(nz) + 0.5) * WALL["texel"]
    XX, ZZ = np.meshgrid(X, Z[::-1])
    px, py = CX + F * XX / D, CY - F * (ZZ - EYE) / D
    xl, xr = 0.5, W - 0.5
    # mirror only a 0.5 m band at each edge, so doorways and frames aren't repeated
    band = 0.5 * F / D
    pxm = np.where(
        px < xl,
        pingpong_f(px, xl, xl + band),
        np.where(px > xr, pingpong_f(px, xr - band, xr), px),
    )
    pxm = np.clip(pxm, xl, xr)
    wtex, ok = bilinear(bg, pxm, py)
    wf, _ = bilinear(fill[..., None].astype(float), pxm, py)
    synth = (px < xl) | (px > xr)
    save(wtex, f"wall_{v}.png")
    save(cls_image(wf[..., 0] > 0.5, synth), f"wallcls_{v}.png")
    wlama, done = run_lama(sess, wtex * ~synth[..., None], ~synth, scale=1)
    save(wlama, f"walllama_{v}.png")
    meta[f"walllama_complete_{v}"] = done
    meta[f"ceiling_rgb_{v}"] = bg[:6].reshape(-1, 3).mean(0).tolist()
    meta[f"floor_src_fraction_{v}"] = float(ok.mean())

# floorboard normal map in floor-flat space: shallow V-grooves at the seams
# board width from the ticket 54 seam fits: seams 0.78, 0.51, 0.29 m apart -> ~0.26 m boards
BOARD_M = 0.26
meta["board_width_m"] = BOARD_M
period_px = BOARD_M / FLOOR["texel"]
nx = int(round((FLOOR["x1"] - FLOOR["x0"]) / FLOOR["texel"]))
ny = int(round((FLOOR["y1"] - FLOOR["y0"]) / FLOOR["texel"]))
phase = np.mod(np.arange(nx), period_px) / period_px
slope = np.where(phase < 0.04, -1, np.where(phase > 0.96, 1, 0)) * 0.6
nrm = np.zeros((ny, nx, 3))
nrm[..., 0] = slope[None, :]
nrm[..., 2] = 1
nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
save((nrm * 0.5 + 0.5) * 255, "floor_normal.png")
json.dump(meta, open(OUT / "surfaces.json", "w"), indent=1)
print(json.dumps(meta, indent=1))
