"""Ticket 71: build the self-contained review page.
Usage: build_review.py V2_DIR PAINTING OUT_HTML"""

import base64
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

V2, PAINT, DST = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
O52 = V2 / "out52"
A = json.load(open(V2 / "analysis.json"))
S = json.load(open(V2 / "surf" / "surfaces.json"))


def b64(im, q=82):
    buf = io.BytesIO()
    im.convert("RGB").save(buf, "JPEG", quality=q, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def beauty(cfg, mv):
    return Image.open(
        O52 / cfg / (f"beauty_{mv}.png" if mv == "locked" else f"beauty_{mv}.jpg")
    ).convert("RGB")


def overlay(cfg, mv):
    """Beauty dimmed, with smear red, revealed fill green, synthesized blue, holes magenta."""
    b = np.asarray(beauty(cfg, mv), float) * 0.45
    c = np.asarray(Image.open(O52 / cfg / f"cover_{mv}.png"))
    hole = c[..., 3] < 128
    smear = (c[..., 0] > 127) & ~hole
    fill = (c[..., 1] > 127) & ~hole & ~smear
    synth = (c[..., 2] > 127) & ~hole & ~smear & ~fill
    for m, col in (
        (smear, (239, 111, 108)),
        (fill, (111, 208, 140)),
        (synth, (124, 196, 255)),
        (hole, (230, 80, 230)),
    ):
        b[m] = b[m] * 0.35 + np.array(col) * 0.65
    return Image.fromarray(b.astype(np.uint8))


def tile(items, scale, crop=None, cols=None):
    """items: list of (label, PIL image). Returns one labelled sheet."""
    ims = []
    for lab, im in items:
        if crop:
            im = im.crop(crop)
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 7 * len(lab) + 10, 15), fill=(0, 0, 0))
        d.text((4, 2), lab, fill=(255, 230, 80))
        ims.append(im)
    cols = cols or len(ims)
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new(
        "RGB", (w * cols + 4 * (cols - 1), h * rows + 4 * (rows - 1)), (17, 20, 24)
    )
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
    return sheet


def fig(im, cap, q=82):
    return f'<figure><img src="{b64(im, q)}" alt="{cap}"><figcaption>{cap}</figcaption></figure>'


def pct(v):
    return f"{v:.2f}"


# ---------- images ----------
SURF = ["proj", "pad", "lama", "flat", "flatlama"]
SURF_NAME = {
    "proj": "projected only",
    "pad": "mirror padding",
    "lama": "LaMa outpaint",
    "flat": "unwarped flats",
    "flatlama": "flats + LaMa",
}
g = {}
for mv, lab in (
    ("orbit_+15", "orbit +15°"),
    ("truck_right_0.5m", "truck right 0.5 m"),
    ("crane_up_0.4m", "crane up 0.4 m"),
):
    g[f"surf_{mv}"] = tile(
        [(SURF_NAME[s], beauty(f"card-floor-none-wall-{s}", mv)) for s in SURF], 0.34
    )
g["surf_tex"] = tile(
    [
        ("mirror padding canvas", Image.open(V2 / "surf/pad_base.png")),
        ("LaMa outpaint canvas", Image.open(V2 / "surf/lama_base.png")),
    ],
    0.25,
)
g["flat_tex"] = tile(
    [
        ("floor flat (extended)", Image.open(V2 / "surf/floor_base.png")),
        ("floor flat + LaMa", Image.open(V2 / "surf/floorlama_base.png")),
    ],
    0.11,
)
g["wall_tex"] = tile(
    [
        ("wall flat (0.5 m mirror)", Image.open(V2 / "surf/wall_base.png")),
        ("wall flat + LaMa", Image.open(V2 / "surf/walllama_base.png")),
    ],
    0.11,
)
CH = [("wall", "chair on wall"), ("card", "chair card"), ("fold", "chair folded card")]
g["chair"] = tile(
    [
        (f"{n}, {m}", beauty(f"card-floor-none-{c}-lama", mv))
        for mv, m in (
            ("orbit_-15", "-15°"),
            ("orbit_+15", "+15°"),
            ("crane_up_0.4m", "crane"),
        )
        for c, n in CH
    ],
    0.85,
    crop=(0, 560, 300, 960),
    cols=3,
)
g["door_m15"] = tile(
    [
        (lab, beauty(c, "orbit_-15"))
        for lab, c in (
            ("card, leaf to floor", "card-floor-none-wall-lama"),
            ("card, leaf fitted", "card-fit-none-wall-lama"),
            ("slab, leaf to floor", "slab-floor-none-wall-lama"),
            ("slab, leaf fitted", "slab-fit-none-wall-lama"),
        )
    ],
    0.5,
    crop=(150, 200, 760, 980),
    cols=4,
)
g["reveal"] = tile(
    [
        (lab, beauty(c, "orbit_+15"))
        for lab, c in (
            ("no reveals", "slab-fit-none-wall-lama"),
            ("reveals, projected", "slab-fit-proj-wall-lama"),
            ("reveals, flat colour", "slab-fit-flat-wall-lama"),
        )
    ],
    0.75,
    crop=(260, 230, 640, 900),
)
g["slab_locked"] = tile(
    [
        ("painting", Image.open(PAINT).convert("RGB")),
        ("card, locked", beauty("card-fit-none-wall-lama", "locked")),
        ("slab, locked", beauty("slab-fit-none-wall-lama", "locked")),
    ],
    1.2,
    crop=(220, 260, 360, 520),
)
NM = [
    ("emission (no normal map)", "slab-fit-flat-fold-flat"),
    ("Principled + spec, normal map", "slab-fit-flat-fold-flat-nm_spec"),
    ("Principled + spec, no normal map", "slab-fit-flat-fold-flat-nm_spec_off"),
    ("lit by sun, normal map", "slab-fit-flat-fold-flat-nm_lit"),
]
g["nm"] = tile(
    [(lab, beauty(c, "orbit_+8")) for lab, c in NM],
    0.62,
    crop=(0, 820, 960, 1150),
    cols=1,
)
BEST = "card-fit-none-card-lama"
BASE = "card-floor-none-wall-proj"
g["cover"] = tile(
    [
        (f"{who}, {m}", overlay(c, mv))
        for mv, m in (
            ("orbit_+8", "+8°"),
            ("truck_right_0.5m", "truck"),
            ("orbit_+15", "+15°"),
        )
        for who, c in (("ticket 54 baseline", BASE), ("recommended", BEST))
    ],
    0.3,
    cols=6,
)
g["large"] = tile(
    [
        (f"{m}", beauty(BEST, mv))
        for mv, m in (
            ("large_35deg_push0.80", "35° + push 0.80"),
            ("dolly_30pct", "dolly in 30%"),
            ("orbit_+15", "orbit +15°"),
        )
    ],
    0.34,
)

# ---------- tables ----------
E = A["effects"]
FN = {
    "door": "Door depth",
    "leaf": "Left leaf placement",
    "reveal": "Doorway reveals",
    "chair": "Chair",
    "surf": "Floor/wall/ceiling surfaces",
}
LN = {
    "card": "card (flat plane)",
    "slab": "slab, 4 cm thick",
    "floor": "free edge from floor point",
    "fit": "fitted to the doorway width",
    "none": "none",
    "proj": "projected painting",
    "flat": "flat colour",
    "wall": "painted on the wall",
    "fold": "folded card (seat + back)",
    "pad": SURF_NAME["pad"],
    "lama": SURF_NAME["lama"],
    "flatlama": SURF_NAME["flatlama"],
}


def eff_rows():
    out = []
    for f, lv in E.items():
        best = min(v["medium_broken"] for v in lv.values())
        for i, (k, v) in enumerate(lv.items()):
            name = LN.get(k, k)
            if f == "surf" and k == "proj":
                name = SURF_NAME["proj"]
            if f == "surf" and k == "flat":
                name = SURF_NAME["flat"]
            cls = (
                ' class="n ok"'
                if v["medium_broken"] == best and f == "surf"
                else ' class="n"'
            )
            out.append(
                f"<tr>{f'<td rowspan={len(lv)}>{FN[f]}</td>' if i == 0 else ''}<td>{name}</td><td class=n>{v['locked_mean']:.2f}</td>"
                f"<td class=n>{pct(v['small_broken'])}</td><td{cls[0:0]}{cls}>{pct(v['medium_broken'])}</td><td class=n>{pct(v['large_broken'])}</td>"
                f"<td class=n>{pct(v['medium_smear'])}</td><td class=n>{pct(v['medium_stretch'])}</td><td class=n>{pct(v['medium_fill'])}</td>"
                f"<td class=n>{pct(v['medium_synth'])}</td><td class=n>{v['n']}</td></tr>"
            )
    return "\n".join(out)


ranked = A["ranked"]
pos = {r["id"]: i + 1 for i, r in enumerate(ranked)}


def rank_row(r):
    return (
        f"<tr><td>{pos[r['id']]}</td><td><code>{r['id']}</code></td><td class=n>{r['locked_mean']:.2f}</td><td class=n>{pct(r['small_broken'])}</td>"
        f"<td class=n>{pct(r['medium_broken'])}</td><td class=n>{pct(r['large_broken'])}</td><td class=n>{pct(r['medium_fill'])}</td><td class=n>{pct(r['medium_synth'])}</td></tr>"
    )


rid = {r["id"]: r for r in ranked}
picked = [ranked[i] for i in range(10)] + [
    rid[x]
    for x in (BEST, "slab-fit-flat-fold-flat", "slab-fit-proj-fold-lama", BASE)
    if pos[x] > 10
]
tw = A["twoway"]["surfxchair"]
tw_rows = "".join(
    f"<tr><td>{SURF_NAME[s]}</td>"
    + "".join(
        f"<td class=n>{pct(tw[f'{s}|{c}'])}</td>" for c in ("wall", "card", "fold")
    )
    + "</tr>"
    for s in SURF
)
nm = A["normal_maps"]
nm_rows = "".join(
    f"<tr><td>{k}</td><td>{mv}</td><td class=n>{v['normal_map_effect_mean']:.2f}</td><td class=n>{v['normal_map_effect_px_over10_pct']:.2f}</td>"
    f"<td class=n>{v['vs_emission_mean']:.2f}</td></tr>"
    for k in nm
    for mv, v in nm[k].items()
    if isinstance(v, dict)
)
par = A["parity"]
par_rows = "".join(
    f"<tr><td><code>{k}</code></td><td class=n>{v['max_metric_diff_pct_points']:.3f}</td><td class=n>{v['locked_render_max_abs']:.0f}</td>"
    f"<td class=n>{v['locked_render_mean_abs']:.4f}</td></tr>"
    for k, v in par.items()
)
geo = A["geometry"]
base, best = rid[BASE], rid[BEST]

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,">
<title>Ticket 71 review: depth, chair cards and surface extension</title>
<style>
  :root {{ color-scheme: dark; --bg:#111418; --panel:#1a1f25; --ink:#e6e8eb; --mute:#9aa3ad; --line:#2c333b; --ok:#6fd08c; --warn:#f2c14e; --bad:#ef6f6c; --accent:#7cc4ff; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink); font:15px/1.55 system-ui, sans-serif; }}
  main {{ max-width: 1180px; margin: 0 auto; padding: 24px 20px 64px; }}
  h1 {{ font-size: 1.6rem; margin: 0 0 4px; }}
  h2 {{ font-size: 1.2rem; margin: 40px 0 8px; padding-top: 12px; border-top: 1px solid var(--line); }}
  h3 {{ font-size: 1rem; margin: 22px 0 6px; }}
  p, li {{ max-width: 80ch; }}
  .sub {{ color: var(--mute); margin: 0 0 16px; }}
  .check {{ background: var(--panel); border-left: 3px solid var(--accent); padding: 8px 12px; margin: 10px 0; max-width: 82ch; }}
  .check b {{ color: var(--accent); }}
  .verdict {{ background: var(--panel); border-left: 3px solid var(--ok); padding: 10px 14px; margin: 14px 0; }}
  .verdict li {{ margin: 3px 0; }}
  figure {{ margin: 10px 0; background: var(--panel); padding: 8px; border-radius: 6px; }}
  figure img {{ display: block; max-width: 100%; height: auto; border-radius: 3px; }}
  figcaption {{ color: var(--mute); font-size: 13px; margin-top: 6px; max-width: 90ch; }}
  table {{ border-collapse: collapse; margin: 10px 0; font-size: 14px; display: block; max-width: 100%; overflow-x: auto; }}
  th, td {{ border: 1px solid var(--line); padding: 4px 9px; text-align: left; vertical-align: top; }}
  th {{ background: var(--panel); }}
  td.n {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .ok {{ color: var(--ok); }} .warn {{ color: var(--warn); }} .bad {{ color: var(--bad); }}
  .legend span {{ display: inline-block; width: 12px; height: 12px; vertical-align: -1px; margin: 0 4px 0 10px; border-radius: 2px; }}
  code {{ background: #232a31; padding: 0 4px; border-radius: 3px; }}
  nav a {{ color: var(--accent); margin-right: 12px; }}
</style>
</head>
<body>
<main>
<h1>Ticket 71 review: depth, chair cards and surface extension</h1>
<p class="sub">Run 5 December 2026. Follow-up to ticket 54's 2.5D projection of Hammershøi's <i>Interior. Strandgade 30</i>. Every combination of five factors: 2 × 2 × 3 × 3 × 5 = {A["n_configs"]} scene variants, each rendered at 13 camera moves in Blender 5.2.5 LTS. Eight variants were rerun in 4.5.9 LTS as a check. Total render time {A["seconds_total"] / 60:.0f} min on the CPU. All of it ran locally at no cost.</p>
<nav><a href="#verdict">Verdict</a><a href="#effects">1 Effects</a><a href="#surf">2 Surfaces</a><a href="#chair">3 Chair</a><a href="#doors">4 Doors</a><a href="#nm">5 Normal maps</a><a href="#coverage">6 Coverage</a><a href="#rank">7 Ranking</a><a href="#versions">8 Versions</a><a href="#defs">9 Definitions and limits</a></nav>

<h2 id="verdict">Verdict</h2>
<div class="verdict"><ul>
<li><b>The biggest gain is extending the surfaces past the frame</b> (G4 step 2). In medium moves (±8°, truck 0.5 m, crane 0.4 m), broken pixels drop from <b>{E["surf"]["proj"]["medium_broken"]:.1f}%</b> to <b>{E["surf"]["lama"]["medium_broken"]:.1f}%</b>, averaged over every other factor. All four extension methods tie on this metric, so the choice between them comes down to how they look:
  <ul><li><b>LaMa outpainting of the projected canvas</b> looks best.</li>
  <li><b>Mirror padding</b> duplicates the chair and the wall panels.</li>
  <li><b>Unwarped flats</b> add {E["surf"]["flat"]["locked_mean"] - E["surf"]["proj"]["locked_mean"]:.2f}/255 of error in the locked view, and their LaMa variant gives the right wall the wrong colour.</li></ul></li>
<li><b>Cut the chair to a single flat card</b> (G4 step 1). On the wall it bends across the floor crease from ±8°. As a card it stands up. The folded card isn't clearly better than the flat one. No coverage metric captures this; it is a visual judgement.</li>
<li><b>Door thickness: a fitted leaf helps, a 4 cm slab is mixed</b> (G4 step 4).
  <ul><li>Fitting the left leaf to its doorway cuts large-move breakage from {E["leaf"]["floor"]["large_broken"]:.1f}% to {E["leaf"]["fit"]["large_broken"]:.1f}%.</li>
  <li>A slab gives the leaf a visible edge when seen edge-on.</li>
  <li>But because the left leaf is nearly edge-on to the camera, the slab's side face shows in the locked view too. Locked error rises by {E["door"]["slab"]["locked_mean"] - E["door"]["card"]["locked_mean"]:.2f}/255.</li></ul></li>
<li><b>Doorway reveals: skip them.</b> They add stretched pixels ({E["reveal"]["none"]["medium_stretch"]:.2f}% → {E["reveal"]["proj"]["medium_stretch"]:.2f}%) and barely show.</li>
<li><b>Normal maps: don't use them on a painted floor.</b> They do nothing under Emission. Under a lit shader they add machine-regular grooves that miss the painted seams, and the lighting itself pulls the locked view 8–11/255 away from the painting.</li>
<li><b>Step 8 limits after these changes:</b>
  <ul><li>Small and medium moves hold: about 0.3–0.4% and 1.3–1.4% broken for the top configs and the recommended set, against {base["small_broken"]:.1f}% and {base["medium_broken"]:.1f}% for the ticket 54 baseline.</li>
  <li>Large moves still break at 13–16%, mostly from magnification stretch in the 30% dolly and the 35° move. Extending the surfaces can't fix that; it needs a higher-resolution source.</li></ul></li>
</ul></div>
<div class="check"><b>Your call:</b> the metrics only count pixels that are smeared, stretched or missing. They can't tell whether the chair looks right or whether the outpainting looks believable. Sections 2–4 show those comparisons side by side. Please judge them yourself; the picks above are mine.</div>

<h2 id="effects">1. Main effects: each factor averaged over all other factors</h2>
<p>Each row averages every variant with that factor level; the n column gives how many. Locked error is the mean absolute difference from the painting in the unmoved view, out of 255. The other columns are the percentage of the frame, averaged over each move group.</p>
<table>
<tr><th>Factor</th><th>Level</th><th>Locked error</th><th>Small: broken %</th><th>Medium: broken %</th><th>Large: broken %</th><th>Medium: smear %</th><th>Medium: stretch %</th><th>Medium: fill shown %</th><th>Medium: synthesized %</th><th>n</th></tr>
{eff_rows()}
</table>
<p>Surface × chair, medium broken %. The surfaces dominate, and the chair barely moves this metric:</p>
<table><tr><th>Surfaces</th><th>chair on wall</th><th>chair card</th><th>folded card</th></tr>{tw_rows}</table>

<h2 id="surf">2. Floor, walls and ceiling past the frame (G4 step 2)</h2>
<p>Ticket 54 projected the painting straight onto the room, so any surface outside the frame repeated the edge pixels out to infinity. This ticket tried four ways to give those surfaces real texture:</p>
<ul>
<li><b>Mirror padding:</b> reflect the canvas 480 px left and right and 360 px top and bottom, then project as before.</li>
<li><b>LaMa outpaint:</b> fill the same padded canvas with LaMa (ONNX, Apache-2.0) in 512 px windows at half resolution, colour-matched to nearby painted pixels.</li>
<li><b>Unwarped flats:</b> rectify the floor and back wall into flat textures at 4 mm per texel. The floor's near edge repeats the nearest 60 cm of boards, and its sides mirror a 1 m band; the wall's sides mirror a 0.5 m band. The ceiling is a flat colour taken from the painting's top rows.</li>
<li><b>Flats + LaMa:</b> the same flats, with the missing area filled by LaMa.</li>
</ul>
{fig(g["surf_orbit_+15"], "Orbit +15° with the chair on the wall. Projected only: the left wall streaks. Mirror padding: the chair appears twice. LaMa: one chair and a plausible wall. Flats: the chair is clipped at the mirror band and the near floor is clean.")}
{fig(g["surf_truck_right_0.5m"], "Truck right 0.5 m. Projected only: the right edge streaks. LaMa and flats + LaMa: the new right wall is dark, and in flats + LaMa it is the wrong colour (brown). Every variant shows a white strip past the right door: the door runs off the painting frame, so its texture ends there. That strip is the remaining 2.6% smear.")}
{fig(g["surf_crane_up_0.4m"], "Crane up 0.4 m. Projected only: the ceiling streaks. Mirror padding: a mirrored seam on the ceiling. LaMa: a soft texture. Flats: plain ceiling colour, the cleanest of the five.")}
{fig(g["surf_tex"], "The two padded canvases. Mirror padding repeats the chair and the door frames. LaMa invents panelling and floor that roughly continue the painting.")}
{fig(g["flat_tex"], "Floor flats, 12 × 5.9 m at 4 mm per texel. The procedural version shows chevron streaks where low-resolution far-floor pixels were repeated sideways.")}
{fig(g["wall_tex"], "Back-wall flats. Mirroring only 0.5 m at each edge keeps the doorway from repeating. LaMa extends the wall less evenly.")}
<div class="check"><b>Check:</b> does the LaMa wall and floor in the orbit +15° and truck images read as part of the room? If not, the mirror-padded flats are the safe fallback: they have no duplicates and a plain ceiling, at a cost of 0.47/255 in the locked view.</div>

<h2 id="chair">3. The chair as its own layer (G4 step 1)</h2>
<p>The chair was cut out of the painting by a brightness threshold ({json.load(open(V2 / "layers/layers.json")).get("chair_px", "?")} px). The wall behind it got a rough mirror fill. Three variants:</p>
<ul>
<li><b>Chair on wall:</b> left in the background layer.</li>
<li><b>Chair card:</b> one upright plane at the chair's front legs, {geo["chair"]["front_depth"]:.2f} m from the camera.</li>
<li><b>Folded card:</b> a front piece, a seat plane and a back plane.</li>
</ul>
{fig(g["chair"], "Rows: orbit −15°, orbit +15°, crane up 0.4 m. Columns: chair on the wall, flat card, folded card. On the wall, the legs bend along the floor crease. Both cards stand up. The folded card bends the seat slightly, with no clear gain. The rough fill shows as a lighter patch behind the card at −15°.")}
<div class="check"><b>Check:</b> the top-left image should show the chair legs smeared along the floor, and the middle column a chair that stays upright. Pick the card over the folded card only if you see no difference.</div>

<h2 id="doors">4. Door thickness, leaf placement and reveals (G4 step 4)</h2>
<p>Recovered geometry:</p>
<ul>
<li><b>Doorway:</b> {geo["doorway"][1] - geo["doorway"][0]:.2f} m wide.</li>
<li><b>Left leaf, from its rough floor point:</b> {geo["leaf_floor"].get("width", 1.18):.2f} m wide.</li>
<li><b>Left leaf, fitted:</b> hinged at the doorway edge, {geo["leaf_fit"].get("width", 0.98):.2f} m wide, angle {geo["leaf_fit"].get("angle_deg", 96.7):.1f}°.</li>
<li><b>Slab:</b> 4 cm thick, with the front face on the projected plane. The side and back faces take the same projection.</li>
<li><b>Reveals:</b> 25 cm deep, either projected or a flat colour taken from the painting.</li>
</ul>
{fig(g["door_m15"], "Orbit −15°. The card leaves become thin slivers when seen edge-on. Slabs show a solid edge. The leaf placed from the floor point is wider than its doorway.")}
{fig(g["slab_locked"], "Locked view at the left leaf: the painting, then the card, then the slab. The slab’s side face shows as a light strip, which is where most of its extra locked error comes from.")}
{fig(g["reveal"], "Orbit +15° at the doorway: no reveals, projected reveals, flat-colour reveals. The jamb depth is just visible, at the cost of stretched pixels on the reveal faces.")}

<h2 id="nm">5. Normal maps on the floor</h2>
<p>Four extra variants on <code>slab-fit-flat-fold-flat</code>. A Principled floor with a sun and specular, with and without a floorboard normal map (V-grooves every 0.26 m, the board width measured from ticket 54's seams). Then the same lit by the sun alone, with and without the map.</p>
{fig(g["nm"], "Orbit +8°, floor strip. Emission ignores normal maps entirely. Lit, the grooves show as regular lines that don’t follow the painted seams, so near the right door the floor has doubled seams. Lighting the floor also shifts its tone away from the painting.")}
<table><tr><th>Variant</th><th>Move</th><th>Normal map on vs off: mean /255</th><th>px changed &gt;10, %</th><th>vs Emission version: mean /255</th></tr>{nm_rows}</table>
<p>Locked view against the painting: {nm["nm_spec"]["locked_vs_painting"]:.1f}/255 with specular, {nm["nm_lit"]["locked_vs_painting"]:.1f}/255 lit. The Emission version scores {rid["slab-fit-flat-fold-flat"]["locked_mean"]:.2f}.</p>

<h2 id="coverage">6. Coverage passes: baseline against the recommended set</h2>
<p class="legend">Overlay colours:<span style="background:#ef6f6c"></span>edge smear<span style="background:#6fd08c"></span>rough fill revealed<span style="background:#7cc4ff"></span>synthesized surface<span style="background:#e650e6"></span>hole. Stretch isn't drawn; it is in the tables. Baseline: <code>{BASE}</code> (ticket 54). Recommended: <code>{BEST}</code>.</p>
{fig(g["cover"], "Each pair is the ticket 54 baseline, then the recommended set. The red edge smear in the baseline turns into blue synthesized surface. The remaining red is the right door running off the frame.")}
{fig(g["large"], "The recommended set at large moves. These still break, from magnification (dolly 30%) and from the far side of the doors showing (35°).")}

<h2 id="rank">7. Ranking by medium-move breakage</h2>
<p>Sorted by medium broken %, then by locked error. The top ten are shown, followed by the recommended set, two all-depth variants and the ticket 54 baseline. Variants with the same surface treatment often tie, because their broken pixels are almost all the right-door smear.</p>
<table><tr><th>#</th><th>Variant (door-leaf-reveal-chair-surfaces)</th><th>Locked</th><th>Small %</th><th>Medium %</th><th>Large %</th><th>Fill %</th><th>Synth %</th></tr>
{"".join(rank_row(r) for r in picked)}</table>

<h2 id="versions">8. Blender 4.5.9 against 5.2.5</h2>
<p>Eight variants, chosen to cover every factor level, were rerun in 4.5.9 LTS:</p>
<table><tr><th>Variant</th><th>Largest metric difference, % points</th><th>Locked render: max difference /255</th><th>Mean difference /255</th></tr>{par_rows}</table>
<p>The two versions match to within one 8-bit level.</p>

<h2 id="defs">9. Definitions and limits</h2>
<ul>
<li><b>Move groups:</b>
  <ul><li>Small: orbit ±4°, 6° with push to 0.92, dolly in 15%.</li>
  <li>Medium: orbit ±8°, truck right 0.5 m, crane up 0.4 m.</li>
  <li>Large: orbit ±15°, dolly in 30%, 35° with push to 0.80.</li></ul>
  Orbits pivot around the doorway, 1.3 m up.</li>
<li><b>Broken</b> means smear, hole or stretch:
  <ul><li><b>Smear:</b> texture looked up outside its image.</li>
  <li><b>Hole:</b> no geometry.</li>
  <li><b>Stretch:</b> the smallest singular value of the screen-to-texture Jacobian, in source pixels per screen pixel, is below 0.5.</li></ul>
  Stretch includes plain magnification from dollying in.</li>
<li><b>Fill shown</b> counts pixels of the rough fill behind a cut-out. <b>Synthesized</b> counts pixels from padding, LaMa or flats: anything not from the painting. Neither counts as broken, but both mark where a hand paint-over would matter.</li>
<li><b>Render settings:</b> Cycles on the CPU. Beauty passes at 16 samples; coverage passes at 4 samples with box filter; UV passes at 1 sample to 32-bit EXR.</li>
<li><b>Fills are rough:</b> the fills behind the doors and chair are mirrored strips, not paint-overs, as in ticket 54.</li>
<li><b>Generated texture:</b> the LaMa output is generated texture, colour-matched but not checked by a painter. LaMa's 512 px windows leave faint seams.</li>
<li><b>Right door:</b> it runs off the painting's right edge, so every variant smears it past about 8°.</li>
<li><b>Scope:</b> one painting, one camera calibration (50° assumed). All picks and visual reads are the agent's.</li>
</ul>
<p class="sub">Scripts: <code>docs/architecture/spikes/animation-blender-projection-variants/scripts/</code>. Write-up: <code>docs/architecture/spikes/animation-blender-projection-variants.md</code>.</p>
</main>
</body>
</html>
"""
DST.parent.mkdir(parents=True, exist_ok=True)
DST.write_text(html)
print(DST, round(len(html) / 1e6, 2), "MB")
