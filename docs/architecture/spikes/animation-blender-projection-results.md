# G4 2.5D projection on a real painting: fSpy importer, Ucupaint, camera-move limits

Date: 2026-12-05. Ticket 54. Guide: [docs/guides/blender-2-5d-projection/](../../guides/blender-2-5d-projection/guide.html). Visual review page: [animation-blender-projection/review.html](animation-blender-projection/review.html).

**Disposition:**

- **Keep:** steps 3–8 as the guide teaches them.
- **Tested:** the fSpy importer and Ucupaint's Emission + Alpha setup work in Blender 4.5.9 LTS and 5.2.5 LTS.
- **Revise:** step 8's move advice. On a real painting a bare orbit smears the frame edges at 4°, so pair any orbit with a small push-in.
- **Unresolved:**
  - The fSpy calibration app itself: the `.fspy` was written by script.
  - How the importer handles portrait images.
  - Steps 1–2 done by hand: the layer split was a rough fill instead of a paint-over, and the flats were skipped.

## Setup

| Item | Version or setting |
|---|---|
| Blender | 4.5.9 LTS (`~/.local/bin/blender`) and 5.2.5 LTS (`~/.local/opt/blender-5.2.5-linux-x64`), Linux, headless (`-b`) |
| fSpy importer | fSpy-Blender 1.0.3 (legacy add-on, `bl_info` version 1.0.3), installed from the release zip into a separate user folder per Blender version via `BLENDER_USER_RESOURCES` |
| Ucupaint | 3.0.2, installed as a Blender extension (`bl_ext.user_default.ucupaint`) in the same folders |
| fSpy app | 1.0.3 AppImage downloaded; **not used** |
| Painting | Vilhelm Hammershøi, *Interior. Strandgade 30*, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Interior._Strandgade_30_(SM_2402).png), public domain; 960 × 1150 copy |
| Render | Cycles, CPU, 32 samples (8 for coverage passes), no denoising, box filter 1 px, Standard view transform, 0 light bounces |
| Cost | Local and free |

Scripts are in [animation-blender-projection/scripts/](animation-blender-projection/scripts/):

- `fit_planks.py` fits the floorboard seams and solves the vanishing point.
- `write_fspy.py` writes a version-1 `.fspy`.
- `make_layers.py` cuts the door layers and makes the rough background fill.
- `run_g4.py` runs everything in Blender: import, blocking, projection, Ucupaint, camera moves, coverage passes, the unsplit control and the animation frames.
- `measure.py` computes the locked-view difference and coverage figures.

Raw renders, the `.blend` files and logs stayed in session scratch (`scratchpad/spike54/out45`, `out52`) and are not kept. The review page holds downscaled copies.

To rerun, in this order:

1. `fit_planks.py painting.png vp.png` (writes `vp.json`)
2. `write_fspy.py painting.png vp.json 50 strandgade.fspy`
3. `make_layers.py painting.png layers/`
4. `BLENDER_USER_RESOURCES=<folder with both add-ons> blender -b -P run_g4.py -- WORK OUT gif`. WORK must hold `strandgade.fspy` and `layers/`, with the painting at `WORK/../painting/c2.png`.
5. `measure.py painting.png OUT`

## What was run, step by step

| G4 step | What we did | Label |
|---|---|---|
| 1 Split layers | Cut the two doors to RGBA layers with hand-placed four-corner polygons. Behind them, a row-by-row mirror of the 40 px to the left, not a paint-over. The chair stays on the wall layer. | Adaptation |
| 2 Flats | Not run. | — |
| 3 Match camera | Picked four floorboard seams by eye, snapped and fitted them, and took the least-squares crossing as the vanishing point: (458, 483). Seams miss it by 6–31 px horizontally (freehand painting). One-point perspective doesn't fix focal length, so 50° was chosen, as fSpy's one-vanishing-point mode also asks you to. Principal point at the vanishing point, eye height 1.6 m, written as `.fspy` v1 with the painting embedded. Imported with `bpy.ops.fspy_blender.import_project`. | Adaptation (calibration); Tested (import) |
| 4 Block shapes | Floor, back wall with doorway hole, inner floor and back wall, two door planes. Each was placed by casting rays from the imported camera through hand-picked painting points. Recovered: back wall 5.94 m, doorway 0.98 × 2.29 m, right door 2.34 m tall. The left leaf came out 1.18 m wide, 20% wider than its doorway, because its floor point is rough. | Tested |
| 5 Project | Per-loop UVs through the locked camera (`world_to_camera_view`, same as UV › Project From View with camera bounds), on 24 × 24 subdivided quads; background as Image Texture → Emission. | Tested |
| 6 Ucupaint, alpha layers | For each door: `wm.y_quick_ypaint_node_setup(type="EMISSION", enable_alpha=True, …)` then `wm.y_open_existing_data_as_layer(type="IMAGE", uv_map="Projected")`. Both returned FINISHED in both versions. The material holds Output, Mix Shader, Transparent BSDF, Emission and the Ucupaint group (channels Color, Alpha; one image layer), the structure shown at source frame 7:17. | Tested (operators, headless) |
| 7 Animate one thing | The left door leaf swings up to 12° about its hinge during an 8° orbit loop (36 frames). Its paint travels with it because UVs were projected once. | Tested |
| 8 Move a copy camera | Copied the imported camera and moved only the copy: orbits around a doorway pivot (1.3 m up), push-ins, and the starter's two moves. | Tested |

## Measurements

The locked copy camera's render against the painting:

- Mean absolute difference 2.58/255; 99th percentile 13.7; 1.86% of pixels differ by more than 10.
- The large differences sit on the door outlines, where the hand-placed polygons and planes don't exactly follow the painted edges.
- The toy starter scored 0.42/255. Re-run in 5.2.5 for this ticket it scored 0.416, with only a `Material.use_nodes` deprecation warning.

### Coverage passes

Each coverage pass shades every pixel by what the camera sees there:

- **Edge smear:** UV outside the painting, so stretched edge pixels.
- **Revealed fill:** the rough fill behind a door.
- **Hole:** no geometry at all.

| Move | Edge smear | Revealed fill | Holes |
|---|---|---|---|
| Locked | 0.13% | 0.72% | 0% |
| Orbit ±4° | 2.4–3.3% | 1.6–3.3% | 0% |
| Orbit ±8° | 4.4–6.7% | 2.5–5.8% | 0% |
| Orbit ±15° | 7.8–11.0% | 5.1–8.3% | 0.5–1.4% |
| Starter small: 6°, push to 0.92 | 0% | 2.56% | 0% |
| Starter large: 35°, push to 0.80 | 13.2% | 12.9% | 2.3% |
| Dolly in 15% | 0% | 2.19% | 0% |
| Dolly in 30% | 0% | 7.11% | 0% |

What the coverage passes show:

- **Starter baseline holds:** the starter's verdict carries over to a real painting. Its small move (6° with push-in) holds and its large move (35°) breaks.
- **New, edge smear:** a bare orbit with no push-in smears the frame edges from 4°, because the painting ends exactly at the frame. A push-in of about 8% removes it.
- **New, revealed fill:** past about 8°, the revealed fill behind the doors is what limits the move. A real paint-over in step 1 would raise that limit; the rough fill only marks where it is needed.
- **Unsplit control:** the whole painting projected onto the same shapes shows each door twice at ±8°. This is why step 1 matters.

### Blender 4.5.9 against 5.2.5

- **Import:** the imported camera was identical in both (angle 50°, lens 38.60 mm, shift 0.0193 / −0.0799, same matrix).
- **Coverage:** every coverage figure matched.
- **Renders:** beauty renders differ by at most 2/255, apart from hole pixels.
- **World background:** in 5.2.5 a new World gets a node tree with a grey Background, and `world.color` no longer reaches the render. Holes rendered grey (63/255), not black, which could hide them on a quick look. The script now sets the Background node; after that both versions matched.
- **Deprecation:** 5.2.5 warns that `Material.use_nodes` and `World.use_nodes` are expected to be removed in Blender 6.0.
- **Render time:** about 2 s per 960 × 1150 still at 32 samples on the CPU in either version.

## Limits

- **fSpy app not used:** the `.fspy` was written by script from my own vanishing-point fit. The importer was exercised; the fSpy app's calibration UI, two-vanishing-point solve and origin placement were not.
- **Portrait images, unresolved:** the importer passes `horizontalFieldOfView` to `camera.data.angle` with sensor fit Auto. For this portrait image Blender applied the 50° to the image height (lens 38.6 mm on a 36 mm sensor), giving about 42.5° horizontally. Whether the fSpy app writes the true horizontal angle for portrait images, making this an importer bug, was not checked. It did not affect this run, because the angle was an assumption.
- **No UI:** all runs were headless. The Ucupaint panel, the fSpy import menu and the camera background image were not seen; the importer reported FINISHED with the background image option on.
- **Steps 1–2 not done by hand:** a rough mirror fill stands in for painting what the doors hid. Flats were skipped.
- **Agent judgement:** the vanishing lines, door corners and "holds/breaks" reads are the agent's. Nobody else has reviewed them yet; the review page exists for that.
- **One painting:** the painting is in one-point perspective with a far back wall. A two-point living-room painting with near furniture would hit the limits sooner.
