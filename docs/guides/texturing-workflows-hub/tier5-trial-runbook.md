# Tier 5 Human Trial Runbook (`T2 → T4 → T1`)

**Purpose:** Validate usability, timing (`15–20 min` per guide), instruction clarity, and real GUI execution across the three prioritized guides (**T2 → T4 → T1**) on this Windows 11 workstation before promoting Tier 5 status in [provenance.json](provenance.json) and [validation-report.md](validation-report.md).

> **Rule:** Never pre-fill or fabricate trial results. Run each trial cleanly with a stopwatch, record exact friction points in the **Feedback Capture Template** below, and paste your filled template back into chat.

---

## Machine Readiness (Verified 2026-12-07)

| Tool | Status on This Workstation | Location / Launch | Notes for Trials |
|---|---|---|---|
| **Material Maker `1.8`** (free, MIT) | **Installed** | `C:\Users\uosmi\AppData\Local\Programs\MaterialMaker\1.8\material_maker.exe` (CLI shim: `C:\Users\uosmi\.local\bin\material_maker.cmd`) | Launches Vulkan 1.4 Forward+ on RTX 5070. Use GUI `File > Export Material` for T2 (CLI `--export-material --target Blender` crashed with `0xC0000005` during smoke testing). |
| **Blender `5.2.5 LTS`** | **Installed** (`mise`) | `C:\Users\uosmi\AppData\Local\mise\shims\blender.cmd` (`blender`) | `mio3_uv`, `ucupaint`, and `texel_density_checker` are **already installed** in Blender 5.2 extensions. `Bool Tool` and `Node Wrangler` ship built-in (`Edit > Preferences > Add-ons`). |
| **`TexTools-Blender`** | Present in legacy `scripts\addons\` | `...\Blender\5.2\scripts\addons\TexTools-Blender-master` | **Keep disabled.** Static inspection confirmed removed Blender 5.x APIs (`MLoopUV.select`, `Scene.node_tree`, hardcoded `bsdf_node.inputs[20]`). Use `mio3_uv` + `texel_density_checker` instead. |
| **`DreamUV`** (CC0, Blender 5.0+) | **Not installed** | Optional: clone/zip from `.references/DreamUV` or GitHub `leukbaars/DreamUV` | Optional for T1 (`mio3_uv` + vanilla `U` projections already work out of the box). Install only if you want `VIEW_3D > UI > DreamUV` hotspotting during T1. |
| **Godot `4.7.1.stable`** | **Installed** (`mise`) | `C:\Users\uosmi\AppData\Local\mise\shims\godot.cmd` | Ready if you optionally test `.tres` + `_orm.png` import after T2/T3. |

**Quick scratch workspace:** Put temporary `.ptex`, `.blend`, and baked PNG/EXR trial outputs under a disposable folder such as `D:\tmp\texturing-trials\` (or inside the companion repo once approved) — **never** save binary trial files into `d:\code\video-buddy\docs\`.

---

## Trial 1 — `T2`: Material Maker Stylized Tiles (`15–20 min`)

- **Guide under test:** [T2 · Build a Deadlock-Style Painted Tile Material in Material Maker](../material-maker-stylized-tiles/guide.html)
- **Why first:** None of Material Maker `v1.8`'s 43 bundled `.ptex` examples use `classic_kuwahara`, `slope_blur`, `multi_warp`, `directional_warp`, or `tones_step`. This tests the guide's custom node recipes plus Step 5's added PBR export bridge (`Normal` / `HBAO` / `Invert → Depth` / `Roughness`).

### Checklist While Following T2

1. **Launch GUI:** Run `material_maker` (or open `material_maker.exe`), set `Preferences` preview / `Idle FPS` if needed, and create a new graph (`D:\tmp\texturing-trials\t2_deadlock_tiles.ptex`).
2. **Base grid (`#step-1`):** `Bricks` (`Rows: 8`, `Cols: 8`, `Offset: 0`, `Mortar: 0.005`, `Bevel: 0`) → `Reroute` hub (`Shift+RMB` drag).
   - *Check:* Are node socket labels and parameter names in v1.8 identical to T2's instructions?
3. **Dual Grout Scratches (`#step-2`):** Build `Grout Scratches 1` (two `Crystal 12×12` branches + one `FBM Noise` `Voronoise 2×2` branch into `Multi Warp` `Min` + `Tones Step` `Width: 0.00`), then `Grout Scratches 2` (`Crystal 8×8`, `Screen` cow-fur mask, `Dilate → Invert (Screen)` bevel subtraction).
   - *Check:* Does `Multi Warp` trigger buffered slowdowns at `2048×2048` on RTX 5070, or does lowering working size / pausing render help?
4. **Painterly Smudges (`#step-3`):** Build the 3 `Classic Kuwahara` branches (`Perlin` + `Dir. Warp`, `Shard FBM` + `Dir. Warp`, `Slope Blur 128×128 Sigma 18.3` → `Invert` → `Classic Kuwahara 1024×1024, Size: 6.0, Buffer: on`).
   - *Check:* Does T2's parameter table give enough values (`Direction` / `Strength` ranges) without forcing constant guesses? Note any missing default slider values.
5. **Checkerboard & Albedo Stack (`#step-4`):** Wire `Checkerboard` (`X: 4.0`, `Y: 4.0` → visually confirm `8×8` squares align with `Bricks`) and stack the 3 `Uniform` + `Detail Color Blend` nodes (`1.00`, `0.71`, `0.50`).
6. **PBR Completion & Blender Test (`#pbr-setup` + `#worked-example`):** Wire combined grout/height through a `Reroute` into `Normal Map`, `HBAO`, `Invert → Depth (0.20)`, and `Roughness` (`Invert` / `Tones`) on `Static PBR Material` (`2048×2048`, `Metallic: 0.00`). Run **GUI** `File > Export Material > Blender`, then open Blender `5.2.5`, enable **Node Wrangler**, create a subdivided `Plane`, press `Ctrl+Shift+T`, and load the mixed `.png`/`.exr` maps.

### Pass Criteria for Trial 1 (T2)
- Completed within `~20 min` using only T2 (+ T3 only if genuinely blocked, and note if you had to detour).
- Exported `_albedo.png`, `_normal.png`, `_rough.exr`, `_occlusion.exr`, `_displace.exr` import cleanly in Blender `Principled BSDF` without seam bleeding or broken normal shading.

---

## Trial 2 — `T4`: Game-Ready Trim Sheets in Blender `5.2.5` (`15–20 min`)

- **Guide under test:** [T4 · Game-Ready Blender Trim Sheets, Decals & Baking](../blender-game-ready-trim-sheets/guide.html)
- **Why second:** Tests the vanilla `5.x` Cycles bake workflow (replacing legacy `TexTools-Blender` with built-in `Bool Tool` + `Node Wrangler` + `mio3_uv` + `texel_density_checker`).

### Checklist While Following T4

1. **Setup (`#worked-example`):** Open Blender `5.2.5`, verify `Bool Tool` and `Node Wrangler` are enabled (and `TexTools-Blender` is disabled). Enable Cycles GPU (`Edit > Preferences > System > OptiX` or `CUDA`).
2. **Model 3-band `2×2 m` trim sheet (`#model-trim`):** Plane (`2×2 m`) split into 3 bands (`Ctrl+R`, `V`, `P`): beveled rib, `2.4 m`-extended strip with 3 cylinder `Bool Tool` dimples (`Ctrl+Numpad -`) above `Smooth by Angle (30°)`, and flat metallic bolt band (`Metallic = 1.0`). Keep all geometry `Z ≤ 0`.
   - *Check:* Were boolean-before-bake steps (`Apply / Convert`) and face orientation (`Shift+N`, `Overlays > Face Orientation`) clear enough to avoid black/speckled bakes on the first try?
3. **2K Cycles `Selected to Active` Bake (`#cycles-bake`):** Add target `2×2 m` Plane at `Z = +0.01 m`. Bake:
   - `Diffuse` (`Direct` & `Indirect` off, source `Metallic = 0` first!)
   - `Emit` (for `Metallic` mask)
   - `Normal` (`OpenGL +Y`, `Non-Color`)
   - `Roughness` (`Non-Color`) & `Ambient Occlusion` (`Non-Color`)
4. **Map a `2×2 m` modular wall (`#uv-foundation` + `#apply-pack`):** Run T4's 4-step UV foundation (`Ctrl+A -> Scale`, `Project from View`, `Mark Seam`, `Unwrap`), inspect `UV Grid` + `Display Stretch` + `Texel Density Checker`, slice 2 horizontal cuts (`Ctrl+R` / `GG`), and straighten strips in `IMAGE_EDITOR > UI > Mio3` (`Straight` / `Gridify`).

### Pass Criteria for Trial 2 (T4)
- Clean 2K trim maps baked with zero all-black metallic panels or boolean artifact holes.
- Two duplicated modular wall sections tile seamlessly side-by-side in Material Preview / Cycles with matched texel density.

---

## Trial 3 — `T1`: Fast Hard-Surface Trim Mapping (`15–20 min`)

- **Guide under test:** [T1 · Texture Hard-Surface Concepts Fast in Blender With One Trim Sheet](../blender-fast-trim-mapping/guide.html)
- **Why third:** Tests beginner/concept speed (`~15 min`) and checks whether the free procedural `2× Ambient Occlusion` + `Noise Texture` shader alternative cleanly replaces `Hull Shader Factors`.

### Checklist While Following T1

1. **Shader list (`#shader`):** Use the baked trim sheet from Trial 2 (or any single CC0 panel texture) to build `Hull_Primary`, `Hull_Accent`, `Dark_Misc`, plus T1's free `2× Ambient Occlusion` (`Inside` on vs off) edge-wear/grime shader on `Principled BSDF`.
   - *Check:* Does `2× Ambient Occlusion` work smoothly in EEVEE vs Cycles in Blender `5.2.5`, or did you need a Cycles-only note? (Note: `Ambient Occlusion` shader node has important EEVEE/Cycles differences worth testing!)
2. **Texture-driven modeling cuts (`#trim-cuts` + `#projection`):** Block out the primitive sci-fi probe (`Cube` hull + `2` tapered `Cylinder` intakes), run `U > Project from View` and `Cylinder Projection`, add `Ctrl+R` loop cuts along painted seams, and extrude recessed `Dark_Misc` cutouts.
3. **Radial sensor dish (`#radial-disc`):** Create flattened `Cylinder` (`Generate UVs` checked), add concentric cuts, uncheck `Correct UVs` in Operator panel, and stretch rings into a radial dish.
   - *Check:* Can a reader locate `Generate UVs` and the `Correct UVs` checkbox immediately in Blender `5.2.5`'s UI from T1's wording?

### Pass Criteria for Trial 3 (T1)
- Cohesive concept probe rendered in under `20 min` with aligned cutouts and clean radial disc UVs using only 3 material slots.

---

## Structured Feedback Capture Template (Copy & Paste Back to Chat)

```markdown
### Tier 5 Human Trial Results

#### Trial 1 — T2 (Material Maker Stylized Tiles)
- **Elapsed time:** __ min
- **Completed end-to-end?** Yes / Partial / Blocked
- **Blender export + Ctrl+Shift+T worked?** Yes / No (note exact map filenames emitted)
- **Exact friction / unclear steps / missing defaults:**
  - (e.g., Step __: ...)
- **Output files saved at:** `D:\tmp\texturing-trials\...` (or companion repo path)

#### Trial 2 — T4 (Blender 5.2.5 Game-Ready Trim Sheets)
- **Elapsed time:** __ min
- **Completed end-to-end?** Yes / Partial / Blocked
- **All 5 Cycles bakes clean (`Diffuse`, `Metallic Emit`, `Normal`, `Roughness`, `AO`)?** Yes / No
- **Mio3 UV / Texel Density Checker notes:**
  - ...
- **Exact friction / unclear steps:**
  - ...

#### Trial 3 — T1 (Fast Hard-Surface Trim Mapping)
- **Elapsed time:** __ min
- **Completed end-to-end?** Yes / Partial / Blocked
- **Free 2× Ambient Occlusion shader (EEVEE vs Cycles) worked cleanly?** Yes / No
- **Radial disc (`Generate UVs` + uncheck `Correct UVs`) easy to find?** Yes / No
- **Exact friction / unclear steps:**
  - ...

#### Cross-Guide Verdict
- **Must-fix inaccuracies found in guides:** ...
- **Nice-to-have additions for companion repo:** ...
```
