# G4 2.5D projection variants: depth, chair cards, surface extension, normal maps

Date: 2026-12-05. Ticket 71. Follow-up to ticket 54 ([results](animation-blender-projection-results.md)). Guide: [docs/guides/blender-2-5d-projection/](../../guides/blender-2-5d-projection/guide.html). Visual review page: [animation-blender-projection-variants/review.html](animation-blender-projection-variants/review.html). Data: [results.json](animation-blender-projection-variants/results.json).

## Disposition

| G4 step | Disposition | Label |
|---|---|---|
| 1 Split layers | **Keep, and add the chair:** cut any object standing on the floor to its own upright card. Left on the wall, the chair bent across the floor crease from 8° of orbit. Cut to a single card, it stood up. A folded card (seat and back) looked no better. | Tested (visual judgement, the agent's) |
| 2 Flats | **Revise:** extend floors, walls and ceiling past the frame before projecting. Outpaint the whole painting (LaMa) and project the result. Unwarped floor and wall flats are a cleaner but less faithful fallback. Straightening small objects into flats, the creator's actual step 2, is still untested. | Tested (floor and wall); untested (small objects) |
| 4 Block shapes | **Keep cards by default.** Fit swinging leaves to their doorway rather than to a rough floor point. Give a door thickness only when it isn't seen nearly edge-on from the painting's camera. Skip doorway reveals. | Tested |
| 8 Move a copy camera | **Revise the limits:** with extended surfaces and the chair card, medium moves hold (±8° orbit, 0.5 m truck, 0.4 m crane). Moves of 15°, 35° or a 30% dolly still break. | Tested |
| Normal maps (not in G4) | **Reject for painted surfaces.** They have no effect under Emission. Lit, they add regular grooves that miss the painted seams, and the lighting moves the locked view 8–11/255 away from the painting. | Tested |

## Setup

| Item | Version or setting |
|---|---|
| Blender | 5.2.5 LTS for every variant; 4.5.9 LTS for an 8-variant parity subset. Linux, headless. |
| Add-ons | fSpy-Blender importer 1.0.3 and Ucupaint 3.0.2, as in ticket 54 |
| Camera | Ticket 54's `.fspy`, unchanged: 50° assumed, vanishing point (458, 483), eye 1.6 m |
| Outpainting | LaMa ONNX, `Carve/LaMa-ONNX` `lama_fp32.onnx` (Apache-2.0, 208,044,816 bytes, sha256 `1faef530…6d8`), onnxruntime on the CPU. Runs in 512 px windows at half resolution, then each channel's mean and spread are matched to a 120 px ring of painted pixels. |
| Render | Cycles on the CPU, box filter, Standard view transform. Beauty at 16 samples; coverage pass at 4 samples; screen-to-painting UV pass at 1 sample to 32-bit EXR. |
| Cost | Local and free. 4,077 s of render time for the 180 variants. |

### Factors

That gives 2 × 2 × 3 × 3 × 5 = 180 variants:

- **door:** `card` (zero thickness) or `slab` (4 cm, with the front face on the projected plane).
- **leaf:** `floor` (left leaf from ticket 54's floor point, 1.18 m wide) or `fit` (hinged on the jamb at the doorway width, 0.98 m, with the angle fitted to the painted free edge: 96.7°, 0.13 px error).
- **reveal:** `none`, `proj` (25 cm doorway reveals with projected paint) or `flat` (the same reveals in a flat colour from the painting).
- **chair:** `wall` (on the background), `card` (one upright plane at the front legs, 5.15 m from the camera) or `fold` (front piece, seat at 0.44 m, back plane at 5.60 m up to 0.97 m). The chair was cut by a brightness threshold (13,300 px), and the wall behind it was mirror-filled.
- **surf:**
  - `proj`: ticket 54, projected only.
  - `pad`: the canvas reflected 480 px to each side and 360 px top and bottom.
  - `lama`: the same padding filled by LaMa.
  - `flat`: unwarped floor flat (12 × 5.9 m) and wall flat (12 × 3.9 m) at 4 mm per texel, extended procedurally. The floor repeats its nearest 60 cm forwards and mirrors 1 m bands sideways; the wall mirrors a 0.5 m band at each edge. Plus a flat ceiling colour.
  - `flatlama`: the same flats, filled by LaMa.

Each variant was rendered at 13 camera moves:

- locked;
- orbits of ±4°, ±8° and ±15° about the doorway, 1.3 m up;
- 6° with a push to 0.92;
- 35° with a push to 0.80;
- dollies in of 15% and 30%;
- a 0.5 m truck right;
- a 0.4 m crane up.

Normal-map check: four extra variants on `slab-fit-flat-fold-flat`. A Principled floor with a sun and specular, with and without a floorboard V-groove normal map (0.26 m boards, from ticket 54's seam spacing). Then the same lit by the sun alone, with and without the map.

### Metrics

Each is the percentage of the frame:

- **Smear:** texture looked up outside its image.
- **Hole:** no geometry.
- **Stretch:** the smallest singular value of the screen-to-painting Jacobian is below 0.5, so the painting is magnified more than 2× in some direction.
- **Broken:** smear, hole or stretch.
- **Fill:** rough fill revealed behind a cut-out.
- **Synth:** texture that doesn't come from the painting.

Locked error is the mean absolute difference from the painting in the unmoved view, out of 255.

Move groups:

- **Small:** ±4°, 6° with push, dolly 15%.
- **Medium:** ±8°, truck, crane.
- **Large:** ±15°, dolly 30%, 35° with push.

## Results

Main effects, each level averaged over every other factor:

| Factor | Level | Locked /255 | Small broken % | Medium broken % | Large broken % |
|---|---|---|---|---|---|
| surf | proj | 2.76 | 1.59 | **8.40** | 20.82 |
| surf | pad | 2.77 | 0.50 | 1.51 | 15.66 |
| surf | lama | 2.77 | 0.50 | 1.51 | 15.66 |
| surf | flat | 3.23 | 0.50 | 1.51 | 15.70 |
| surf | flatlama | 3.26 | 0.50 | 1.51 | 15.70 |
| door | card | 2.54 | 0.70 | 2.88 | 16.59 |
| door | slab | 3.38 | 0.73 | 2.90 | 16.83 |
| leaf | floor | 2.86 | 0.72 | 2.88 | 18.09 |
| leaf | fit | 3.06 | 0.71 | 2.90 | 15.32 |
| reveal | none | 2.89 | 0.59 | 2.75 | 16.19 |
| reveal | proj / flat | 2.89 / 3.09 | 0.78 | 2.96 | 16.97 |
| chair | wall | 2.92 | 0.66 | 2.84 | 16.65 |
| chair | card | 2.98 | 0.74 | 2.91 | 16.66 |
| chair | fold | 2.98 | 0.74 | 2.92 | 16.81 |

What the data shows:

- **Surfaces:**
  - Any extension past the frame turns the edge smear into synthesized surface. Medium-move smear falls from 8.2% to 1.3%.
  - The four methods tie on every coverage metric, because they cover the same area. Only the renders tell them apart:
    - **Mirror padding** shows the chair twice and repeats wall panels.
    - **LaMa outpaint** reads most like the room.
    - **Unwarped flats** give a clean near floor and a plain ceiling, but add 0.47/255 of locked error through resampling. The floor shows chevron streaks where far-floor pixels were repeated sideways.
    - **Flats + LaMa** gives the right wall a brown cast.
- **Remaining medium smear (1.3%):**
  - The right door runs off the painting's right edge, so its texture ends at the frame. From +8° or a truck right, a white strip shows past it.
  - No surface method can fix this. It needs the door painted past the frame.
- **Chair:**
  - The coverage metrics are blind to the chair: medium broken stays at 2.8–2.9% whichever variant is used.
  - The renders are not: on the wall, its legs smear along the floor at ±15°. As a card it stands up.
  - The card shows 0.5 points more revealed fill (medium 3.35% → 3.86%), from the rough patch behind it.
- **Doors:**
  - The slab's extra locked error (+0.84/255) comes almost entirely from the left leaf, at x 240–280. That leaf is nearly edge-on to the painting's camera, so the 4 cm side face takes projected paint and shows as a light strip.
  - In moves, slabs show a solid edge where cards thin to a sliver.
  - Fitting the leaf to the doorway reduces large-move breakage by 2.8 points. The floor-point leaf, 20% too wide, swings through more of the frame.
- **Reveals:** they add stretched pixels on faces seen at grazing angles (0.07% → 0.28% medium stretch), and their visible depth is a few pixels.
- **Large moves:**
  - They still break at 13–16% in the best variants. Most of it is stretch: dolly 30% is 17–20% stretch, and 35° with push is 25–27%.
  - That is magnification of a 960 px source, which surface extension can't reduce.
- **Normal maps:**
  - Normal map on against off: a mean difference of 0.24–0.75/255; under 0.9% of pixels change by more than 10.
  - Seen in the renders, the grooves form regular lines that don't follow the painted seams, so the floor shows doubled seams.
  - Lighting the floor at all moves the locked view to 8.2/255 (specular) or 11.4/255 (sun) from the painting, against 3.96/255 for the Emission version.

Ranking by medium broken, then locked error:

- **Top of the ranking:** `card-floor-none-wall-pad` and `-lama` (1.30%, locked 2.21). They win partly because a chair on the wall costs nothing on this metric.
- **Recommended set:** `card-fit-none-card-lama` ranks 22nd (small 0.39%, medium 1.38%, large 13.5%, locked 2.34). That is the best large-move figure among the LaMa variants with a chair card.
- **Ticket 54 baseline:** `card-floor-none-wall-proj` ranks 145th (small 1.41%, medium 8.22%, large 21.6%, locked 2.20).

### Blender 4.5.9 against 5.2.5

The 8 parity variants cover every factor level. Their metrics matched to within 0.001 percentage points. Their locked renders differed by at most 1/255, with a mean difference of 0.0001.

## Failures and fixes during the run

- **Procedural floor:** the near-floor extension first repeated the far band, and the sideways extension repeated a single edge strip. Fixed by repeating the nearest 60 cm forwards and mirroring a 1 m band sideways.
- **Wall flat:** mirroring the whole wall repeated the doorway as phantom doors. Limited to 0.5 m bands at each edge.
- **Board width:** autocorrelation of the floor gave inconsistent board widths (0.10 vs 0.27 m). Used 0.26 m, from ticket 54's seam spacings, instead.
- **LaMa colour:** output drifted cool and flat on large holes. Fixed by matching colour to nearby painted pixels.
- **False smear:** the flat-colour ceiling and reveals were first counted as smear. They now use a constant UV inside the texture.
- **Inner room too narrow:** at +15° there were holes beyond the inner room. Widened it to 3 m past each doorway edge.

## Reproduce

Scripts are in [animation-blender-projection-variants/scripts/](animation-blender-projection-variants/scripts/). Inputs come from ticket 54: the painting, the `.fspy` file, and Blender user folders with both add-ons.

1. `make_layers2.py painting.png W/layers` cuts the door and chair layers and makes the fills.
2. `build_surfaces.py W/layers lama_fp32.onnx W/surf` makes the padded, LaMa and flat textures.
3. `colour_match.py W/surf` colour-matches the LaMa output in place.
4. `run_all.sh W U52 U45` runs every variant in 5.2.5, the normal-map variants, and the parity subset in 4.5.9. It took about 70 minutes of CPU rendering.
5. `analyze.py painting.png W/out52 W/out45 analysis.json` computes the summaries.
6. `build_review.py W painting.png review.html` builds the review page. It also needs `analysis.json` in `W`.

Raw renders (1.8 GB), logs and textures stayed in session scratch and were not kept. `results.json` holds the per-variant metrics, effects, two-way tables, normal-map and parity figures, and the recovered geometry.

## Limits

- **One painting:** one-point perspective, one assumed focal length (50°), 960 × 1150 source.
- **Rough fills:** the fills behind the doors and chair are mirrored strips, not paint-overs. Fill % marks where a paint-over would matter.
- **Coverage metrics:** they don't judge whether something looks right. Which surface method to use, how to handle the chair, and how the slab edge reads are the agent's visual calls from the review page. No one else has reviewed them yet.
- **Stretch:** it counts plain magnification, so dollies always score as stretched.
- **LaMa:** the output is generated texture, colour-matched but not checked by a painter, with faint 512 px window seams.
- **Headless only:** all runs were headless. Normal maps were only tried on the floor.
