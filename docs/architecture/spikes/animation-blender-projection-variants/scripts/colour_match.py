"""Match per-channel mean and spread of LaMa-generated pixels to the painted pixels
within BAND px of them (LaMa drifts cool and flat on big holes). In place.
Usage: colour_match.py SURF_DIR"""

import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

d = Path(sys.argv[1])
BAND = 120
pairs = []
for v in ("base", "chair"):
    pairs += [
        (f"lama_{v}.png", f"padcls_{v}.png"),
        (f"floorlama_{v}.png", f"floorlamacls_{v}.png"),
        (f"walllama_{v}.png", f"wallcls_{v}.png"),
    ]
for img_name, cls_name in pairs:
    a = np.asarray(Image.open(d / img_name).convert("RGB"), float)
    synth = np.asarray(Image.open(d / cls_name))[..., 2] > 127
    # cheap dilation: repeat a moderate max filter
    m = Image.fromarray((synth * 255).astype(np.uint8))
    for _ in range(BAND // 15):
        m = m.filter(ImageFilter.MaxFilter(31))
    ring = (np.asarray(m) > 127) & ~synth
    out = a.copy()
    for c in range(3):
        s, r = a[..., c][synth], a[..., c][ring]
        out[..., c][synth] = (s - s.mean()) / max(s.std(), 1e-6) * r.std() + r.mean()
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(d / img_name)
    print(
        img_name,
        "synth mean",
        a[synth].mean(0).round(1),
        "->",
        out[synth].mean(0).round(1),
        "ring",
        a[ring].mean(0).round(1),
    )
