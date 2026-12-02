# Proposed follow-up spikes: tuned UVgami, Smart UV Project and Mio3 UV

Status: **S1–S4 and S5–S9 run on 1 December 2026.** The second round re-measured everything with better measures and was reviewed twice by an adversarial critic; its outcomes are at the end. Full tables: [results.md](results.md). The outcomes are at the end of this file, the full results are in [README.md](README.md), and they are shown visually in [compare.html](compare.html). The research below is based on reading the installed sources (UVgami 2.5.0 with OptCuts engine 1.25.1, Mio3 UV 2.2.0, and the Blender 5.2.5 source tag) plus the vendor docs. docs.blender.org returned 403, so the Blender details come from the source and the release notes.

## What the research changed

### Our harness was unfair to every method except Auto Unwrap

- **Smart UV Project packs islands by their bounding boxes.** Its internal pack uses `shape_method=AABB` (`geometry/intern/uv_pack.cc`), and `pack_islands` defaults to `CONCAVE` with `rotate_method=ANY`. So part of Smart UV's low coverage (46% on the head) comes from its packer, not its cuts.
- **UVgami packs axis-aligned, and our margin was 10× too big.** It runs `average_islands_scale` and then `pack_islands(rotate_method="AXIS_ALIGNED")` (`src/pack.py:156-159`). Its default margin is 0.001, but we passed 0.01. Three large, irregular head islands at a 0.01 margin go some way to explaining the 37% coverage.
- **Coverage was comparing packers as much as unwraps.** Each method packed differently.
- **`uv.unwrap` reads unpassed settings from the scene's tool settings and writes passed ones back.** This is in the `rna_property_sync_*` functions. Settings left unpassed can leak between runs.

### UVgami: the defaults we accepted are the wrong ones for two of our assets

- **Priority sets the stretch bound.** It controls the OptCuts bound: LESS_STRETCH 4.05, BALANCED 4.2 (what we used), FEWER_SEAMS 5.0 (`engines/optcuts/flags.py:1`). Lowering it trades more seams for less stretch, which is what the head needs (7.9% of its area was badly scaled).
- **AUTO mode may have treated the crate as organic.** That would explain the crate's bent flat faces (2.9°). HARD mode cuts at sharp turns and flattens charts (`hard_surface.py:86-123`). Our run didn't log which mode AUTO picked.
- **The head may have been unwrapped from a decimated copy.** Proxy AUTO unwraps large organic parts from such a copy and then transfers the seams back (`props.py:189-205`). Whether that happened to the head is unverified.
- **Likely cause of the intermittent merge failure.**
  - Part files sit in shared `<extension dir>/input` and `/output` folders. Every `.obj` there is deleted when a new session starts (`manager.py:139-143`).
  - Part 1's output must still exist when the parts are merged (`unwrap/objfile.py:33-35`).
  - So any second UVgami run on the same profile, overlapping in time, deletes `organic_1.obj`. We haven't confirmed that this is what happened.
- **Driver bug.** `uv_trial.py:85` sets `show_progress_bar`, `show_popup` and `autosave` on `scene.uvgami`, but the source defines them as add-on preferences.
- **Two more engines are installed: XAtlas and PartUV.** Neither has been tried.
- **Licence limits.** The engine licence forbids "automated commercial use (running the software from a script, a server or a pipeline)" and using it to make ML training data. This spike is non-commercial evaluation. Any production pipeline would need permission from the author.

### Smart UV Project and Blender's own unwrap

- **Smart UV Project is the wrong tool for cloth.** It projects each cluster of similar normals flat, and `angle_limit` is capped at 90°, so a draped surface breaks into pieces however it is tuned (158 islands). A draped grid with an open border is already a disc, so cutting only the border and running Minimum Stretch should give one island.
- **Blender has no automatic seams by curvature.** The built-in automatic route is `edges_select_sharp(sharpness)` then `mark_seam`. Curvature-based seams would need bmesh code.
- **Minimum Stretch has unused controls.**
  - `iterations` defaults to 10, with a soft range of 1–30.
  - `fill_holes` and `no_flip` are both off by default.
  - Importance weights (`use_weights`, `weight_group`, `weight_factor`) let a vertex group say where stretch matters most, for example the face on the head.
- **Correction to the research (checked in our code).** One agent suggested that `smart_slim` ignored Smart UV's islands. It doesn't: `uv_trial.py:117` marks seams from the UV splits before unwrapping. The 38% coverage comes from Minimum Stretch making islands less rectangular.

### Mio3 UV is a finishing toolkit, and we used it as an unwrapper

- **Mio3 Relax is plain smoothing.** It is Taubin smoothing of UV positions with no term for 3D area (`relax.py:136-160`).
- **The "keep boundary" setting is only applied through the interface.** It is set in `invoke`, so our script call let island borders move. That accounts for the jump to 17% (head) and 25% (cloth) of area badly scaled. Its `MINIMIZE` method just calls Blender's `minimize_stretch`.
- **Seam-by-angle at 50° can't find bevelled corners or Suzanne's soft folds.** It only fires on edges sharper than 50°. A bevel splits a 90° corner into steps below that, and Suzanne has very few. Box mode is designed for boxes but needs a 3D viewport.
- **The tools that fit a pipeline are finishing steps:**
  - `rectify` and `gridify` make quad islands rectangular.
  - `straight` straightens edges.
  - `unwrap_mirrored` and `symmetrize` handle symmetric heads (`unwrap_mirrored` needs a Mirror modifier).
  - `orient_world` aligns islands to world axes.
  - `texel_density_set` gives consistent texture density.
- **Several Mio3 operators need the interface.** Several set their state in `invoke` or read the viewport, so they need the `xvfb-run` route already used for Auto Unwrap, called with `INVOKE_DEFAULT`.

## Proposed spikes

Each spike adds methods to `uv_trial.py` (or an xvfb runner) and reruns `make_compare.py`.

### S1. Fair packing and reproducible settings (do first: it changes every other number)

- Add a normalised re-pack step to the metrics run. It applies to every method, including the Auto Unwrap and UVgami outputs:
  - `average_islands_scale()`
  - then `pack_islands(shape_method="CONCAVE", rotate=True, rotate_method="ANY", margin_method="FRACTION", margin=0.005)`.
  - Use `rotate_method="CARDINAL"` for the hard-surface asset so its islands stay axis-aligned.
- Report both coverages: "as delivered" (raw) and "re-packed" (normalised).
- Pass every `unwrap` and `smart_project` argument explicitly.
- Done when: compare.html shows both coverage columns, and re-running any method gives the same metrics.

### S2. Tuned Blender built-ins (free, no add-on)

New methods:

| Method | Steps | Target asset |
|---|---|---|
| `smart_repack` | Smart UV 66° + S1 re-pack | all (the cheapest win) |
| `sharp_abf` | `edges_select_sharp` at 30° / 45° / 60° → `mark_seam` → `unwrap(ANGLE_BASED)` → CARDINAL pack | crate |
| `boundary_slim` | clear seams, mark only the open border → `unwrap(MINIMUM_STRETCH, fill_holes=True, no_flip=True, iterations=50)` | cloth |
| `sharp_slim` | sharp-edge seams at a high angle → Minimum Stretch with `iterations` set to 10, 30 and 100 | head |
| `slim_weighted` | `sharp_slim` plus a `uv_importance` vertex group weighting the face front (`use_weights=True`) | head |

- Done when: each row has metrics on all three assets, and we can say whether a free built-in route matches UVgami or Auto Unwrap per asset type.
- Hypothesis: `boundary_slim` gives one cloth island, close to Auto Unwrap's Garment Seams result.

### S3. UVgami tuned (non-commercial evaluation only)

- **Fix the harness first.**
  - Set preference settings on the add-on preferences, not on `scene.uvgami`.
  - Give each run its own profile copy, and run strictly one at a time.
  - Log which mode AUTO picks for each part, and whether the part was proxied.
- **Variants:**
  - crate with `optcuts.mode=HARD`
  - head with `LESS_STRETCH`
  - head with `proxy_mode=OFF`
  - margin 0.001
  - the XAtlas and PartUV engines, as a quick check after reading their licences.
- **Reliability:** 10 repeat runs of the head, counting merge failures, so we can confirm or rule out the shared-folder cause.
- Done when: the crate's angle error is close to Smart UV's (≈0.1°), or we can explain why it isn't; the head's badly-scaled area is lower than 7.9% at a known seam cost; and the merge failure rate is measured.

### S4. Mio3 UV as a finishing pass (needs xvfb, like the Auto Unwrap runner)

- **Variants:**
  - Crate: `sharp_abf` (from S2) → select all → `uv.mio3_rectify` / `uv.mio3_gridify` on the quad islands → `uv.mio3_orient_world`.
  - Cloth: the one-island result from `boundary_slim` → `uv.mio3_gridify`, which should snap the quad grid square. Measure how much area distortion squaring adds against how straight the texture lines become.
  - Head: bisect Suzanne and add a Mirror modifier → `uv.mio3_unwrap_mirrored`. Compare with `sharp_slim`.
  - Drop `mio3_relax` from the trial. Its useful mode is Blender's own minimize-stretch.
- **Add one metric: grid straightness.** For each quad island, measure how far its UV edges are from the U and V axes. Area and angle metrics don't show what rectify and gridify are for.
- Done when: we can say whether Mio3 adds value after an automatic unwrap on hard-surface and cloth assets, and whether it can run unattended (headless or via xvfb).

## Cost and risk

- **Run time:** each spike is a few minutes of CPU. UVgami is about 35 s per head run, and the 10-run reliability check is about 6 min.
- **Disk:** about 50 MB more under the ignored `trial/out/`.
- **Risks:**
  - Mio3 operators may refuse to run with their context overridden even under xvfb. The fallback is to call their internal functions, as was done for seams.
  - PartUV may need its own model download. Check its size and licence before installing.
- **Order:** S1 first, then S2 and S3, which are independent of each other, then S4, which builds on the S2 seams.

## Outcomes (run 1 December 2026)

| Spike | Result | Verdict |
| --- | --- | --- |
| S1 fair packing and explicit settings | Re-pack and explicit settings added to every run. Smart UV Project's own re-runs match the first trial exactly. Re-packing lifts Smart UV's coverage (head 46% → 61%, cloth 49% → 58%) but is worse than Auto Unwrap's and xatlas's own packers (Auto Unwrap's head 61% → 51%). | Adopt: re-pack after Smart UV Project; keep add-on packing otherwise |
| S2 tuned built-ins | `boundary_slim` gives the cloth as 1 island, 0.75% badly scaled, 93% space in about 1 s, better than Auto Unwrap's Garment engine. Smart UV at 80° + 30 iterations of Minimum Stretch gives the least badly scaled head (0.03%), but 68 islands. Sharp-edge seams fail on the head (≥92% badly scaled at 20–30°) and on the bevelled crate (flipped faces). Iterations help with good cuts (cloth 8.7° → 2.6°). Importance weights changed nothing on bad cuts. | Adopt `boundary_slim` for open sheets and `smart_slim:80:30` for scripted organic work; reject sharp-edge seams |
| S3 tuned UVgami | Less Stretch: head 5 islands, 0.9% badly scaled, 3.0° (best head); crate 0.7° (fixes Balanced's 2.9°). Hard Surface forced: identical to Auto on the crate and cloth. xatlas engine: 4–8 s, lowest angle error, many islands. Proxy wasn't in play: Auto only proxies parts over 20,000 triangles, and the head has about 15,700. 10/10 serial runs succeeded with identical results. | Adopt Less Stretch for organic and hard-surface work, from the panel for commercial jobs; xatlas for lightmaps. PartUV not run (5 GB checkpoint) |
| S4 Mio3 UV finishing | Runs headless. Gridify after `boundary_slim` gives a perfectly square cloth grid (0° skew, 99% space, 2.6% badly scaled). Gridify + Orient World after Smart UV squares the crate (0.09° skew) but adds islands. Unwrap Virtual Mirror shares a texture area across the head's halves, with more stretch (7.9%, Angle Based). Rectify on every island at once breaks the layout. | Adopt Gridify, Orient World and Virtual Mirror as finishing steps; Rectify and Relax only by hand |

Corrections to the research above:
- **Proxy:** UVgami's Proxy did not apply to the head (it is under the 20,000-triangle trigger).
- **Logging Auto's choice:** the attempt to log Auto mode's choice never fired, so the hook was removed. That Auto picked Hard for the crate is inferred from identical results.

## Second round: S5–S9 (proposed 1 December 2026)

These test the combinations the first round suggested but didn't run, and tighten the measures.

### S5. Measures first
- **Overlap from pixels:** draw the UVs into a 1024² grid and count pixels covered more than once. "Flipped" misses overlaps that aren't mirrored.
- **Gap between islands in pixels** at 512 and 1024, the padding that stops bakes bleeding.
- **Stretch from singular values:** Sander's L2 and L∞ stretch, conformal (angle) distortion σ₁/σ₂ and symmetric Dirichlet energy, per triangle after normalising global scale. The "badly scaled" ratio misses stretch that keeps area.
- **Texel density spread** (coefficient of variation) across islands and parts.
- **Seam visibility:** seam length weighted by how open the surface is (rays from 26 directions), as a share of visible edge length.
- **Repeat timings** with CPUs reserved, three runs per method.
- Re-run every earlier setup with these measures.

### S6. UVgami Less Stretch, then a better pack (combination 5)
- Keep UVgami's islands. Try Pack Islands with Concave and Convex shapes, margins 0.001–0.005, scaling on and off.
- Try one extra cut inside the largest island, taken from Smart UV Project's seams, then Minimum Stretch on that island only.
- Pass if space used ≥ 55% with badly scaled under 1.5%.

### S7. UVgami on half a head, then mirror (combination 6)
- (a) UVgami on the half, then Mio3 Unwrap Virtual Mirror. (b) UVgami on the half, then a plain Mirror modifier, which copies the UVs onto the other side. (c) `mirror_smart` as the baseline.
- Measure the half alone, so deliberate overlap isn't counted as a fault.
- Pass if badly scaled is under 1.5% with about 5 islands per half and no overlap within the half.

### S8. Split by part (combination 7)
- A composite asset: the head, crate and cloth joined into one object, one material per part.
- Route: separate by material, run each part's best method, join, average island scale, pack once.
- Baselines on the whole object: Smart UV Project, UVgami Auto and Auto Unwrap.
- Measure each part, and texel density spread across parts.

### S9. Two UV layers (combination 8), plus small follow-ups
- UV0 for textures (UVgami Less Stretch or Smart UV + Minimum Stretch); UV1 for lightmaps (xatlas, Lightmap Pack, or Smart UV re-packed).
- Check UV1 has no overlap and gaps of at least 4 px at 512. Bake ambient occlusion into UV1 at 512 with Cycles and measure dark lines at its seams against interior edges. Export glTF and confirm both layers.
- Follow-ups: importance weights on good cuts (`smart_slim:80:30` with the face weight), UVgami Fewer Seams, UniV finishing tools against Mio3.
- Not run without approval: PartUV (5 GB download and a CUDA environment), and the user's real assets.

## Outcomes of the second round (run 1 December 2026)

Every earlier setup was re-run with the new measures (see [research-judging.md](research-judging.md) and the rules at the top of [analyse.py](analyse.py)), plus a 14-model breadth check and five timing repeats. Numbers below use symmetric Dirichlet p95 for distortion (1 = none; 1.025 is PartUV's limit, 1.25 a 2:1 stretch) and seam length per √area for seams.

| Spike | Result | Verdict |
| --- | --- | --- |
| S5 measures | Added singular-value distortion, folds per island, collapsed-UV share, raster coverage and overlap, island gaps in pixels, texel-density spread, seam openness, five timing repeats and a 14-model breadth set. Two critic passes found and fixed: Virtual Mirror never acting, flat 2D models counted as organic, collapsed triangles dropped from distortion, a distortion bound looser than claimed, a re-pack with 3 px gaps, and a broken UV copy in the two-layer route. | Adopt; all docs now use these measures |
| S6 UVgami + a better pack | No pack setting lifts UVgami Less Stretch's 5-island head past 43% at gaps ≤ 2 px (Concave or Convex, any margin, scaling on or off). The islands already fill 79% of their convex hulls, better than Auto Unwrap's 76%: the limit is a few large islands, not their shape or the packer. Cutting the largest island along Smart UV's seams reaches 59–62%, but with 32–34 islands and seams 4.3 → 9.4 per √area. On the crate the split lowers coverage. | Reject as a general fix; split only where texture space matters more than seams |
| S7 symmetric head | UVgami Less Stretch on the half + a plain Mirror modifier: 6 islands, seams 3.0, p95 1.047, 3.5 s. Mio3 Virtual Mirror re-unwraps the half (Angle Based, from its source): on UVgami's seams it wrecked the layout (p95 5.72, 71% badly scaled); on Smart UV 80° seams it lowered distortion (1.574 → 1.023) but left 205 triangles outside the square and 1.6% self-overlap. An earlier "Virtual Mirror stretched 7.9%" was wrong: the operator had done nothing. | Adopt UVgami half + Mirror modifier; Virtual Mirror only with checking |
| S8 split by part | On the composite (head + crate + cloth as one object): per-part routing gives 30 islands at p95 1.036 (UVgami head) or 93 at 1.035 (all free), and even density across parts (max/min 1.01). Whole-object UVgami Less Stretch: 51 islands, 1.030. Auto Unwrap: 29 islands, 1.187, best coverage (74%). Smart UV 80° + Minimum Stretch on the whole composite cut the crate badly (part p95 5.76, invalid). | Adopt per-part routing for mixed assets in a free pipeline |
| S9 two UV layers | Smart UV and xatlas lightmap layers passed on the head and crate: no overlap or folds, gaps ≥ 15 px at 1024, texture layer unchanged, both texture-coordinate sets kept in glTF. The xatlas route returns xatlas's own mesh (head 7,872 → 7,991 faces). A first version copied UVs between the two meshes inexactly and broke the crate's texture layer; the critic caught it and the copy is now exact by shared vertices. UVgami's xatlas engine hung past 600 s whenever the mesh carried Smart UV + Minimum Stretch UVs: 5 of 5 times on the head and once on the crate, even with seams cleared. Cause unknown. Lightmap Pack gives one island per face (7,872 on the head). The bake is a smoke test only: at these gaps it can't show bleed. | Adopt Smart UV or xatlas lightmap layers, with the caveats |
| Follow-ups | Minimum Stretch iterations matter with good cuts (head 1.038 at 10 → 1.005 at 100; cloth 1.042 → 1.018; crate flat from 10), not with bad ones (conformal p95 1.75 at every count). Importance weights work: face density ×1.23 (factor 1) and ×1.50 (factor 5); negative factors are ignored. UVgami Fewer Seams trades too much (head p95 1.70). UniV Quadrify matched Mio3 Gridify on the cloth and was invalid on the crate (folds, 8% overlap). | See README |
| UVgami failures | A second Blender process loading a file on the same profile empties UVgami's part folders (its load handler calls `clear_io_dir`): reproduced 2 of 2 times, with 10 of 10 serial controls succeeding. Logs: `out/evidence/uvgami_repro/`. | Run UVgami jobs on a profile no other Blender uses |
