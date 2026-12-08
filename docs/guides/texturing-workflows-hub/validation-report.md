# Validation Report · 3D Texturing & Materials Guide Suite

- **Checked date:** 2026-12-07
- **Suite covered:** Hub ([`guide.html`](guide.html)) + T1–T5 (`blender-fast-trim-mapping`, `material-maker-stylized-tiles`, `material-maker-to-blender-and-godot`, `blender-game-ready-trim-sheets`, `blender-painterly-texturing`) + [`docs/guides/index.html`](../index.html)
- **Evidence standard:** [video-guide-authoring.md](../../agents/video-guide-authoring.md) — Artifact checks, UI observations, Executed technical trials, and Human functionality / learner outcomes are recorded separately and do not substitute for each other.

---

## 1 · Artifact & Content Checks (Tier 1)

1. **HTML, Links & Evidence Integrity:**
   - All 7 HTML files parse cleanly with balanced open/close tags and zero external CSS/JS/font dependencies.
   - All relative links, local `#fragment` targets, and cross-guide fragments (`#uv-foundation`, `#step-3`, `#routes`) resolve.
   - All 32 evidence JPEGs are under `1024 KB` and match their recorded byte lengths and SHA-256 digests.
2. **Independent Adversarial Guide Audit & Remediations Applied:**
   - **T4 Unity normal orientation:** Corrected `DirectX -Y for Unreal/Unity` to `OpenGL (+Y) for Blender/Godot/Unity; DirectX (-Y) for Unreal`, noting `sny8ot97Ixc` misspeaks on Unity.
   - **T2 `_occlusion.exr` extension & `Detail Color` accuracy:** Fixed T2's worked example to list occlusion as EXR (`_occlusion.exr` per `material.mmg:81`); updated `Detail Color` `Blend` swatches (`Layer1` warm brown-grey `1.00`, `Layer2` dark maroon `0.71`, `Layer3` slate blue `0.50`, fourth grey swatch unconnected) and `Background = tan grout` / `Layer1 = checkerboard` un-inverted mask wiring against `detail-color-blend-0654.jpg`; updated bundled `.ptex` count (`42 -> 43`) across T2 and `texturing-prior-art-and-digest-2026-12.md`.
   - **HTML / pathway fixes:** Removed literal Markdown `*Deadlock*` and backtick leaks in Hub, T2, T3, and T5; added T3 missing-program MIT download note (`T2#routes`) + `T4#uv-foundation` cross-link + Godot CLI `--target` note + `Static PBR Material Displacement` naming; added Blender 4.x fallback for `DreamUV` (T1, T4); clarified Ucupaint `Emission` setup vs. `Linear Color Blending` menu checkbox (T5); aligned `<summary>` recovery hints (T3, T4) and per-sample Kuwahara wording (T2, T5).

---

## 2 · UI Observations (Tier 2 — Real Browser)

- **Environment:** Chrome DevTools MCP over temporary local HTTP server (`http://127.0.0.1:8765/`, server stopped and tabs closed after verification).
- **Viewports checked:** Desktop (`1280×800`) and Mobile (`390×844`, `2x DPR`, `mobile, touch`) across all 7 pages before remediation, plus reload re-verification of all 6 suite pages after edits.
- **Observed results:**
  - Zero console errors from page HTML/CSS/assets (only expected `/favicon.ico` 404 on localhost).
  - Zero horizontal overflow (`scrollWidth <= innerWidth`) with `<details>` closed or open at both `1280×800` and `390×844`.
  - Zero unwrapped wide tables; zero inline SVG container overflows or `<text>` bounding-box overlaps.
  - All 65 `<details>` disclosures across T1–T5 start collapsed (`openInitially: 0`); keyboard focus + toggle and in-page `#anchor` jumps verified; all 32 lazy-loaded evidence JPEGs load cleanly when opened and scrolled into view.
  - Computed WCAG contrast ratios: `body` `7.74–12.94`, `code` `13.39`, `<summary>` `10.46–11.67`.

---

## 3 · Executed Technical Trials Under Stated Conditions (Tiers 3 & 4)

All transient scripts, renders, bakes, and throwaway `.ptex`/Godot test projects ran in conversation scratch storage (`--factory-startup` and isolated `BLENDER_USER_SCRIPTS`) with zero workspace binaries or `.references/` mutations left behind.

| Scope | Runtime / Version | What ran | Observed result & caveats |
| --- | --- | --- | --- |
| **T1 · Fast trim mapping** | Blender `5.2.5 LTS` (Cycles CPU) | Cylinder UV topology check, `edge_slide.correct_uv`, projection op RNA, free `Ambient Occlusion` (`Inside` True/False) + `Noise Texture` shader render (`128×128`, 8 samples) | `edge_slide.correct_uv` (`default=True`), `uv.project_from_view`, `uv.cylinder_project` verified; Cycles render succeeded (`17557` B PNG, `min: 0.0`, `max: 0.6353`, `mean: 0.2462`, non-degenerate). |
| **T4 · Cycles trim bake** | Blender `5.2.5 LTS` (Cycles CPU) | `2×2` high/low `Selected to Active` bakes (`128×128`, 4 samples) | Confirmed Diffuse pitfall: `Metallic=1.0` strip baked black (`r_min=0.0`), `Metallic=0.0` baked full albedo (`r_min=0.8941`). `Roughness` (`0.251–0.749`), `Normal`, `AO`, and `Emit` metallic mask (`0.0–1.0`) succeeded. |
| **T1/T4/T5 · Add-ons** | Blender `5.2.5 LTS` | Isolated `BLENDER_USER_SCRIPTS` registration & operator calls on 5 `.references/` repos | `mio3_uv` `v2.2.0` (`mio3_texel_density_get`/`mio3_orient` `{'FINISHED'}`); `texel_density` `v2026.1.1` (`texel_density_check` `{'FINISHED'}`, `0.080`); `DreamUV` `aecc2b5` (27 ops registered; `dreamuv_uvboxmap` without box ref hits upstream `NameError: 'self'`); `TexTools-Blender` `v1.6.2` (Python 3.13 `SyntaxWarning`s, poll fail in UV override); `ucupaint` `v3.0.2` (`y_quick_ypaint_node_setup` + `y_bake_to_layer(type='AO')` finished in `4.03s` when given `VIEW_3D` `area` + `space_data`). |
| **T5 · Shader & Compositor** | Blender `5.2.5 LTS` | Shader Closure/Repeat node creation + `compositing_nodes_essentials.blend` & `CompositorNodeKuwahara` check | `NodeClosureInput`, `NodeClosureOutput`, `NodeEvaluateClosure`, `GeometryNodeRepeatInput` exist (`ShaderNodeRepeatInput`/`NodeRepeatInput` undefined). `Scene.compositing_node_group` creates `CompositorNodeKuwahara`; bundled essentials has 24 groups (`Paint Filter` not pre-bundled, confirming online Asset Shelf download in `9mQMGIa96wg`). |
| **T2/T3 · Material Maker → Blender & Godot** | Material Maker `1.8.0.0` on Godot `4.7.1.stable` (RTX 5070 Vulkan) + Blender `5.2.5 LTS` | Copy to scratch, Godot `--import`, `--export-material --target Blender` and `"Godot/Godot 4 ORM"` (`256×256`) on `bricks.ptex` and `dl_tiles_trial.ptex` / `dl_tiles_nobuf.ptex` | Shader-only exports emitted rich non-uniform PNG+EXR (`_albedo.png`, `_normal.png`, `_rough.exr`, `_occlusion.exr`) + shaded Cycles PNG (`16397` B); Godot `4.7.1` headless loaded `.tres` as `ORMMaterial3D` with valid `256×256` `albedo_texture`, `orm_texture`, and `normal_texture`. CLI caveats observed: Godot `4.7` swallows `-t`/`--` so `--target` without `--headless` is needed; `gen_buffer` compute nodes (`Slope Blur`) hit `MMComputeShader` null `RenderingDevice` in direct `parse_args.gd` CLI startup. |

---

## 4 · Open / Human-Owned Validation (Tier 5 Checklist)

Automated checks, browser inspection, and headless technical scripts do **not** measure real human comprehension or interactive GUI usability. Suggested 15–20 minute human test (supporting workspace ticket `21`):

1. **Pick one guide** without pre-reading the others (recommended: **T2** in Material Maker GUI, or **T4** in Blender GUI, or **T1** for a 10-minute trim test).
2. **Skim pass (5 min, disclosures closed):** Read only headings, takeaways, `First action`, and diagrams. Write one sentence describing what workflow the guide teaches and where you would start.
3. **Bounded task pass (10–15 min, stopwatch running):** Perform the first `Try`/`Do` block and `Check` step inside the real app (never pre-opened by an agent). Note:
   - Did any step assume a menu, hotkey, or setting that differed in your UI?
   - When something looked wrong, did the closed `<summary>` hint immediately point to the fix?
   - Did any external link or cross-guide jump (`#routes`, `#uv-foundation`, `#step-3`) leave you lost without a clear return path?
4. **Log separately:** Record any human functionality bug fixes separately from observed learner outcomes (comprehension/completion).
