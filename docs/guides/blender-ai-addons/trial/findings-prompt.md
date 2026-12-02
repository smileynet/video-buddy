# Prompt: apply the UV unwrap trial findings

Paste the block below into a new agent session, or hand it to a person, to apply what the trial found. Every path is absolute.

---

You are setting up automatic UV unwrapping for Blender assets. A trial on 1 December 2026 compared 35 unwrap setups on three stand-in models: a subdivided Suzanne head, a bevelled crate with boolean holes, and a draped cloth sheet. It also ran a composite of all three, a two-layer lightmap check, and a breadth check on 14 common test models (8 organic, 3 CAD, a teapot and 2 flat meshes), decimated to at most 10,000 faces. It ran on Linux with Blender 5.2.5 LTS. An adversarial critic reviewed the measures and conclusions twice. Use the findings to choose a method for each asset, then prove the choice on a few real assets before scaling up.

## How results were judged

- **Distortion:** symmetric Dirichlet energy, 95th percentile over the surface, normalised so 1 means none. 1.025 matches PartUV's limit; 1.25 is a 2:1 stretch.
- **Seams:** seam length ÷ √(surface area).
- **Valid** means all of these hold:
  - Folds cover at most 0.1% of the surface.
  - Unintended overlap is under 0.5%.
  - Collapsed UVs cover at most 0.1%.
  - Nothing is outside the 0–1 square after one shared re-pack.
- **Ranking:** there is no single winner. A model's "front" lists the valid results that no other result beats on both seams and distortion.

## What was found

| Asset | Use | Measured | Avoid |
| --- | --- | --- | --- |
| Open sheet with one border (cloth panel, flag, decal) | Clear seams, then Unwrap › Minimum Stretch, Fill Holes, 50 iterations. For straight patterns on a quad grid, add Mio3 UV Gridify or UniV Quadrify. | 1 island, distortion 1.093, 93% coverage, about 1 s. With Gridify: 1.071, no folds, 99%. Tested on one regular quad drape only. | Smart UV Project alone (158 islands, folds) |
| Organic (character, creature, scan) | UVgami **Less Stretch**, from its panel for commercial work. For scripted commercial work, use Smart UV Project at 80° + Minimum Stretch (30–100 iterations), if many islands are acceptable. | UVgami Less Stretch was on the front for 8/8 organic test models at the 2:1 bound, with a median of 8 islands and distortion 1.038. It made 0/8 at the strict 1.025 bound. Smart UV + Minimum Stretch made 6/8 at both bounds, with about 200 islands. | **Auto Unwrap at its defaults:** 0/8, median distortion 3.23, often one big island with uneven texture scale. It was fine on the head stand-in, so check it on your own models. Also avoid sharp-edge seams, border-only unwraps, Mio3 Relax and UVgami Fewer Seams. |
| Symmetric organic, tight texture budget | UVgami Less Stretch on one half (bisect at the symmetry plane), then a plain Mirror modifier. | 6 islands, distortion 1.047, 3.5 s; the texture area is halved. | Mio3 Unwrap Virtual Mirror without checking. It re-unwraps the half: on UVgami's seams the distortion rose to 5.7. |
| Hard surface (bevels, booleans, CAD) | Any of: Auto Unwrap (fewest islands), UVgami's xatlas engine or Less Stretch, or Smart UV + Minimum Stretch 10 (free). | Crate: Auto Unwrap 12 islands, 1.002; xatlas 1.006, 85% coverage; Smart UV + Minimum Stretch 1.007. Across 3 CAD models: xatlas 3/3 fronts and Auto Unwrap 1/3. | Sharp-edge seams on bevels. Mio3 Rectify on every island. UniV Quadrify on the crate (folds, overlap). |
| Mixed asset in one object | Separate by material, unwrap each part with its own method, join, Average Islands Scale, pack once. | 30 islands, distortion 1.036, even density across parts. | Smart UV + Minimum Stretch on the whole object, which broke the crate part. |
| Trim sheets | Smart UV Project, then Mio3 Gridify and Orient World. | Square grid on the crate, distortion 1.171. | Rectify on every island at once |
| Lightmaps | A second UV layer from Smart UV, re-packed with gaps of at least 4 px, or from xatlas. | No overlap or folds; gaps of 15 px or more at 1024; both layers kept in glTF. xatlas returns its own mesh, with some faces split. | Lightmap Pack on dense meshes (one island per face). UVgami's xatlas step on a mesh carrying Smart UV + Minimum Stretch UVs (hung every time). |

Rules that came out of the trial:

1. **Pass every Blender unwrap setting explicitly in scripts.** `bpy.ops.uv.unwrap` reads any setting you leave out from the scene's tool settings, and writes the ones you pass back to them.
2. **Check that add-on operators really changed the UVs.** Mio3 UV and UniV act only on UV-selected corners, and otherwise report FINISHED while doing nothing. Set `loop.uv_select_vert = True` in Edit Mode first, and compare a hash of the UVs before and after.
3. **Re-pack before baking.** Delivered gaps between islands at 1024² were:
   - UVgami and xatlas: 0–1 px
   - Auto Unwrap: 2–3 px
   - Smart UV: 7–12 px

   Engines ask for 4 px. `pack_islands(margin_method="FRACTION", margin=0.003)` gave at least 4 px.
4. **Minimum Stretch:**
   - 10 iterations, Blender's default, gets most of the way.
   - 30–100 iterations help on curved or draped models (head 1.038 → 1.005).
   - With bad cuts, nothing helps.
   - Importance weights work: the face got 1.23× (factor 1) or 1.50× (factor 5) the texel density. Negative factors are ignored.
5. **Give each UVgami job a Blender profile that no other process uses.** Any Blender process that loads a file on the same profile empties UVgami's part folders and breaks the running job. This was reproduced 2 of 2 times. Logs are in `out/evidence/uvgami_repro/`.
6. **Licences:**
   - UVgami's engines are free, but their licence forbids running them from a script, server or pipeline for commercial purposes. Run it from its panel, or get the author's permission.
   - Blender, Mio3 UV, UniV and Auto Unwrap's bundled engine are GPL.
   - Auto Unwrap 2 costs $18. Its unwrap runs only through Blender's interface, so scripts drive it under `xvfb-run` (see `au_runner.py`).
   - UniV also needs the interface (see `univ_runner.py`).

Limits:
- Three stand-ins and 14 decimated test meshes narrow the choice, but they don't settle it.
- No number judges whether a seam is hidden, so look at the checker renders.
- Times are medians of five runs on a shared, loaded machine. On the head:

| Setup | Median time |
| --- | --- |
| Smart UV + Minimum Stretch | 1.9 s |
| xatlas | 8 s |
| Auto Unwrap | 28 s |
| UVgami Balanced | 36 s |
| UVgami Less Stretch | 52 s |

- Not tested:
  - UVgami's PartUV engine (5 GB download)
  - Zeeks Auto UV Unwrap
  - Auto Unwrap's non-default engines on the test meshes
  - irregular or triangulated open sheets

## How to apply it

1. Classify each asset: open sheet, organic, symmetric, hard surface, mixed, trim sheet, or lightmap.
2. Pick the method from the table. Run it with the trial harness on a copy of your `.blend`. Name the mesh objects and set `TRIAL_ASSETS`, for example `TRIAL_ASSETS=my_head,my_crate`.
3. Run `python3 analyse.py` and read `results.md`. Accept a result only if all of these hold:
   - it is valid;
   - its distortion is within your bound;
   - checker squares stay square;
   - seams fall in hidden creases.
4. Re-pack with at least 4 px gaps before baking.
5. Run `python3 make_compare.py` to rebuild the visual page if you add runs to the stand-ins.
6. Keep paid and licensed binaries out of Git. Everything under `trial/out/` is ignored.

Commands, from `/home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial`:

```bash
export BLENDER_USER_RESOURCES=/home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/out/blender5_profile
```

```bash
TRIAL_ASSETS=cloth blender5 -b out/assets.blend -P uv_trial.py -- boundary_slim+gridify
```

```bash
TRIAL_ASSETS=organic blender5 -b out/assets.blend -P uv_trial.py -- smart_slim:80:30
```

```bash
BLENDER_USER_RESOURCES=$PWD/out/blender5_profile_uvgami TRIAL_ASSETS=organic blender5 -b out/assets.blend -P uv_trial.py -- mirror_uvgami:modifier
```

```bash
python3 analyse.py
```

## Generated docs and artifacts

Docs (untracked; nothing committed):
- Guide: /home/sam/code/video-buddy/docs/guides/blender-ai-addons/guide.html. See stage 2, the UV alternatives, and "Optional: the UV unwrap trial".
- Guide README: /home/sam/code/video-buddy/docs/guides/blender-ai-addons/README.md
- Provenance: /home/sam/code/video-buddy/docs/guides/blender-ai-addons/provenance.json
- Visual comparison page (self-contained): /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/compare.html
- All result tables (generated): /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/results.md
- Trial README (which to use when, findings, commands, measures, caveats, repository health): /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/README.md
- How to judge unwraps (cited research): /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/research-judging.md
- Spike plans and outcomes, both rounds: /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/next-spikes.md
- This prompt: /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/findings-prompt.md
- Source note from the video: /home/sam/code/video-buddy/vb-workspace/notes/best-ai-addons-for-blender.md
- Video frames: /home/sam/code/video-buddy/docs/guides/blender-ai-addons/evidence/

Scripts, all in /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/:
- `make_assets.py`: builds the stand-ins.
- `make_composite.py`: builds the composite.
- `make_breadth.py`: builds the breadth set.
- `uv_trial.py`: unwraps and renders.
- `uv_metrics.py`: the measures.
- `analyse.py`: the judging rules and `results.md`.
- `make_compare.py`: the page.
- `uvgami_driver.py`: UVgami headless.
- `au_runner.py`: Auto Unwrap via xvfb.
- `univ_runner.py`: UniV via xvfb.

Outputs (Git-ignored):
- Per-setup results (`metrics.json`, `result.blend`, `checker_*.png`, `uv_*.png`): /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/out/b5/. The first trial's raw results are in the `*.first` folders.
- Assets:
  - /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/out/assets.blend
  - /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/out/composite.blend
  - /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/out/breadth.blend
  - Downloaded test meshes: /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/out/ext_models/raw/
- UVgami failure evidence: /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/out/evidence/uvgami_repro/
- Auto Unwrap results:
  - /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/out/auto_unwrap.blend
  - /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/out/au_rec.blend
  - /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/out/au_composite.blend
  - /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/out/au_breadth.blend
- Isolated Blender 5 profiles:
  - Main (UVgami with OptCuts and xatlas engines, Mio3 UV 2.2.0, UniV 4.0.0, Auto Unwrap): /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/out/blender5_profile/
  - UVgami-only copies: `blender5_profile_uvgami/`, `blender5_profile_repro/`
- Auto Unwrap purchase (paid; do not redistribute): /home/sam/code/video-buddy/docs/guides/blender-ai-addons/trial/out/purchased/auto_unwrap_v2.1.1_linux.zip
- Blender 5.2.5: /home/sam/.local/opt/blender-5.2.5-linux-x64, run as `blender5`
