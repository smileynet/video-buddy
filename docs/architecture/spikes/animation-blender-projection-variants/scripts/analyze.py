"""Ticket 71: summarise the variant runs.
Usage: analyze.py PAINTING OUT52 OUT45 RESULT_JSON"""

import itertools
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

paint = np.asarray(Image.open(sys.argv[1]).convert("RGB"), float)
o52, o45, dst = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
GROUPS = {
    "small": ["orbit_-4", "orbit_+4", "small_6deg_push0.92", "dolly_15pct"],
    "medium": ["orbit_-8", "orbit_+8", "truck_right_0.5m", "crane_up_0.4m"],
    "large": ["orbit_-15", "orbit_+15", "dolly_30pct", "large_35deg_push0.80"],
}
run = json.load(open(o52 / "run_5.2.5.json"))
FACTORS = run["factors"]


def locked_err(d):
    b = np.asarray(Image.open(d / "beauty_locked.png").convert("RGB"), float)
    diff = np.abs(b - paint).mean(2)
    return round(float(diff.mean()), 3), round(float((diff > 10).mean() * 100), 3)


rows = []
for d in sorted(o52.iterdir()):
    mj = d / "metrics.json"
    if not mj.exists():
        continue
    m = json.load(open(mj))
    c = m["config"]
    if c.get("extra", "none") != "none":
        continue
    r = {"id": d.name, **{k: c[k] for k in FACTORS}, "seconds": m["seconds"]}
    r["locked_mean"], r["locked_over10"] = locked_err(d)
    for g, mv in GROUPS.items():
        for k in ("broken", "smear", "hole", "stretch", "fill", "synth"):
            r[f"{g}_{k}"] = round(float(np.mean([m["moves"][x][k] for x in mv])), 3)
    r["moves"] = m["moves"]
    rows.append(r)

# main effects: mean over every other factor
effects = {}
for f, levels in FACTORS.items():
    effects[f] = {}
    for lv in levels:
        sel = [r for r in rows if r[f] == lv]
        effects[f][lv] = {
            k: round(float(np.mean([r[k] for r in sel])), 3)
            for k in (
                "locked_mean",
                "small_broken",
                "medium_broken",
                "large_broken",
                "medium_smear",
                "medium_hole",
                "medium_stretch",
                "medium_fill",
                "medium_synth",
            )
        }
        effects[f][lv]["n"] = len(sel)

# two-way: surface x chair, surface x door on medium broken
twoway = {}
for fa, fb in (
    ("surf", "chair"),
    ("surf", "door"),
    ("door", "leaf"),
    ("reveal", "door"),
):
    twoway[f"{fa}x{fb}"] = {
        f"{a}|{b}": round(
            float(
                np.mean([r["medium_broken"] for r in rows if r[fa] == a and r[fb] == b])
            ),
            3,
        )
        for a, b in itertools.product(FACTORS[fa], FACTORS[fb])
    }

ranked = sorted(rows, key=lambda r: (r["medium_broken"], r["locked_mean"]))
base = next(r for r in rows if r["id"] == "card-floor-none-wall-proj")

# normal-map checks: on/off pairs
nm = {}
for kind in ("nm_spec", "nm_lit"):
    on, off = (
        o52 / f"slab-fit-flat-fold-flat-{kind}",
        o52 / f"slab-fit-flat-fold-flat-{kind}_off",
    )
    ref = o52 / "slab-fit-flat-fold-flat"
    if not (on / "metrics.json").exists():
        continue
    per = {}
    for mv in ("locked", "orbit_+8", "orbit_-15", "dolly_30pct"):
        ext = "png" if mv == "locked" else "jpg"
        a = np.asarray(Image.open(on / f"beauty_{mv}.{ext}").convert("RGB"), float)
        b = np.asarray(Image.open(off / f"beauty_{mv}.{ext}").convert("RGB"), float)
        e = np.asarray(Image.open(ref / f"beauty_{mv}.{ext}").convert("RGB"), float)
        per[mv] = {
            "normal_map_effect_mean": round(float(np.abs(a - b).mean()), 3),
            "normal_map_effect_px_over10_pct": round(
                float((np.abs(a - b).mean(2) > 10).mean() * 100), 3
            ),
            "vs_emission_mean": round(float(np.abs(a - e).mean()), 3),
        }
    a = np.asarray(Image.open(on / "beauty_locked.png").convert("RGB"), float)
    per["locked_vs_painting"] = round(float(np.abs(a - paint).mean()), 3)
    nm[kind] = per

# version parity
parity = {}
for d in sorted(o45.iterdir()) if o45.exists() else []:
    if (
        not (d / "metrics.json").exists()
        or not (o52 / d.name / "metrics.json").exists()
    ):
        continue
    m45, m52 = (
        json.load(open(d / "metrics.json")),
        json.load(open(o52 / d.name / "metrics.json")),
    )
    dm = max(
        abs(m45["moves"][mv][k] - m52["moves"][mv][k])
        for mv in m45["moves"]
        for k in m45["moves"][mv]
    )
    a = np.asarray(Image.open(d / "beauty_locked.png").convert("RGB"), float)
    b = np.asarray(Image.open(o52 / d.name / "beauty_locked.png").convert("RGB"), float)
    parity[d.name] = {
        "max_metric_diff_pct_points": round(dm, 3),
        "locked_render_max_abs": float(np.abs(a - b).max()),
        "locked_render_mean_abs": round(float(np.abs(a - b).mean()), 4),
    }

out = {
    "n_configs": len(rows),
    "groups": GROUPS,
    "effects": effects,
    "twoway": twoway,
    "baseline": base,
    "ranked": [{k: v for k, v in r.items() if k != "moves"} for r in ranked],
    "best": ranked[0],
    "normal_maps": nm,
    "parity": parity,
    "geometry": run["geometry"],
    "seconds_total": round(sum(r["seconds"] for r in rows), 1),
}
dst.write_text(json.dumps(out, indent=1))
print("configs", len(rows), "total render s", out["seconds_total"])
print("baseline medium broken", base["medium_broken"], "locked", base["locked_mean"])
for r in ranked[:12]:
    print(
        f"{r['id']:34s} small {r['small_broken']:6.2f} med {r['medium_broken']:6.2f} large {r['large_broken']:6.2f} locked {r['locked_mean']:5.2f} fill {r['medium_fill']:5.2f} synth {r['medium_synth']:5.2f}"
    )
for f, e in effects.items():
    print(
        f,
        {
            lv: (
                v["locked_mean"],
                v["small_broken"],
                v["medium_broken"],
                v["large_broken"],
            )
            for lv, v in e.items()
        },
    )
print("normal maps", json.dumps(nm))
print("parity", json.dumps(parity))
