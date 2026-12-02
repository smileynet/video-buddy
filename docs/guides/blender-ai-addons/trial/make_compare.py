"""Build a self-contained compare.html from the trial's metrics.json files and renders.

Images are shrunk to 420 px JPEGs with ffmpeg (into the ignored out/compare_images/)
and embedded as data: URIs, so the page is one file with no external assets.

Run with plain Python 3 from this folder after the trial runs listed in README.md:
    python3 make_compare.py
"""

import base64
import html
import json
import math
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyse  # noqa: E402  judging rules shared with results.md; needs HERE on sys.path

OUT = HERE / "out"

PAID, FREE, BUILTIN, MIO3, UNIV = "paid", "free", "builtin", "mio3", "univ"
COST = {
    PAID: "Paid · $18",
    FREE: "Free · GPL add-on, closed engine",
    BUILTIN: "Free · built in",
    MIO3: "Free · GPL (Mio3 UV) + built in",
    UNIV: "Free · GPL (UniV) + built in",
}


def m(key, dir_, name, sub, tag, group):
    return {
        "key": key,
        "dir": dir_,
        "name": name,
        "sub": sub,
        "tag": tag,
        "group": group,
    }


# Every result folder under out/b5/ shown on the page, grouped as in the tables.
# (key, folder, name, subtitle, cost tag, group)
METHODS = [
    m(*row)
    for row in [
        (
            "au_default",
            "existing_auto_unwrap",
            "Auto Unwrap 2",
            "Organic engine, add-on defaults",
            PAID,
            "Paid add-on",
        ),
        (
            "au_tutorial",
            "existing_au_recommended",
            "Auto Unwrap 2, engine per model",
            "Tutorial's choice: Organic head · Smart UV crate (Parts 1) · Garment cloth",
            PAID,
            "Paid add-on",
        ),
        (
            "uvgami",
            "uvgami",
            "UVgami Balanced",
            "OptCuts engine, default priority, Auto mode",
            FREE,
            "UVgami",
        ),
        (
            "uvgami_hard",
            "uvgami_optcuts_balanced_hard",
            "UVgami Balanced, Hard Surface",
            "Hard Surface mode forced",
            FREE,
            "UVgami",
        ),
        (
            "uvgami_less",
            "uvgami_optcuts_less_stretch",
            "UVgami Less Stretch",
            "OptCuts engine, Less Stretch priority",
            FREE,
            "UVgami",
        ),
        (
            "uvgami_fewer",
            "uvgami_optcuts_fewer_seams",
            "UVgami Fewer Seams",
            "OptCuts engine, Fewer Seams priority",
            FREE,
            "UVgami",
        ),
        (
            "uvgami_xatlas",
            "uvgami_xatlas",
            "UVgami xatlas engine",
            "Fast chart-based engine",
            FREE,
            "UVgami",
        ),
        (
            "smart_uv",
            "smart_uv",
            "Smart UV Project",
            "66°, its own packing",
            BUILTIN,
            "Blender built-ins",
        ),
        (
            "smart_slim",
            "smart_slim",
            "Smart UV + Minimum Stretch",
            "66° cuts, 10 iterations",
            BUILTIN,
            "Blender built-ins",
        ),
        (
            "smart_slim_80_1",
            "smart_slim_80_1",
            "Smart UV 80° + Minimum Stretch",
            "1 iteration",
            BUILTIN,
            "Blender built-ins",
        ),
        (
            "smart_slim_80_10",
            "smart_slim_80_10",
            "Smart UV 80° + Minimum Stretch",
            "10 iterations",
            BUILTIN,
            "Blender built-ins",
        ),
        (
            "smart_slim_80",
            "smart_slim_80_30",
            "Smart UV 80° + Minimum Stretch",
            "30 iterations",
            BUILTIN,
            "Blender built-ins",
        ),
        (
            "smart_slim_80_100",
            "smart_slim_80_100",
            "Smart UV 80° + Minimum Stretch",
            "100 iterations",
            BUILTIN,
            "Blender built-ins",
        ),
        (
            "boundary_slim",
            "boundary_slim_50",
            "Border only + Minimum Stretch",
            "No seams; 50 iterations, Fill Holes",
            BUILTIN,
            "Blender built-ins",
        ),
        (
            "sharp_abf_20",
            "sharp_abf_20",
            "Sharp-edge seams + Angle Based",
            "Seams on edges over 20°",
            BUILTIN,
            "Seams from sharp edges",
        ),
        (
            "sharp_abf_30",
            "sharp_abf_30",
            "Sharp-edge seams + Angle Based",
            "Seams on edges over 30°",
            BUILTIN,
            "Seams from sharp edges",
        ),
        (
            "sharp_abf_45",
            "sharp_abf_45",
            "Sharp-edge seams + Angle Based",
            "Seams on edges over 45°",
            BUILTIN,
            "Seams from sharp edges",
        ),
        (
            "sharp_slim_30_1",
            "sharp_slim_30_1",
            "Sharp-edge seams 30° + Minimum Stretch",
            "1 iteration",
            BUILTIN,
            "Seams from sharp edges",
        ),
        (
            "sharp_slim_30_10",
            "sharp_slim_30_10",
            "Sharp-edge seams 30° + Minimum Stretch",
            "10 iterations",
            BUILTIN,
            "Seams from sharp edges",
        ),
        (
            "sharp_slim_30",
            "sharp_slim_30_30",
            "Sharp-edge seams 30° + Minimum Stretch",
            "30 iterations",
            BUILTIN,
            "Seams from sharp edges",
        ),
        (
            "sharp_slim_30_100",
            "sharp_slim_30_100",
            "Sharp-edge seams 30° + Minimum Stretch",
            "100 iterations",
            BUILTIN,
            "Seams from sharp edges",
        ),
        (
            "sharp_slim_45",
            "sharp_slim_45_30",
            "Sharp-edge seams 45° + Minimum Stretch",
            "30 iterations",
            BUILTIN,
            "Seams from sharp edges",
        ),
        (
            "boundary_gridify",
            "boundary_slim-gridify",
            "Border only + Min. Stretch + Mio3 Gridify",
            "Gridify squares the quad grid, then axis-aligned pack",
            MIO3,
            "Finishing tools",
        ),
        (
            "univ_quad",
            "existing_univ_quadrify",
            "Base + UniV Quadrify",
            "Cloth: border only + Min. Stretch; crate: Smart UV",
            UNIV,
            "Finishing tools",
        ),
        (
            "univ_quad_orient",
            "existing_univ_quadrify_orient",
            "Base + UniV Quadrify + Orient",
            "As above, then UniV Orient",
            UNIV,
            "Finishing tools",
        ),
        (
            "smart_gridify",
            "smart_uv-gridify-orient",
            "Smart UV + Mio3 Gridify + Orient World",
            "Then axis-aligned pack",
            MIO3,
            "Finishing tools",
        ),
        (
            "boundary_rectify",
            "boundary_slim-rectify",
            "Border only + Min. Stretch + Mio3 Rectify",
            "Rectify run on every island at once",
            MIO3,
            "Finishing tools",
        ),
        (
            "smart_rectify",
            "smart_uv-rectify-orient",
            "Smart UV + Mio3 Rectify + Orient World",
            "Rectify run on every island at once",
            MIO3,
            "Finishing tools",
        ),
        (
            "mio3_seam",
            "mio3_seam",
            "Mio3 seam rule + Minimum Stretch",
            "Mark Seam by Angle 50°",
            MIO3,
            "Finishing tools",
        ),
        (
            "mio3_relax",
            "smart_mio3_relax",
            "Smart UV + Mio3 Relax",
            "Relax on every island",
            MIO3,
            "Finishing tools",
        ),
        (
            "mirror_uvgami",
            "mirror_uvgami_modifier",
            "Half: UVgami Less Stretch, Mirror modifier",
            "Both halves share the half's UVs (judged on the half)",
            FREE,
            "Symmetric (head only)",
        ),
        (
            "mirror_uvgami_mio3",
            "mirror_uvgami_mio3",
            "Half: UVgami Less Stretch, Mio3 Virtual Mirror",
            "Virtual Mirror re-unwraps the half (judged on the half)",
            MIO3,
            "Symmetric (head only)",
        ),
        (
            "mirror",
            "mirror_smart_80",
            "Half: Smart UV 80°, Mio3 Virtual Mirror",
            "Judged on the half",
            MIO3,
            "Symmetric (head only)",
        ),
        (
            "smart_slim_w1",
            "smart_slim_80_30_1",
            "Smart UV 80° + Min. Stretch, face weight 1",
            "Uneven density by design: not ranked",
            BUILTIN,
            "Importance weights (head only)",
        ),
        (
            "smart_slim_w5",
            "smart_slim_80_30_5",
            "Smart UV 80° + Min. Stretch, face weight 5",
            "Uneven density by design: not ranked",
            BUILTIN,
            "Importance weights (head only)",
        ),
    ]
]
BY_KEY = {x["key"]: x for x in METHODS}
# Six featured cards per model: the leading option of each kind, plus one instructive failure.
CARDS = {
    "organic": [
        "au_default",
        "uvgami",
        "uvgami_less",
        "uvgami_xatlas",
        "smart_slim_80",
        "mirror_uvgami",
    ],
    "hard_surface": [
        "au_default",
        "uvgami_less",
        "uvgami_xatlas",
        "smart_uv",
        "smart_slim_80",
        "smart_gridify",
    ],
    "cloth": [
        "au_tutorial",
        "uvgami",
        "uvgami_less",
        "smart_uv",
        "boundary_slim",
        "boundary_gridify",
    ],
}
ASSETS = [
    (
        "organic",
        "Head",
        "Subdivided Suzanne, 7,872 faces, closed and curved. Tests organic seam placement.",
    ),
    (
        "hard_surface",
        "Crate",
        "Bevelled box with three boolean holes and a handle, 452 faces. Tests flat faces and holes.",
    ),
    (
        "cloth",
        "Cloth",
        "48×48 grid draped over a sphere, 2,304 faces. An open sheet that could lie flat.",
    ),
]
COLUMNS = [  # key, label, explanation, format
    ("islands", "Islands", "Separate UV pieces", "{:.0f}"),
    (
        "seam_length_per_sqrt_area",
        "Seams",
        "Seam length ÷ √(surface area), as OptCuts measures it; lower means fewer cuts",
        "{:.1f}",
    ),
    (
        "sym_dirichlet_p95",
        "Distortion p95",
        "Symmetric Dirichlet energy, 95th percentile over the surface, normalised so 1 = no distortion; 1.025 ≈ PartUV's limit, 1.25 ≈ a 2:1 stretch",
        "{:.3f}",
    ),
    (
        "conformal_p95",
        "Angle p95",
        "Ratio of the two stretch directions (σ₁/σ₂), 95th percentile; 1 = shapes keep their angles",
        "{:.2f}",
    ),
    (
        "within_island_badly_scaled_pct",
        "Badly scaled",
        "Surface whose area is off by more than √2 (linear texel density off by more than about 19%) within its own island",
        "{:.1f}%",
    ),
    (
        "texel_density_cv",
        "Density spread",
        "How much texel density differs between islands (coefficient of variation); 0 = all islands at the same density",
        "{:.3f}",
    ),
    (
        "folds",
        "Folds",
        "Triangles folded over inside their own island, with their share of the surface",
        "{}",
    ),
    (
        "raster_coverage_pct",
        "Coverage",
        "Share of the 0–1 square covered at 1024² as delivered, overlap counted once",
        "{:.0f}%",
    ),
    (
        "repacked_coverage",
        "Re-packed",
        "Coverage after the same Average Islands Scale + Pack Islands (about 4 px gaps at 1024²) for every result",
        "{:.0f}%",
    ),
    (
        "min_island_gap_px_1024",
        "Gap",
        "Smallest gap between two islands as delivered, in pixels at 1024²; under 2 px bleeds when baking",
        "{} px",
    ),
    (
        "seconds",
        "Time",
        "Unwrap wall time, single run on a shared, loaded machine; see the timing repeats",
        "{}",
    ),
]
CARD_COLUMNS = [
    "islands",
    "seam_length_per_sqrt_area",
    "sym_dirichlet_p95",
    "folds",
    "repacked_coverage",
    "seconds",
]


IMAGES = OUT / "compare_images"
CHECKER_BG = "0xc9d3df"  # light backdrop so the dark checker models read against it
UV_BG = "0x101b2c"


def embedded_image(method, asset, kind):
    """Return a data: URI for a 420 px JPEG of one render, made with ffmpeg."""
    src = OUT / "b5" / method["dir"] / f"{kind}_{asset}.png"
    dst = IMAGES / f"{method['key']}_{asset}_{kind}.jpg"
    if kind == "checker":
        size, bg, chain = (
            "720x720",
            CHECKER_BG,
            "[0][1]overlay,crop=560:560:80:80,scale=420:420",
        )
    else:
        size, bg, chain = "1024x1024", UV_BG, "[0][1]overlay,scale=420:420"
    IMAGES.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c={bg}:s={size}",
            "-i",
            str(src),
            "-filter_complex",
            chain,
            "-frames:v",
            "1",
            "-q:v",
            "7",
            str(dst),
        ],
        check=True,
    )
    return "data:image/jpeg;base64," + base64.b64encode(dst.read_bytes()).decode(
        "ascii"
    )


def load(method):
    """Judged measures per asset (the half's for mirrored results), with display extras."""
    path = OUT / "b5" / method["dir"] / "metrics.json"
    if not path.exists():
        print("missing", path)
        return {}
    data = json.loads(path.read_text())["assets"]
    rows = {}
    for asset, raw in data.items():
        if "failed" in raw:
            continue
        row = dict(analyse.judged(raw))
        row["valid"] = analyse.valid(raw)
        row["repacked_coverage"] = raw["repacked"]["raster_coverage_pct"]
        row["raster_coverage_pct"] = raw["raster_coverage_pct"]
        row["folds"] = f"{row['folded_triangles']} ({row['folded_area_pct']:.2f}%)"
        secs = analyse.AU_TIMES.get(
            "existing:" + method["dir"].removeprefix("existing_"), {}
        )
        row["seconds"] = secs.get(asset, raw.get("seconds"))
        rows[asset] = row
    return rows


def fmt_seconds(v):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "–"
    return f"{v:.2f} s" if v < 1 else f"{v:.0f} s"


def front_keys(metrics, asset):
    """Keys on analyse.py's Pareto front for this asset (valid, distortion-bounded, ε-ties)."""
    rows = [
        (k, analyse_row(m[asset]))
        for k, m in metrics.items()
        if asset in m
        and m[asset]["valid"]
        and not BY_KEY[k]["group"].startswith("Importance")
    ]
    return set(analyse.pareto(rows))


def analyse_row(row):
    return row  # already judged; analyse.judged() leaves rows without "half" unchanged


def _nan(v):
    return v is None or (isinstance(v, float) and math.isnan(v))


def cell(col, fmt, value):
    if col == "seconds":
        return fmt_seconds(value)
    if _nan(value):
        return "–"
    if isinstance(value, str):
        return value if col != "min_island_gap_px_1024" else value + " px"
    return fmt.format(value)


def breadth_html():
    """Breadth-check summary: medians over valid results per model kind, and front counts."""
    e = html.escape
    runs = [r for r in analyse.load_runs() if r.get("tag") == "breadth"]
    kinds = analyse.breadth_kinds()
    models = sorted({a for r in runs for a in r["assets"]})
    fronts, strict = {}, {}
    for model in models:
        ok = [
            (analyse.name(r["method"]), r["assets"][model])
            for r in runs
            if model in r["assets"] and analyse.valid(r["assets"][model])
        ]
        fronts[model] = set(analyse.pareto(ok))
        strict[model] = set(analyse.pareto(ok, analyse.STRICT_BOUND))
    rows = []
    for kind, label in (("organic", "Organic (8)"), ("hard", "Hard surface, CAD (3)")):
        rows.append(
            f'<tr class="group"><th colspan="7" scope="rowgroup">{label}</th></tr>'
        )
        for r in sorted(runs, key=lambda r: analyse.name(r["method"])):
            ms = {a: m for a, m in r["assets"].items() if kinds.get(a) == kind}
            good = [m for m in ms.values() if analyse.valid(m)]
            if not good:
                continue

            def med(k, g=good):
                return statistics.median(m[k] for m in g)

            n = analyse.name(r["method"])
            on = sum(n in fronts[a] for a in ms)
            on_s = sum(n in strict[a] for a in ms)
            rows.append(
                f'<tr><th scope="row">{e(n)}</th><td>{med("islands"):.0f}</td>'
                f"<td>{med('seam_length_per_sqrt_area'):.1f}</td><td>{med('sym_dirichlet_p95'):.3f}</td>"
                f"<td>{len(ms) - len(good)}</td><td>{on}/{len(ms)}</td><td>{on_s}/{len(ms)}</td></tr>"
            )
    head = "".join(
        f'<th scope="col">{h}</th>'
        for h in (
            "Setup",
            "Islands (median)",
            "Seams (median)",
            "Distortion p95 (median)",
            "Invalid or failed",
            "On front, p95 ≤ 1.25",
            "On front, p95 ≤ 1.025",
        )
    )
    return f"""<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>"""


def main():
    metrics = {x["key"]: load(x) for x in METHODS}
    e = html.escape
    sections = []
    for asset, label, blurb in ASSETS:
        cols = COLUMNS
        front = front_keys(metrics, asset)

        def mark(key, front=front, asset=asset):
            if key in front:
                return ' <span class="best">front</span>'
            if not metrics[key][asset]["valid"]:
                return ' <span class="invalid">invalid</span>'
            return ""

        cards = []
        for key in CARDS[asset]:
            x, v = BY_KEY[key], metrics[key][asset]
            stats = "".join(
                f"<div><dt>{e(c[1])}</dt><dd>{cell(c[0], c[3], v.get(c[0]))}</dd></div>"
                for c in cols
                if c[0] in CARD_COLUMNS
            )
            cards.append(f"""<article class="card {x["tag"]}">
<header><h4>{e(x["name"])}{mark(key)}</h4><p class="sub">{e(x["sub"])}</p><p class="cost">{e(COST[x["tag"]])}</p></header>
<figure><img class="checker" src="{embedded_image(x, asset, "checker")}" alt="{e(label)} with a checker texture, unwrapped by {e(x["name"])} ({e(x["sub"])})" width="420" height="420">
<img class="uvmap" src="{embedded_image(x, asset, "uv")}" alt="UV layout of the {e(label.lower())} from {e(x["name"])}: {v["islands"]} islands" width="420" height="420"></figure>
<dl class="stats">{stats}</dl>
</article>""")
        rows, group = [], None
        for x in METHODS:
            if asset not in metrics[x["key"]]:
                continue
            if x["group"] != group:
                group = x["group"]
                rows.append(
                    f'<tr class="group"><th colspan="{len(cols) + 1}" scope="rowgroup">{e(group)}</th></tr>'
                )
            v = metrics[x["key"]][asset]
            tds = "".join(f"<td>{cell(c[0], c[3], v.get(c[0]))}</td>" for c in cols)
            rows.append(
                f'<tr><th scope="row">{e(x["name"])}{mark(x["key"])}<span class="rowsub">{e(x["sub"])}</span></th>{tds}</tr>'
            )
        head = "".join(
            f'<th scope="col"><abbr title="{e(c[2])}">{e(c[1])}</abbr></th>'
            for c in cols
        )
        sections.append(f"""<section class="asset" id="{asset}" aria-labelledby="{asset}-h">
<h2 id="{asset}-h">{e(label)}</h2>
<p class="blurb">{e(blurb)}</p>
{VERDICT[asset]}
<div class="grid">{"".join(cards)}</div>
<details><summary>All {sum(1 for x in METHODS if asset in metrics[x["key"]])} variants for the {e(label.lower())}</summary>
<div class="table-wrap"><table><thead><tr><th scope="col">Method</th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<p class="note">“front”: on the Pareto front for this model — valid, distortion p95 ≤ 1.25, and no other valid result has clearly fewer seams and clearly less distortion (ties within 0.01 and 5%). “invalid”: folds over 0.1% of the surface, over 0.5% unintended overlap, collapsed (zero-area) UVs over 0.1%, or UVs outside the 0–1 square. Mirrored results are judged on the unwrapped half. Lower is better except Coverage, Re-packed and Gap.</p>
</details>
</section>""")

    page = (
        TEMPLATE.replace("{{SECTIONS}}", "\n".join(sections))
        .replace("{{ANALYSIS}}", ANALYSIS.replace("{h}", "2"))
        .replace("{{BREADTH}}", breadth_html())
    )
    (HERE / "compare.html").write_text(page)
    print("wrote", HERE / "compare.html")


VERDICT = {
    "organic": """<p class="asset-verdict"><strong>Verdict:</strong> No single winner: several results sit on the front, trading seams against distortion. UVgami <em>Less Stretch</em> gave 5 islands at distortion 1.040. Smart UV 80° + Minimum Stretch reached the lowest distortion (1.010 at 30 iterations, 1.005 at 100) with 68 islands. On this head Auto Unwrap was reasonable (10 islands, 1.083), but across 8 organic test models it was worst on every one (see the breadth check). For a symmetric head, UVgami on one half plus a plain Mirror modifier gives 6 islands at 1.047 in 3.5 s, with both halves sharing the texture. Mio3 Virtual Mirror re-unwraps the half, and on UVgami's seams that wrecked it. Sharp-edge seams, border-only unwraps, the Mio3 seam rule and Relax all fail here.</p>""",
    "hard_surface": """<p class="asset-verdict"><strong>Verdict:</strong> Most tools do well on a bevelled crate. Auto Unwrap alone is on the front: 12 islands, distortion 1.002, 76% coverage. UVgami's xatlas engine (30 islands, 1.006, 85% coverage) and Smart UV + Minimum Stretch (24 islands, 1.007, 4 tiny folds) are within a hair of it. UVgami Balanced bends flat faces (1.088); <em>Less Stretch</em> fixes most of that (1.017). Smart UV Project alone gives 1.047. Seams from sharp edges fail on bevels and boolean holes, with folds and overlap. Mio3 Gridify + Orient World squares the grid at a small distortion cost (1.171), for trim-sheet work. UniV Quadrify was invalid here: 3% of the surface folded, 8% overlap.</p>""",
    "cloth": """<p class="asset-verdict"><strong>Verdict:</strong> No add-on is needed for an open sheet. Minimum Stretch with no seams, only the open border, gives 1 island, distortion 1.093 and 93% coverage in about 1 s, with 3 tiny folds. Mio3 Gridify or UniV Quadrify on top makes the grid square, removes the folds, lowers distortion to 1.071 and fills 99–100%; both need quad-grid topology. UVgami (8 islands, 1.046) and Auto Unwrap Organic (9 islands, 1.066) are also on the front. Smart UV Project alone breaks the drape into 158 islands with folds. This was tested on one regular quad drape only.</p>""",
}


ANALYSIS = """<section id="tools" aria-labelledby="tools-h">
<h{h} id="tools-h">Strengths, weaknesses and combinations</h{h}>
<p>From the stand-in models, the composite and the 14-model breadth check, after two adversarial reviews. Distortion is symmetric Dirichlet p95 (1 = none). Seams are seam length ÷ √area.</p>
<div class="table-wrap"><table class="tools">
<thead><tr><th scope="col">Tool or technique</th><th scope="col">Strengths</th><th scope="col">Weaknesses</th><th scope="col">Use it when</th></tr></thead>
<tbody>
<tr><th scope="row">Auto Unwrap 2<span class="rowsub">paid, $18</span></th><td>Fewest islands on the crate (12, distortion 1.002) and the best composite coverage (74%). GPL, so it can be scripted for commercial work.</td><td>At its defaults it was worst on all 8 organic test models: median distortion 3.23, often one island with strongly varying texture scale. Its unwrap runs only through the interface. Delivered gaps of 2–3 px are below the 4 px baking guidance.</td><td>Hard-surface models, with a checker render to confirm. For organic models, try its other engines and check the result.</td></tr>
<tr><th scope="row">UVgami, OptCuts engine<span class="rowsub">free; licence restricts scripting</span></th><td><em>Less Stretch</em> was on the organic front for 8 of 8 test models at the 2:1 bound, with about 8 islands. It is the most consistent low-seam organic unwrapper tested, and it is very well maintained.</td><td>Not within the strict 1.025 bound (median 1.038). Balanced, the default, distorts more (1.119). Few large islands pack poorly (43% on the head), and its gaps of 0–1 px are too small to bake. Slow: 36–52 s on the head. A second Blender process on the same profile breaks a running job. <strong>Its engine licence forbids scripted commercial use.</strong></td><td>Hero organic models, run from its panel, then re-packed with gaps.</td></tr>
<tr><th scope="row">UVgami, xatlas engine</th><td>Low distortion everywhere (CAD median 1.005, organic 1.018), 8 s on the head, densest crate pack (85%).</td><td>Many islands (median 82 on organic models). Returns its own mesh, with faces split. Gaps of 1 px. Hung when the mesh carried Smart UV + Minimum Stretch UVs. Same engine licence as UVgami.</td><td>Lightmaps and bakes, and hard-surface models where island count doesn't matter.</td></tr>
<tr><th scope="row">Smart UV Project<span class="rowsub">built in</span></th><td>Instant, with clean gaps (7–12 px). A good first cut.</td><td>Many islands on curved shapes (228 median on organic models). Folds on draped cloth. Distortion 1.05–1.28 on the stand-ins without a follow-up.</td><td>A first cut for Minimum Stretch, trim sheets, or a lightmap layer.</td></tr>
<tr><th scope="row">Minimum Stretch<span class="rowsub">built in</span></th><td>On good cuts it gives the lowest distortion of any free method: Smart UV 80° + Minimum Stretch made the organic front at both bounds on 6 of 8 models. Iterations help on curved shapes (head 1.038 at 10, 1.005 at 100). Importance weights really enlarge the face (×1.23, ×1.50).</td><td>Can't fix bad cuts: with sharp-edge seams on the head nothing changed from 1 to 100 iterations. Leaves the odd tiny fold.</td><td>After Smart UV Project's cuts, or on its own for an open sheet.</td></tr>
<tr><th scope="row">Seams from sharp edges<span class="rowsub">built in</span></th><td>Predictable.</td><td>Fails on smooth and bevelled shapes, with collapsed or folded islands and overlap.</td><td>Only low-poly models with real hard edges and no bevels.</td></tr>
<tr><th scope="row">Mio3 UV<span class="rowsub">free, GPL</span></th><td>Gridify squares a quad sheet (cloth 1.071, no folds, 99%). Gridify + Orient World squares a crate for trim sheets. Runs headless.</td><td>Acts only on UV-selected corners and reports success otherwise. Virtual Mirror re-unwraps the half and needs checking. Rectify on every island and Relax made results worse. No commits in 90 days.</td><td>Finishing quad sheets and trim-sheet layouts.</td></tr>
<tr><th scope="row">UniV<span class="rowsub">free, GPL</span></th><td>Quadrify matched Gridify on the cloth (1.071, 100%). Actively maintained.</td><td>Needs Blender's interface (it won't load in background mode). Quadrify was invalid on the crate (3% folded, 8% overlap).</td><td>The same as Mio3 Gridify, where a quad sheet needs squaring.</td></tr>
</tbody></table></div>
<p><strong>Combinations, all tested:</strong></p>
<ol>
<li><strong>Border only → Minimum Stretch → Gridify or Quadrify:</strong> quad sheets with straight patterns. 1 island, distortion 1.071.</li>
<li><strong>Smart UV 80° → Minimum Stretch (30–100 iterations):</strong> scripted commercial organic work, and baked textures. Lowest distortion, about 70 islands on the head and 200 on scans.</li>
<li><strong>UVgami on a half → plain Mirror modifier:</strong> symmetric models. 6 islands, distortion 1.047, 3.5 s, texture area halved.</li>
<li><strong>Split by part:</strong> mixed assets. 30 islands at distortion 1.036 with even density across parts.</li>
<li><strong>Texture layer + Smart UV or xatlas lightmap layer:</strong> lightmaps. No overlap, wide gaps, and both layers kept in glTF.</li>
<li><strong>Smart UV → Gridify → Orient World:</strong> trim sheets.</li>
<li><strong>UVgami → split the largest island → pack:</strong> head coverage 43% → 62%, but 5 → 32 islands. Only where texture space matters more than seams.</li>
</ol>
<p class="note"><strong>Avoid:</strong> Auto Unwrap's defaults on organic models without checking; sharp-edge seams on bevels; Rectify or Relax on every island; UVgami Fewer Seams; Lightmap Pack on dense meshes; another Blender process on UVgami's profile while it runs.</p>
</section>"""


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>UV unwrap trial: results compared · Video Buddy</title>
<style>
:root{color-scheme:dark;font:16px/1.6 system-ui,sans-serif;color:#dce9fa;background:#091422}
*{box-sizing:border-box}body{margin:0}
header.top,main{max-width:1180px;margin:auto;padding:24px}
main{background:#102136;border:1px solid #324e70;border-radius:14px;padding:28px;margin:12px auto 48px}
h1{font-size:clamp(1.6rem,3.2vw,2.2rem);line-height:1.2;color:#edf5ff;margin:.2em 0 .4em}
h2{font-size:1.35rem;color:#edf5ff;margin:2em 0 .3em;padding-top:12px;border-top:3px solid #6689bc}
h4{margin:0;font-size:1rem;color:#edf5ff}
p{max-width:80ch}
a{color:#87bdff}
a:focus-visible,summary:focus-visible,label:focus-within{outline:3px solid #86c4ff;outline-offset:3px}
.tag{color:#a7bed9;margin:0}
nav{display:flex;gap:14px;flex-wrap:wrap;margin-top:6px}
.lead{font-size:1.08rem;color:#d2e4ff}
.verdicts{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:18px 0}
.verdicts div{background:#152a43;border:1px solid #365575;border-top:4px solid #7da4ff;border-radius:10px;padding:12px 14px}
.verdicts div.v-paid{border-top-color:#e6bd70}.verdicts div.v-free{border-top-color:#6bd2b4}.verdicts div.v-builtin{border-top-color:#8fa8d6}.verdicts div.v-no{border-top-color:#ff9c8f}
.verdicts strong{display:block;color:#edf5ff}
.verdicts p{margin:.3em 0 0;font-size:.92rem}
.view{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin:14px 0;position:sticky;top:0;background:#102136;padding:10px 0;z-index:2;border-bottom:1px solid #2a4363}
.view span{color:#a7bed9;margin-right:4px}
.view label{border:1px solid #4a6a91;border-radius:8px;padding:6px 12px;cursor:pointer;background:#132a45}
.view input{position:absolute;opacity:0}
.view label:has(input:checked){background:#2b5a8f;border-color:#86c4ff;color:#fff;font-weight:600}
.view a{margin-left:auto}
.blurb{color:#b9cde6;margin-top:0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}
.card{background:#132741;border:1px solid #365575;border-radius:12px;padding:12px;display:flex;flex-direction:column}
.card.paid{border-top:4px solid #e6bd70}.card.free{border-top:4px solid #6bd2b4}.card.builtin{border-top:4px solid #8fa8d6}
.card header{min-height:5.4em}
.sub{margin:.15em 0;font-size:.82rem;color:#b2c9e3;line-height:1.35}
.cost{margin:.2em 0 0;font-size:.75rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:#a7bed9}
figure{margin:8px 0;border-radius:8px;overflow:hidden;background:#0b192b}
figure img{display:block;width:100%;height:auto}
.uvmap{display:none}
body:has(#v-uv:checked) .uvmap{display:block}
body:has(#v-uv:checked) .checker{display:none}
.stats{display:grid;grid-template-columns:1fr 1fr;gap:4px 10px;margin:4px 0 0;font-size:.86rem}
.stats div{display:flex;justify-content:space-between;gap:6px;border-bottom:1px solid #24405f;padding:2px 0}
.stats dt{color:#a7bed9}.stats dd{margin:0;text-align:right;color:#edf5ff;font-variant-numeric:tabular-nums}
.best{display:inline-block;font-size:.66rem;font-weight:700;letter-spacing:.05em;text-transform:uppercase;background:#174a3f;color:#c9f3e5;border-radius:4px;padding:0 4px;vertical-align:1px}
details{background:#152a43;border:1px solid #365575;border-radius:10px;padding:12px 14px;margin:16px 0}
summary{cursor:pointer;font-weight:600;color:#bdd9ff}
.table-wrap{overflow:auto}
table{border-collapse:collapse;width:100%;font-size:.88rem;font-variant-numeric:tabular-nums}
th,td{text-align:left;vertical-align:top;padding:8px;border-bottom:1px solid #365575}
thead th{color:#edf5ff}abbr{text-decoration:underline dotted;cursor:help}
.rowsub{display:block;font-weight:400;font-size:.78rem;color:#a7bed9}
.note{font-size:.85rem;color:#a8bdd7}
.asset-verdict{background:#152a43;border:1px solid #365575;border-left:4px solid #6bd2b4;border-radius:8px;padding:12px 16px;max-width:none}
tr.group th{background:#0f2034;color:#bdd9ff;font-size:.8rem;letter-spacing:.04em;text-transform:uppercase;padding-top:14px}
table.which th[scope=row]{color:#edf5ff;min-width:12em}
table.tools th[scope=row]{color:#edf5ff;min-width:10em}table.tools td{min-width:14em}
.card.mio3{border-top:4px solid #c79bff}
.card.univ{border-top:4px solid #e6a0c8}
.invalid{display:inline-block;font-size:.66rem;font-weight:700;letter-spacing:.05em;text-transform:uppercase;background:#4a2027;color:#ffd5dc;border-radius:4px;padding:0 4px;vertical-align:1px;margin-left:4px}
.best{margin-left:4px}
.callout{background:#30281c;border:1px solid #655638;border-left:4px solid #e6bd70;border-radius:8px;padding:12px 16px}
.callout strong:first-child{color:#f0d398}
ul{padding-left:20px}li{max-width:80ch}
code{background:#0b192b;color:#c5e1ff;padding:1px 5px;border-radius:4px}
@media(max-width:700px){main{margin:8px;padding:16px}header.top{padding:16px}.grid{grid-template-columns:1fr 1fr;gap:10px}.card header{min-height:0}.stats{grid-template-columns:1fr}table{min-width:640px}.view a{margin-left:0}}
@media(max-width:420px){.grid{grid-template-columns:1fr}}
</style>
</head>
<body>
<header class="top">
<p class="tag">Video Buddy · UV unwrap trial</p>
<nav aria-label="Page sections"><a href="#which">Which to use when</a><a href="#tools">Strengths and combinations</a><a href="#organic">Head</a><a href="#hard_surface">Crate</a><a href="#cloth">Cloth</a><a href="#breadth">Breadth check</a><a href="#how">How this was measured</a><a href="../guide.html#uv">Back to the guide</a></nav>
</header>
<main>
<h1>Automatic UV unwrapping, compared</h1>
<p class="lead">Thirty-five unwrap setups on a head, a crate and a draped cloth: Blender's built-in tools tuned several ways, UVgami's engines and priorities, Mio3 UV and UniV as finishing passes, and the paid Auto Unwrap 2. Plus a composite of all three, a two-layer lightmap check, and a breadth check on 14 common test models. Each model shows six featured results as checker renders and UV layouts, with every variant in a table below.</p>
<p class="tag">Run 1 December 2026 on Linux with Blender 5.2.5 LTS. Judged by the rules in <a href="#how">How this was measured</a>, after two adversarial reviews. Full tables: <a href="results.md">results.md</a>.</p>

<section id="which" aria-labelledby="which-h">
<h2 id="which-h">Which to use when</h2>
<div class="table-wrap"><table class="which">
<thead><tr><th scope="col">Your model</th><th scope="col">Use</th><th scope="col">Why (measured)</th><th scope="col">Avoid</th></tr></thead>
<tbody>
<tr><th scope="row">Open sheet with one border: cloth panel, flag, decal</th><td>Clear seams, then <em>Minimum Stretch</em> with Fill Holes. Add Mio3 <em>Gridify</em> or UniV <em>Quadrify</em> if patterns must run straight (quad grids only).</td><td>1 island, distortion 1.093, 93% coverage. With Gridify: 1.071, no folds, 99%. Tested on one quad drape.</td><td>Smart UV Project alone (158 islands, folds)</td></tr>
<tr><th scope="row">Organic: character, creature, scan</th><td>UVgami <em>Less Stretch</em> from its panel. For scripted commercial work: Smart UV 80° + Minimum Stretch (30–100 iterations).</td><td>UVgami Less Stretch: front on 8/8 organic test models at the 2:1 bound, about 8 islands, median distortion 1.038. Smart UV + Minimum Stretch: lowest distortion (6/8 at both bounds), about 200 islands.</td><td>Auto Unwrap's defaults (0/8, median 3.23); sharp-edge seams; Mio3 Relax</td></tr>
<tr><th scope="row">Symmetric, tight texture budget</th><td>UVgami on one half, then a plain <em>Mirror</em> modifier.</td><td>6 islands, distortion 1.047, 3.5 s, halves sharing texture.</td><td>Mio3 Virtual Mirror without checking</td></tr>
<tr><th scope="row">Hard surface: bevels, booleans, CAD</th><td>Auto Unwrap, UVgami's xatlas engine or Less Stretch, or Smart UV + Minimum Stretch (free).</td><td>Crate: Auto Unwrap 12 islands at 1.002; xatlas 1.006 and 85% coverage; Smart UV + Minimum Stretch 1.007. On 3 CAD test models xatlas made 3/3 fronts and Auto Unwrap 1/3.</td><td>Sharp-edge seams on bevels; Rectify on everything</td></tr>
<tr><th scope="row">Mixed asset in one object</th><td>Split by material, unwrap each part its own way, pack once.</td><td>30 islands, distortion 1.036, even density.</td><td>Smart UV + Minimum Stretch on the whole object (broke the crate part)</td></tr>
<tr><th scope="row">Trim sheets, tiling textures</th><td>Smart UV Project, then Mio3 <em>Gridify</em> and <em>Orient World</em>.</td><td>Square grid on the crate, distortion 1.171.</td><td>Rectify on everything at once</td></tr>
<tr><th scope="row">Lightmaps and bakes</th><td>A second layer from Smart UV (re-packed with 4 px gaps) or xatlas.</td><td>No overlap or folds, gaps ≥ 15 px, and both layers kept in glTF.</td><td>Lightmap Pack on dense meshes; baking with the 0–3 px gaps most add-ons deliver</td></tr>
</tbody></table></div>
<p class="note">UVgami's engines are free, but their licence forbids running them from a script for commercial work, so use its panel for paid jobs. Blender, Mio3 UV, UniV and Auto Unwrap's bundled engine are GPL.</p>
</section>

{{ANALYSIS}}

<div class="view" role="radiogroup" aria-label="Image view">
<span>Show:</span>
<label><input type="radio" name="view" id="v-checker" checked> Checker on model</label>
<label><input type="radio" name="view" id="v-uv"> UV layout</label>
<a href="#how">What the numbers mean</a>
</div>

{{SECTIONS}}

<section id="breadth" aria-labelledby="breadth-h">
<h2 id="breadth-h">Breadth check: 14 common test models</h2>
<p>The key setups were also run on models from <a href="https://github.com/alecjacobson/common-3d-test-models">common-3d-test-models</a>, decimated to at most 10,000 faces. Medians are over valid results. A model counts as "on front" when the setup is on that model's front at the stated bound. This is where Auto Unwrap's defaults fell down on organic models, although they were reasonable on the head stand-in. The teapot and two flat 2D meshes are in <a href="results.md">results.md</a>.</p>
{{BREADTH}}
</section>

<section id="how" aria-labelledby="how-h">
<h2 id="how-h">How this was measured</h2>
<ul>
<li><strong>Distortion p95:</strong> the symmetric Dirichlet energy (the measure OptCuts uses), divided by 4. It is the 95th percentile over the surface, after scaling so total UV area equals total surface area. 1 means no distortion; 1.025 matches PartUV's area limit; 1.25 allows a 2:1 stretch. Each triangle is clipped at 10, and collapsed UV triangles count at 10.</li>
<li><strong>Seams:</strong> seam length ÷ √(surface area), as OptCuts measures it.</li>
<li><strong>Angle p95:</strong> the ratio of each triangle's two stretch directions, which shows as skewed checker squares.</li>
<li><strong>Badly scaled:</strong> surface whose area within its own island is off by more than √2, that is, linear texel density off by about 19%. <strong>Density spread</strong> is how much density differs between islands.</li>
<li><strong>Folds:</strong> triangles folded against their own island's orientation. A deliberately mirrored island isn't a fold.</li>
<li><strong>Coverage:</strong> share of the texture square covered at 1024², overlap counted once. <strong>Re-packed</strong> is the same after one shared Average Islands Scale and Pack Islands with gaps of at least 4 px. Packing the same islands from different starts varied by up to about 6 points. <strong>Gap</strong> is the smallest distance between two islands as delivered.</li>
<li><strong>Valid:</strong> folds ≤ 0.1% of the surface, unintended overlap &lt; 0.5%, collapsed UVs ≤ 0.1%, and nothing outside the square after the shared re-pack. Mirrored setups are judged on the unwrapped half for distortion and overlap, and on the whole model for seams.</li>
<li><strong>Front:</strong> valid results within distortion 1.25 that no other valid result matches or beats on both seams and distortion. The stricter 1.025 fronts are in results.md.</li>
<li><strong>Time:</strong> wall time on a shared 12-thread machine (load 9–19). Repeat medians are in results.md: the head took 1.9 s with Smart UV + Minimum Stretch, 8 s with xatlas, 28 s with Auto Unwrap, 36 s with UVgami Balanced and 52 s with Less Stretch.</li>
</ul>
<p><strong>Settings:</strong> every Blender unwrap and pack setting is passed explicitly, because <code>uv.unwrap</code> otherwise reads leftovers from the scene's tool settings. Add-on operators are checked to have really changed the UVs: Mio3 and UniV report success and do nothing unless UV corners are selected. UVgami used its defaults, and Auto Unwrap 2.1.1 its defaults unless stated. A second Blender process loading a file on UVgami's profile empties its part folders and breaks the running job (reproduced 2 of 2 times), so UVgami ran on its own profile, one job at a time.</p>
<p class="callout"><strong>Limits:</strong> three stand-in models and 14 decimated test meshes can narrow the choice, but they can't settle it. No number here judges whether a seam is hidden, so look at the checker images. Auto Unwrap's other engines weren't run on the breadth set, and UVgami's PartUV engine wasn't tried (5 GB download). Try the leading options on a few of your real models before deciding.</p>
<p>Scripts, commands and caveats are in the <a href="README.md">trial README</a>; all tables are in <a href="results.md">results.md</a>. This page is generated by <code>make_compare.py</code>.</p>
</section>
</main>
</body>
</html>
"""

main()
