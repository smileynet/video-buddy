"""Render three 4 s stand-in clips for the G3 checklist trial (ticket 56).

variant good:     anticipation, eased arc hop, volume-preserving squash/stretch,
                  lagging tail, blinks, static camera, eyes look along travel.
variant glide:    constant-speed straight slide, skating feet, rigid tail,
                  no anticipation.
variant pushin:   the good hop, plus an unmotivated camera push-in, pupils
                  locked on the lens, and body volume swelling in the air.
"""

from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

W, H, FPS, N = 640, 360, 24, 96
FLOOR = 290
X0, X1 = 150.0, 470.0


def smooth(t: float) -> float:
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def hop_state(f: int) -> dict:
    """Body centre, squash factor (sy; sx = 1/sy keeps area), velocity."""
    if f < 14:  # hold
        return {"x": X0, "y": 0.0, "sy": 1.0}
    if f < 26:  # anticipation crouch
        k = smooth((f - 14) / 12)
        return {"x": X0 - 8 * k, "y": 0.0, "sy": 1 - 0.32 * k}
    if f < 50:  # airborne: arc, stretch early, ease toward apex
        t = (f - 26) / 24
        x = X0 - 8 + (X1 - X0 + 8) * t
        y = 4 * 110 * t * (1 - t)
        sy = 1 + 0.28 * (1 - abs(2 * t - 1)) * (1 if t < 0.5 else 0.4)
        return {"x": x, "y": y, "sy": sy}
    if f < 58:  # landing squash
        k = math.sin(math.pi * (f - 50) / 8)
        return {"x": X1, "y": 0.0, "sy": 1 - 0.3 * k}
    if f < 68:  # small overshoot settle
        k = (f - 58) / 10
        return {"x": X1, "y": 0.0, "sy": 1 + 0.06 * math.sin(math.pi * k) * (1 - k)}
    return {"x": X1, "y": 0.0, "sy": 1.0}


def glide_state(f: int) -> dict:
    return {"x": X0 + (X1 - X0) * f / (N - 1), "y": 0.0, "sy": 1.0}


def render(variant: str, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    tail_angle, tail_vel = 150.0, 0.0
    prev_x, prev_y = X0, 0.0
    for f in range(N):
        s = glide_state(f) if variant == "glide" else hop_state(f)
        vx = s["x"] - prev_x
        prev_x = s["x"]
        # Tail angle in degrees from +x (screen up is positive). It follows a
        # damped spring toward a target pushed by velocity (lag), or is fixed
        # for the glide variant (lockstep).
        if variant == "glide":
            tail_angle = 150.0
        else:
            vy = s["y"] - prev_y
            target = 150.0 + 2.2 * vx - 2.5 * vy
            tail_vel += (target - tail_angle) * 0.2
            tail_vel *= 0.75
            tail_angle += tail_vel
        prev_y = s["y"]

        swell = 1.0
        if variant == "pushin" and 26 <= f < 58:
            swell = 1 + 0.3 * math.sin(math.pi * (f - 26) / 32)

        img = Image.new("RGB", (W, H), (236, 232, 222))
        d = ImageDraw.Draw(img)
        d.rectangle([0, FLOOR, W, H], fill=(196, 186, 168))
        d.rectangle([420, 60, 540, 170], outline=(120, 110, 100), width=4)
        d.line([480, 60, 480, 170], fill=(120, 110, 100), width=3)
        d.line([420, 115, 540, 115], fill=(120, 110, 100), width=3)
        d.rectangle([60, 110, 130, 160], outline=(140, 120, 100), width=3)

        sy = s["sy"]
        sx = 1 / sy
        bw, bh = 46 * sx * swell, 46 * sy * swell
        cx = s["x"]
        base = FLOOR - s["y"]
        cy = base - bh - 10

        # feet: step (planted, alternate) for hop variants; skate for glide
        for side in (-1, 1):
            fx = cx + side * 16 * sx
            if variant != "glide" and s["y"] > 0:
                fy = base - 2
            else:
                fy = base
            d.ellipse([fx - 10, fy - 8, fx + 10, fy + 2], fill=(70, 60, 80))

        # tail from back of body, bending further along its length
        tx, ty = cx - bw * 0.8, cy + bh * 0.2
        pts = [(tx, ty)]
        for i in range(4):
            a = math.radians(tail_angle + (tail_angle - 150.0) * 0.5 * i)
            tx, ty = tx + 15 * math.cos(a), ty - 15 * math.sin(a)
            pts.append((tx, ty))
        d.line(pts, fill=(70, 60, 80), width=7, joint="curve")

        d.ellipse([cx - bw, cy - bh, cx + bw, cy + bh], fill=(232, 120, 80))

        blink = variant != "glide" and (f in (8, 9) or f in (80, 81))
        for side in (-1, 1):
            ex, ey = cx + 14 + side * 12 * sx, cy - 10 * sy
            if blink:
                d.line([ex - 7, ey, ex + 7, ey], fill=(30, 30, 30), width=3)
                continue
            d.ellipse([ex - 8, ey - 9, ex + 8, ey + 9], fill=(255, 255, 255))
            if variant == "pushin":
                px, py = ex, ey + 1  # centred pupils: staring into the lens
            else:
                px, py = ex + 4, ey + 1  # looking along the direction of travel
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(20, 20, 20))

        if variant == "pushin":
            z = 1 + 0.35 * f / (N - 1)
            cw, ch = W / z, H / z
            left, top = (W - cw) / 2 + 40 * (z - 1), (H - ch) / 2
            img = img.crop((left, top, left + cw, top + ch)).resize((W, H))

        img.save(out_dir / f"f_{f:03d}.png")


def main() -> None:
    root = Path(sys.argv[1])
    names = {"good": sys.argv[2], "glide": sys.argv[3], "pushin": sys.argv[4]}
    for variant, name in names.items():
        frames = root / "frames" / variant
        render(variant, frames)
        subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-framerate",
                str(FPS),
                "-i",
                str(frames / "f_%03d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "18",
                str(root / "clips" / f"{name}.mp4"),
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
