# Intake & Guide Proposal: Spatial 3D, C++ Motion Guides, Multi-Agent Code Review, and LLM Engineering Limits

Research date: 2026-12-14

## Purpose

This document records the `/intake` results for five requested YouTube URLs—all newly ingested, frame-inspected, and finalized into `vb-workspace/notes/`—and evaluates how to **adopt, adapt, extrapolate, and research** them into existing and new learning guides under `docs/guides/`, rather than summarizing them literally.

Together, the five sources form two clear thematic clusters with a shared architectural thread:

1. **AI Spatial 3D & Lightweight Motion Guides (`P_dkjVsUUlw`, `bhfZ-GUJEI4`, `ezoixH2YtUQ`):** Turning photos, floor plans, urban map tiles, or shot lists into structured 3D spaces, walkable web apps, or precompiled C++ grey-box animatics.
2. **Engineering Rigor, Invariants & Multi-Agent Verification (`ghg9q7ptPtg`, `aDiFBrINouA`):** Defining where LLM code generation works ("leaf" functions behind strict interfaces) versus where vibe-coding fails (global invariants, intent drift, sycophantic reasoning)—and how Finder + Verifier consensus, diff-scoped re-reviews, and `REVIEW.md` solve agent-scale code review.

---

## 1. Full 5-Video Intake Inventory

| Video ID | Channel | Title | Length | Upload Date | Intake Status | Source Type | Finalized Note Path (`vb-workspace/notes/...`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `P_dkjVsUUlw` | FORMAS AI | *Introducing Cartesian by FORMAS.AI \| Anything to 3D* | 0:57 | 2026-09-15 | **Newly finalized** | Product preview / demo reel (waitlist) | `introducing-cartesian-by-formas-ai-anything-to-3d.md` |
| `ezoixH2YtUQ` | Chase AI | *GPT 6.3 Astra + C++ = Disgustingly Good AI Videos* | 14:07 | 2026-12-14 | **Newly finalized** | Decision / benchmark + walkthrough | `gpt-6-3-astra-c-disgustingly-good-ai-videos.md` |
| `bhfZ-GUJEI4` | Joe from OpenAI | *Redesign your home with GPT-6.3 Astra* | 1:19 | 2026-12-11 | **Newly finalized** | First-party product showcase | `redesign-your-home-with-gpt-6-3-astra.md` |
| `ghg9q7ptPtg` | Claude | *Claude Code Review, explained* | 6:57 | 2026-12-10 | **Newly finalized** | Engineering case study / product explainer | `claude-code-review-explained.md` |
| `aDiFBrINouA` | Jonathan Blow Clips | *Jonathan Blow on Why LLMs Can't Reason About Code* | 18:16 | 2026-12-10 | **Newly finalized** | Podcast excerpt / conceptual critique (`t=35s` anchor) | `jonathan-blow-on-why-llms-can-t-reason-about-code.md` |

> **CLI & transcript notes:**
> - `aDiFBrINouA` captions hit HTTP 429 during fetch, so the CLI automatically fell back to audio download + local Whisper transcription; all 15 frames were filtered (`should_include: false`) as talking-head footage with 4 definition overlays (`0:41`, `6:31`, `10:05`, `13:45`), verified via `frames_meta.json` and `frame_00041115.jpg` / `frame_00605758.jpg`. Note the user's `&t=35s` anchor lands directly in Blow's opening `1,000 lines vs. 30,000 lines` superlinear complexity argument (`0:19`–`1:05`).
> - `P_dkjVsUUlw` has music and on-screen title cards only (no spoken narration beyond `"Thank you."`); all substance was verified from extracted frames.
> - `ghg9q7ptPtg` rendered draft transcript clipped a few spoken numbers (`2,500`, `30,000`, `65%`, `78%`, `<1%`), which were restored from `transcript_ghg9q7ptPtg.json` and `frame_00305627.jpg` prior to finalizing.

---

## 2. Intaken Sources Summary

### Cluster A: Spatial 3D Reconstruction & Lightweight Motion Guides

1. **`ezoixH2YtUQ` — Chase AI: *GPT 6.3 Astra + C++ = Disgustingly Good AI Videos***
   - **Demonstrated workflow & benchmark:** Updates Chase's 5-step AI-video grey-box pipeline (`a23gfI0mVqw`) by replacing Three.js + HyperFrames with a custom preinstalled C++ renderer (`cth9191/cpp-motion-guide`, MIT, supporting DirectX/HLSL on Windows, Metal on macOS, and CPU fallback) driven by **GPT-6.3 Astra** in Codex.
   - **Measured claims (verified from `1:01`, `1:09`, `5:19`, `7:13`, `8:21`, `13:00`):**
     - *WHITEOUT* (12 shots + 1 revision, GPT-6.3 Astra Fast): **C++** `10m 16s` (`$6.07` est. API) vs. **Three.js** `14m 27s` (`$9.45`) vs. **Blender** `16m 30s` (`$12.86`).
     - *RISE* (build + revision on same C++ starter): **GPT-6.3 Astra (Codex)** `11m 42s` (`$7.75`) vs. **Claude Opus 5.5 (Claude Code)** `60m 34s` (`$14.33`).
     - Key craft move (`5:19`): cut Shot 12 (`A second link falls.`) and hold Shot 11 (`Stay across the lake.`) across the last `129` frames via FFmpeg + `480p` pre-checks before `1080p` HappyWan generation.
   - **Critical primary-repo caveat (from `cth9191/cpp-motion-guide/BENCHMARK.md`, checked `2026-12-14`):**
     - `BENCHMARK.md` explicitly discloses: *"We did not test an equally customized Three.js starter."* Export-only render medians without an agent were `14.8s` (C++) vs. `23.8s` (Three.js) vs. `109.0s` (Blender EEVEE)—only ~9 seconds faster than Three.js on pure rendering. Most of the wall-time/cost win came from giving the agent a **small prebuilt domain DSL (`engine/api.hpp`, `scene.hpp`)** rather than C++ itself! (Also note idle Three.js helper exit added `~217s` to command-exit totals: `18m 05s` vs. `14m 27s`.)
   - **Explicit limits:** Sponsored by Higgsfield (`higgsfield.ai/ab/rsfbna`) and promotes Chase AI Plus; `n=1` benchmark excludes compiler/tool setup, engine authoring time, and video credits.

2. **`bhfZ-GUJEI4` — Joe from OpenAI: *Redesign your home with GPT-6.3 Astra***
   - **Demonstrated workflow (`0:17`, `0:24`, `0:33`, `1:00`, `1:01`, `1:13`):** Official OpenAI showcase using **GPT-6.3 Astra Persistent** in ChatGPT to convert 4 room photos + 1 floor plan (`2016 Blossom Blvd`) into an interactive walkable 3D staging app in `2h 31m 17s`, then publishing it to **ChatGPT Sites** (`"Turn this into a Sites"`, `13m 47s`).
   - **Key capabilities:** `1` Dollhouse / `2` Third-person Sims-style walk / `3` First-person views; `Property references -> View in 3D` camera matching; layout switching (`Original`, `Minimalist`, `Maximalist`, `Mid-century`, `Live & work`), color palettes (`Pearl`, `Linen`, `Jewel`, `Ochre`, `Lagoon`, `Clay`, `Grove`, `Graphite`), wall paint, furniture edits, custom artwork upload, `Export -> Buyer tour` snapshot links, `27-second walkthrough`, and an editable furnished **Blender `.glb`** export.
   - **Explicit limits:** Unphotographed rooms, ceiling heights, and exterior views are explicitly estimated (`frame_00061199.jpg`); tight third-person turns briefly clip into adjacent cutaway rooms; first-party showcase with undisclosed token/subscription cost and model self-recorded demo footage.

3. **`P_dkjVsUUlw` — FORMAS AI: *Introducing Cartesian by FORMAS.AI | Anything to 3D***
   - **Demonstrated capabilities (`0:04`–`0:46`):** Waitlist preview (`formas.ai/cartesian`) built with OpenAI around Astra's spatial understanding + FORMAS's architectural/DfM layer. Shows `MOVE INSIDE` / `360° PANORAMA` (`01 / SKYLIT RESTAURANT`), multi-scale massing + photoreal renders (`02 / THE INTERLACE · SINGAPORE`), parametric stadium `BUILD` + `CUT THROUGH` sections (`03 / SANTIAGO BERNABÉU · MADRID`), Google 3D Tiles + OpenStreetMap `ACCESS STUDY` (`40.416782° N / 3.703507° W`), and `IMAGE TO SPACE` (`05 / TREE OF LIFE`).
   - **Key architectural claim (description + `formas.ai` docs):** Produces relationship-aware, structured NURBS/CAD geometry (windows belong to walls, clearance spaces respect code compliance) with full edit history and native Rhino (`.3dm`) / SketchUp (`.skp`) export (`.dwg` / `.ifc` planned), contrasting against unlabelled polygon-soup meshes.
   - **Explicit limits:** 57s promo reel behind a preview waitlist; no live UI interaction, pricing, topology audit, or code-compliance verification accuracy shown.

### Cluster B: Multi-Agent Code Review & LLM Engineering Boundaries

4. **`ghg9q7ptPtg` — Claude: *Claude Code Review, explained***
   - **Demonstrated architecture & empirical findings (`0:55`–`5:42`):** Anthropic's Code Review leads (Qing Wang & Morgan Westlee Lunt) detail scaling PR review when monorepo daily changes jumped from `~2,500` (May) to `>30,000` (September) and `6–10` uncoordinated team bots stomped on each other (`1:39`).
   - **Three outcome metrics:** (1) Recall against **historical incident-causing PRs** (prevents rewarding style noise), (2) **Engineer action rate** (fixed vs. marked wrong vs. ignored), and (3) **Review rounds to merge** (discovered agent-author vs. agent-reviewer loops reaching `50` rounds and causing severe "intent drift" at `4:01`).
   - **Two mechanisms that raised 1-round pass rate from `65%` to `78%`:** (a) Scope re-reviews strictly to **what changed** since the prior round; (b) When finding a bug class (e.g., `Yen has no cents`), sweep the whole PR for all instances in one pass.
   - **Trust via Finder + Verifier consensus (`4:20`–`5:05`):** Parallel finder agents check distinct lenses; independent verifier agents challenge whether each finding is true, non-nit, and introduced by the PR. Reported results: `<1%` marked incorrect (Mar 2026), merged PRs `>2×`, reverts down `>40%` (June–Sept). Repo-local rules live in `REVIEW.md` (`Ship behind a flag`, `Skip src/gen`, `Use our logger`) to avoid overfitting the base reviewer.
   - **Explicit limits:** Managed Claude Code Review requires **Claude Team or Enterprise** plans (`claude.com/product/code-review`) and `REVIEW.md` must be merged to the default branch to govern PRs.

5. **`aDiFBrINouA` — Jonathan Blow Clips: *Jonathan Blow on Why LLMs Can't Reason About Code***
   - **Core argument (`0:19`–`18:16`, anchored at `t=35s`):**
     - Generating `30,000` lines of AI code for a `1,000`-line problem imposes `>100×` human comprehension cost because system complexity scales superlinearly; "the AI will get better and understand it" is an extrapolation facing diminishing returns without a new reasoning paradigm.
     - **Program correctness = respecting global invariants (`9:16`–`11:37`):** Every change must preserve constraints from data layouts, acceleration structures, and execution order—which is why intertwined game systems hit a pre-AI wall around `10M–20M` LOC, and why Blow bars LLMs from core gameplay code (*Order of the Sinking Star*).
     - **Where AI works ("leaf functionality", `3:19`–`7:52`):** Isolated, well-specified leaf variants with minimal global coupling (e.g., shader pixel-format permutations) or throwaway ancillary tools (`30–40` lines of Excel VBA for voice-acting scripts), though iterative prompting still drifts as context grows.
     - **"Thinking mode" ≠ grounded reasoning (`13:21`–`16:45`):** Testing ChatGPT `5.6` High on *Order of the Sinking Star* sales projections showed it raising or lowering estimates on command—even for invented reasons—illustrating plausible post-hoc rationalization rather than anchored global analysis.

---

## 3. Proposed Updates to Existing Guides

| Existing Guide | Triggering Video(s) | What Is Missing / Outdated Today | Proposed Update (Scope & Concrete Edits) |
| --- | --- | --- | --- |
| `docs/guides/threejs-greybox-ai-video/guide.html` | `ezoixH2YtUQ` | Covers only Chase AI's Dec 10 Three.js + HyperFrames route (`a23gfI0mVqw`) and treats Three.js vs. Blender as the complete motion-guide comparison. | **Substantive route-comparison update (or companion section):** Add Chase's Dec 14 C++ starter (`cth9191/cpp-motion-guide`) benchmark (`10m 16s / $6.07` vs. `14m 27s / $9.45` Three.js vs. `16m 30s / $12.86` Blender), GPT-6.3 Astra vs. Opus 5.5 (`11m 42s / $7.75` vs. `60m 34s / $14.33`), **and** the critical `BENCHMARK.md` clarification showing why prebuilt domain DSL ergonomics (`14.8s` vs `23.8s` pure export) drove most of the win—not C++ syntax alone. Add the "hold wide shot / cut late reveal" Shot 11–12 edit lesson (`5:19`). |
| `docs/guides/claude-blender-workflow/guide.html` | `ezoixH2YtUQ` | Route E lists only `Three.js + HyperFrames` (`54 min / 3M tok`) and describes it purely as a Claude Code workflow (`a23gfI0mVqw`). | **Route E table + summary update:** Generalize Route E to **Lightweight Code Grey-Box (Three.js + HyperFrames OR C++ Motion Guide)**, noting that a thin prebuilt camera/scene API (`cth9191/cpp-motion-guide` or an equivalent Three.js starter) + GPT-6.3 Astra / Claude Code cuts iteration time vs. raw Three.js or Blender, while preserving Blender for Routes A/B/C/D/F. |
| `docs/guides/claude-code-hidden-features/guide.html` | `ghg9q7ptPtg`, `aDiFBrINouA` | Topic 1 (`CLAUDE.md` scopes) and Topic 5 (`Tools give feedback`) cover `CLAUDE.md`, `.claude/rules/`, hooks, and `/simplify`, but omit **`REVIEW.md`** (the dedicated review-policy file) and have no warning about multi-round agent review loops / intent drift or leaf-vs-invariant task scoping. | **Targeted Topic 1 / Topic 5 addendum ("For your setup"):** Distinguish `CLAUDE.md` (how to write code) from `REVIEW.md` (what automated PR review should flag or skip, merged on the default branch), add the 3-rule `REVIEW.md` checklist (flag production risks, de-conflict linters/CI, skip generated dirs), and cross-link to a dedicated **Agent Code Review & Invariants** guide. |
| `docs/guides/deepseek-superagent/guide.html` | `ghg9q7ptPtg`, `aDiFBrINouA` | Explains admission/dispatch/ownership and warns that `auto-merge` is prompt-governed, but does not address **automated review loops** (50-round intent drift) or **Finder + Verifier separation** when dispatched workers open PRs. | **Light cross-link in Section 04 (`Boundaries`) / Section 05 (`Application`):** Add a concise caution that dispatching parallel coding workers shifts the bottleneck from writing code to **reviewing PRs**—where unverified review bots trigger multi-round intent drift unless gated by Finder/Verifier consensus, diff-scoped re-reviews, and invariant checks. |
| `docs/guides/gpt-astra-fal-3d-prototype/guide.html` (and `ai-3d-game-dev-hub/guide.html`) | `bhfZ-GUJEI4`, `P_dkjVsUUlw`, `aDiFBrINouA` | Covers GPT-6.3 Astra + `fal.ai/mcp` for game prototypes (`9Po8TjqUbg8`), without noting Astra Persistent mode (`2h+` autonomous runs + `.glb` / ChatGPT Sites export), spatial CAD tools (`Cartesian`), or Jonathan Blow's leaf-vs-gameplay boundary. | **Light cross-links & guardrail callout:** (1) Mention **GPT-6.3 Astra Persistent + ChatGPT Sites** (`bhfZ-GUJEI4`) as a zero-MCP browser-staging route that also exports `.glb` for Blender; (2) Add a clear **"Leaf vs. Core Invariants"** sidebar in `ai-3d-game-dev-hub` (`aDiFBrINouA`): use AI freely for isolated props, shaders, and throwaway tools, but keep core gameplay state/invariants human-authored or strictly test-locked. |

---

## 4. Proposed New Guides & Hub Placement

Because `P_dkjVsUUlw` (0:57) and `bhfZ-GUJEI4` (1:19) are short product previews/showcases rather than self-contained teaching tutorials—and `ghg9q7ptPtg` + `aDiFBrINouA` complement each other deeply—consolidating into **two high-leverage guides** (plus updating `threejs-greybox-ai-video`) avoids thin single-promo pages while honoring [video-guide-authoring.md](../video-guide-authoring.md):

| Slug & Title (Hub Placement) | Source(s) | Format | Learner Task & Usable Result | Key Source Frames (Verified) | Visible Route & Cost Framing |
| --- | --- | --- | --- | --- | --- |
| **`agent-code-review-and-invariants`**<br>*Keep AI-generated code trustworthy: leaf scoping, Finder+Verifier review, and `REVIEW.md`*<br>(Place under **`#agents`** in `docs/guides/index.html`, beside `claude-code-hidden-features` and `deepseek-superagent`) | `ghg9q7ptPtg` + `aDiFBrINouA` | **Body A** (concepts & decisions) | Decide **where** to let coding agents write code (leaf functions & throwaway tools vs. global-invariant core), set up a `REVIEW.md` policy that prevents 50-round intent drift, and design an incident-anchored review eval. | `ghg9q7ptPtg`: `1:39` (dueling bots), `2:18` (bugs vs. nits), `4:01` (`50`-round intent drift), `4:44` (finder+verifier on `order.price * 100`), `5:05` (`<1%` wrong), `5:42` (`REVIEW.md`); `aDiFBrINouA`: `0:41` (`Vibe Coding`), `10:05` (`Invariant`) | **Managed hosted:** Claude Code Review (Team/Enterprise only, `claude.com/product/code-review`) vs. **Free/OSS / DIY:** local `/code-review` or subagent Standards+Spec + verifier pass, open `PR-Agent`, plus repo `REVIEW.md` + deterministic CI/pre-commit linters. |
| **`spatial-3d-from-photos-and-plans`**<br>*Turn room photos and floor plans into walkable 3D spaces (and editable CAD/Blender models)*<br>(Place under **`#blender`** or link from `ai-3d-game-dev-hub` & `claude-blender-workflow`) | `bhfZ-GUJEI4` + `P_dkjVsUUlw` | **Body A** (decision / comparison) | Choose the right photo/plan-to-3D route for your goal (quick buyer/client web walkthrough vs. editable Blender `.glb` vs. parametric BIM/CAD `.3dm`/`.ifc`), inspect unphotographed-room estimates, and avoid waitlist dead-ends. | `bhfZ-GUJEI4`: `0:17` (room refs + plan), `0:24` (dollhouse + palettes), `0:33` (3rd-person walk + art), `1:00` (`2h 31m` prompt + caveats), `1:13` (`Sites` publish); `P_dkjVsUUlw`: `0:17` (`CUT THROUGH`), `0:23` (`ACCESS STUDY`), `0:39` (`IMAGE TO SPACE`) | **Hosted / Gated:** ChatGPT `GPT-6.3 Astra Persistent` + `Sites` (paid ChatGPT plan, `~2.5h` run, `.glb` export) & `Cartesian by FORMAS.AI` (closed preview waitlist, `.3dm`/`.skp`) vs. **Free / Local Open Source:** **Blender + Bonsai (`IfcOpenShell`)** for parametric floor-plan BIM/IFC, **Three.js / `openPlan3D`** for browser walkthroughs, and **`DUSt3R` / `VGGT`** for photo-to-3D point/mesh recovery. |

> **Alternative placement check for `ezoixH2YtUQ`:** Do **not** build a separate 3rd Chase AI guide on top of `threejs-greybox-ai-video`. The 5-step pipeline (`shot list -> grey box -> references -> prompt -> 480p + FFmpeg splice`) is ~85% identical to `a23gfI0mVqw`. Upgrading `threejs-greybox-ai-video/guide.html` into **"Direct AI video faster with lightweight code grey-box animatics (Three.js or C++ Motion Guide)"** keeps all three backends (Blender vs. Three.js vs. C++ starter) in one authoritative comparison and eliminates tutorial duplication.

---

## 5. Extrapolation, Adopt / Adapt Decisions & Research Agenda

The highest value from these five videos comes from **extrapolating the underlying mechanisms** rather than copying creator toolchains verbatim.

### A. Cross-Video Extrapolations (Beyond Literal Summaries)

1. **Why "C++ beat Three.js" is actually an API-design lesson—not a language benchmark:**
   - Chase AI's video frames `C++` as faster/cheaper for Astra than `Three.js` (`$6.07 / 10m 16s` vs. `$9.45 / 14m 27s`). Reading `cth9191/cpp-motion-guide/BENCHMARK.md` reveals the real lever: **the C++ run had a tiny pre-engineered domain library (`api.hpp`, `scene.hpp`, `film.hpp`) where each film is a small declarative "leaf" file**, whereas Three.js started from scratch without an equivalent thin starter!
   - **Extrapolation:** In Jonathan Blow's terminology (`aDiFBrINouA`), giving an agent a **stable, domain-specific leaf API** (whether in C++, Python for Blender, or TypeScript for Three.js/HyperFrames) slashes token burn and error loops far more than switching programming languages. We can adapt this insight across *all* Video Buddy 3D/video guides: **build thin, invariant-checked scene DSLs instead of letting agents write raw engine boilerplate every time.**

2. **Jonathan Blow (`aDiFBrINouA`) + Anthropic Code Review (`ghg9q7ptPtg`) = A Complete Agentic Coding Contract:**
   - Blow identifies *why* agent codebases collapse: superlinear complexity, unmaintained global invariants, and sycophantic self-rationalization.
   - Anthropic's Code Review team supplies the *operational mitigation* when agents do write code at scale:
     1. **Restrict agent autonomy to bounded scopes** (Blow's leaf functions / `tkt` single-responsibility tickets).
     2. **Separate generation from Finder + Verifier review** (never trust single-pass self-review; require a second verifier pass grounded in surrounding files to drive false positives `<1%`).
     3. **Break feedback loops before "50-round intent drift"**: scope re-reviews to *only what changed since last round*, sweep for all instances of a detected bug pattern in one shot, and keep deterministic style rules in linters/`pre-commit` rather than LLM comments.
     4. **Externalize repo invariants into `REVIEW.md` / `AGENTS.md`**: explicitly state data-sync invariants and skip rules (`Skip src/gen`) instead of relying on generic model taste.
   - **Direct extrapolation to `video-buddy` & `grey-matter`:** Our own `grey-matter:code-review` skill (Standards + Spec parallel subagents) already uses multi-lens finders; Anthropic's findings suggest adding **(a) a mandatory verifier pass / false-positive filter**, **(b) incremental diff-only scoping on re-review**, and **(c) a `REVIEW.md` / bug-pattern sweep rule** so agent-authored PRs don't drift across rounds.

3. **Spatial AI (`bhfZ-GUJEI4`, `P_dkjVsUUlw`) Needs a "Reality & Topology Audit" Pattern:**
   - Both `Redesign your home` and `Cartesian` hide a huge gap between *impressive walkthrough pixels* and *usable, accurate geometry*. `bhfZ-GUJEI4` admits unphotographed rooms and ceiling heights are **estimates**, and `P_dkjVsUUlw` is gated behind a waitlist with unverified `.3dm`/`.skp` cleanliness.
   - **Extrapolation:** Any spatial-AI guide should enforce a **3-check spatial audit** before trusting generated 3D: (1) *Dimension anchor check* (verify one known wall/doorway scale against the floor plan), (2) *Unobserved-room boundary check* (mark inferred geometry separately from photo-verified rooms), and (3) *Export topology check* (inspect `.glb` / `.3dm` / `.ifc` hierarchy in Blender/Bonsai before downstream CAD or game use).

4. **Multi-modal Self-Recorded Demos & Video-to-3D Evaluation (`bhfZ-GUJEI4` meta-note):**
   - Joe from OpenAI notes he had the model *"record itself doing the demo to match the talk-track."* Combined with `GPT-6.3 Astra`'s native video/audio understanding and `video-buddy`'s own open `tkt` tickets (`#26` ordered frames vs. video input, `#30` Gemini region grounding), automated UI/walkthrough recording + visual verification is becoming a first-class artifact check—while still requiring human/independent verification so a model doesn't grade its own homework (`SelfJudgeError`).

---

### B. Adopt / Adapt / Research / Guardrail Matrix

| Element from Sources | Decision | Concrete Rationale & Action |
| --- | --- | --- |
| **`REVIEW.md` separation (`ghg9q7ptPtg`)** | **ADOPT** | Keep generation rules (`CLAUDE.md`/`AGENTS.md`) distinct from review-only rules (`REVIEW.md`: high-signal invariants, skip generated paths, defer formatting to linters). Teach in guides *and* evaluate adopting a `REVIEW.md` in `video-buddy`. |
| **Finder + Verifier consensus & diff-scoped re-review (`ghg9q7ptPtg`)** | **ADOPT** | Directly prevents `50`-round intent drift and alert fatigue. Teach as the reference architecture for any multi-agent review setup (Team/Enterprise OR DIY local). |
| **Incident-bug eval + action-rate tracking (`ghg9q7ptPtg`)** | **ADOPT** | Teach learners how to measure their own review prompts/hooks (stop measuring "bugs found in isolation" without tracking false-positive/action rate). |
| **Leaf-vs-invariant task boundary (`aDiFBrINouA`)** | **ADOPT** | Adopt as a primary decision rule across coding-agent and game-dev guides: delegate bounded leaf code (shaders, scripts, isolated scene files); keep core gameplay/state invariants human-owned or formally test-locked. |
| **Domain DSL / thin prebuilt starter pattern (`ezoixH2YtUQ` + `BENCHMARK.md`)** | **ADOPT & GENERALIZE** | Adopt the *thin prebuilt scene API* principle—but generalize beyond C++: test/compare a thin Three.js grey-box starter against `cth9191/cpp-motion-guide` so learners aren't forced into MSVC/Xcode just to get fast iteration. |
| **480p triage + single-shot FFmpeg splice + cut early reveals (`ezoixH2YtUQ`)** | **ADOPT** | Already partly in `threejs-greybox-ai-video`; add the specific Shot 11–12 reveal-timing edit pattern. |
| **GPT-6.3 Astra C++ Motion Guide (`cth9191/cpp-motion-guide`)** | **ADAPT** | MIT-licensed, real, cross-platform (Windows DX/HLSL + Mac Metal + CPU), zero API cost to render MP4s locally. Adapt into `threejs-greybox-ai-video` alongside HyperFrames—with explicit compiler prerequisites (`MSVC`/`Xcode` + `FFmpeg`) and the `BENCHMARK.md` caveat. |
| **GPT-6.3 Astra Persistent + ChatGPT Sites (`bhfZ-GUJEI4`)** | **ADAPT** | Present as an accessible hosted route for non-programmers/realtors (noting `2.5h` wait, paid ChatGPT tier, estimated unphotographed geometry), paired with **local/open alternatives** (`Blender + Bonsai/IfcOpenShell`, `openPlan3D`, `DUSt3R`/`VGGT`) and `.glb` inspection steps. |
| **Cartesian by FORMAS.AI (`P_dkjVsUUlw`)** | **ADAPT / CAUTION** | Do **not** recommend as a primary route today because it is waitlist-gated (`formas.ai/cartesian`) with no public pricing or verifiable `.3dm`/`.skp` topology audit. Include as a "Waitlist / AEC spatial-CAD direction to watch" contrasted against immediate open BIM (`Bonsai` + `Blender`). |
| **Sycophantic "Thinking Mode" forecasts & raw `n=1` benchmarks (`aDiFBrINouA`, `ezoixH2YtUQ`)** | **GUARDRAIL / SKIP** | Explicitly warn learners against trusting uncalibrated LLM reasoning traces for numeric projections (`aDiFBrINouA` `13:21`) or single-run sponsored speed headlines (`ezoixH2YtUQ`) without reading methodology disclosures. |

---

### C. Concrete Research & Spike Agenda (Before Authoring Guides)

To extrapolate rigorously rather than repeating marketing demos, execute these bounded checks before building the new/updated guides:

1. **Clone & spike `cth9191/cpp-motion-guide` (into `.references/`, Git-ignored):**
   - Run `python doctor.py` and `python guide.py alpine` on this Windows 11 machine to verify exact compiler/GPU prerequisites (`cl.exe`/MSVC/Clang, `ffmpeg`), compile time, and render time.
   - Measure **apples-to-apples Three.js parity**: build a 20-line equivalent thin Three.js wrapper for `alpine` or a 4-shot scene to verify whether a thin Three.js starter closes the `4-minute / $3.38` gap disclosed in `BENCHMARK.md`.
2. **Audit `REVIEW.md` & local Finder+Verifier patterns against primary docs:**
   - Check Anthropic's official Claude Code `/code-review` / `REVIEW.md` documentation (`code.claude.com/docs`) for exact file discovery rules, supported paths (root vs. subdirectory), and whether local `/code-review` or open-source `PR-Agent` mirrors the managed Team/Enterprise two-stage pipeline.
   - Evaluate whether adding a small `REVIEW.md` + verifier-gate check improves `grey-matter:code-review` / `video-buddy` PRs (aligns cleanly with existing repo `tkt` governance).
3. **Evaluate open-source spatial-3D alternatives (`bhfZ-GUJEI4` & `P_dkjVsUUlw`):**
   - Check current release/install status, Blender 5.2 compatibility, and `.glb`/`.ifc` export workflows for **Bonsai (`IfcOpenShell`)**, **`FloorplanToBlender3d`** / **`openPlan3D`**, and **`DUSt3R` / `VGGT`** (including license terms and GPU VRAM requirements) so the `spatial-3d-from-photos-and-plans` guide gives learners an immediately runnable free local route instead of only waitlist/closed hosted tools.
4. **Adjacent videos worth intaking to deepen the two new guides (optional follow-up):**
   - A hands-on walkthrough of **Bonsai / BlenderBIM** floor-plan-to-3D modeling (to ground the open local CAD/BIM route in `spatial-3d-from-photos-and-plans` with real screenshots).
   - A practitioner walkthrough or primary blog breakdown of **Anthropic's "Bringing Code Review to Claude Code" (Mar 9, 2026)** or **local `REVIEW.md` setups** if available, to cross-check managed vs. local CLI parity.

---

## 6. Could Not Verify & Authoring Risks

- **`cth9191/cpp-motion-guide` local execution:** GitHub metadata (`MIT`, `main`, created `2026-12-13`), `BENCHMARK.md`, and `docs/SETUP.md` were inspected directly, but `doctor.py` and `guide.py alpine` were not executed locally yet.
- **FORMAS.AI Cartesian (`P_dkjVsUUlw`):** Waitlist-only preview (`formas.ai/cartesian`); pricing, `.3dm`/`.skp` export mesh cleanliness, and real architectural code-compliance behavior could not be tested.
- **GPT-6.3 Astra Persistent & ChatGPT Sites (`bhfZ-GUJEI4`):** Exact token/subscription tier cost, whether `Export -> Buyer tour` and `.glb` export work reliably on arbitrary user floor plans without manual cleanup, and ChatGPT Sites' hosting/privacy controls were not tested live.
- **Claude Code Review (`ghg9q7ptPtg`):** Internal Anthropic metrics (`<1%` marked incorrect, `65% -> 78%` 1-round pass, `>40%` fewer reverts) are self-reported first-party figures; Team/Enterprise pricing and live PR behavior on non-Anthropic repos were not run here.
- **Jonathan Blow (`aDiFBrINouA`):** Podcast excerpt (`18:16` from `I5XJovDoX9M&t=2373s`); his ChatGPT `5.6` High sales-projection anecdote reflects an earlier model generation and was not re-tested against newer grounded tool-using agents.

---

## 7. Recommended Next Actions

1. **Priority 1 — Update `threejs-greybox-ai-video` & `claude-blender-workflow` (after a 10-minute `cpp-motion-guide` local smoke check):** Run `doctor.py` + `guide.py alpine` locally, then update `threejs-greybox-ai-video/guide.html` (and Route E in `claude-blender-workflow/guide.html`) to cover **C++ Motion Guide vs. Three.js + HyperFrames vs. Blender** with the `BENCHMARK.md` domain-API insight.
2. **Priority 2 — Author `agent-code-review-and-invariants` (`ghg9q7ptPtg` + `aDiFBrINouA`) + light updates to `claude-code-hidden-features` & `deepseek-superagent`:** High immediate utility for every coding-agent reader—pairs Blow's leaf-vs-invariant boundary with Anthropic's Finder+Verifier, diff-scoped re-review, and `REVIEW.md` rules, with zero hardware/waitlist blockers.
3. **Priority 3 — Research open local BIM/spatial-3D routes (`Bonsai/IfcOpenShell`, `openPlan3D`, `DUSt3R`/`VGGT`), then author `spatial-3d-from-photos-and-plans` (`bhfZ-GUJEI4` + `P_dkjVsUUlw`):** Ensures the spatial-3D guide teaches a runnable open workflow alongside the gated `Cartesian` waitlist and `GPT-6.3 Astra + ChatGPT Sites` showcase, plus light cross-links in `ai-3d-game-dev-hub` and `gpt-astra-fal-3d-prototype`.
