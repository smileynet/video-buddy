# Proposal: T1–T5 Worked-Example Companion Repo & `media-helper` Updates / Spikes

**Date:** 2026-12-07
**Context:** Requested during the [3D Texturing & Materials Guide Suite](../../guides/texturing-workflows-hub/review.html) review:
- **Decision 3:** Build runnable worked-example companions across **T1–T5**, propose a separate repository to hold detailed results/artifacts, and evaluate what belongs in `media-helper`.
- **Decision 6:** Review `d:\code\media-helper` and propose concrete CLI/skill updates and bounded technical spikes grounded in our texturing findings before applying T2/T3/T4 rules to a game asset pipeline.

> **Status:** Proposal only — neither `d:\code\media-helper` nor a new companion repository has been modified yet.

---

## Part A — Companion Repository Architecture for T1–T5 Worked Examples

### 1. Why Binary Companions & Trial Results Should NOT Live in `video-buddy`

`d:\code\video-buddy` is the media-intake and guide-authoring workbench (`vb-workspace/` is Git-ignored, and `docs/guides/` tracks static HTML + compact `≤ 1 MiB` JPEG evidence frames). Storing `.blend` scenes, 2K/4K Cycles bakes (`.png`/`.exr`), Godot `.tres` imports, and Tier 5 trial screenshots/renders directly inside `video-buddy` would bloat repository clone size and mix reference guides with executable build pipelines.

Meanwhile, `d:\code\media-helper` (`README.md`, `docs/cleanup-and-lfs.md`, `examples/`) intentionally keeps `examples/` tiny (`folding_field_beacon`, `harbor_pier_tilemap`, `harbor_reprise_scene`, `mara_vance_character`) — script-first regression fixtures rather than multi-guide human-authored binary galleries or full 2K texture packs.

### 2. Three Placement Options Compared

| Option | Location | Strengths | Weaknesses | Verdict |
|---|---|---|---|---|
| **1. Dedicated Companion / Lab Repo** (e.g., `d:\code\texturing-companions` or `d:\code\3d-texturing-lab`) | Standalone Git + path-scoped Git LFS repo initialized with `mh init --lfs` | Clean isolation for T1–T5 `.ptex` + `.blend` + `.glb` + 2K bakes + Tier 5 trial logs; applies `media-helper`'s 4-tier storage matrix cleanly; keeps `video-buddy` lightweight and `media-helper` focused on reusable CLI/skills | Adds one more repo to clone/manage (links from `video-buddy` point to GitHub URL or sibling path) | **Recommended** for full worked examples + trial results (or host under an existing sibling repo like `d:\code\3d-pipeline` or `d:\code\asset-production` if you prefer fewer repos) |
| **2. Inside `d:\code\media-helper\examples\`** | Subdirectories under `d:\code\media-helper\examples\` | Zero extra repo setup; covered directly by `media-helper` CI & `verify_repo.py` | Pollutes `media-helper` with tutorial-specific binary `.blend`/2K `.exr`/`.png` bakes and Tier 5 human trial logs; triggers LFS fetch burden on CLI contributors | **Not recommended** for full T1–T5 binary packs |
| **3. Hybrid Split** (**Companion Repo + Selective Graduation**) | Rich T1–T5 companions & Tier 5 trial results in companion repo; reusable `bpy` helpers + tiny procedural regression fixtures graduate to `media-helper` | Best separation of concerns: tutorial artifacts & trial logs stay organized in the companion repo, while verified automation rules graduate into `mh` CLI/skills with zero LFS bloat | Requires explicit promotion checklist after spikes pass | **Recommended overall** (Option 1 + upstream graduation) |

> **Sibling check on disk:** `d:\code\3d-pipeline`, `d:\code\asset-production`, and `d:\code\shader-library` already exist in `d:\code\`. If you want zero new GitHub repos, a dedicated folder inside `3d-pipeline` (or a fresh `d:\code\texturing-companions` repo) gives the same clean boundary.

### 3. Proposed Companion Repository Layout & 4-Tier Storage Policy

Follow `d:\code\media-helper\docs\cleanup-and-lfs.md` literally:

```text
texturing-companions/
├── .gitattributes                 # Path-scoped LFS: *.blend, 2K *.png/*.exr, heavy *.glb > 500 KB
├── .gitignore                     # .media-cache/, .scratch/, *.blend[1-9], *_raw_render/
├── README.md                      # Quick launcher + version matrix (Blender 5.2.5, MM 1.8, Godot 4.7.1)
├── media/project.toml             # [tools] blender = "5.2"
├── trials/                        # Tier 5 human trial logs & timed results (T2, T4, T1)
│   ├── README.md
│   └── 2026-12-xx-results.md      # Completed trial feedback + measured build times
├── t1-fast-trim-concept/
│   ├── asset-blueprint.yaml       # Primitive sci-fi probe metric bounds
│   ├── build_probe.py             # Modular bpy script (procedural hull + Project/Cylinder/Radial disc UVs)
│   ├── shaders/ao_edge_wear.py    # Free 2x AO + Noise Principled BSDF alternative to Hull Shader Factors
│   └── preview_sheet.png          # Compact turntable/wireframe sheet (<= 500 KB, ordinary Git)
├── t2-deadlock-tile-mm/
│   ├── deadlock_tiles.ptex        # Plain JSON Material Maker v1.8 graph (ordinary Git, ~30-80 KB)
│   ├── exports_blender/           # 2K/1K _albedo.png, _normal.png, _rough.exr, _occlusion.exr, _displace.exr (LFS)
│   ├── verify_blender.py          # Headless Blender 5.2 shader + angled-light preview check
│   └── preview_sheet.png          # Ordinary Git
├── t3-mm-blender-godot-bridge/
│   ├── lava_pbr_bridge.ptex       # Full Static PBR Material + Smooth Curvature + Roughness/HBAO
│   ├── exports_godot/             # _orm.png + Godot 4 .tres (Standard & ORM)
│   ├── verify_godot_headless.sh   # Imports .tres/_orm.png into Godot 4.7.1 headless test scene
│   └── preview_sheet.png
├── t4-game-ready-trim-sheet/
│   ├── trim_highpoly_source.blend # 2x2m 3-band strips + Bool Tool dimples (LFS)
│   ├── build_and_bake_trim.py     # Headless Cycles Selected-to-Active bake (Diffuse Metallic=0, Emit Metallic, Normal, Roughness, AO)
│   ├── bakes_2k/                  # Baked 2K trim maps (LFS) + UV guide viewport render
│   ├── modular_wall_test.glb      # Exported test wall using mio3_uv/metric UV rules
│   └── inspect_report.json        # Per-surface texel density + mh blender inspect output
└── t5-painterly-ucupaint-kuwahara/
    ├── ucupaint_stylized_prop.blend # Unlit Emission/Edge-Detect base (LFS)
    ├── shader_5x5_kuwahara.py     # Procedural 5x5 Closure + Repeat Zone Blender 5.2 node builder
    └── preview_sheet.png
```

**Why `.ptex` belongs in ordinary Git:** Material Maker `.ptex` files are human-readable JSON graphs (typically `10–100 KB`), diff cleanly, and require zero Git LFS pointers. Only multi-megabyte 2K `.exr`/`.png` bakes and sculpted `.blend` sources use path-scoped LFS (`docs/**` and preview sheets stay outside LFS so offline review always works).

---

## Part B — `media-helper` Updates & Bounded Technical Spikes Roadmap

Reviewing `d:\code\media-helper` (`src/media_helper/core/doctor.py`, `src/media_helper/blender/runner.py`, `src/media_helper/blender/scripts/{scene_kit.py,inspect_mesh.py,export_gltf.py,render_plate.py}`, `skills/model-blender-3d/references/game-prop-texturing.md`, and `docs/proposals/01–18`) shows strong Blender `5.2.5` mesh/turntable/plate coverage (`R4` in Proposal 18), alongside **five clear gaps** exposed by our Material Maker, trim-sheet, and painterly workflows.

Following `media-helper`'s documented empirical-spike discipline (`Proposal 04` / `Proposal 18`: prove with bounded experiments before cementing CLI subcommands or skill rules), here is the proposed work package (**Proposal 19** inside `media-helper`):

### Spike 1 — Material Maker `1.8` CLI Wrapping, EXR-in-`Blender` Target & Shader Wiring

- **Observed gap today:**
  - `mh doctor` (`src/media_helper/core/doctor.py:20-21`) checks `blender`, `ffmpeg`, `ffprobe`, `elevenlabs`, `node`, `agy`, `git`, `git-lfs`, with **no** `material_maker` detection.
  - Our **2026-12-07 empirical smoke test** on Windows with installed `Material Maker 1.8` (`Godot 4.7.2`) uncovered critical CLI bugs/constraints:
    1. `--headless` crashes immediately (`0xC0000005` / `-1073741819`) because Material Maker relies on Vulkan Forward+ RenderingDevice (`RTX 5070`).
    2. Passing `-t Blender` gets partially intercepted by Godot's built-in `-t` (`--always-on-top`) flag, falling back to `Godot/Godot 4 ORM` (`_orm.png` + `.tres`), while direct `--target Blender` and `--target Unity/Standard` crashed (`0xC0000005`) right after printing `Output dir:` on Windows `v1.8`.
    3. Meanwhile, static inspection of `.references/material-maker/addons/material_maker/nodes/material.mmg:34-85,605` shows `Blender` export emits mixed PNG + float EXR (`_albedo.png`, `_normal.png`, `_emission.png`, `_rough.exr`, `_metal.exr`, `_displace.exr`, `_sss.exr`, `_occlusion.exr`) with a vestigial `"export_extension": "tres"`, and `Godot/Godot 4 Standard` writes `format=2` at line `605`.
    4. `scene_kit.make_pbr_material()` (`src/media_helper/blender/scripts/scene_kit.py:103-139`) only sets scalar defaults (`Base Color`, `Metallic`, `Roughness`) and has no image-set loader for mixed PNG/EXR PBR maps.
- **Bounded spike goals:**
  1. Isolate why `--target Blender` crashes in `material_maker.exe` CLI (test user profile `user://export_targets`, `--output-file`, custom `.mmg` preset vs GUI export, or invoking a tiny `Material Maker` export helper script) — determine whether unattended Blender PBR export from `.ptex` can run deterministically on Windows/Linux or requires exporting `Godot/Godot 4 ORM` + channel-splitting `_orm.png` into R/G/B (`AO`, `Roughness`, `Metallic`) in Python/Pillow! *(That fallback guarantees zero-crash automated `.ptex` → Blender PBR extraction even if upstream v1.8 `--target Blender` stays broken.)*
  2. Prototype `scene_kit.make_textured_pbr_material(name, map_dir, prefix)` supporting mixed Material Maker PNG/EXR maps AND split `_orm.png` textures (`sRGB` Albedo/Emission vs `Non-Color` Normal/Roughness/Metallic/AO + bump/displacement, matching `Node Wrangler Ctrl+Shift+T`).
  3. Add optional `material_maker` binary check to `mh doctor` (optional like `godot`, with explicit warning on Windows CLI `--headless` constraint).

### Spike 2 — Per-Surface Texel Density & Trim-Sheet Audits in `inspect_mesh.py`

- **Observed gap today:**
  - `skills/model-blender-3d/references/game-prop-texturing.md:5-11` already requires **per-surface `px/m` checks** (noting an area-weighted median hides a 10th-percentile surface at `52 px/m`), **metre-mapped UVs** over `smart_uv_unwrap`, and **3-surface / draw-call budgets**, **but `src/media_helper/blender/scripts/inspect_mesh.py` does not compute texel density or per-material UV metrics yet!** It only checks boolean UV layer presence (`missing_uvs`), triangle count, manifoldness, grounding, and bounds.
- **Bounded spike goals:**
  1. Extend `inspect_mesh.py` (using pure `bmesh` + Blender `bpy`, zero add-on dependencies) with optional `--tex-res W,H` and `--target-px-per-m` flags to compute per-material-slot `px/m` (`min`, `p10`, `median`, `p90`, `max`) and area-weighted variance, surfacing out-of-band surfaces cleanly in `metrics` / `warnings`.
  2. Add an optional `--trim-bands` (horizontal/vertical UV strip tolerance) check for T4 trim-sheet props so U-tiling bands spanning outside `[0, 1]` horizontally don't falsely fail while V-clamped bands catching neighbor strips trigger a clear warning.
  3. Update `game-prop-texturing.md` with the trim-sheet exception/rule alongside single-tile grain props and print atlases.

### Spike 3 — Headless Cycles `Selected to Active` Trim/Decal Baker & Normal-Space Checker

- **Observed gap today:**
  - T4 (`ga89MuH_ubk` + `F-UqAcw7Uqw` + `sny8ot97Ixc`) documented repeated human failure modes: black `Diffuse` bakes when `Metallic > 0`, unapplied booleans causing speckled holes, inverted face normals causing blank normal bakes, missing `Diffuse`-vs-`Emit` Metallic separation, and OpenGL (`+Y`) vs DirectX (`-Y`) normal green-channel flips across Blender/Godot/Unity vs Unreal.
  - `media-helper` currently has `render_plate.py` (camera passes) and `toon_kit.py`, but no texture-sheet baker (`Selected to Active`).
- **Bounded spike goals:**
  1. Prototype `mh blender bake-trim <source.blend> --out-dir <dir>` (driving GPU Cycles via `scene_kit.configure_cycles_gpu()`):
     - Pre-flight check: detect non-applied modifiers / inward-pointing face normals (`Shift+N` / consistent outward normal check) and fail fast with exact object names before wasting GPU bake minutes.
     - Force temporary `Metallic = 0` copy for `Diffuse` color bake + direct `Emit` bake for `Metallic` mask + `Roughness` + `Normal` (`OpenGL +Y` default, optional `--normal-convention directx`) + `Ambient Occlusion` (all data passes strictly under `compat.apply_data_pass_settings(..., view_transform="Raw")`).
  2. Add a fast unit/image check (`mh image check-normals` or inside bake output) verifying normal map RGB mean (`~(128, 128, 255)` flat vector baseline, `0–255` range, no `AgX` washout).

### Spike 4 — Godot `4.7.1` PBR / ORM & Vertex-Color (`COLOR_0`) Round-Trip Gate

- **Observed gap today:**
  - `game-prop-texturing.md:15,35-37` already notes subtle Godot `4.7.1` issues (`COLOR_0` linear vs sRGB mismatch between Compatibility and Forward+ renderers; `GLTFDocument` losing `vertex_color_use_as_albedo`), and our `material-maker` audit (`eNmRe2I8SiI` + `material.mmg:605`) noted Material Maker's `Godot 4 ORM` `.tres` export vs `format=2` legacy header in `Godot 4 Standard`.
- **Bounded spike goals:**
  1. Run a repeatable `godot --headless` (using `Godot 4.7.1.stable` already on PATH!) import + pixel-readback smoke script against:
     - Material Maker's `Godot/Godot 4 ORM` `.tres` + `_orm.png` export;
     - A T4 Blender `5.2.5` trim-sheet `.glb` exported via `mh blender export-glb`;
     - A vertex-tinted prop matching `game-prop-texturing.md`.
  2. Confirm whether `Godot 4 Standard`'s `format=2` `.tres` throws load warnings in Godot `4.7.1` and document an exact clean rule in `skills/model-blender-3d/`.

### Spike 5 — Painterly Material & Texture-Variation Pre-Check (`ucupaint` / Kuwahara)

- **Observed gap today:**
  - `9mQMGIa96wg` visual enrichment confirmed Blender `5.2.0`'s `Paint Filter` compositor node requires underlying object/surface color variation — flat uniform shaders collapse under `Simplification`, and `T5` showed two distinct Blender-native paint pipelines (`ucupaint` emission/edge-detect baking vs Shader Editor `Closure` + `Repeat Zone` Kuwahara).
- **Bounded spike goals:**
  1. Measure whether `critic/prep.py` or `mh image` should add a simple local-variance / flat-region advisory metric when evaluating stylized/painterly textures prior to compositing.
  2. Test `scene_kit` compatibility with Blender `5.2` `CompositorNode` `Paint Filter` and `ShaderNode` `Repeat Zone` (`introspect_rna` check cleanly).

---

### Proposed Skill & Documentation Changes Inside `d:\code\media-helper` (After Spikes Pass)

1. **Author `docs/proposals/19-procedural-and-trim-texturing-pipeline.md`** (matching `media-helper`'s numbered `docs/proposals/01..18` convention) specifying exact ticket scopes, clean-room licensing (no GPL-3.0 code copied from `mio3_uv`/`ucupaint` into MIT `media-helper`), and regression fixtures.
2. **Extend `skills/model-blender-3d/references/game-prop-texturing.md`** beyond flat-shaded low-poly props to cover **trim-sheet UV rules** (when horizontal wrapping is legal vs clamped V-bands), **OpenGL `+Y` vs DirectX `-Y` normal validation**, and **Material Maker `.ptex` → Blender/Godot hand-off** (noting Windows CLI `--headless` crash and `_orm.png` split workaround if Spike 1 confirms it).
3. **Evaluate a focused new skill (`skills/texture-pbr-and-trims/SKILL.md`)** OR sub-sections inside `model-blender-3d` + `reference-and-blueprints`, routed from `skills/media-router/SKILL.md` once Spikes 1–3 land working `mh` commands.

---

## Decisions Needed to Kick Off Next Phase

1. **Companion Repo Home:** Create a dedicated `d:\code\texturing-companions` repo (using `mh init --lfs` 4-tier layout), OR place companions inside an existing sibling repo (`d:\code\3d-pipeline` / `d:\code\asset-production`)?
2. **`media-helper` Priority Order:** Which of Spikes 1–5 should move into `d:\code\media-helper/docs/proposals/19-*.md` + tickets first? *(Recommended order for a game pipeline: Spike 2 texel density in `inspect_mesh.py` → Spike 1 Material Maker export/ORM wrapper → Spike 3 headless trim baker → Spike 4 Godot `4.7.1` verification → Spike 5 painterly QA.)*
3. **Target Game Project:** Which local game project (`d:\code\...`) will receive the T2/T3/T4 rules first, and what is its target renderer (Godot `4.7.1` Forward+ / Compatibility, Unity, WebGPU/Three.js, etc.) and target texel density (e.g., `256 px/m` or `512 px/m`)?
