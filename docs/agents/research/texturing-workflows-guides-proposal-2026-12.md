# Texturing Workflows Guide Proposal, Related Videos, and Prior Art

Research date: 2026-12-07

## Purpose

This note captures the `/intake` findings from two newly ingested texturing tutorials—Technouveau’s Blender trim-sheet mapping walkthrough (`Oz2alwiACy0`) and NoPoly’s Material Maker *Deadlock*-style tile tutorial (`XfMCpjomkSM`)—and proposes:

1. Two core learning guides (following [video-guide-authoring.md](../video-guide-authoring.md)) and how to place them in [docs/guides/index.html](../../guides/index.html).
2. Related topics and four adjacent guides that connect procedural material authoring, fast concept mapping, and production-ready 3D texturing.
3. Live-verified YouTube videos to intake next, split into enhancing the core guides versus building adjacent guides.
4. Open-source prior-art GitHub repositories to clone into `.references/` (Git-ignored) for shader inspection, UV/trim-sheet tooling, and runnable companion examples.

### Intaken Sources (Local Workspace Notes)

- **Blender fast trim-sheet mapping:** Technouveau™, *“It's not difficult unless you make it difficult - Tutorial - T0047”* (`12:12`, 2026-12-07) — [YouTube](https://www.youtube.com/watch?v=Oz2alwiACy0), finalized workspace note: `vb-workspace/notes/it-s-not-difficult-unless-you-make-it-difficult-tutorial-t0047.md`.
- **Material Maker stylized tiles:** NoPoly, *“Making Deadlock Style Textures In Material Maker | Tutorial”* (`7:22`, 2026-12-01) — [YouTube](https://www.youtube.com/watch?v=XfMCpjomkSM), finalized workspace note: `vb-workspace/notes/making-deadlock-style-textures-in-material-maker-tutorial.md`.

---

## 1. Intaken Sources Summary

### Source 1 (`Oz2alwiACy0`) — Technouveau™: Fast Trim-Sheet Mapping in Blender 5.3.0

- **Source classification:** Concept / demonstration (design-workflow showcase on the creator’s `ZT-800_MKI.blend` spacecraft in Blender 5.3.0).
- **What the video actually shows (transcript + inspected frames):**
  - **Minimal shader architecture (`1:02`–`2:08`):** The ship avoids a sprawling 40-material list by relying on two main hull shaders (`Hull_Shader`, `Hull_Shader_Aux`), `Dark_Misc` for occluded gaps, and small effect materials (`Glass`, `Lights_&_Windows_ALPHA`, `Lamp_Warm`, `Lamp_Red`, `Engine_Glow`). Both hull shaders use a custom node group (`Hull Shader Factors` at `1:29`) wired to a single `Principled BSDF` (`Base Color`, `Roughness`, `Normal`), exposing `Crevasse Dirt Amount`, `Crevasse Dirt Radius`, `Edge Wear Scale`, `Crevasse Dirt Noise`, `Sheen / Wetness`, and `Normal Map Depth`. Scene footprint stays around `3.2 GB` (`~1.8 GB` Blender baseline).
  - **Hybrid trim sheet (`2:08`–`3:25`, UV editor at `9:18`):** Uses one texture (`Steel_Sheeting_Classic_Space_01.jpg`) combining horizontal bands, vertical bands, and isolated focal details (vents, hatches, weathered/missing-plate patches). Although non-tiling details break strict trim-sheet discipline, Technouveau uses them intentionally to create visual variety during rapid UV placement.
  - **Texture-driven modeling & fast projection (`3:25`–`8:30`):** Maps the texture onto rough geometry early, aligns loop cuts to painted seams, and extrudes/cuts armor gaps (`5:10`–`5:53`). Uses `Project from View` for boxy parts (`5:57`) and top-down `Cylinder Projection` for tapered cylindrical intakes (`6:55`).
  - **Cylinder-to-disc radial UV trick (`9:10`–`10:48`):** Creates a fresh `Cylinder` with `Generate UVs` enabled (`9:32`), reshapes it with `Loop Cut and Slide` (`10:23`), and turns **off** `Correct UVs` (misheard by YouTube auto-captions as “quick face attributes” at `10:00`) before stretching vertices (`10:38`) so rectangular hull plating wraps radially around circular saucer hulls.
- **Explicit limits and gaps to address:**
  - **Scope boundary (`8:30`, `11:38`):** Strictly a visdev/concept-art and model-development workflow for chunky 90-degree hard-surface geometry; breaks down on organic characters, cars, or production game/VFX hero assets requiring unique unwraps and baked normal/AO maps.
  - **Missing internals & paid assets:** The video never opens the `Hull Shader Factors` node group to show how crevasse dirt and edge wear are computed, and the ship (`technouveau.net`) plus referenced greeble pack (`BMS Modelshop Greebles`) are paid assets.

### Source 2 (`XfMCpjomkSM`) — NoPoly: *Deadlock*-Style Stylized Tiles in Material Maker

- **Source classification:** Worked walkthrough (`DL TILES TUT.ptex` in Material Maker, with a *Deadlock* floor screenshot open in the `Reference` panel).
- **What the video actually shows (transcript + inspected frames):**
  - **Base grid (`0:35`–`1:00`):** Starts with an `8×8` `Bricks` node (`Offset: 0`, `Mortar: 0.005`, `Bevel: 0`) routed through a `Reroute` hub.
  - **Two-pass edge chipping (`1:00`–`3:53`):**
    - `Grout Scratches 1` (`1:35`): Three `Multi Warp` (`Mode: Min`) branches—two warped against randomized `Crystal` (`12×12`, `2048×2048`, `Intensity: 0.500`, `Quality: 32.0`) and one against `FBM Noise (Voronoi)` (`2×2`, `1024×1024`, `Intensity: 2.000`, `Quality: 15.0`)—thresholded via `Tones Step` (`Width: 0.00`) and combined with `Blend (Multiply)`.
    - `Grout Scratches 2` + variation (`2:34`–`3:51`): Warps the tiles with `Crystal (8×8)`, `Screen`-blends a thresholded Perlin “cow-fur” mask, masks parts of `Grout Scratches 1` with another `Crystal` + `Tones Step` (`Screen`), `Multiply`-combines both passes, and `Screen`-overlays a subtle inverted `Dilate` highlight bevel along exposed grout.
  - **Three painterly smudge passes (`3:53`–`5:56`):**
    1. `Perlin` -> `Directional Warp` (by `Voronoi`) -> `Classic Kuwahara` -> `Tones Step` (`Width: 0.28`, `Invert: on`).
    2. `Shard` -> `Directional Warp` (by `Voronoi` -> `Tonality` `Ease In`) -> `Classic Kuwahara` -> `Tones` -> inverted `Tones Step`.
    3. Reuses the combined edge-wear mask -> `Slope Blur` (`128×128`, `Sigma: 18.3` against `Perlin` `2×2`) -> `Invert` -> `Classic Kuwahara` (`1024×1024`, `Size: 6.0`, `Buffer: on`).
  - **Mask-driven color stack (`5:57`–`7:04`):** Uses `Checkerboard` (`4.0×4.0` to match the `8×8` tiles) to mask two `Uniform` colors, blends tan grout via the edge-damage mask, and layers three `Uniform` smudge tints (`Opacity` `1.00`, `0.71`, `0.50`) in a `Detail Color` `Blend` node.
- **Explicit limits and gaps to address:**
  - **Albedo-only stop point:** The tutorial finishes at the base-color `Blend` node and never wires Height/Normal, Roughness, Ambient Occlusion, or Metallic outputs into Material Maker’s `Material` output node.
  - **No DCC/engine export step:** Does not show exporting textures for Blender (`Principled BSDF` + Node Wrangler) or Godot (`.tres` / glTF).

### How the Two Videos Complement Each Other

Together, the two sources cover both halves of a free/low-cost 3D texturing loop: **Material Maker** authors crisp, stylized, tileable textures and trim patterns from math/noise graphs without subscriptions, while **Technouveau’s Blender workflow** maps a single trim sheet onto complex 3D hard-surface geometry in minutes. Bridging the gap between them—exporting PBR maps (including normal/roughness) from Material Maker and graduating from Technouveau’s concept-only overlapping UVs to clean trim-sheet snapping—forms a natural multi-guide curriculum.

---

## 2. Proposed Core Guides & Hub Placement

Following [video-guide-authoring.md](../video-guide-authoring.md), keep each source guide faithful to what its video teaches, separate added application guidance and optional companions cleanly, and keep route/cost comparisons visible up front.

### Guide 1 (from `Oz2alwiACy0`): *Texture Hard-Surface Concepts Fast in Blender With One Trim Sheet*

- **Proposed path:** `docs/guides/blender-fast-trim-mapping/guide.html`
- **Source type & pedagogy:** **Concept + demonstration** (Body A structure with compact Try / Check / If stuck blocks grounded in Technouveau’s principles, plus explicit “Concept visdev vs. game production” framing in `Where this fits`).
- **Learner task & usable result:** Texture a multi-part hard-surface blockout in Blender using one tiling/trim image and projection mapping so you can test design proportions and panel rhythm in under 20 minutes—knowing upfront when to switch to unique UVs.
- **Core sections:**
  1. `Where this fits · Concept vs. production texturing` (distinguishes overlapping visdev trim UVs from baked game-ready UVs).
  2. `The whole approach at a glance` (one-sheet + minimal shader list → texture-driven cuts → planar/cylindrical projection → radial disc trick).
  3. `Keep the shader setup small` (why 2–3 hull materials + accent materials beat 40 materials; brief AO/cavity edge-wear explanation for `Hull Shader Factors` labeled as researched guidance).
  4. `Let a hybrid trim sheet drive geometry cuts` (mixing directional bands with focal vents/hatches; aligning loop cuts and extrusions to painted lines).
  5. `Project fast without over-unwrapping` (`Project from View` for boxy hulls, top-down `Cylinder Projection` for intakes, and knowing when to stop polishing).
  6. `Wrap rectangular plating radially with the cylinder-to-disc trick` (`Cylinder` with `Generate UVs` → `Loop Cut and Slide` → turning off `Correct UVs` before stretching).
  7. `Keep handy` (shortcut/operator lookup + symptom recovery table).
- **Key source frames to embed:** `1:29` (`Hull Shader Factors` + shader list), `5:38` (cutouts matching trim plating), `9:18` (`Steel_Sheeting_Classic_Space_01.jpg` UV layout), `9:32` (`Add Cylinder` with `Generate UVs`), `10:23` (`Loop Cut and Slide` with `Correct UVs` checkbox), `10:38` (rotated radial disc result), `11:59` (close-up final ship render).
- **Route comparison (visible up front):**
  - **Recommended free starting point:** Vanilla Blender (`Project from View` / `Cylinder Projection`) + **DreamUV** (CC0, 3D viewport trim-sheet tools) or **Mio3 UV** (GPL-3.0, Blender 4.x & 5.x UV straightening/gridify).
  - **Paid alternatives:** `DECALmachine` / `Zen UV` (Blender paid add-ons for faster trim snapping/decals) or `Substance 3D Painter` (paid subscription/perpetual Steam license for per-asset painting/baking).
- **Gaps to fill before authoring:**
  - Provide a free/CC0 recipe for the unseen `Hull Shader Factors` internals (Blender `Ambient Occlusion` with `Inside` checked for edge wear + unchecked for crevice dirt, mixed with `Noise Texture`, feeding `Principled BSDF` roughness/color).
  - Point to CC0 sci-fi/metal textures (e.g., ambientCG or a Material Maker-generated trim sheet) so readers are not blocked by Technouveau’s paid `ZT-800_MKI` ship or `BMS Modelshop Greebles` pack.
- **Optional worked-example companion (kept separate):** A standalone follow-along exercise applying Technouveau’s planar + cylinder-to-disc workflow to a simple primitive sci-fi probe built from Blender cylinders and cubes (no paid packs required).

### Guide 2 (from `XfMCpjomkSM`): *Build a Deadlock-Style Painted Tile Material in Material Maker*

- **Proposed path:** `docs/guides/material-maker-stylized-tiles/guide.html`
- **Source type & pedagogy:** **Worked walkthrough** (Body B `Do / Why / Check / If this fails` steps matching NoPoly’s exact node chain and parameters, followed by a clearly labeled **For your setup** bridge for PBR outputs and Blender/Godot export).
- **Learner task & usable result:** Build a procedural stylized checkered floor material in Material Maker 1.4+ (verified current through v1.8) with multi-scale chipped grout and Kuwahara-painted smudges, ready to extend with normal/roughness outputs and export.
- **Core sections:**
  1. `Where this fits · Procedural stylized PBR vs. hand painting` (why node graphs scale across tile variants while remaining easy to recolor, versus 3D brush painting).
  2. `Before you start` (free MIT Material Maker 1.4+–1.8 desktop install; no paid tools required; note that the source video stops at Base Color).
  3. `The whole approach at a glance` (visual signal-flow diagram: `Bricks 8×8` → dual `Multi Warp` grout damage → 3× `Directional Warp`/`Slope Blur` + `Classic Kuwahara` smudges → masked `Uniform` `Blend` stack).
  4. `Step 1: Set up the 8×8 tile grid and Reference pane` (`Bricks` `Offset: 0`, `Mortar: 0.005`, `Bevel: 0`, `Reroute`).
  5. `Step 2: Chip the tile edges in two masked passes` (`Grout Scratches 1`, `Grout Scratches 2`, `Crystal` variation mask, `Dilate` bevel highlight).
  6. `Step 3: Build three painterly surface smudges` (`Perlin` + `Shard` (`Tonality Ease In`) through `Directional Warp` + `Classic Kuwahara`; edge-wear through `Slope Blur 128×128 Sigma 18.3` + `Classic Kuwahara 1024×1024 Size 6.0`).
  7. `Step 4: Layer checkerboard base and smudge tints` (`Checkerboard 4.0×4.0` + `Uniform` `Blend` masks).
  8. `For your setup: Wire Normal & Roughness and export to Blender or Godot` (researched addition using Material Maker’s `Normal Map` / `Tones` nodes and export targets: PNG/EXR + Blender `Node Wrangler` `Ctrl+Shift+T`, or Godot `.tres` / glTF).
- **Key source frames to embed:** `0:37` (`Grout Scratches 1` exact settings + *Deadlock* reference pane), `1:44` (`Tones Step` parameters), `3:06` (combining `Grout Scratches 1` & `2`), `3:57` (`Dilate` grout bevel close-up), `5:47` (`Smudges 3` `Slope Blur` + `Classic Kuwahara`), `6:34` (`Checkerboard` + `Uniform` color `Blend`), `6:54` (`Detail Color` `Blend` opacities & final 2D/3D preview).
- **Route comparison (visible up front):**
  - **Recommended free starting point:** **Material Maker 1.8** (MIT, free, Godot-powered GLSL node graphs, runs locally).
  - **Alternatives:** **InstaMAT** (free indie tier under revenue cap, proprietary), **Adobe Substance 3D Designer** (paid subscription or Steam perpetual license, industry standard), **Blender Shader Nodes + Kuwahara** (free/GPL, stays live inside Blender without separate app, harder to export clean game-engine maps without baking), or **Ucupaint** in Blender (GPL-3.0, better for direct 3D mesh painting than tiling generators).
- **Optional worked-example companion (kept separate):** A downloadable/inspectable `.ptex` graph reproducing `DL TILES TUT` plus the added Normal/Roughness export wiring and a minimal Blender `Principled BSDF` test scene.

### Hub Placement Recommendation in `docs/guides/index.html`

- **Immediate step (if authoring Guide 1 & Guide 2 first):** Add Guide 1 under the existing `#blender` section (which currently has only 1 card, `blender-ai-addons`), or create a new **`#materials` (“3D Texturing & Materials”)** standalone section on [docs/guides/index.html](../../guides/index.html) alongside `#blender`.
- **Target structure (once 1–2 adjacent guides are built):** Promote this cluster into a **Topic Hub** (`docs/guides/texturing-workflows-hub/guide.html`) modeled on `animation-guide-hub` and `music-craft-hub`:
  - **T1:** *Build a Deadlock-Style Painted Tile Material in Material Maker* (`XfMCpjomkSM`) — authoring procedural stylized textures.
  - **T2:** *Texture Hard-Surface Concepts Fast in Blender With One Trim Sheet* (`Oz2alwiACy0`) — rapid concept UV projection & trim-sheet mapping.
  - **T3 (Adjacent):** *Game-Ready Trim Sheets: Bake, Pack, and Snap Clean UVs in Blender* — upgrading from concept projection to production assets.
  - **T4 (Adjacent):** *Painterly 3D Surfaces in Blender: Ucupaint, Kuwahara Shaders, and Compositor Filters* — hero-prop hand-painting and post-process stylization.

---

## 3. Related Topics & Adjacent Guide Roadmap

| Adjacent Guide Idea | Core Learner Job | How It Extends `Oz2alwiACy0` / `XfMCpjomkSM` | Key Tools / Routes to Compare |
| --- | --- | --- | --- |
| **A1. Game-Ready Trim Sheets in Blender** | Model/bake a tiling trim sheet and snap clean non-overlapping UVs for Godot/Unreal/Unity. | Bridges Technouveau’s visdev shortcuts (`Oz2alwiACy0`) to actual production game assets; connects to NoPoly’s Blender trim-sheet tutorial (`ga89MuH_ubk`). | Vanilla Blender UV + `TexTools` / `DreamUV` / `Mio3 UV` / `Texel Density Checker` vs. paid `DECALmachine` / `Zen UV`. |
| **A2. Painterly 3D Texturing & Shading in Blender** | Paint or filter hero props to match *Deadlock* / *Arcane* style in Eevee and Cycles. | Extends *Deadlock* floor tiles (`XfMCpjomkSM`) from tiling surfaces to characters/props using layer-based painting and Kuwahara filters. | `Ucupaint` (free GPL-3.0) + Blender 5.2+ Compositor Painterly Filter + shader-editor Kuwahara vs. `Substance 3D Painter`. |
| **A3. Material Maker to Blender & Godot Pipeline** | Wire full PBR channels, bake `Mesh Map` curvature/AO, and export clean maps/materials. | Directly closes `XfMCpjomkSM`’s missing PBR wiring and export gap; covers Material Maker 1.4–1.8 features (`Mesh Map`, `Aperture`, glTF, `.tres`). | Material Maker `.tres` / glTF / PNG export + Blender `Node Wrangler` vs. Substance Designer `.sbsar` plugins. |
| **A4. Procedural Edge Wear, Dirt & Sci-Fi Shader Accents** | Build reusable Blender shader node groups (`AO`/cavity wear, roughness breakup, glowing thrusters). | Reverse-engineers the unseen `Hull Shader Factors` node group (`Oz2alwiACy0`) and pairs with Technouveau’s afterburner/jet shader follow-up (`LslnUbZAzMU`). | Procedural Blender Shader Nodes (Eevee/Cycles caveats) vs. baked curvature/AO masks from Material Maker or `Ucupaint`. |

---

## 4. Proposed Videos to Intake

All candidate videos below were **live-verified via `yt-dlp --skip-download` on 2026-12-07** (titles, channels, durations, upload dates, view counts, and descriptions checked directly).

### Group A: Enhance the Two Core Guides

| Video | Channel | Date | Length | Views | Confidence & Coverage | Guide / Gap Served |
| --- | --- | --- | --- | --- | --- | --- |
| [The Quickest Texture Mapping Method in Blender 3D - Process - T0038](https://www.youtube.com/watch?v=t4Srg_WdvLY) | Technouveau™ | 2025-10-08 | 7:17 | 4,516 | **High** (verified description: earlier prototype texture-mapping breakdown using the same philosophy & BMS greebles). | **Guide 1 (`Oz2alwiACy0`)** — enriches early planar/projection tips & rationale. |
| [The easiest way to make afterburners in Blender 3D](https://www.youtube.com/watch?v=LslnUbZAzMU) | Technouveau™ | 2026-10-12 | 17:38 | 14,713 | **High** (explicitly recommended at `12:00` of `Oz2alwiACy0` for spaceship jet shaders). | **Guide 1 (`Oz2alwiACy0`) / A4** — pairs hull texturing with engine glow shaders. |
| [User interface and making your first glorious material - Material Maker 1.6 tutorial](https://www.youtube.com/watch?v=eNmRe2I8SiI) | unfa🇺🇦 | 2026-09-11 | 31:22 | 2,343 | **High** (verified description: libre-software 1.6 UI walkthrough & building a first material for Godot game *Liblast*; notes bad mic audio). | **Guide 2 (`XfMCpjomkSM`) / A3** — fills Material Maker UI orientation & Godot context. |
| [Material Maker 1.7 - An AMAZING and FREE Substance Designer Alternative!](https://www.youtube.com/watch?v=S7jgUOKQidI) | Gamefromscratch | 2026-07-15 | 8:23 | 20,451 | **High** (verified description + linked release notes: covers Material Maker 1.7 & Steam release). | **Guide 2 (`XfMCpjomkSM`)** — current version framing & Substance Designer comparison. |
| [How to make stylized stone tiles in Material Maker](https://www.youtube.com/watch?v=8GkZK29U-1A) | NoPoly | 2026-04-16 | 13:17 | 11,954 | **High** (verified description: NoPoly’s own "Material Maker Basics" prerequisite cited in his brick tutorial). | **Guide 2 (`XfMCpjomkSM`)** — beginner bridge before `DL TILES TUT` and normal/height output context. |
| [How to Make Game Assets in BLENDER Like The Pros With Trim Sheets!](https://www.youtube.com/watch?v=ga89MuH_ubk) | NoPoly | 2025-04-28 | 8:58 | 77,498 | **High** (verified description: seamless trim sheets in Blender targeting Godot, Unreal, and Unity). | **Bridges Guide 1 & Guide 2 -> A1** — same creator as `XfMCpjomkSM`, showing the game-ready trim workflow Technouveau intentionally skips. |

### Group B: Build Adjacent Guides

| Video | Channel | Date | Length | Views | Confidence & Coverage | Adjacent Guide Target |
| --- | --- | --- | --- | --- | --- | --- |
| [Make your Own DECALS/TRIM SHEETS - Start to finish in Blender](https://www.youtube.com/watch?v=F-UqAcw7Uqw) | Markom3D | 2025-04-03 | 29:25 | 20,597 | **High** (chapters in description: modeling `0:14`, baking `16:20`, material setup `22:38`, mesh prep `24:06`; also links DreamUV). | **A1 (Game-Ready Trim Sheets)** — covers baking & DreamUV workflow. |
| [Trim Sheets: A Complete Tutorial](https://www.youtube.com/watch?v=sny8ot97Ixc) | Josh - Blender Bros | 2021-11-05 | 49:25 | 140,401 | **Medium-High** (verified metadata; uses paid HardOPS/Boxcutter/MaterialWorks in links, so treat as conceptual/method reference alongside free routes). | **A1 (Game-Ready Trim Sheets)** — deep hard-surface trim-sheet rules. |
| [Blender 4.0: How to UV Unwrap Anything](https://www.youtube.com/watch?v=XleO7DBm1Us) | On Mars 3D | 2023-12-04 | 7:36 | 773,987 | **High** (18-chapter TOC in description: Apply Scale, `Project from View`, Mark Seams, checker map, UV Distortion Overlay, Packing, all vanilla Blender). | **A1 (UV Fundamentals)** — clean production unwrap counterpoint to `Oz2alwiACy0`. |
| [Stylized Brick Material Maker Tutorial](https://www.youtube.com/watch?v=JEEnCCququM) | NoPoly | 2026-08-06 | 21:23 | 5,423 | **High** (verified description: deeper stylized material build in Material Maker after Steam release). | **A3 (Material Maker -> Engine)** — second stylized Material Maker reference. |
| [Create your first material in Material Maker](https://www.youtube.com/watch?v=yKQRfrxJRLM) | Pavel Oliva Art | 2022-09-03 | 31:55 | 36,832 | **High** (links published finished material `materialmaker.org/material?id=444`; older MM version, check UI changes against 1.8). | **A3 (Material Maker -> Engine)** — full PBR material graph including normal/roughness outputs. |
| [Ucupaint for Beginners! (Free Blender Texture Painting Addon)](https://www.youtube.com/watch?v=i89WJ-ap4C4) | Ryan King Art | 2026-04-02 | 44:40 | 81,955 | **High** (23-chapter TOC in description: install, UV unwrap, layers, dirt & rust, roughness, scratches, rivets, baking textures `41:37`). | **A2 (Painterly 3D Texturing)** — comprehensive free Blender layer-painting baseline. |
| [Complete Guide of Hand Painting Game Assets in Blender with Ucupaint](https://www.youtube.com/watch?v=5nwoGU_ZmhY) | Craft Reaper | 2025-01-22 | 34:46 | 190,379 | **High** (11-chapter TOC in description: Ucupaint masks `9:03`, curvature map `13:44`, directional lighting `24:00`, baking `33:25`). | **A2 (Painterly 3D Texturing)** — game-asset hand-painting + curvature masks. |
| [Do THIS to get the Arcane Look in Blender! A Painterly Texturing Tutorial](https://www.youtube.com/watch?v=qH54N1Di4Ak) | Bread For Today | 2025-01-06 | 5:39 | 27,262 | **High** (verified description: Cycles & Eevee painterly shader + Ucupaint; notes paid Quad Remesher can be skipped for a 100% free workflow). | **A2 (Painterly 3D Texturing)** — fast *Arcane*/stylized hero look. |
| [This Material Makes Any Texture Painterly](https://www.youtube.com/watch?v=AVf8bPOulkI) | SouthernShotty | 2026-09-05 | 25:00 | 40,403 | **High** (6-chapter TOC in description: builds a Kuwahara-inspired painterly filter inside Blender’s Shader Editor with a CC0 cobblestone texture). | **A2 / A4 (Painterly Shaders)** — material-level Kuwahara directly comparable to Material Maker’s `Classic Kuwahara`. |
| [NEW Painterly Filter in Blender is AMAZING!](https://www.youtube.com/watch?v=9mQMGIa96wg) | SouthernShotty | 2026-07-06 | 16:08 | 43,590 | **High** (8-chapter TOC in description: Blender 5.2 Compositor Painterly Filter, position/depth passes, AOV masks, animated brush strokes). | **A2 (Painterly Rendering)** — native Blender 5.2+ compositor alternative. |

### Ready-to-Intake URL List (for `/digest` or selective `/intake`)

```text
# Enhance Core Guides (Priority 1)
https://www.youtube.com/watch?v=t4Srg_WdvLY
https://www.youtube.com/watch?v=LslnUbZAzMU
https://www.youtube.com/watch?v=eNmRe2I8SiI
https://www.youtube.com/watch?v=S7jgUOKQidI
https://www.youtube.com/watch?v=8GkZK29U-1A
https://www.youtube.com/watch?v=ga89MuH_ubk

# Adjacent Guides: Trim Sheets, Ucupaint, Painterly Shaders (Priority 2)
https://www.youtube.com/watch?v=F-UqAcw7Uqw
https://www.youtube.com/watch?v=XleO7DBm1Us
https://www.youtube.com/watch?v=JEEnCCququM
https://www.youtube.com/watch?v=yKQRfrxJRLM
https://www.youtube.com/watch?v=i89WJ-ap4C4
https://www.youtube.com/watch?v=5nwoGU_ZmhY
https://www.youtube.com/watch?v=qH54N1Di4Ak
https://www.youtube.com/watch?v=AVf8bPOulkI
https://www.youtube.com/watch?v=9mQMGIa96wg
```

---

## 5. Proposed Prior Art Repositories to Clone

Clone target recommendation: `.references/<repo-name>` (already Git-ignored in [`.gitignore`](../../../.gitignore)). All repository metadata below was checked via the GitHub API and raw license files on 2026-12-07.

| Repository | License | Stars | Last Push / Release | What to Inspect / Reuse | Target Guide |
| --- | --- | --- | --- | --- | --- |
| [`RodZill4/material-maker`](https://github.com/RodZill4/material-maker) | MIT | 6,415 | 2026-12-05 / v1.8 (2026-10-25) | Built-in `.mmg` node library (`Bricks`, `Multi Warp`, `Classic Kuwahara`, `Slope Blur`, `Mesh Map`), Godot `.tres` / Blender / glTF export templates, and `.ptex` JSON schema for building/checking companion materials. | Guide 2, A3 |
| [`leukbaars/DreamUV`](https://github.com/leukbaars/DreamUV) | CC0 (`__init__.py` header) | 1,821 | 2026-04-17 | 3D-viewport UV manipulation operators specifically built for trim sheets, tiling textures, and atlases—ideal free companion to Technouveau’s viewport-first style. | Guide 1, A1 |
| [`mio3io/mio3_uv`](https://github.com/mio3io/mio3_uv) | GPL-3.0 | 567 | 2026-08-03 | Actively maintained UV unwrapping/straightening/gridify add-on with v1.x (Blender 4) and v2.x (Blender 5+) support; useful for straightening radial/strip UVs cleanly. | Guide 1, A1 |
| [`ucupumar/ucupaint`](https://github.com/ucupumar/ucupaint) | GPL-3.0 | 2,360 | 2026-12-06 | Non-destructive Blender texture layer stack, masks, curvature/AO generators, and map baking for Eevee and Cycles; primary free alternative to Substance Painter. | Guide 1 (alt), A2 |
| [`mrven/Blender-Texel-Density-Checker`](https://github.com/mrven/Blender-Texel-Density-Checker) | GPL-3.0 | 465 | 2026-07-06 | Standard Blender add-on for measuring and matching texel density across trim-sheet islands—critical when graduating from Technouveau’s loose scaling to game assets. | A1 |
| [`franMarz/TexTools-Blender`](https://github.com/franMarz/TexTools-Blender) | GPL-3.0 (`LICENSE.txt`) | 2,408 | 2024-12-02 / v1.6.1 (2024-03-13) | Reference implementation for Blender UV layout, checker maps, and texture baking; note slower recent commits—verify Blender 5.x compatibility before recommending as primary. | A1 |
| [`REDxEYE/SourceIO`](https://github.com/REDxEYE/SourceIO) | MIT | 1,007 | 2026-12-06 | Blender 4.0+ importer for Source 1/Source 2 assets; useful only if inspecting how Valve’s *Deadlock* shaders/textures are structured locally (study-only; game assets remain Valve IP). | Guide 2 / A2 (study-only) |

### Additional Optional Repositories Observed (Lower Priority)

- [`caspianmoon/open_painter`](https://github.com/caspianmoon/open_painter) (`GPL-3.0-or-later`, 8 stars, pushed 2026-10-14): early-stage non-destructive PBR layer/mask/baking Blender add-on—worth watching, though `ucupaint` is far more mature today.
- [`SS-360/materialpilot`](https://github.com/SS-360/materialpilot) (13 stars, pushed 2026-10-16; license file not verified in root directory): local MCP bridge targeting Material Maker 1.7 and Godot 4.7; inspect license and code before considering any automation integration.

---

## 6. Could Not Verify

- **Candidate video transcripts:** All 16 candidate YouTube videos in Section 4 were verified from live `yt-dlp` metadata and creator descriptions/chapter lists rather than full ingested transcripts or frame inspections. Confidence is marked accordingly, and exact tutorial steps should only be written after `/intake` or `/digest` ingestion.
- **Blender 5.3 runtime compatibility of add-ons:** Technouveau uses Blender 5.3.0 in `Oz2alwiACy0`, whereas several candidate repositories (`DreamUV` targets `2.90+` in `bl_info`; `TexTools-Blender` last pushed 2024-12-02) were not executed inside Blender 5.3 in this session. `mio3_uv` and `ucupaint` explicitly list current Blender 5.x support/updates, which still require local test execution when building a worked companion.
- **Material Maker v1.8 exact UI deltas:** `XfMCpjomkSM` did not announce its exact Material Maker version on screen, and Material Maker v1.8 (released 2026-10-25) was not launched locally in this session; node defaults and export dialog labels for v1.8 should be verified against the cloned/installed binary before publishing Guide 2.
- **`Hull Shader Factors` internal node graph:** Technouveau did not expand the `Hull Shader Factors` group inside `Oz2alwiACy0`; our suggested AO/cavity edge-wear implementation is researched Blender guidance, not his exact recovered node tree.

---

## 7. Recommended Next Actions

1. **Author the two core guides (`Oz2alwiACy0` and `XfMCpjomkSM`)** — optionally after cloning `RodZill4/material-maker` and `leukbaars/DreamUV` into `.references/` so Material Maker export menus and Blender viewport UV shortcuts are verified firsthand.
2. **Run `/digest` on Priority 1 enhancement videos** (`t4Srg_WdvLY`, `LslnUbZAzMU`, `eNmRe2I8SiI`, `S7jgUOKQidI`, `8GkZK29U-1A`, `ga89MuH_ubk`) if you want full transcript/frame evidence before authoring Guide 1, Guide 2, and a **3D Texturing & Materials** hub.
3. **Decide hub timing:** Publish Guide 1 under `#blender` + Guide 2 under a new `#materials` section on `docs/guides/index.html` now, or launch a `texturing-workflows-hub` once Adjacent Guide A1 or A3 lands.
