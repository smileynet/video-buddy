# AI 3D Game Dev, Animation, and Video Guides Proposal

Research date: 2026-12-12

## Purpose

This document records the `/intake` results for the 11 requested YouTube URLs—**9 newly ingested and finalized** into `vb-workspace/notes/` plus **2 already finalized and published** in the 3D Texturing & Materials suite—alongside the already-intaken Imaginate series companion (`cs2DxQdUD5M`). Grounded in the finalized transcripts, visually inspected keyframes, and a direct review of overlapping guides under `docs/guides/`, it proposes:

1. **Targeted updates to existing guides** (`claude-blender-workflow`, `claude-3d-documentary`, `blender-ai-addons`, and `animation-guide-hub`), while confirming `blender-fast-trim-mapping` (`Oz2alwiACy0`) and `material-maker-stylized-tiles` (`XfMCpjomkSM`) need no rebuild.
2. **New guides and a proposed `AI 3D Game Development` topic hub** following [video-guide-authoring.md](../video-guide-authoring.md), keeping source-first teaching, visible route/cost comparisons, and separate optional companions intact.

---

## 1. Full 11-Video Intake Inventory (+ Companion)

| Video ID | Channel | Title | Length | Upload Date | Intake Status | Source Type | Finalized Note Path (`vb-workspace/notes/...`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `UnH-VNylUS8` | Ben c Studio | *How to Actually Build Good Video Games With AI* | 14:37 | 2026-11-19 | **Newly finalized** | Worked walkthrough (setup + process) | `how-to-actually-build-good-video-games-with-ai.md` |
| `H5YzNSF2j0U` | Chase AI | *The Secret Workflow That Makes Claude a 3D Genius* | 15:06 | 2026-12-04 | **Newly finalized** | Concept / demonstration | `the-secret-workflow-that-makes-claude-a-3d-genius.md` |
| `6w_6iDnvrrw` | WASD Engine | *Why Your Game Characters Look Like AI Slop (And How to Fix It)* | 5:47 | 2026-12-01 | **Newly finalized** | Decision / comparison | `why-your-game-characters-look-like-ai-slop-and-how-to-fix-it.md` |
| `8DZr7wgc0sI` | Imaginate | *Animating 3D models using AI* | 6:28 | 2026-11-30 | **Newly finalized** | Decision / comparison (Ep 3) | `animating-3d-models-using-ai.md` |
| `9Po8TjqUbg8` | fal | *GPT-6.3 Astra \| MAJOR Upgrades for 3D Game Dev!* | 9:12 | 2026-12-12 | **Newly finalized** | Concept / demonstration | `gpt-6-3-astra-major-upgrades-for-3d-game-dev.md` |
| `YufAFiNBupg` | Adventure Masters | *How Gossip Goblin Made an AI Movie for Theaters \| AI Filmmaker* | 12:24 | 2026-12-03 | **Newly finalized** | Case study / video essay | `how-gossip-goblin-made-an-ai-movie-for-theaters-ai-filmmaker.md` |
| `Kub0f5EK_tc` | Leverage Wolf | *How I Make 3D Earth Documentaries With Claude + Blender (Full Workflow)* | 7:36 | 2026-12-12 | **Newly finalized** | Concept / demonstration | `how-i-make-3d-earth-documentaries-with-claude-blender-full-workflow.md` |
| `a23gfI0mVqw` | Chase AI | *Forget Blender. ThreeJS + Claude Is The NEW AI Video Meta* | 12:46 | 2026-12-10 | **Newly finalized** | Decision / comparison + workflow | `forget-blender-threejs-claude-is-the-new-ai-video-meta.md` |
| `hmOUrpNCoxA` | Imaginate | *I Made Magic Spells for My Game With AI* | 7:16 | 2026-11-24 | **Newly finalized** | Decision / comparison (Ep 1) | `i-made-magic-spells-for-my-game-with-ai.md` |
| `Oz2alwiACy0` | Technouveau™ | *It's not difficult unless you make it difficult - Tutorial - T0047* | 12:12 | 2026-12-07 | **Already finalized & published** (T1) | Concept / demonstration | `it-s-not-difficult-unless-you-make-it-difficult-tutorial-t0047.md` |
| `XfMCpjomkSM` | NoPoly | *Making Deadlock Style Textures In Material Maker \| Tutorial* | 7:22 | 2026-12-01 | **Already finalized & published** (T2) | Worked walkthrough | `making-deadlock-style-textures-in-material-maker-tutorial.md` |
| `cs2DxQdUD5M` *(companion)* | Imaginate | *I Designed a Map for My Game* | 7:01 | 2026-11-26 | **Already finalized** (Ep 2) | Concept / demonstration | `i-designed-a-map-for-my-game.md` |

> **Note on `a23gfI0mVqw` transcription:** YouTube caption fetch returned HTTP 429 during ingestion, so the CLI automatically fell back to audio download and local Whisper transcription; all 9 notes were finalized after inspecting extracted frames under `vb-workspace/notes/media/<id>/`.

---

## 2. Intaken Sources Summary

### Cluster A: AI-Directed 3D Video, Multi-Agent Blender, and Three.js Pipelines

1. **`Kub0f5EK_tc` — Leverage Wolf: *How I Make 3D Earth Documentaries With Claude + Blender (Full Workflow)***
   - **Demonstrated workflow:** 7-step terrain documentary pipeline (`Claude Code`, `Blender`, `Python`, `FFmpeg`) demonstrated via a 53-second, 20-shot opening draining the Pacific Ocean around Hawaii.
   - **Key mechanics (verified from frames `1:10`, `1:51`, `3:28`, `3:40`, `5:43`, `5:56`):** Pulls public-domain **NOAA ETOPO 2022** elevation data (`~1.3M` cells around Hawaii), applies `7–10×` vertical exaggeration while keeping on-screen figures locked to primary sources (**USGS** `10,211 m` base-to-peak for Mauna Kea vs. Everest `8,849 m`) because grid smoothing under-reads peaks by `~90 m`. Extracts `122` word-level timestamps so cuts land every `2–3s` (`20` shots in `53s`) under three rules (`Camera never stops`, `Light changes`, `Every cut has a sound`). Simulates ocean drainage by animating a single Z-height number on a flat water plane, checks all `20` stills in `~90s` before rendering `1,272` individual image frames (`~6s/frame` on a non-gaming laptop), and applies voice-ducked audio (`Voice up, music down`).
   - **Explicit limits:** Underlying skill/code sits behind a paid Skool community (`ai-animation-skills-1645`); TTS and word-alignment tools are not named.

2. **`a23gfI0mVqw` — Chase AI: *Forget Blender. ThreeJS + Claude Is The NEW AI Video Meta***
   - **Demonstrated workflow & benchmark:** 5-step AI video steering pipeline (`Claude Code` on Opus 5.5, `Three.js`, `HyperFrames` via `npx hyperframes`, `Higgsfield MCP` with **HappyWan** + **Nano Banana 3** / **GPT Image 2.6**, `FFmpeg`) producing a 25-second, 12-shot monster film.
   - **Key mechanics (verified from frames `0:51`, `5:31`, `6:01`, `6:59`, `8:19`, `8:50`, `10:33`, `11:58`):** Uses `step-2-grey-box.md` to generate a metric `1920×1080` `24 fps` Three.js grey-box MP4 with flat per-subject colors and hard cuts, paired with empty location photos and character turnarounds inside an `11,182`-character HappyWan prompt (accepting up to `70` inputs: `50` images + `10` videos) that explicitly overrides flat grey proxy appearance. Recommends 480p triage when credit-limited and single-shot FFmpeg splicing rather than re-rolling a full 100-credit 1080p render (`~50 min`).
   - **Measured benchmark:** Same brief + edit took **54 min total** in Three.js (`40 min` / `$11.48` initial + `14.3 min` / `$4.55` edit; `3M` tokens) vs. **94 min** in Blender (`75 min` / `$15` initial + `18 min` edit; `47M` tokens), with comparable HappyWan 1080p results.
   - **Explicit limits:** Sponsored by Higgsfield; HappyWan is capped at 1080p (vs. Seedance 2.5's 4K); prompt templates are hosted externally (`higgsfield.ai/ab/xenqja`).

3. **`H5YzNSF2j0U` — Chase AI: *The Secret Workflow That Makes Claude a 3D Genius***
   - **Demonstrated workflow:** 6-step spec-driven pipeline (`cth9191/blender-to-web`) building a `252`-part, `~3.0M`-triangle twin jet engine in headless **Blender 5.2** and porting an interactive cutaway to **Three.js** (`ORRIN Engine`).
   - **Key mechanics (verified from frames `4:47`, `4:52`, `6:54`, `10:45`, `12:43`, `13:47`):** Generates 8 concept gallery picks via Higgsfield MCP, turns the pick into orthographic flat views (`side`, `top`, `front`, `rear`, `nozzle`) and an arithmetic-verified `parts.json` (`2.40 m` overall length, per-part radii, envelopes, attachments), dispatches **6 parallel Opus 5.5** builders under a **Fable 5.2** orchestrator to write modular `parts.py` scripts, runs **28 blind verification sub-agents** across `7 rounds + final` checking both geometry math and blind A/B renders, renders `528` frames across `8` rented Higgsfield GPUs (`~700` credits), and decimates from `3.0M` (Blender) to `1.66M` (heavy web) or `350K` (first web cut) triangles for interactive Three.js playback (`241` separable parts).
   - **Explicit limits & cost:** Consumed `~20%` of a Claude Max 20 weekly plan (`~$776` raw API equivalent) plus `~2,900` Higgsfield credits despite a local RTX 5090; relies on Higgsfield MCP and `cth9191/blender-to-web`.

### Cluster B: AI-Assisted 3D Game Development, Characters, Animation, and VFX

4. **`UnH-VNylUS8` — Ben c Studio: *How to Actually Build Good Video Games With AI***
   - **Demonstrated workflow:** 5-step setup and phased build workflow for a Backrooms horror game (*The Fluorescent Mile*) targeting Steam, connecting **VS Code**, **Claude Code** (`$20/mo` plan, Opus 5.5), **Blender 3.0+** (`uvx MCP-4-Blender install-add-on`, `.mcp.json`), and **Unreal Engine 5.8+** (built-in `Model Context Protocol` + `All Tool Sets` + Epic's Claude Code plugin).
   - **Key mechanics (verified from frames `8:13`, `9:05`, `9:23`, `10:20`):** Brain-dumps requirements + numbered references (`ref-01`, `ref-02`, reference MP4s) in Claude chat first to generate `build-prompt.md`, mirrors the `references/` folder into VS Code, builds one phase at a time with mandatory post-edit viewport screenshots compared against `ref-XX`, and follows a 60/40 build-to-iteration discipline (specific visual notes, circled screenshots, 2–3 edits per prompt, Git commits before big changes, escalating loops back to chat).
   - **Explicit limits:** Exact `.mcp.json` / plugin commands sit in an external Claude artifact link; Steamworks packaging is mentioned without walkthrough detail (and speaker is unsure of Steam's fee).

5. **`6w_6iDnvrrw` — WASD Engine: *Why Your Game Characters Look Like AI Slop (And How to Fix It)***
   - **Demonstrated comparison:** Single-prompt A/B test of **Fable 5.2** building a medieval knight duel twice: pure Three.js code vs. **WASD Engine** (open-source Godot 4 harness pre-installed with Blender, GIMP, SuperCollider, ElevenLabs, Nano Banana 2.1, Poly Haven, ambientCG, and 56 add-ons including **MakeHuman**; frame `0:18`).
   - **Key mechanics (verified from frames `0:18`, `0:47`, `5:04`, `5:29`):** MakeHuman supplies parametric sliders (age/muscle/weight) and a **53-bone fingered skeleton** compatible with ~30 free **Quaternius** motion clips. Because MakeHuman lacked medieval armor and facial bones, Fable sliced chain mail and surcoat geometry from MakeHuman's hidden off-skin helper surfaces (inheriting bone weights), textured from Poly Haven, deleted underlying skin faces to stop poke-through, mapped bone names, measured blade hit windows in a test scene, paused wind-ups `~0.5s` with a blade glint for parries, froze/straightened a repair-kneel clip for surrender, and blended walk legs with shield-block arms.
   - **Explicit limits:** Faces stay unrigged/static when speaking, and hit reactions only face forward (defenders snap to face hits).

6. **`8DZr7wgc0sI` — Imaginate: *Animating 3D models using AI* (Wizard Shooter Ep 3)**
   - **Demonstrated comparison:** Animates third-person multiplayer wizard opponents (`idle`, 8-way `jog`, `sprint`, `jump/land`, `hit`, `death`, `spell casts`) while keeping first-person viewmodel arms separate (`THE FPS TRICK` at `0:30`).
   - **Key mechanics:** Splits the animation job across three tools because none solved all clips alone: **Claude + Blender Python** (best for frame-accurate spell releases, wrist-flick repeaters, jumps, hits, and crisp fast deaths; fixed stiff runs only after measuring leg joint angles), **NVIDIA Kimodo** (`nv-tlabs/kimodo`, local text-to-motion for relaxed idle torso and forward jog, rotated by Claude into 8 directions; failed on crab-legged strafes, skating sprints, floaty deaths, stiff fingers), and **NVIDIA GEM-X** (`NVlabs/GEM-X`, video-to-motion from real hand footage grafted solely onto Kimodo's idle fingers; rejected for jittery full-body/floor-sinking toes). Locks every clip's start/end frame to the identical idle pose for pop-free Unity blending.

7. **`hmOUrpNCoxA` — Imaginate: *I Made Magic Spells for My Game With AI* (Wizard Shooter Ep 1)**
   - **Demonstrated comparison:** Builds Fireball, Force Lightning, and Gust Jump in Unity + headless Blender via Claude Opus 5.5 and GPT image textures, comparing **procedural particle cannons** (~15 emitters), **UV-scrolling painted 3D cones/spheres** (GPT white-on-black tiling streaks, black-to-alpha, edge fade, additive blend, near-camera fade), and **recursive midpoint code lightning** (`20 Hz` re-roll, wide blue glow + thin white core + particle sparks + floor scorch; `4:20`, `5:23`).
   - **Rule of thumb:** Particles win for chaotic/volumetric debris, sparks, and explosions (at higher CPU + GPU overdraw cost and multi-emitter recolor friction); mesh + shader wins for readable cones/shields/trails, steady GPU cost, and one-color swaps.
   - **Series note (`cs2DxQdUD5M`):** Pairs directly with already-finalized Ep 2 (*I Designed a Map for My Game*: code-generated gray box with `1 m`/`3 m` height linter -> layout-locked ChatGPT paint-overs -> scripted Blender kits vs. decimated/recolored Meshy props).

8. **`9Po8TjqUbg8` — fal: *GPT-6.3 Astra \| MAJOR Upgrades for 3D Game Dev!***
   - **Demonstrated workflow:** Uses OpenAI **GPT-6.3 Astra** inside GPT Codex + **fal MCP** (`fal.ai/mcp`) + headless **Blender 5.2.3** to build a playable Three.js flying game (*Astra Boy: Sky Circuit*, `astraboy-sky-circuit.vercel.app`).
   - **Key mechanics (verified from frames `0:35`, `1:04`, `1:10`, `2:38`, `5:39`):** Generates four character concepts across **Sunburst Max** and **Seedream 5.5**, then generates turnaround, expressions/parts, and exploded flight-pack wing sheets before headless Blender modeling, flat sail UV layout, vertex groups (`sail.H.L`, `sail.R.L`, etc.), bone rigging (including cape and face bones), and idle/walk/flying animations, plus six Three.js obstacle-course props (`SOLAR TURBINE`, `LAUNCH PAD`).
   - **Explicit limits:** Promotional fal channel demo; API pricing/credit usage undisclosed; author notes dense head topology, basic flat/roughness UVs, and rough collision tuning typical of fast prototyping.

### Cluster C: AI Theatrical Filmmaking Case Study

9. **`YufAFiNBupg` — Adventure Masters: *How Gossip Goblin Made an AI Movie for Theaters \| AI Filmmaker***
   - **Case study synthesis:** Reconstructs Zack London's (**Gossip Goblin**) pipeline behind *Gods Don't Give Gifts* from interviews (Rick Rubin, PJ Ace, *AI Live*) and behind-the-scenes material (noting cinematographer/lead animator **Alexandru Mihai**, frame `4:55`).
   - **Key craft lessons:** 10 years of world-building notebooks + 11 months of `2–3` shorts/week in *13 Cycles of Humanity* before the feature; in-person studio voice direction (3–4 days) before visuals; **Midjourney v7** mood boards/profile codes + **Nano Banana** as virtual Photoshop for compositing and alternate angles (`4:07`); **90% of color grading baked into stills**; **no AI upscalers** (adds film grain instead to avoid waxy skin and sharpened flaws); `<=12–15s` **Kling** / **Seedance** shots with heavy culling for eyelines/continuity; human crew (composer, editor, Foley); self-distribution (*Iron Lung* model) alongside Academy Animation branch rejection and training-data/continuity criticism.

### Already Finalized & Published Texturing Sources (No Rebuild Needed)

- **`Oz2alwiACy0` (Technouveau™)** is already finalized at `vb-workspace/notes/it-s-not-difficult-unless-you-make-it-difficult-tutorial-t0047.md` and published as **T1** (`docs/guides/blender-fast-trim-mapping/guide.html`) inside the 5-guide **3D Texturing & Materials** hub (`docs/guides/texturing-workflows-hub/guide.html`).
- **`XfMCpjomkSM` (NoPoly)** is already finalized at `vb-workspace/notes/making-deadlock-style-textures-in-material-maker-tutorial.md` and published as **T2** (`docs/guides/material-maker-stylized-tiles/guide.html`) inside `docs/guides/texturing-workflows-hub/guide.html`.

---

## 3. Proposed Updates to Existing Guides

| Existing Guide | Triggering Video(s) | What Is Missing / Outdated Today | Proposed Update (Scope & Concrete Edits) |
| --- | --- | --- | --- |
| `docs/guides/claude-blender-workflow/guide.html` | `Kub0f5EK_tc`, `a23gfI0mVqw`, `H5YzNSF2j0U` | Currently presents only 3 routes (A: Leverage Wolf cartoons, B: Mr omi documentaries, C: 2D sprite cards) and treats Three.js strictly as "what Claude reaches for by default, falls short of documentary quality". | **Substantive hub/router update:** Keep Routes A/B/C intact, add a **"When to leave Blender (or pair Blender with Three.js)"** decision comparison covering: (1) **Data terrain documentaries** (`Kub0f5EK_tc` -> link to new Earth documentary guide), (2) **Three.js + HyperFrames grey-box animatics** for AI video (`a23gfI0mVqw`, citing the `54 min / 3M tok` vs. `94 min / 47M tok` benchmark), and (3) **Blender-to-Three.js interactive web ports** (`H5YzNSF2j0U`, citing decimation from `3.0M` to `1.66M`/`350K` triangles). |
| `docs/guides/claude-3d-documentary/guide.html` | `Kub0f5EK_tc` | Covers only Mr omi's assembled-asset + chart-template pipeline (`REAL` / `2D` / `3D` / `3D+DATA`). | **Light cross-link addendum** (preserving single-source fidelity to Mr omi): Add a `"Related route"` pointer in *Where this fits* / *For your setup* linking to the proposed **3D Earth & Terrain Documentaries** guide (`Kub0f5EK_tc`) for creators building map/elevation explainers from NOAA ETOPO 2022 data instead of stock scenes, plus a note on `a23gfI0mVqw`'s Three.js grey-box alternative for AI-video pipelines. |
| `docs/guides/blender-ai-addons/guide.html` | `8DZr7wgc0sI`, `6w_6iDnvrrw`, `9Po8TjqUbg8` | Stage 6 (`Start character animation from captured video`) covers only Windows-only `MotionGen` and `FreeMoCap`; context table does not address agent-driven headless Blender or parametric MakeHuman + clip workflows. | **Targeted addendum in Stage 6 & Context:** Add **NVIDIA Kimodo** (text-to-motion) and **NVIDIA GEM-X** (video-to-motion for fingers) alongside `FreeMoCap` as local open-repo alternatives, plus a cross-link to the new **AI Game Characters & Animation** guides (`6w_6iDnvrrw`, `8DZr7wgc0sI`) and headless agent-driven Blender (`9Po8TjqUbg8`, `H5YzNSF2j0U`). Verify Kimodo/GEM-X licenses/VRAM before publishing. |
| `docs/guides/animation-guide-hub/guide.html` & `ai-animation-ready-stills/guide.html` | `YufAFiNBupg` | Already teaches *"fix problems in the still images, not in the video"*, but lacks a feature-film case study and recommends drafting at 480p + upscaling winners without noting the upscaler-vs-grain tradeoff. | **Light cross-link:** Link the proposed **Gossip Goblin Case Study** guide (`YufAFiNBupg`) from `animation-guide-hub` and add a **For your setup / Style nuance** note in `ai-animation-ready-stills` highlighting why stylized/analog-look projects intentionally skip AI upscalers in favor of film grain. |
| `docs/guides/texturing-workflows-hub/guide.html` (`T1`, `T2`) | `Oz2alwiACy0`, `XfMCpjomkSM`, `6w_6iDnvrrw` | `Oz2alwiACy0` (T1) and `XfMCpjomkSM` (T2) are already complete. | **No rebuild needed.** Optionally add a future cross-link from the proposed **AI 3D Game Dev** hub back to T1/T4 (trim mapping) and T2/T3 (Material Maker PBR), since `6w_6iDnvrrw` relies on Poly Haven/Blender materials. |

---

## 4. Proposed New Guides & Hub Architecture

### A. Proposed New Topic Hub: `docs/guides/ai-3d-game-dev-hub/guide.html`
*(Placed under `#hubs` in `docs/guides/index.html`, modeled on `texturing-workflows-hub` and `animation-guide-hub`)*

**Core learner outcome:** Choose the right AI-assisted game-dev workflow (UE5/Blender MCP vs. Godot+MakeHuman+Quaternius vs. headless Blender/Three.js prototypes), avoid geometric/animation "AI slop," and iterate phase-by-phase with measurable checks.

| Slug & Title | Source(s) | Format | Learner Task & Usable Result | Key Source Frames (Verified) | Route / Cost Framing Up Front |
| --- | --- | --- | --- | --- | --- |
| **`ai-game-mcp-workflow`**<br>*Build 3D Unreal & Blender games phase-by-phase with Claude Code MCP* | `UnH-VNylUS8` | Body B (worked setup + iteration workflow) | Wire VS Code, Claude Code, `MCP-4-Blender`, and UE 5.8's built-in MCP, author a reference-locked `build-prompt.md`, and complete Phase 1 with screenshot self-checks. | `8:13` (idea checklist), `9:05` (build prompt), `9:23` (`build-prompt.md` layout), `10:20` (`references/` folder) | **Free engine route:** Godot 4 + Blender + WASD Engine/MCP vs. **UE 5.8 + Claude Code (`$20/mo` Pro)**; Steam Direct `$100` app fee (clarifying speaker's uncertainty). |
| **`ai-game-characters-and-rigs`**<br>*Fix AI-slop game characters with MakeHuman, clothing helpers, and Quaternius clips* | `6w_6iDnvrrw` | Body A (decision / comparison) | Decide when to stop coding primitive characters and move to MakeHuman + Blender/Godot + retargeted Quaternius clips, including how to fit armor, prevent skin poke-through, and wire combat timing. | `0:18` (WASD Engine tool stack), `0:47` (Three.js code-only primitives), `5:04` (poses vs. clips), `5:29` (Fable-built armor on MakeHuman) | **Free local stack:** Blender + MakeHuman + Quaternius + Poly Haven/ambientCG + Godot 4 (via open-source WASD Engine or standalone) vs. paid Mixamo/Maya/store rigs + Claude/Fable subscription. |
| **`ai-3d-character-animation`**<br>*Animate 3D game characters by splitting jobs across Blender code, Kimodo, and GEM-X* | `8DZr7wgc0sI` | Body A (decision / comparison) | Route each game animation clip (casts/deaths -> Blender Python; idle/jog -> local Kimodo; fingers -> GEM-X video-to-motion) and stitch them around one shared idle pose. | `0:30` / `1:16` (FPS viewmodel vs. capsule enemy), `5:25` (in-game blended casts), `6:17` (final animated wizard) | **Local open-source + Blender:** `nv-tlabs/kimodo` + `NVlabs/GEM-X` + Blender Python (GPU/VRAM + license check required) vs. Quaternius/Mixamo clip libraries vs. paid mocap add-ons. |
| **`ai-game-levels-and-vfx`**<br>*Design gray-box-first 3D maps and layered spell VFX with AI* | `hmOUrpNCoxA` + `cs2DxQdUD5M` | Body A (concepts & decisions) | Apply gray-box height linting (`<=1m` / `>=3m`) and layout-locked paint-overs for levels, and choose particles vs. UV-scrolling mesh shaders vs. recursive code for spells. | `hmOUrpNCoxA`: `4:20` (code lightning), `5:02` (sparks), `5:23` (particles vs. mesh fireball), `5:47` (gust cone); `cs2DxQdUD5M`: `1:46` (`239 boxes` linter) + paint-over comparisons | **Free/local:** Blender + Unity/Godot particles & shaders + Krita/GIMP vs. GPT image textures + Meshy image-to-3D (requires cleanup/decimation). |
| **`gpt-astra-fal-3d-prototype`**<br>*Prototype rigged 3D web characters and Three.js mini-games with GPT-6.3 Astra and fal MCP* | `9Po8TjqUbg8` | Body A (concept / demonstration) | Generate turnaround + exploded mechanism reference sheets via `fal.ai/mcp`, drive headless Blender 5.2+ rigging, and evaluate when a fast Three.js prototype needs manual topology/collision cleanup. | `0:35` (Sunburst Max vs. Seedream 5.5), `1:04` (expressions/parts sheet), `1:10` (exploded wing mechanics), `2:38` (Blender 5.2.3 UV/vertex groups), `5:39` (3D turbine prop) | **Hosted fast prototype:** GPT Codex (`GPT-6.3 Astra`) + fal MCP credits vs. **Local/free alternative:** Blender + MakeHuman + Poly Haven + Three.js authored via local/standard coding agent. |

*(Consolidation option: if a tighter 4-guide hub is preferred, **`ai-game-characters-and-rigs`** (`6w_6iDnvrrw`) and **`ai-3d-character-animation`** (`8DZr7wgc0sI`) combine naturally into one character-rigging-and-animation guide, though keeping them separate mirrors the MakeHuman+Godot vs. Unity+Kimodo/GEM-X distinction cleanly.)*

### B. Proposed New Guides Extending the AI Video & 3D Code Cluster

| Slug & Title (Hub Placement) | Source(s) | Format | Learner Task & Usable Result | Key Source Frames (Verified) | Route / Cost Framing & Gaps |
| --- | --- | --- | --- | --- | --- |
| **`threejs-greybox-ai-video`**<br>*Direct AI video faster with Three.js + HyperFrames grey-box animatics*<br>(Link from `claude-blender-workflow` + `#agents` or `#video`) | `a23gfI0mVqw` | Body A/B hybrid | Replace Blender grey-boxing with a metric Three.js + `npx hyperframes` MP4 (`1920×1080`, `24 fps`) and structure empty location plates + proxy-override prompts for multi-ref video models. | `0:51` (Three.js vs. Blender base), `5:31` (`14.3 min` edit + `100` credits), `6:01` (`step-2-grey-box.md` template), `8:19` (HappyWan 70-input UI), `8:50` (`11,182`-char prompt), `10:33` (480p splice fix), `11:58` (side-by-side crane shot) | **Comparison:** Three.js + HyperFrames (`54 min`, `3M` tokens) vs. Blender grey-box (`94 min`, `47M` tokens); HappyWan (`100` credits/1080p render, capped at 1080p) vs. Seedance 2.5 (4K) vs. non-generative Blender final render. **Gap:** verify `npx hyperframes` package/license and fetch public prompts from `higgsfield.ai/ab/xenqja` if accessible. |
| **`claude-blender-to-threejs`**<br>*Build 250-part Blender assemblies with blind judge agents and port to Three.js*<br>(Link from `claude-blender-workflow` + `#blender`) | `H5YzNSF2j0U` | Body A (concept / demonstration) | Decompose a complex 3D concept into orthographic views + an arithmetic-checked `parts.json`, orchestrate parallel Blender Python builders with blind math/visual judges, and decimate cleanly for Three.js web views. | `4:47` (`parts.json` dimensions), `4:52` (orthographic prompt + Higgsfield views), `6:54` (`145`-part nozzle color-coded), `10:45` (`3.0M` vs `1.66M` vs `350K` triangles), `12:43` (live ORRIN web cutaway), `13:47` (6-step summary) | **Cost transparency:** Full run cost `~20%` Claude Max 20 weekly limit (`~$776` raw API eq.) + `~2,900` Higgsfield credits (`~700` for 8 cloud GPUs); contrast local RTX GPU + free `cth9191/blender-to-web` inspection vs. manual Blender modeling. **Gap:** clone and audit `cth9191/blender-to-web` before authoring. |
| **`claude-earth-documentaries`**<br>*Make 3D Earth & terrain documentaries with Claude, NOAA ETOPO 2022, and Blender*<br>(Link from `claude-blender-workflow` + `claude-3d-documentary`) | `Kub0f5EK_tc` | Body A/B | Turn public-domain NOAA ETOPO 2022 elevation grids into a Blender terrain scene, animate sea-level drainage via one variable, sync 20 moving/lit shots to 122 word timestamps, and catch layout bugs on 90s stills. | `1:10` (7-step bar + NOAA ETOPO), `1:51` (Hawaii height matrix), `3:28` (20-shot grid + USGS `10,211 m`), `3:40` (3 shot rules), `5:43` (PNG frame strip), `5:56` (voice-ducked waveform) | **Free core stack:** NOAA ETOPO 2022 (public domain) + Blender + Python + FFmpeg + Claude Code (paid) vs. Leverage Wolf's paid Skool skill. **Optional companion:** small Python script fetching a tiny NOAA ETOPO bounding box and generating a displaced Blender terrain still. |
| **`gossip-goblin-ai-filmmaking`**<br>*Scale AI shorts to theatrical storytelling: world-building, pre-graded stills, and skipping upscalers*<br>(Link from `animation-guide-hub`) | `YufAFiNBupg` | Body A (case study) | Apply Gossip Goblin's craft principles—pre-production world bible, studio voice direction first, Midjourney+Nano Banana pre-graded stills, film grain over upscalers, and short-clip assembly—while weighing ethical/continuity limits. | `1:19` (co-writer notebook), `3:15` (Crab Juice lore prop), `4:07` (Midjourney v7 still rule), `4:55` (Alexandru Mihai storyboard canvas), `8:35` (live voice cast), `9:19` (theatrical screening poster) | **Route framing:** AI hybrid crew (`Midjourney v7` + `Nano Banana` + `Kling`/`Seedance` + human voice/Foley/composers) vs. pure open-local ComfyUI pipelines vs. traditional animation. **Note:** Explicitly state copyright/Academy eligibility and continuity critiques. |

---

## 5. Could Not Verify & Authoring Risks

- **External / paywalled artifacts & scripts not yet inspected:**
  - `UnH-VNylUS8`: Exact `.mcp.json` and `/plugin install` strings live in the video description's `claude.ai/artifact/...` link (not expanded on screen). Also verify Unreal Engine 5.8's exact current plugin/console command names against official Epic docs before publishing a Body B guide.
  - `H5YzNSF2j0U`: `github.com/cth9191/blender-to-web` has not been cloned or audited yet (`parts.py` patterns, Blender 5.2 compatibility, license).
  - `a23gfI0mVqw`: `npx hyperframes` (`hyperframes.heygen.com`) and the prompt pack on `higgsfield.ai/ab/xenqja` were not executed or inspected locally.
  - `6w_6iDnvrrw`: `github.com/WASDEngine` (`wasdengine.com`) was not cloned or tested locally to verify MakeHuman/Quaternius/56-add-on bundling and licenses.
  - `8DZr7wgc0sI`: `nv-tlabs/kimodo` and `NVlabs/GEM-X` were not cloned or tested here; GPU VRAM requirements, commercial license clauses, and Blender/Unity retargeting glue need primary-source verification before authoring.
  - `9Po8TjqUbg8`: GPT-6.3 Astra API/Codex pricing, `fal.ai/mcp` credit burn, and `astraboy-sky-circuit.vercel.app` source code were not inspected.
  - `Kub0f5EK_tc`: Leverage Wolf's Skool skill is paywalled; NOAA ETOPO 2022 direct download URL/format and forced-alignment tool choice should be verified when building the optional companion.
  - `YufAFiNBupg`: Secondary video essay synthesizing interviews; exact feature-film tool list for *Gods Don't Give Gifts* is undisclosed beyond the earlier shorts (*The Patchwright*, *Pomegranate*).
- **Pending workspace/repo items:** Existing `tkt` frontier tickets (`21`, `44`, `61`, etc.) remain separate from this proposal.

---

## 6. Recommended Next Actions

1. **Priority 1 — Update `claude-blender-workflow/guide.html` (plus light cross-links in `claude-3d-documentary`, `blender-ai-addons`, `animation-guide-hub`):** High leverage immediately because `claude-blender-workflow` currently has an outdated "Blender always beats Three.js" framing that `a23gfI0mVqw`, `H5YzNSF2j0U`, and `Kub0f5EK_tc` directly refine.
2. **Priority 2 — Author the AI 3D Video & Code Guides (`threejs-greybox-ai-video`, `claude-earth-documentaries`, `claude-blender-to-threejs`):** Clone `cth9191/blender-to-web` into `.references/` and check `hyperframes` + NOAA ETOPO 2022 primary docs before authoring.
3. **Priority 3 — Launch the `ai-3d-game-dev-hub` Suite (`UnH-VNylUS8`, `6w_6iDnvrrw`, `8DZr7wgc0sI`, `hmOUrpNCoxA` + `cs2DxQdUD5M`, `9Po8TjqUbg8`):** Clone `WASDEngine`, `nv-tlabs/kimodo`, and `NVlabs/GEM-X` into `.references/` to verify licenses, Blender/Godot/Unity versions, and VRAM limits upfront.
4. **Priority 4 — Author `gossip-goblin-ai-filmmaking` (`YufAFiNBupg`):** Publish as a standalone Body A case study linked from `animation-guide-hub`.
