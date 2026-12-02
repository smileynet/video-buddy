"""Summarise every trial run into results.md: tables, Pareto fronts, breadth medians, timings.

Run: python3 analyse.py   (plain Python 3; reads out/b5/*/metrics.json)

Judging rules (reasoning in research-judging.md; reviewed twice by an adversarial critic):
- Distortion: symmetric Dirichlet p95 over the surface, normalised so 1 = no distortion,
  each triangle clipped at 10 and collapsed (zero-area) UV triangles counted at the clip.
- Seams: seam length ÷ √(surface area), as OptCuts measures it.
- Valid: folds ≤ 0.1% of the surface (counted against each island's own orientation),
  unintended overlap < 0.5%, collapsed UVs ≤ 0.1% of the surface, and no UVs outside the 0–1
  square after the shared re-pack (stray placement that one pack fixes isn't a defect). A
  composite is valid only if every part is.
- Mirrored (symmetric) results: distortion, folds and overlap from the unwrapped half, seams
  from the whole model. They halve texture use, so they are shown but ranked separately.
- Fronts: per model, valid results within a distortion bound that no other valid result
  matches or beats on both seams and distortion. Reported at two bounds: 1.025 (PartUV's
  area limit) and 1.25 (a 2:1 stretch). Runs are deterministic (repeats gave identical
  numbers), so no tolerance is applied; near-ties are third-decimal differences.
- Packing: raster coverage at 1024² (overlap counted once), as delivered and after one shared
  re-pack (Average Islands Scale + Pack Islands, Fraction 0.003, gaps of at least 4 px at
  1024²). Re-packing identical islands from different starting layouts varied by up to about
  6 points, so smaller coverage differences are packer noise.
- Times: minimum, median and maximum of five repeats, on a shared, loaded machine.
"""

import ast
import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "b5"
MAIN_ASSETS = ["organic", "hard_surface", "cloth"]
ASSET_LABEL = {
    "organic": "Head",
    "hard_surface": "Crate",
    "cloth": "Cloth",
    "composite": "Composite",
}
OVERLAP_LIMIT = 0.5
FOLD_LIMIT = 0.1  # % of surface area in folded triangles
# Distortion bounds for the Pareto front, on symmetric Dirichlet p95 (normalised so 1 =
# isometric). Papers compare seams at a fixed distortion bound instead of ranking wrecks with
# few seams. For a pure area ratio r this measure is (r + 1/r)/2, so 1.025 matches PartUV's
# r = 1.25 and OptCuts' 4.1/4 (both applied to means, not p95: ours is stricter there); 1.25
# allows a 2:1 stretch. Fronts are reported at both.
STRICT_BOUND = 1.025
DIST_BOUND = 1.25
# Tolerances for ties. Zero: built-in and UVgami runs repeat exactly, so there is no run-to-run
# noise to absorb (an earlier 0.01 tolerance changed which results made the front).
EPS_DIST = 0.0
EPS_SEAMS = 0.0  # relative
DEGENERATE_LIMIT = 0.1  # % of surface area in zero-area UV triangles
# Runs whose UV density is uneven on purpose (importance weights) aren't ranked: every
# distortion measure here counts the intended enlargement as distortion.
UNRANKED = ("smart_slim:80:30:", "slim_weighted:")
# Symmetric workflows share one texture area between halves; ranked apart from full unwraps.
SYMMETRIC = ("mirror_",)
KEEP_TAGS = {None, "composite", "breadth"}
SIDE_TABLES = ("two_layer:", "existing:uvgami_less+")  # reported in their own sections
STALE = []  # runs measured before the current measures; left out
# Auto Unwrap is timed from its interface runs (au_runner.py), not by uv_trial.py.
AU_FILE = HERE / "out" / "interface_timings.json"  # Auto Unwrap and UniV runners
AU_TIMES = json.loads(AU_FILE.read_text()) if AU_FILE.exists() else {}

NAMES = {
    "existing:auto_unwrap": "Auto Unwrap 2 (defaults: Organic)",
    "existing:au_recommended": "Auto Unwrap 2 (engine per model)",
    "existing:au_composite": "Auto Unwrap 2 (defaults)",
    "existing:au_breadth": "Auto Unwrap 2 (defaults)",
    "uvgami": "UVgami Balanced (default)",
    "uvgami:optcuts:balanced:hard": "UVgami Balanced, Hard Surface mode",
    "uvgami:optcuts:less_stretch": "UVgami Less Stretch",
    "uvgami:optcuts:fewer_seams": "UVgami Fewer Seams",
    "uvgami:xatlas": "UVgami xatlas engine",
    "smart_uv": "Smart UV Project 66°",
    "smart_slim": "Smart UV 66° + Minimum Stretch 10",
    "smart_slim:80:30": "Smart UV 80° + Minimum Stretch 30",
    "smart_slim:80:1": "Smart UV 80° + Minimum Stretch 1",
    "smart_slim:80:10": "Smart UV 80° + Minimum Stretch 10",
    "smart_slim:80:100": "Smart UV 80° + Minimum Stretch 100",
    "smart_slim:80:30:1": "Smart UV 80° + Min. Stretch 30, face weight 1",
    "smart_slim:80:30:5": "Smart UV 80° + Min. Stretch 30, face weight 5",
    "boundary_slim:50": "Border only + Minimum Stretch 50",
    "boundary_slim+gridify": "Border only + Min. Stretch + Mio3 Gridify",
    "boundary_slim+rectify": "Border only + Min. Stretch + Mio3 Rectify (all)",
    "smart_uv+gridify+orient": "Smart UV + Mio3 Gridify + Orient",
    "smart_uv+rectify+orient": "Smart UV + Mio3 Rectify (all) + Orient",
    "existing:univ_quadrify": "Base + UniV Quadrify",
    "existing:univ_quadrify_orient": "Base + UniV Quadrify + Orient",
    "mio3_seam": "Mio3 seam rule 50° + Minimum Stretch",
    "smart_mio3_relax": "Smart UV + Mio3 Relax",
    "mirror_smart:80": "Half: Smart UV 80° → Mio3 Virtual Mirror",
    "mirror_uvgami:modifier": "Half: UVgami Less Stretch → Mirror modifier",
    "mirror_uvgami:mio3": "Half: UVgami Less Stretch → Mio3 Virtual Mirror",
    "split_parts:uvgami": "Split by part (head: UVgami Less Stretch)",
    "split_parts:smartslim": "Split by part (all free: Smart UV 80° + Min. Stretch)",
}


def name(method):
    if method in NAMES:
        return NAMES[method]
    if method.startswith("existing:uvgami_less+"):
        steps = method.split("+")[1:]
        return "UVgami Less Stretch + " + " + ".join(
            s.replace("avgpack", "average + pack")
            .replace("pack:", "pack ")
            .replace(":", " ")
            for s in steps
        )
    for prefix, label in (
        ("sharp_abf:", "Sharp-edge seams {}° + Angle Based"),
        ("sharp_slim:", "Sharp-edge seams {}° + Min. Stretch {}"),
        ("slim_weighted:", "Sharp 30° + weighted Min. Stretch, factor {1}"),
    ):
        if method.startswith(prefix):
            return label.format(*method.split(":")[1:])
    if method.startswith("two_layer:"):
        _, uv0, uv1 = method.split(":")
        return f"Two layers: {uv0} + {uv1} lightmap"
    return method


def load_runs():
    runs = []
    for path in sorted(OUT.glob("*/metrics.json")):
        if path.parent.name.endswith(".first") or "__test" in path.parent.name:
            continue
        d = json.loads(path.read_text())
        d["dir"] = path.parent.name
        tag = d.get("tag") or None  # the batch scripts pass an empty tag
        if not (
            tag in KEEP_TAGS or ((tag or "").startswith("t") and tag[1:].isdigit())
        ):
            continue
        current = all(
            "failed" in m or "seam_openness_pct" in m or set(m) == {"seconds"}
            for m in d["assets"].values()
        )
        if current:
            interface = (
                {} if (tag or "").startswith("t") else AU_TIMES.get(d["method"], {})
            )
            for asset, secs in interface.items():
                if asset in d["assets"] and "failed" not in d["assets"][asset]:
                    d["assets"][asset]["seconds"] = secs
            runs.append(d)
        else:
            STALE.append(d["dir"])
    return runs


def judged(m):
    """The measures a result is judged on. For mirrored results, distortion, folds and overlap
    come from the unwrapped half (overlap between halves is deliberate), while seams and
    islands come from the whole model, since halving changes seam length per √area."""
    if "half" not in m:
        return m
    j = dict(m["half"])
    for k in (
        "islands",
        "seam_length_pct",
        "seam_length_per_sqrt_area",
        "seam_openness_pct",
    ):
        j[k] = m.get(k)
    return j


def valid(m):
    if "failed" in m:
        return False
    j = judged(m)
    placed = m.get("repacked", j)  # stray placement outside 0–1 is fixed by one pack
    ok = (
        j.get("folded_area_pct", 0) <= FOLD_LIMIT
        and j.get("degenerate_area_pct", 0) <= DEGENERATE_LIMIT
        and placed.get("triangles_outside_0_1", 0) == 0
        and j.get("overlap_pct_of_covered", 0) < OVERLAP_LIMIT
    )
    return ok and all(valid(pm) for pm in m.get("parts", {}).values())


def beats(b, a):
    """b ε-dominates a on (seams, distortion): no worse beyond tolerance on both, clearly
    better on at least one."""
    (bs, bd), (as_, ad) = b, a
    no_worse = bs <= as_ * (1 + EPS_SEAMS) and bd <= ad + EPS_DIST
    better = bs < as_ * (1 - EPS_SEAMS) or bd < ad - EPS_DIST
    return no_worse and better


def pareto(rows, bound=DIST_BOUND):
    """Valid rows within the distortion bound that no other such row ε-dominates."""
    keys = ("seam_length_per_sqrt_area", "sym_dirichlet_p95")
    rows = [
        (lab, m)
        for lab, m in rows
        if judged(m)["sym_dirichlet_p95"] <= bound and not lab.startswith("~")
    ]
    pts = {lab: tuple(judged(m)[k] for k in keys) for lab, m in rows}
    return [
        lab for lab in pts if not any(beats(pts[o], pts[lab]) for o in pts if o != lab)
    ]


def fmt(v, digits=2, suffix=""):
    if v is None:
        return "–"
    if isinstance(v, str):
        return v
    if isinstance(v, float) and abs(v) >= 1000:
        return f"{v:.2g}{suffix}"
    return f"{v:.{digits}f}{suffix}" if isinstance(v, float) else f"{v}{suffix}"


def gap(m):
    g = m.get("min_island_gap_px_1024")
    return g if isinstance(g, str) else fmt(g)


COLUMNS = [
    ("Islands", lambda m: fmt(judged(m)["islands"])),
    ("Seams /√area", lambda m: fmt(judged(m)["seam_length_per_sqrt_area"], 1)),
    ("Seam openness %", lambda m: fmt(judged(m).get("seam_openness_pct"), 1)),
    ("Sym. Dirichlet p95", lambda m: fmt(judged(m)["sym_dirichlet_p95"], 3)),
    ("Conformal p95", lambda m: fmt(judged(m)["conformal_p95"], 2)),
    (
        "In-island badly scaled %",
        lambda m: fmt(judged(m)["within_island_badly_scaled_pct"], 1),
    ),
    ("Density CV", lambda m: fmt(judged(m)["texel_density_cv"], 3)),
    (
        "Folds (area %)",
        lambda m: (
            f"{judged(m)['folded_triangles']} ({fmt(judged(m)['folded_area_pct'], 3)})"
        ),
    ),
    ("Degenerate %", lambda m: fmt(judged(m).get("degenerate_area_pct"), 2)),
    ("Outside 0–1", lambda m: fmt(judged(m).get("triangles_outside_0_1"))),
    ("Overlap %", lambda m: fmt(judged(m)["overlap_pct_of_covered"], 2)),
    ("Coverage %", lambda m: fmt(m["raster_coverage_pct"], 0)),
    ("Re-packed %", lambda m: fmt(m["repacked"]["raster_coverage_pct"], 0)),
    ("Gap px", gap),
    ("Time s", lambda m: fmt(m.get("seconds"), 1)),
]


def table(rows, front):
    head = "| Setup | " + " | ".join(c for c, _ in COLUMNS) + " |"
    sep = "| --- " * (len(COLUMNS) + 1) + "|"
    lines = [head, sep]
    for label, m in rows:
        if "failed" in m:
            lines.append(
                f"| {label} | failed: {m['failed'][:80]} |" + " |" * (len(COLUMNS) - 1)
            )
            continue
        mark = (
            " **(front)**" if label in front else ("" if valid(m) else " *(invalid)*")
        )
        if label.startswith("~"):
            label = label[1:] + " *(uneven density by design; not ranked)*"
        elif label.startswith("^"):
            label = (
                label[1:]
                + " *(symmetric: halves share texture; ranked among symmetric setups)*"
            )
        lines.append(
            f"| {label}{mark} | " + " | ".join(f(m) for _, f in COLUMNS) + " |"
        )
    return "\n".join(lines)


def section_main(runs, out):
    for asset in MAIN_ASSETS:
        rows = []
        for r in runs:
            if (
                r.get("tag")
                or asset not in r["assets"]
                or r["method"].startswith(SIDE_TABLES)
            ):
                continue
            label = name(r["method"])
            if r["method"].startswith(UNRANKED):
                label = "~" + label  # shown, not ranked
            elif r["method"].startswith(SYMMETRIC):
                label = "^" + label  # ranked among symmetric workflows only
            rows.append((label, r["assets"][asset]))
        rows.sort(key=lambda x: x[0].lstrip("~"))
        ok = [(lab, m) for lab, m in rows if valid(m) and not lab.startswith("^")]
        front = pareto(ok)
        strict = pareto(ok, STRICT_BOUND)
        sym = [(lab, m) for lab, m in rows if valid(m) and lab.startswith("^")]
        front += pareto(sym)
        out.append(f"### {ASSET_LABEL[asset]}\n")
        out.append(
            f"Front (valid, p95 ≤ {DIST_BOUND}; fewest seams per √area against least distortion;"
            f" ties within {EPS_DIST} p95 or {EPS_SEAMS:.0%} seams): "
            + (
                "; ".join(
                    f.lstrip("^") + (" (symmetric)" if f.startswith("^") else "")
                    for f in front
                )
                or "none"
            )
            + ".\n"
        )
        out.append(
            f"Strict front (p95 ≤ {STRICT_BOUND}): "
            + ("; ".join(strict) or "none")
            + ".\n"
        )
        out.append(table(rows, front) + "\n")


def section_packing(runs, out):
    """S6: UVgami Less Stretch's own islands, packed several ways (distortion is unchanged)."""
    rows = [
        r
        for r in runs
        if r["method"] == "uvgami:optcuts:less_stretch" and not r.get("tag")
    ]
    rows += sorted(
        (r for r in runs if r["method"].startswith("existing:uvgami_less+")),
        key=lambda r: r["method"],
    )
    if not rows:
        return
    out.append("### UVgami Less Stretch, packed differently (S6)\n")
    out.append(
        "| Setup | Model | Islands | Seams /√area | Sym. Dirichlet p95 | Valid | Coverage % | Gap px @1024 | Hull fill % |"
    )
    out.append("| --- " * 9 + "|")
    for r in rows:
        for a in MAIN_ASSETS:
            m = r["assets"].get(a)
            if not m or "failed" in m:
                continue
            label = (
                "as delivered"
                if r["method"] == "uvgami:optcuts:less_stretch"
                else name(r["method"])
            )
            out.append(
                f"| {label} | {ASSET_LABEL[a]} | {fmt(m['islands'])} | {fmt(m['seam_length_per_sqrt_area'], 1)}"
                f" | {fmt(m['sym_dirichlet_p95'], 3)} | {'yes' if valid(m) else 'no'}"
                f" | {fmt(m['raster_coverage_pct'], 0)} | {gap(m)} | {fmt(m.get('island_hull_fill_pct'), 0)} |"
            )
    out.append("")


def section_composite(runs, out):
    rows = []
    for r in runs:
        m = r["assets"].get("composite")
        if m and r.get("tag") in (None, "composite") and set(m) != {"seconds"}:
            rows.append((name(r["method"]), m))
    if not rows:
        return
    rows.sort(key=lambda x: x[0])
    out.append("### Composite (head + crate + cloth as one object)\n")
    head = "| Setup | Part | Islands | Seams /√area | Sym. Dirichlet p95 | Folds | Overlap % | Part density |"
    out.append(head)
    out.append("| --- " * 8 + "|")
    for label, m in rows:
        if "failed" in m:
            out.append(f"| {label} | failed: {m['failed'][:80]} |||||||")
            continue
        for part, pm in m.get("parts", {}).items():
            flag = "" if valid(pm) else " *(invalid)*"
            out.append(
                f"| {label} | {part}{flag} | {fmt(pm['islands'])} | {fmt(pm['seam_length_per_sqrt_area'], 1)}"
                f" | {fmt(pm['sym_dirichlet_p95'], 3)} | {fmt(pm['folded_triangles'])}"
                f" | {fmt(pm['overlap_pct_of_covered'], 2)} | {fmt(m['part_density'].get(part), 3)} |"
            )
        out.append(
            f"| {label} | **whole**{'' if valid(m) else ' *(invalid)*'} | {fmt(m['islands'])} | {fmt(m['seam_length_per_sqrt_area'], 1)}"
            f" | {fmt(m['sym_dirichlet_p95'], 3)} | {fmt(m['folded_triangles'])}"
            f" | {fmt(m['overlap_pct_of_covered'], 2)} | max/min {fmt(m.get('part_density_max_over_min'), 2)};"
            f" coverage {fmt(m['raster_coverage_pct'], 0)}%, {fmt(m.get('seconds'), 1)} s |"
        )
    out.append("")


def section_lightmap(runs, out):
    rows = [(r, a, m) for r in runs for a, m in r["assets"].items() if "lightmap" in m]
    failed = [
        (r, a, m)
        for r in runs
        if r["method"].startswith("two_layer:")
        for a, m in r["assets"].items()
        if "failed" in m
    ]
    if not rows and not failed:
        return
    single = {
        a: m
        for r in runs
        if r["method"] == "uvgami:optcuts:less_stretch" and not r.get("tag")
        for a, m in r["assets"].items()
    }
    out.append("### Two UV layers: texture layer (UV0) and lightmap checks\n")
    out.append(
        "UV0 is compared with the same unwrap run on its own; the lightmap layer must have no"
        " overlap, no folds and gaps of at least 4 px. The baked ambient occlusion is a"
        " smoke test only: at these gaps bleed can't show, so no bleed measure is claimed.\n"
    )
    out.append(
        "| Setup | Model | UV0 valid | UV0 p95 (alone) | Lightmap valid | Lightmap islands | Overlap % | Folds | Gap px @1024 | Coverage % | Faces | Bake s | glTF sets |"
    )
    out.append("| --- " * 13 + "|")
    for r, a, m in sorted(rows, key=lambda x: (x[0]["method"], x[1])):
        lm = m["lightmap"]
        alone = (
            single.get(a, {}).get("sym_dirichlet_p95")
            if "uvgami" in r["method"]
            else None
        )
        out.append(
            f"| {name(r['method'])} | {ASSET_LABEL.get(a, a)} | {'yes' if valid(m) else '**no**'}"
            f" | {fmt(m['sym_dirichlet_p95'], 3)} ({fmt(alone, 3)})"
            f" | {'yes' if valid(lm) else '**no**'} | {fmt(lm['islands'])}"
            f" | {fmt(lm['overlap_pct_of_covered'], 2)} | {fmt(lm['folded_triangles'])} | {gap(lm)}"
            f" | {fmt(lm['raster_coverage_pct'], 0)} | {fmt(m['faces'])}"
            f" | {fmt(lm.get('bake', {}).get('bake_seconds'), 0)} | {', '.join(lm.get('gltf_texcoords', []))} |"
        )
    for r, a, m in failed:
        out.append(
            f"| {name(r['method'])} | {ASSET_LABEL.get(a, a)} | failed: {m['failed'][:90]} |"
            + " |" * 10
        )
    out.append("")


def breadth_kinds():
    """Model -> kind, read from make_breadth.py (which needs Blender, so isn't imported)."""
    tree = ast.parse((HERE / "make_breadth.py").read_text())
    node = next(
        n
        for n in tree.body
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "KINDS"
    )
    return {k.replace("-", "_"): v for k, v in ast.literal_eval(node.value).items()}


def section_breadth(runs, out):
    rows = [r for r in runs if r.get("tag") == "breadth"]
    if not rows:
        return
    kinds = breadth_kinds()
    models = sorted({a for r in rows for a in r["assets"]})
    out.append("### Breadth check: 14 common test models\n")
    out.append(
        'Medians across models of each kind, over valid results only; failures and invalid results are counted separately. "flat" models are 2D meshes (z = 0) kept as a sanity check.\n'
    )
    out.append(
        "| Setup | Kind | Models | Failed | Invalid | Islands | Seams /√area | Sym. Dirichlet p95 | Re-packed % | Front (p95 ≤ 1.25) | Front (p95 ≤ 1.025) |"
    )
    out.append("| --- " * 11 + "|")
    fronts, strict_fronts = {}, {}
    for model in models:
        ok = [
            (name(r["method"]), r["assets"][model])
            for r in rows
            if model in r["assets"] and valid(r["assets"][model])
        ]
        fronts[model] = set(pareto(ok)) if ok else set()
        strict_fronts[model] = set(pareto(ok, STRICT_BOUND)) if ok else set()
    for r in sorted(rows, key=lambda x: name(x["method"])):
        for kind in ("organic", "hard", "smooth", "flat"):
            ms = {a: m for a, m in r["assets"].items() if kinds.get(a) == kind}
            if not ms:
                continue
            failed = sum(1 for m in ms.values() if "failed" in m)
            ran = [m for m in ms.values() if "failed" not in m]
            invalid = sum(1 for m in ran if not valid(m))
            good = [m for m in ran if valid(m)]  # medians over valid results only

            def med(k, sub=None, good=good):
                vals = [
                    (m[sub] if sub else m)[k]
                    for m in good
                    if (m[sub] if sub else m).get(k) is not None
                ]
                return statistics.median(vals) if vals else None

            on_front = sum(1 for a in ms if name(r["method"]) in fronts.get(a, set()))
            on_strict = sum(
                1 for a in ms if name(r["method"]) in strict_fronts.get(a, set())
            )
            out.append(
                f"| {name(r['method'])} | {kind} | {len(ms)} | {failed} | {invalid} | {fmt(med('islands'), 0)}"
                f" | {fmt(med('seam_length_per_sqrt_area'), 1)} | {fmt(med('sym_dirichlet_p95'), 3)}"
                f" | {fmt(med('raster_coverage_pct', 'repacked'), 0)} | {on_front}/{len(ms)} | {on_strict}/{len(ms)} |"
            )
    out.append("")


def section_timing(runs, out):
    groups = {}
    for r in runs:
        tag = r.get("tag") or ""
        if not tag.startswith("t") or not tag[1:].isdigit():
            continue
        for a, m in r["assets"].items():
            if "seconds" in m:
                groups.setdefault((r["method"], a), []).append(
                    (m["seconds"], r["load_average"][0])
                )
    if not groups:
        return
    out.append("### Timing repeats\n")
    out.append("| Setup | Model | Runs | Min s | Median s | Max s | Load (1 min) |")
    out.append("| --- " * 7 + "|")
    for (method, a), vals in sorted(
        groups.items(), key=lambda x: (name(x[0][0]), x[0][1])
    ):
        secs = [v for v, _ in vals]
        loads = [lv for _, lv in vals]
        out.append(
            f"| {name(method)} | {ASSET_LABEL.get(a, a)} | {len(secs)} | {min(secs):.2f} | {statistics.median(secs):.2f}"
            f" | {max(secs):.2f} | {min(loads):.0f}–{max(loads):.0f} |"
        )
    out.append("")


def main():
    runs = load_runs()
    out = [
        "# Trial results (generated by analyse.py)\n",
        (
            "Do not edit by hand. Measures are defined in [uv_metrics.py](uv_metrics.py); judging rules"
            " are in the docstring of [analyse.py](analyse.py) and the reasoning in"
            " [research-judging.md](research-judging.md).\n"
        ),
        (
            "Key: **(front)** = on the Pareto front for that model at p95 ≤ 1.25 (no other valid"
            " result matches or beats it on both seams and distortion); *(invalid)* = folds over"
            f" {FOLD_LIMIT}% of the surface, over {OVERLAP_LIMIT}% unintended overlap, collapsed UVs"
            f" over {DEGENERATE_LIMIT}%, or UVs outside 0–1 after the shared re-pack. Mirrored"
            " setups take distortion, folds and overlap from the unwrapped half and seams from the"
            " whole model, and are ranked among themselves. Coverage = share of the 0–1 square"
            " covered at 1024² (overlap counted once); differences under about 6 points are packer"
            " noise. Gap = smallest gap between two islands in pixels at 1024².\n"
        ),
        "## Stand-in models\n",
    ]
    section_main(runs, out)
    out.append("## Combinations\n")
    section_packing(runs, out)
    section_composite(runs, out)
    section_lightmap(runs, out)
    out.append("## Breadth and timing\n")
    section_breadth(runs, out)
    section_timing(runs, out)
    if STALE:
        out.append(
            "Left out (measured with older measures): " + ", ".join(STALE) + "\n"
        )
    (HERE / "results.md").write_text("\n".join(out) + "\n")
    print("wrote", HERE / "results.md", f"({len(runs)} runs)")


if __name__ == "__main__":
    main()
