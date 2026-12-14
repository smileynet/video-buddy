# Open-Source Prior Art & Roll-Your-Own Alternatives (Grey-Box Video, Code Review, Spatial 3D)

Research date: 2026-12-14

## Purpose & Framing

The five recently intaken videos showcase capable—but heavily gated or SaaS-dependent—workflows (`Higgsfield MCP` / `HappyWan`, `Claude Code Review` Team/Enterprise, `ChatGPT Sites`, and `Cartesian` waitlist). This report maps **verified open-source prior art, libraries, and roll-your-own architectures** across all three domains so builders can compose their own pipelines, inspect source code, keep data local, and avoid recurring subscriptions or waitlists.

Two cross-cutting rules apply throughout:
1. **Separate code licenses from model-weight/rule licenses:** Several open repos ship `Apache-2.0` or `MIT` code while pairing non-commercial weights (`CubiCasa5k`, `DUSt3R`, `VGGT-1B`) or restricted rule packs (`Semgrep Rules v1.0`). Commercial-safe building blocks are highlighted explicitly.
2. **Ground local AI video/3D in 12 GB consumer VRAM reality:** Our local Windows test box carries an **NVIDIA GeForce RTX 5070 (12 GB VRAM)**. Where a flagship 14B–22B model needs 24–32+ GB natively, we flag quantized/CPU-offload paths vs. realistic local limits rather than assuming cloud GPUs.

---

## 1. Domain 1: Roll-Your-Own Grey-Box Animatics & Local Conditioned Video
*(Replacing Higgsfield MCP, HappyWan, and HyperFrames SaaS/wrappers; extends `ezoixH2YtUQ` & `a23gfI0mVqw`)*

### Verified Open-Source Components

| Component | Repo / Project | License (Code vs. Weights) | Activity (Checked 2026-12-14) | Role & 12 GB RTX 5070 Fit |
| --- | --- | --- | --- | --- |
| **Thin C++ GPU grey-box starter** | [`cth9191/cpp-motion-guide`](https://github.com/cth9191/cpp-motion-guide) | `MIT` | Created `2026-12-13`, pushed `2026-12-14` | Prebuilt DX11/Metal/CPU scene DSL (`box`, `tube`, `ball`, `beam`, `camera`). **Tested locally:** `120` 1080p frames in `2.081 s` cold / `1.723 s` warm on RTX 5070. |
| **DIY C/C++ graphics primitives** | [`raysan5/raylib`](https://github.com/raysan5/raylib) | `zlib/libpng` | Mature C/C++ library | Good base if rolling your own cross-platform grey-box renderer with custom shaders/debug overlays (`FFmpeg` pipe). |
| **Zero-SaaS JS grey-box** | `Three.js` + headless Playwright/Chromium → `FFmpeg` | `MIT` + `Apache-2.0` + `LGPL/GPL` | Standard web/CLI stack | Replaces `heygen-com/hyperframes` (`Apache-2.0`) directly if you want a 40-line Node script rendering canvas frames straight to `libx264`. |
| **Open-weight multi-ref + V2V conditioning** | [`Wan-Video/Wan2.1`](https://github.com/Wan-Video/Wan2.1) + [`ali-vilab/VACE`](https://github.com/ali-vilab/VACE) | `Apache-2.0` (code & weights) | `17,644`★ (`2026-03-05`) / `4,097`★ (`2025-10-17`) | Closest open counterpart to HappyWan: **VACE** accepts reference images + depth/pose/grey-box video + masks. `1.3B` / `Wan 2.2 5B` fit `8–12 GB` VRAM; `14B` requires `24 GB+` or aggressive ComfyUI block-swap/FP8/GGUF CPU offload. |
| **Local node-graph & Wan orchestration** | [`Comfy-Org/ComfyUI`](https://github.com/Comfy-Org/ComfyUI) + [`kijai/ComfyUI-WanVideoWrapper`](https://github.com/kijai/ComfyUI-WanVideoWrapper) | `GPL-3.0` / `Apache-2.0` | `151,331`★ (`2026-12-14`) / `6,856`★ (`2026-11-13`) | Exposes a local HTTP/WebSocket JSON API (`/prompt`) so your own Python CLI or coding agent can submit grey-box + ref-image jobs headlessly. |
| **Alternative open video family** | [`Lightricks/LTX-Video`](https://github.com/Lightricks/LTX-Video) | `Apache-2.0` (repo); **LTX-2.x Community License** (`<$10M` ARR cap on LTX-2/2.5 weights) | `11,694`★ (`2026-11-02`) | LTX-2/2.5 audio-video models (`19B–22B` + Gemma `12B`) target `32 GB+` VRAM; earlier LTX-Video 2B/13B variants are lighter, while Wan2.1/VACE stays `Apache-2.0` without revenue caps. |

### Roll-Your-Own Blueprint (Zero Cloud Credits)
1. **Grey-box generator (`film.cpp` or `scene.mjs`):** Keep the domain-DSL lesson from `BENCHMARK.md`—lock a tiny camera/primitive library (`cpp-motion-guide` or a 100-line Three.js wrapper piped through headless Playwright + `ffmpeg`) so edits take `<3 s` locally.
2. **Depth / layout pass:** Use `cpp-motion-guide`'s built-in `--pass depth` / `--pass ids` layers (already in `guide.py`!) or Three.js depth buffer output instead of relying solely on RGB grey blobs—giving local ControlNet/VACE much cleaner geometry hints.
3. **Local conditioning via ComfyUI API:** Drive `ComfyUI` + `ComfyUI-WanVideoWrapper` (`Wan 2.1 1.3B VACE` or offloaded FP8/GGUF `14B`) over local `127.0.0.1:8188` REST API, generating `480p` clips per shot (4–5s) rather than 25s in one pass.
4. **Post & splicing:** Assemble/hold/re-cut shots with `FFmpeg` (film grain, LUT, audio ducking), completely independent of Higgsfield.

---

## 2. Domain 2: Roll-Your-Own Multi-Agent Code Review & Invariant Enforcement
*(Replacing Claude Code Review Team/Enterprise, CodeRabbit, and SaaS PR bots; extends `ghg9q7ptPtg` & `aDiFBrINouA`)*

### Verified Open-Source Components

| Layer | Repo / Tool | License | Activity (Checked 2026-12-14) | What It Solves in Your Stack |
| --- | --- | --- | --- | --- |
| **Structural AST lint & bug-class sweeps** | [`ast-grep/ast-grep`](https://github.com/ast-grep/ast-grep) | `MIT` | `17,131`★ (`2026-12-14`) | Replaces LLM style/pattern nits with fast deterministic AST rules; ideal for Anthropic's **"sweep the whole PR for all instances of a detected bug pattern"** rule in milliseconds. |
| **Semantic pattern scanner (OSS fork)** | [`opengrep/opengrep`](https://github.com/opengrep/opengrep) (vs. Semgrep CE) | `LGPL-2.1` (note: official Semgrep rules carry proprietary Semgrep Rules License v1.0) | Active LGPL fork | Multi-language taint/security pattern scanning without proprietary SaaS rule lock-in. |
| **Architecture boundary linters** | [`tach-org/tach`](https://github.com/gauge-sh/tach) / `import-linter` | `MIT` / `BSD-2-Clause` | Active | Enforces Jonathan Blow's **leaf-vs-core boundary** mechanically in CI so "leaf" modules cannot import or mutate core gameplay/domain internals. |
| **Property-based invariant tests** | [`HypothesisWorks/hypothesis`](https://github.com/HypothesisWorks/hypothesis) / `proptest` | `MPL-2.0` / `MIT OR Apache-2.0` | Standard Python / Rust libs | Tests Blow-style global invariants (round-trip serialization, index sync, non-negative balances) across randomized edge cases automatically. |
| **Diff-aware inline PR poster** | [`reviewdog/reviewdog`](https://github.com/reviewdog/reviewdog) | `MIT` | `9,801`★ (`2026-12-14`) | Maps findings from *any* linter or custom Python Finder+Verifier script onto exact GitHub PR diff lines (filtering out pre-existing untouched lines automatically!). |
| **Full OSS PR reviewer** | [`The-PR-Agent/pr-agent`](https://github.com/The-PR-Agent/pr-agent) | `MIT` | `17,056`★ (`2026-12-07`) | Self-hostable CLI / GitHub Action supporting OpenAI-compatible, Ollama, and vLLM endpoints—good prior art to fork or borrow prompts from. |
| **Claude GitHub Action** | [`anthropics/claude-code-action`](https://github.com/anthropics/claude-code-action) | `MIT` | Official Anthropic repo | Lets you run `REVIEW.md`-governed Claude workflows in your own GitHub Actions using your own API key without Team/Enterprise Code Review. |

### Roll-Your-Own Blueprint (Finder + Verifier + `REVIEW.md` in ~150 Lines)
Instead of paying for Team/Enterprise hosted review or running 10 noisy bots:
1. **Deterministic Layer 0 (0 LLM tokens):** Run `pre-commit` + `ast-grep` + `tach`/`import-linter` + `Hypothesis` tests before any LLM sees the PR.
2. **Scoped Diff Extraction:** On Round 2+, pass `git diff <last_reviewed_sha>..HEAD` (not the whole PR from Round 1) to eliminate 50-round intent drift.
3. **Parallel Finders + Independent Verifier:**
   - Launch 2–3 focused read-only Finder prompts (e.g., *Invariants & Data Sync*, *Auth/Security*, *Spec Adherence*) reading the diff + `REVIEW.md` + surrounding file context, outputting structured JSON `{file, line, severity, claim, evidence}`.
   - Feed candidates into a separate **Verifier** prompt (ideally a different model or clean context) instructed to *read the actual referenced file lines* and reject any finding that is (a) factually false, (b) a style nit covered by CI, or (c) pre-existing outside the PR.
4. **Publish via `reviewdog` or `gh pr review`:** Emit RDJSON (`reviewdog -f=rdjson`) so GitHub only receives verified, diff-scoped comments, and track your own 3 metrics (`incident recall`, `fix/dismiss action rate`, `rounds to merge`) in a small JSONL log.

---

## 3. Domain 3: Roll-Your-Own Spatial 3D, Parametric CAD/BIM, Urban Context & Photo Walkthroughs
*(Replacing ChatGPT Sites, Cartesian waitlist, Matterport; extends `bhfZ-GUJEI4` & `P_dkjVsUUlw`)*

### Verified Open-Source Components

| Job | Repo / Tool | License (Code vs. Weights) | Activity (Checked 2026-12-14) | Why It Fits Roll-Your-Own |
| --- | --- | --- | --- | --- |
| **Programmatic NURBS/B-rep CAD** | [`build123d/build123d`](https://github.com/build123d/build123d) / [`CadQuery/cadquery`](https://github.com/CadQuery/cadquery) | `Apache-2.0` | `4,124`★ (`2026-12-14`) | Python-first OpenCascade B-rep modeling—gives coding agents a clean declarative CAD DSL (`Box`, `Extrude`, `Fillet`, assemblies) exporting `.step`, `.stl`, `.glb`. |
| **Native Rhino `.3dm` I/O without Rhino** | [`mcneel/rhino3dm`](https://github.com/mcneel/rhino3dm) | `MIT` | `783`★ (`2026-12-10`) | Read/write native `.3dm` files directly from Python, JS, or C++—replaces Cartesian's closed `.3dm` export bridge. |
| **Scriptable OpenBIM & Blender add-on** | [`IfcOpenShell/IfcOpenShell`](https://github.com/IfcOpenShell/IfcOpenShell) (`ifcopenshell.api` + Bonsai) | `LGPL-3.0-or-later` / `GPL-3.0-or-later` | Active OpenBIM standard | Programmatically author semantic `IfcWall`, `IfcWindow`, `IfcDoor`, `IfcSpace` clearances in Python, cut sections, and export `.ifc` / `.glb`. |
| **2D floor-plan parser (NC caveat)** | [`CubiCasa/CubiCasa5k`](https://github.com/CubiCasa/CubiCasa5k) | `CC BY-NC 4.0` (non-commercial) | `646`★ (`2026-11-08`) | Neural segmentation turning 2D floor plan images into wall/opening/room polygons. **Caveat:** non-commercial; for commercial apps use OpenCV contour/line extraction or manual tracing in `openPlan3D` / Bonsai. |
| **Web floor-plan & 3D walkthrough viewers** | [`laanlabs/openPlan3D`](https://github.com/laanlabs/openPlan3D) / [`furnishup/blueprint3d`](https://github.com/furnishup/blueprint3d) / Sweet Home 3D | `MIT` / `MIT` / `GPL-2.0+` | Active (`openPlan3D`) | Self-hosted Three.js floor-plan editors and first/third-person walkthroughs—eliminates ChatGPT Sites hosting lock-in. |
| **Commercial-safe photo → 3D walkthroughs** | [`colmap/colmap`](https://github.com/colmap/colmap) + [`nerfstudio-project/gsplat`](https://github.com/nerfstudio-project/gsplat) + [`playcanvas/supersplat`](https://github.com/playcanvas/supersplat) (or `GaussianSplats3D`) | `BSD-3-Clause` / `Apache-2.0` / `MIT` | `6,053`★ (`gsplat`, `2026-12-03`), `10,809`★ (`supersplat`, `2026-12-07`) | Pure geometry + Gaussian Splatting pipeline with **zero non-commercial dataset weight traps** (`DUSt3R` `CC BY-NC-SA 4.0`, `VGGT-1B` `CC BY-NC 4.0`). Produces crisp browser-walkable `.ply`/`.splat` tours. |
| **Urban site & street-approach analysis** | [`gboeing/osmnx`](https://github.com/gboeing/osmnx) + [`NASA-AMMOS/3DTilesRendererJS`](https://github.com/NASA-AMMOS/3DTilesRendererJS) + [`vvoovv/blosm`](https://github.com/vvoovv/blosm) | `MIT` / `Apache-2.0` / `GPL-2.0+` | `5,936`★ (`2026-12-13`) / `2,563`★ (`2026-12-14`) | Open equivalent of Cartesian's Madrid `ACCESS STUDY`: `OSMnx` pulls building footprints & street approach graphs in Python; `3DTilesRendererJS` renders 3D Tiles in Three.js; `blosm` imports OSM/terrain into Blender. |

### Two Roll-Your-Own Blueprints
- **Blueprint A — Self-Hosted Floor-Plan & Photo Staging Viewer (replaces ChatGPT Sites):**
  - Trace or script walls/openings into a clean JSON schema or IFC (`ifcopenshell.api` or `openPlan3D`), furnish with CC0 Poly Haven / Quaternius `.glb` assets, add optional `COLMAP + gsplat` room splats rendered via `SuperSplat` / `GaussianSplats3D` (`MIT`), and deploy as a static HTML/Three.js bundle anywhere.
- **Blueprint B — Scriptable Architectural / Urban Site Pipeline (replaces Cartesian waitlist):**
  - Query parcel context and street-approach networks with `OSMnx` (`MIT`), generate parametric massing and assemblies in `build123d` (`Apache-2.0`) or `ifcopenshell.api` (`LGPL-3.0`), and write native `.3dm` via `mcneel/rhino3dm` (`MIT`) or `.glb` for Three.js/Blender inspection.

---

## 4. Highest-Signal Prior Art Shortlist to Clone into `.references/`

If you want working code to read and adapt locally, these six repositories cover the sharpest primitives across all three domains:
1. **`cth9191/cpp-motion-guide`** (`MIT`) — *Already cloned*; study `engine/api.hpp` and `engine/scene.hpp` for how to design a tiny agent-friendly 3D DSL.
2. **`ali-vilab/VACE`** (`Apache-2.0`) + **`kijai/ComfyUI-WanVideoWrapper`** (`Apache-2.0`) — Study multi-reference + depth/grey-box conditioning inputs for open video models.
3. **`ast-grep/ast-grep`** (`MIT`) + **`reviewdog/reviewdog`** (`MIT`) — Study RDJSON output and structural AST patterns for deterministic PR sweeps.
4. **`The-PR-Agent/pr-agent`** (`MIT`) — Study diff chunking, PR compression, and self-hosted LLM review prompts.
5. **`build123d/build123d`** (`Apache-2.0`) + **`mcneel/rhino3dm`** (`MIT`) — Study Python B-rep CAD syntax and native `.3dm` serialization.
6. **`gboeing/osmnx`** (`MIT`) + **`playcanvas/supersplat`** (`MIT`) — Study street-network approach analysis and lightweight WebGL Gaussian-splat viewing.

---

## 5. Where Canned Services Still Have Real Advantages (Honest Boundaries)

- **70-reference 1080p generative video on 12 GB VRAM:** Local `Wan 2.1 1.3B VACE` or offloaded `14B` handles short `480p` single-shot conditioning well, whereas multi-shot `1080p` synthesis across dozens of character/location plates in one pass still favors high-VRAM cloud GPUs (or renting raw GPU hours via RunPod/Modal running ComfyUI rather than paying Higgsfield SaaS markups).
- **Zero-effort org-wide GitHub integration:** Managed `Claude Code Review` handles webhook auth, org rollout, and historical incident tuning automatically; a DIY `reviewdog` + Finder/Verifier action takes ~1–2 days to wire and tune against your own incident history.
- **Instant non-technical realtor staging:** Asking ChatGPT `Persistent` to turn 4 photos into a polished Sims-like UI takes one prompt (plus 2.5h wait); assembling `openPlan3D` + `COLMAP/gsplat` gives you full code and data ownership in exchange for initial pipeline setup.
