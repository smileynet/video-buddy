# Prior Art Exploration and 16-Video Digest Triage: 3D Texturing Workflows

Research date: 2026-12-07

## Provenance

This report records the findings from cloning and statically inspecting all seven prior-art repositories in `.references/` (Git-ignored) and executing the full `/digest` workflow across all 16 recommended YouTube videos from [texturing-workflows-guides-proposal-2026-12.md](texturing-workflows-guides-proposal-2026-12.md).

### Cloned Prior-Art Repositories (`.references/`)

| Repository | Commit SHA | Ref / Tag | License (Verified on Disk) |
| --- | --- | --- | --- |
| [`RodZill4/material-maker`](https://github.com/RodZill4/material-maker) | `8ab66fa` | `master` (`config/actual_release="1.8"`) | MIT (`LICENSE.md`) |
| [`leukbaars/DreamUV`](https://github.com/leukbaars/DreamUV) | `aecc2b5` | `master` | CC0 (`__init__.py:1-2`) |
| [`mio3io/mio3_uv`](https://github.com/mio3io/mio3_uv) | `5a1a212` | `main` (`v2.2.0`) | GPL-3.0-or-later (`LICENSE`, `blender_manifest.toml`) |
| [`ucupumar/ucupaint`](https://github.com/ucupumar/ucupaint) | `64f829b` | `master` (`v3.0.2`) | GPL-3.0-or-later (`COPYING`, `blender_manifest.toml`) |
| [`mrven/Blender-Texel-Density-Checker`](https://github.com/mrven/Blender-Texel-Density-Checker) | `3737a8c` | `v2026.1.1` (`master`) | GPL-3.0-or-later (`LICENSE`, `texel_density/blender_manifest.toml`) |
| [`franMarz/TexTools-Blender`](https://github.com/franMarz/TexTools-Blender) | `89cb4cf` | `master` (`v1.6.2` in `bl_info`) | GPL-3.0-or-later (`LICENSE.txt`) |
| [`REDxEYE/SourceIO`](https://github.com/REDxEYE/SourceIO) | `cc9f7af` | `master` (`v6.1.0`) | MIT (`LICENSE`) |

### Local Digest Artifacts (`vb-workspace/`, Git-ignored)

- **URL list:** `vb-workspace/intermediates/texturing-digest-urls-2026-12-07.txt` (16 URLs)
- **Manifest:** `vb-workspace/intermediates/digest-manifest-20261208_022126.json` (`16/16` succeeded, `0` failed, `4` captionless videos transcribed via Whisper)
- **Compiled digest:** `vb-workspace/notes/digests/digest-2026-12-07.md`
- **Per-video breakdowns:** `vb-workspace/notes/digests/2026-12-07/video_<id>.md` (16 files)
- **Per-video triage summaries:** `vb-workspace/intermediates/summaries/video_<id>.md` (16 files)

---

## Part 1 — Prior Art Findings & Compatibility Matrix

### Compatibility & Role Matrix (Static Source Inspection)

| Repo | Target App / Version | Blender 5.3 Verdict | Key Guide Mapping |
| --- | --- | --- | --- |
| `material-maker` (`8ab66fa`) | Standalone v1.8.0.0 (Godot 4.7) | N/A (exports PNG/EXR for Blender; `.tres` for Godot) | Guide 2 (`XfMCpjomkSM`), A3 |
| `DreamUV` (`aecc2b5`) | Blender 5.0+ (`uv_select_vert` migrated 2026-04-16) | **Confirmed 5.x** (breaks on 4.x; `DUV_UVBoxwrap.py` unmigrated & disabled) | Guide 1 (`Oz2alwiACy0`), A1 |
| `mio3_uv` (`5a1a212`) | Blender 5.0–5.2+ (`blender_version_min = "5.0.0"`) | **Confirmed 5.x** (incompatible with 4.x; use v1.5 for 4.x) | Guide 1, A1 |
| `ucupaint` (`64f829b`) | Blender 4.2–5.3 (`is_bl_newer_than(5, 3)` present) | **Confirmed 5.x** (minor `ShaderNodeMixRGB` alias in tangent vector displacement only) | Guide 1 (alt), A2, A4 |
| `Blender-Texel-Density-Checker` (`3737a8c`) | Blender 3.0–5.x (`blender_version_min = "4.2.0"`) | **Confirmed 5.x** (explicit `< (5,0,0)` branch; minor `MixRGB` / `vertex_colors` in `viz_operators.py`) | A1 |
| `TexTools-Blender` (`89cb4cf`) | Blender 3.2–4.x | **Deprecated API risk — breaks on 5.0–5.3** (`MLoopUV.select`, `Scene.node_tree`, hardcoded `bsdf_node.inputs[20]`) | Reference only; **do not recommend for Blender 5.x** |
| `SourceIO` (`cc9f7af`) | Blender 4.5–5.3 (`sycreation-s-default_5_3.blend` present) | **Confirmed 5.x** | Study-only (*Deadlock* / Source 2 `.vmat_c` reference) |

### 1.1 `material-maker` (`8ab66fa`, v1.8.0.0, MIT)

- **Exact `.mmg` node mechanics behind `XfMCpjomkSM` (`addons/material_maker/nodes/`):**
  - `bricks.mmg` (plus `bricks2.mmg` / `bricks3.mmg`): SDF box distance with optional `mortar_map`, `bevel_map`, `round_map`. `bricks2`/`bricks3` normalize parameters by `1.0 / $rows` and emit `fill` companion data (the green `Fill` socket used in `JEEnCCququM`).
  - `multi_warp.mmg` & `multi_warp2.mmg`: `graph` wrapping `buffer` nodes around `edge_detect_3_3_3`, iteratively stepping `ceil(intensity * quality)` times along heightmap finite differences (`Min`/`Blur`/`Max`). `multi_warp2.mmg` adds `param4` (`32 Bits` `f32` toggle).
  - `tones_step.mmg`: `clamp((in.rgb - value) / max(0.0001, width) + 0.5, 0.0, 1.0)` — setting `Width: 0.00` creates a hard threshold.
  - `directional_warp.mmg`: offsets UVs along `(cos(rad), sin(rad)) * (strengthmap(uv) - 0.5) * strength`.
  - `slope_blur.mmg` & `slope_blur2.mmg`: computes heightmap slope once at `uv`, then executes a 51-tap (`i = 0..50`) one-sided Gaussian walk scaled by `Sigma`. `slope_blur2.mmg` adds `32 Bits` (`f32`).
  - `classic_kuwahara.mmg`: 4-quadrant BT.601 luminance mean/variance filter adapted from Garrett Gunnell's shader, with an optional `buffer` toggle (`buffer_2`). Companion nodes `generalized_kuwahara.mmg` (8-sector polynomial kernel) and `anisotropic_kuwahara.mmg` (Sobel structure tensor + elliptical kernel) also ship in v1.8.
  - `dilate.mmg`: 2-pass separable distance transform using an **unfiltered 32-bit float intermediate buffer** (`buffer_3`: `f32=true, filter=false, mipmap=false`) to prevent distance quantization artifacts.
  - `checkerboard` is **not** a `.mmg` node; it is a library preset `"Pattern/Generic/Checkerboard"` in `material_maker/library/base.json` (`lines 1421–1435`) built on `pattern.mmg` (`mix=4` XOR, `x_wave=2` square, `y_wave=2` square, `x_scale=4`, `y_scale=4`). Because each XOR cycle holds two alternating squares, `4.0 × 4.0` produces an `8×8` tile checkerboard matching `Bricks (8×8)`—explaining NoPoly's `4.0 × 4.0` setting in `XfMCpjomkSM`.
  - `reroute` (`engine/nodes/gen_reroute.gd`), `mesh_map` (`engine/nodes/gen_meshmap.gd`, 11 baked mesh maps including `Maximum/Minimum Curvature`, `Cavity`, `Pointiness`, `Ambient occlusion`, `Bent normals`, `Thickness`), and `aperture` (`engine/nodes/gen_portal.gd`, wireless named links) live in GDScript engine nodes.
- **Export targets, headless CLI, and concrete limitations (`material.mmg`, `parse_args.gd`, `material_maker/doc/export.rst`):**
  - **Headless CLI:** Supports `--export` / `--export-material`, `-t <target>` (fuzzy-matched via `String.similarity()`), `-o <output-dir>`, `--output-file <pattern>` (`%f`, `%N`, `%A`), and `--size <int>` (default `2048`).
  - **Blender profile (`material.mmg`):** Exports **raw image maps only** (`_albedo.png`, `_normal.png`, `_emission.png` as PNG, and `_rough.exr`, `_metal.exr`, `_displace.exr`, `_sss.exr`, `_occlusion.exr` as float-capable EXR). Generates no `.blend` or shader node group (note a vestigial `"export_extension": "tres"` line in `material.mmg:35`, though no `.tres` file is emitted). Guide 2 / A3 should document Blender `Node Wrangler` (`Ctrl+Shift+T`) for wiring these mixed PNG/EXR maps into `Principled BSDF`.
  - **Godot profile:** `Godot/Godot 4 Standard` and `Godot/Godot 4 ORM` export 8-bit PNGs (packing AO/Roughness/Metallic into `_orm.png`) plus a `.tres` (`StandardMaterial3D` or `ORMMaterial3D`; note the `Godot 4 Standard` template still writes `format=2` at `material.mmg:605`). Dynamic/3D materials export `ShaderMaterial` `.tres` + `.gdshader` (with no Blender/glTF profiles).
  - **glTF limitation:** `GLTF/Plane` writes an ASCII `.gltf` bound to a hardcoded `2×2 m` plane mesh (no binary `.glb` exporter exists in the codebase) and omits displacement and SSS maps.
- **Bundled examples (`material_maker/examples/`):** 43 `.ptex` files exist (including `stylized_wall.ptex`, `medieval_wall.ptex`, `tiles.ptex`, `floor1.ptex`, `floor2.ptex`), though none of the bundled `.ptex` files use `kuwahara`, `slope_blur`, `multi_warp`, `directional_warp`, or `tones_step`—making a custom worked-example `.ptex` companion for `XfMCpjomkSM` genuinely additive.

### 1.2 Blender UV & Trim-Sheet Add-ons (`DreamUV`, `mio3_uv`, `Blender-Texel-Density-Checker`, `TexTools-Blender`)

- **`DreamUV` (`aecc2b5`, CC0):** Provides 3D-viewport trim-sheet & atlas operators (`DREAMUV_PT_uv` in `VIEW_3D > UI > DreamUV`) including `view3d.dreamuv_uvtrim`, `uvcap`, `hotspotter`, `uvboxmap`, `uvunwrapsquare`, `uvproject`, `uvtranslate`, `uvscale`, `uvrotate`, `uvmovetoedge`, and `uvtransfer`. Commit `aecc2b5` (2026-04-16) updated core selection calls unconditionally to Blender 5.0's `uv_select_vert` (`DUV_Utils.py:928-929`, `DUV_UVMoveToEdge.py`, `DUV_UVTransfer.py`), so current `master` supports **Blender 5.0–5.3** and **breaks on Blender 4.x**. Note `DUV_UVBoxwrap.py:37` remains unmigrated and commented out (`__init__.py:331`).
- **`mio3_uv` (`5a1a212`, v2.2.0, GPL-3.0-or-later):** Explicitly targets **Blender 5.0–5.2+** (`blender_version_min = "5.0.0"`, with v1.5 maintained for Blender 4.x) and handles Blender 5.2 Geometry Nodes modifier socket differences (`view_checker_map.py:69-73`). Exposes `IMAGE_EDITOR > UI > Mio3` operators essential for cleaning/snapping trim-sheet UVs (`uv.mio3_straight`, `gridify`, `rectify`, `align_edges`, `orient`, `stack`, `unwrap_project`) plus built-in texel density (`mio3_texel_density_get/set/coverage`) and checker-map inspection (`mio3uv.checker_map`).
- **`Blender-Texel-Density-Checker` (`3737a8c`, v2026.1.1, GPL-3.0-or-later):** Explicitly branches on `version < (5, 0, 0)` for `uv_select_vert` (`utils.py:28-47`), supporting Blender 3.0–5.x (`object.texel_density_check`, `set`, `copy`, `preset_set`, `select_by_td_uv`, `material_assign`, `vc_bake`).
- **`TexTools-Blender` (`89cb4cf`, v1.6.2, GPL-3.0-or-later):** **Incompatible with Blender 5.0–5.3.** Uses removed `MLoopUV.select` / `select_edge` across `utilities_uv.py` and operators, removed `Scene.node_tree` in `op_bake.py:663-667` (breaking `curvature` baking), and hardcodes `bsdf_node.inputs[20]` for Normal preview in `utilities_bake.py:554-557` (wrong in Blender 4.0+). **Recommendation:** Replace `TexTools-Blender` with `mio3_uv` + `Texel Density Checker` + `ucupaint` (baking) in all Blender 5.x guides.

### 1.3 Blender Layer Painting & Source 2 Study (`ucupaint`, `SourceIO`)

- **`ucupaint` (`64f829b`, v3.0.2, GPL-3.0-or-later):** Explicitly gates Blender 5.0–5.3 APIs (`is_bl_newer_than(5, 3)` in `node_connections.py:735`), handles both `BLENDER_EEVEE_NEXT` (4.x) and `BLENDER_EEVEE` (5.x), and supports Blender 4/5 `Principled BSDF` sockets. Provides non-destructive layer stacks (`wm.y_new_layer`), mask generators (`wm.y_new_layer_mask`: `AO`, `EDGE_DETECT`, `HEMI`, `BACKFACE`), adjustments (`RGB_CURVE`, `COLOR_RAMP`), and built-in Cycles baking (`wm.y_bake_to_layer` for `AO`, `CAVITY`, `CURVATURE`, `BEVEL_NORMAL`, `DUST`, `THICKNESS`; `wm.y_bake_channels` / `y_bake_all_targets`).
- **`SourceIO` (`cc9f7af`, v6.1.0, MIT):** Supports Blender 4.5–5.3 (`sycreation-s-default_5_3.blend`) and parses Source 2 `.vmat_c` / `.vtex_c` including *Deadlock* (`SteamAppId.DEADLOCK`, `citadel_overlay.vfx` in `citadel_overlay.py` and `vmdl_loader.py`). Confirms Source 2 stylized assets pack Albedo + Opacity/Metalness in `g_tColor`, `HemiOctNormal` + Roughness-in-Alpha in `g_tNormalRoughness`, and optional vertex color `TINT` (`color_srgb` for Deadlock). Strictly a study/inspection tool—game assets remain Valve IP.

---

## Part 2 — 16-Video Digest Triage & Cross-Video Synthesis

All 16 videos fetched and transcribed cleanly (`digest-manifest-20261208_022126.json`: 12 captioned, 4 Whisper-transcribed, 0 failed).

### Complete Triage Table

| Video ID | Channel & Title | Len | Src | Verdict | Target Guide | Top Takeaway & Caveat |
| --- | --- | --- | --- | --- | --- | --- |
| `8GkZK29U-1A` | NoPoly — *How to make stylized stone tiles in Material Maker* | 13:17 | Cap | **Keep & Enrich** | Guide 2 (`XfMCpjomkSM`) | Beginner bridge into `XfMCpjomkSM`; demonstrates `Normal`/`HBAO`/`Invert->Depth` wiring (`Advanced Tile`, `Fill to Gradient`, `Kuwahara`). Enrich to verify slider values & `"filter gradient"` caption errors. |
| `eNmRe2I8SiI` | unfa🇺🇦 — *User interface and making your first glorious material - MM 1.6* | 31:22 | Cap | **Keep & Enrich** | Guide 2, A3 | Best Material Maker UI orientation (`Idle FPS`, seeds, `Shift+RMB` reroutes) + full PBR (`Albedo`/`Metallic`/`Roughness`/`Normal`) -> Godot 4 `_orm.png` & `.tres` export. Poor mic audio; enrich for menu/export visuals. |
| `yKQRfrxJRLM` | Pavel Oliva Art — *Create your first material in Material Maker* | 31:55 | Cap | **Keep & Enrich** | Guide 2, A3 | Full Substance-style lava PBR (`material?id=444`), `Static PBR Material Displace`, `Roughness` via `Smooth Curvature 2`, and `Export` + OpenGL/DirectX normal `Convert` nodes. Dated (2022 vs v1.8) + heavy ASR errors; enrich & verify against v1.8. |
| `JEEnCCququM` | NoPoly — *Stylized Brick Material Maker Tutorial* | 21:23 | Cap | **Keep & Enrich** | Guide 2, A3 | Post-v1.7 stylized brick using `Bricks`'s green `Fill` socket -> `Fill to Gradient`, `Fill to Random Gray`, `Smooth Curvature` + `AO`. Uses external `NP_Stylized_Brick_01` crack group; enrich for decimal/subgraph clarity. |
| `S7jgUOKQidI` | Gamefromscratch — *Material Maker 1.7* | 8:23 | Whisp | **Keep (Transcript Sufficient)** | Guide 2 | Crisp v1.7 route/licensing framing: Steam (~$13) vs free MIT itch.io/GitHub, panel presets/`Ctrl+Space`, export targets. No node-graph build; no frame enrichment needed. |
| `t4Srg_WdvLY` | Technouveau™ — *The Quickest Texture Mapping Method in Blender 3D - T0038* | 7:17 | Cap | **Keep (Transcript Sufficient)** | Guide 1 (`Oz2alwiACy0`) | Direct prequel to `Oz2alwiACy0`: `Numpad 5` ortho screen grab -> Photoshop livery -> view planar projection with solid-color seam hiding. Concept-only; enrich only if Photoshop layer screenshots are wanted. |
| `ga89MuH_ubk` | NoPoly — *How to Make Game Assets in BLENDER Like The Pros With Trim Sheets!* | 8:58 | Cap | **Keep (Enrich Optional)** | Guide 1 -> A1 | Vanilla Blender Cycles trim-sheet pipeline: atlas vs trim rationale, `2×2` grid-snapped strips, `Selected to Active` baking (`Diffuse` `Metallic=0`, `Roughness`, `Normal`, `Emit` Metallic), `Viewport Render Image` UV guides. Mentions AO in intro but omits AO bake; `Extrusion=0.5` lacks cage context. |
| `F-UqAcw7Uqw` | Markom3D — *Make your Own DECALS/TRIM SHEETS - Start to finish in Blender* | 29:25 | Cap | **Keep & Enrich** | A1 | Built-in `Bool Tool` + `Node Wrangler` decal/panel-line baking (2K AO/Normal/`Transmission`-alpha), live Cycles black-bake debugging (`Shift+N`), `GG` UV-safe card slicing, `Face Project`, `Shrinkwrap`. Enrich for bake margins, non-standard `Transmission` alpha trick, and `G Z` offsets. |
| `XleO7DBm1Us` | On Mars 3D — *Blender 4.0: How to UV Unwrap Anything* | 7:36 | Cap | **Keep (Transcript Sufficient)** | A1 (prereq for A2) | Crisp 4-step vanilla Blender UV pipeline (`Ctrl+A -> Scale`, `Project from View`, `Mark Seam`, `Unwrap`), `UV Grid` + `Display Stretch`, `Average Island Scale`, `Pack Islands`. Spot-check `Pack Islands` margin (`0.01` vs `0.1`) if cited precisely. |
| `i89WJ-ap4C4` | Ryan King Art — *Ucupaint for Beginners!* | 44:40 | Cap | **Keep & Enrich** | A2 | Cleanest 2026 Blender Extensions Ucupaint PBR baseline (`Color`, `Roughness`, `Normal` bump, `Noise` `Factor` driving multiple channels, `32-bit float` bump scratches, `Line` rivets, `Bake All Channels`). Minimal overlap with `5nwoGU_ZmhY`. |
| `5nwoGU_ZmhY` | Craft Reaper — *Complete Guide of Hand Painting Game Assets in Blender with Ucupaint* | 34:46 | Cap | **Keep & Enrich** | A2 | Stylized/unlit game-asset Ucupaint workflow (`Emission`, linear blending off, `Standard` view transform, `Face Masking`, baked `Edge Detect` + `Alpha Lock`, Clip Studio `Quick Edit`, `RGB Curves`, game bake). High caption garbling; enrich before citing UI settings. |
| `AVf8bPOulkI` | SouthernShotty — *This Material Makes Any Texture Painterly* | 25:00 | Whisp | **Keep & Enrich** | A2 / A4 | Builds a `5×5` Kuwahara-inspired `Closure` + `Repeat Zone` shader-editor filter (`Filter Base` -> `Degree Pass` -> `Stylize Filter`), contrasting live pre-lighting stylization with Material Maker's `Classic Kuwahara`. Enrich for dense `+X/-X`/`0.25 / I Width` node wiring. |
| `sny8ot97Ixc` | Josh - Blender Bros — *Trim Sheets: A Complete Tutorial* | 49:25 | Whisp | **Optional / Defer** | A1 | Good sci-fi trim concepts (`GrabDoc` 4K bake, `Shift+G` `Co-planar`, `Weighted Normal`, `OpenGL` normals), but heavily tied to paid `HardOPS`/`Boxcutter` + `Substance Painter` (2021 UI with `MixRGB`). Redundant for free-first A1 once `ga89MuH_ubk` + `F-UqAcw7Uqw` are used. |
| `9mQMGIa96wg` | SouthernShotty — *NEW Painterly Filter in Blender is AMAZING!* | 16:08 | Whisp | **Optional / Defer** | A2 (footnote) | Post-render Blender 5.2 Compositor `Paint Filter` (`Simplification`, `Position` tracking, `AOV Output` eye masks, `#floor(frame/8)` boil). Not texture authoring, though confirms flat colors fail painterly filters unless textures carry variation first. |
| `LslnUbZAzMU` | Technouveau™ — *The easiest way to make afterburners in Blender 3D* | 17:38 | Cap | **Cut (from current track)** | A4 (VFX only) | Animated EEVEE/Cycles exhaust plume VFX (`#frame` UV scroll, `Layer Weight` `Facing`), not PBR surface texturing or trim sheets. Cut from this digest unless authoring a dedicated sci-fi VFX shader guide later. |
| `qH54N1Di4Ak` | Bread For Today — *Do THIS to get the Arcane Look in Blender!* | 5:39 | Cap | **Cut** | None | **Music-only captions:** all 66 caption entries are `[Music]`, `[Applause]`, and lyrics with zero spoken instructions. Covered better and transparently by `5nwoGU_ZmhY`, `i89WJ-ap4C4`, and `AVf8bPOulkI`. |

### Cross-Video Synthesis: How the Digest Changes Our Guide Plans

1. **Guide 2 (`XfMCpjomkSM`) now has a complete, free PBR + export bridge without inventing steps:** `8GkZK29U-1A` (`Normal`/`HBAO`/`Invert->Depth`), `JEEnCCququM` (green `Fill` socket + `Smooth Curvature` + `AO`), `eNmRe2I8SiI` (full PBR + Godot 4 `_orm.png`/`.tres` export), and `yKQRfrxJRLM` (`Static PBR Material Displace` + OpenGL/DirectX normal `Convert` nodes) directly fill every gap in `XfMCpjomkSM`, backed by `.references/material-maker/addons/material_maker/nodes/material.mmg` for Blender mixed PNG/EXR export.
2. **A1 (Game-Ready Trim Sheets) can be 100% free & Blender 5.x native:** Combining `ga89MuH_ubk` (NoPoly's vanilla Cycles trim-sheet baking) + `F-UqAcw7Uqw` (Markom3D's `Bool Tool` decals, live bake debugging, and `Shrinkwrap`) + `XleO7DBm1Us` (vanilla UV unwrapping) + `DreamUV` (CC0, Blender 5.x) + `mio3_uv` v2.2 (GPL-3.0, Blender 5.x) + `Texel Density Checker` v2026.1.1 replaces both `TexTools-Blender` (broken on Blender 5.x) and `sny8ot97Ixc`'s paid `HardOPS`/`Boxcutter`/`Substance Painter` stack.
3. **A2 (Painterly 3D Texturing) splits cleanly into three complementary Blender 5.x routes:**
   - **Mesh-level hand-painting + baking:** `i89WJ-ap4C4` (PBR Ucupaint) + `5nwoGU_ZmhY` (unlit stylized game assets + `Edge Detect` curvature bake) using `ucupaint` v3.0.2.
   - **Material-level procedural painterly breakup:** `AVf8bPOulkI` (Shader Editor `Closure` + `Repeat Zone` Kuwahara) vs. Material Maker's `Classic Kuwahara` (`XfMCpjomkSM`).
   - **Compositor post-process (footnote/branch):** `9mQMGIa96wg` (Blender 5.2+ `Paint Filter`, requiring underlying texture variation to work well).

---

## Part 3 — Could Not Verify / Limits

- **No binary runtime execution:** Neither Blender 5.3 nor Material Maker 1.8 was launched in this session. All compatibility verdicts (`DreamUV`, `mio3_uv`, `ucupaint`, `Texel Density Checker`, `TexTools-Blender`, `SourceIO`) and Material Maker export behaviors come from static inspection of the cloned source files in `.references/`.
- **Transcript-only digest notes:** All 16 digest breakdowns (`2026-12-07/video_*.md`) rely on captions or Whisper transcripts plus video descriptions. Visual-only settings (slider values, node socket pairings, `Encode`/`Bake` dialogs, and caption-garbled terms) are explicitly flagged for frame/OCR enrichment and are **not** yet verified from frames.
- **Unresolved `qH54N1Di4Ak` visual content:** Because `qH54N1Di4Ak` had music-only captions, its actual shader setup was not inspected; recommending **Cut** rests on having zero spoken tutorial content and stronger, fully narrated coverage in `5nwoGU_ZmhY`, `i89WJ-ap4C4`, and `AVf8bPOulkI`.

---

## Part 4 — Recommended Next Steps

1. **Prune the 2026-12-07 digest first (Cut 2, Defer 2):**
   - **Cut:** `qH54N1Di4Ak` (music-only captions) and `LslnUbZAzMU` (off-topic exhaust VFX) using the `/digest` cut flow (`delete breakdown + transcript + remove entry from digest-2026-12-07.md`).
   - **Defer (keep in digest, skip enrichment for now):** `sny8ot97Ixc` (paid toolchain duplicate) and `9mQMGIa96wg` (post-render Compositor footnote).
2. **Enrich (`/intake`) the Phase 1 Material Maker bridge videos before authoring Guide 1 & Guide 2:**
   - Run `/intake` (frames + OCR) on **`8GkZK29U-1A`**, **`eNmRe2I8SiI`**, **`yKQRfrxJRLM`**, and **`JEEnCCququM`** so exact Material Maker `Normal`/`HBAO`/`Roughness`/`Export` node settings and v1.6–1.8 UI deltas are visually verified alongside `.references/material-maker`.
3. **Author Core Guides 1 & 2 (`video-guide-authoring.md` HTML format):**
   - **Guide 1 (`Oz2alwiACy0` + `t4Srg_WdvLY` + `DreamUV`/`mio3_uv`):** *Texture Hard-Surface Concepts Fast in Blender With One Trim Sheet* (`docs/guides/blender-fast-trim-mapping/guide.html`), documenting the Blender 5.x `DreamUV`/`mio3_uv` compatibility findings and providing a free AO/cavity recipe for `Hull Shader Factors`.
   - **Guide 2 (`XfMCpjomkSM` + Phase 1 MM bridge):** *Build a Deadlock-Style Painted Tile Material in Material Maker* (`docs/guides/material-maker-stylized-tiles/guide.html`), documenting the exact `Checkerboard` (`4.0 × 4.0` = `8×8`) math and closing the video's Normal/Roughness/Blender-PNG+EXR/Godot-`.tres` export gap.
4. **Then enrich Phase 2 videos (`ga89MuH_ubk`, `F-UqAcw7Uqw`, `i89WJ-ap4C4`, `5nwoGU_ZmhY`, `AVf8bPOulkI`) and launch the `3D Texturing & Materials` Topic Hub** (`docs/guides/texturing-workflows-hub/guide.html`) alongside Adjacent Guides **A1** (Game-Ready Trim Sheets), **A2** (Painterly 3D Texturing with Ucupaint & Kuwahara), and **A3** (Material Maker → Blender/Godot Pipeline).

---

## 2026-12-07 Visual Enrichment Update (`14/14` Kept Digest Videos)

Following Decision 5 of the suite review, the remaining five kept digest breakdowns (`9mQMGIa96wg`, `S7jgUOKQidI`, `sny8ot97Ixc`, `t4Srg_WdvLY`, and `XleO7DBm1Us`) were run through `video-buddy ingest` (enrichment mode), 15 extracted keyframes per video were visually inspected, and all `"Not yet processed"` placeholders in `vb-workspace/notes/digests/2026-12-07/video_*.md` were replaced with concrete frame + OCR observations (`0` kept videos remain transcript-only):

- **`9mQMGIa96wg` (Blender `5.2.0 b` Compositor `Paint Filter`):** Frames confirmed exact node/pass UI labels (`ID_Eyes` underscore Shader AOV socket, `Background` scene name vs spoken "BG", plural `Accidental Colors` slider `0.050`, Foreground `Size: 10` / `Simplification: 4.000` / `Pooling: 0.250` / `Sharpness: 0.600`, `#floor(frame/8)` seed driver, `STOP-MO` `Step Amount: 4.00`). Updated T5 (`guide.html` + `provenance.json`) accordingly.
- **`S7jgUOKQidI` (Material Maker `1.7`, `Godot Engine v4.7stable`):** Confirmed `About Material Maker`, community `Load from website` modal grid, and Steam pricing screen (`CDN$ 17.99` regular / `-10%` `CDN$ 16.19` intro; host estimates `~$13 USD` aloud) vs itch.io `$0` optional download.
- **`sny8ot97Ixc` (Blender `2.92.0`, `BoxCutter 7.19.3`, `HOps 0.9.87.21`, `Substance 3D Painter 7.3.0`):** Frames clarified the trim grid dimensions are `2 m × 2 m` (`0.4 m` pipe strip + `0.6 m` tri-panel strip; `"16"` in transcript was 16-bit PNG export), `Bevel` (`0.00155 m`, 3 segs, `30°`) + `WeightedNormal` (`Keep Sharp: OFF`), while `GrabDoc` export and `Substance Painter` New Project (`OpenGL` vs `DirectX`) fell outside the 15 extracted keyframes.
- **`t4Srg_WdvLY` (Blender `4.3.2` + `3840×2160` Photoshop overlay):** Confirmed `Numpad 5` User Orthographic grab, minimal 3-node `Tech` shader (`Tech_F1.jpg`), multi-angle UV projection onto solid color zones, and refined T1 caption-note spelling (`"TechnoVoo"`/`"Technobore"`).
- **`XleO7DBm1Us` (Blender `4.0.1`):** Confirmed `UV_Checker` (`UV Grid`), `Display Stretch` (`Angle`) menu, clean-slate `Project from View`, `Average Islands Scale`, `L`+`G` island repositioning, V-axis alignment, and UV Editor `Pack Islands` context menu (`Pack Islands` popover parameters fell just after the 5:50 frame).

See [texturing-companions-and-media-helper-proposal-2026-12.md](texturing-companions-and-media-helper-proposal-2026-12.md) for the companion repo plan and `media-helper` Proposal 19 spikes derived from this work.
