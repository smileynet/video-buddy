# Spike S2: Hybrid planner/worker vs. solo model cost on a procedural Three.js diorama

Date: 2026-12-23 · Ties to 2026-12-23 proposal Spike `S2` (motivated by `BayOupeBCAU` and Meng To's Fable-planner / Opus-worker Souls-like workflow).

## Verdict

- **Adapt** (do **not** blindly adopt planner+worker for small 2-file tasks).
- On this compact 2-file procedural diorama (`index.html` + `scene.js`), **Sonnet 5.5 solo (`$0.5601`, `188 s`)** passed **100% of syntax and structural checks (`12/12`)** at **36% of Opus 5.5 solo's cost (`$1.5408`, `338 s`)**.
- **Opus planner → Sonnet worker** cut worker implementation time/cost modestly (`$0.5106`, `155 s` vs. `$0.5601`, `188 s` — only **`$0.05` / `17%`** saved on the worker), while the Opus planning call itself cost **`>$1.00` and `≤$1.50`** (v1 hit the `$1.00` cap; v2 succeeded under `$1.50`!).
- **Generalizable rule:** Splitting planning onto a flagship model only pays back when the plan is **amortized across many files or parallel workers** (e.g., 4–6 modules or 20+ shots), not for single self-contained scenes.

## Environment & Frozen Prompt

- **Host:** Windows 11, Claude Code CLI `2.1.347`, Node.js (`node --check`), `.scratch/s2-threejs-spike/`.
- **Task:** Zero-asset procedural Three.js r170 diorama *"Lighthouse in a Storm"* (`index.html` + `scene.js`): GLSL ocean (`ShaderMaterial`, multi-wave displacement, foam, Fresnel), rocky island, tapered lighthouse + lantern + cottage annex, rotating additive volumetric beam + synced light, `FogExp2`, lightning flashes, `1500+` slanted rain particles, `OrbitControls`, FPS overlay, camera presets, resize, WebGL context-loss fallback, and delta clamping.
- **Note on CLI base overhead:** Even a `"Reply with OK only"` Opus probe spent `$0.3264` in 1-hour prompt cache creation (`40,351` cache-write tokens), so per-arm caps were set to `$1.50–$2.50`.

## Raw Measured Results

| Metric | Arm A: Sonnet 5.5 solo | Arm B: Opus 5.5 solo | Arm C: Opus plan → Sonnet build |
| --- | --- | --- | --- |
| **Wall clock** | `188.3 s` (3 turns) | `337.7 s` (5 turns) | `25.1 s` plan + `155.5 s` build (`180.6 s` total) |
| **Metered USD cost (list basis)** | **`$0.5601`** | `$1.5408` | **Plan:** `($1.00, $1.50]` *(raw JSON)* + **Build:** `$0.5106` (**~$1.51–$2.01** total) |
| **Output / thinking tokens** | `27,632` / `11,672` | `41,131` / `23,468` | Build: `23,995` / `10,500` *(plan tokens unprinted)* |
| **Cache read / write tokens** | `145,182` / `67,315` | `353,230` / `80,934` | Build: `150,167` / `63,912` |
| **Output size (`index.html` / `scene.js`)** | `3,883 B` / `25,801 B` (`628 L`) | `3,585 B` / `29,688 B` (`727 L`) | `2,196 B` / `22,813 B` (`596 L`) |
| **`node --check` ES module syntax** | Pass | Pass | Pass |
| **Structural rubric (`12` checks)** | **`12 / 12`** | **`12 / 12`** | **`12 / 12`** |
| **`ShaderMaterial` / GLSL lines** | `4` / `110 L` | `4` / **`157 L`** | `3` / `127 L` |
| **Geometry instances / unique types** | `25` (`8` types) | **`31` (`9` types, incl. `ExtrudeGeometry`)** | `21` (`9` types) |
| **Lights** | `5` | `6` | `6` |
| **Explicit delta clamp (`Math.min(dt, ...)`)** | Yes | **No** (missed numeric clamp pattern) | Yes |
| **Error / WebGL context-loss UI** | Yes | Yes | Yes |

*Receipt note on Arm C planner:* Attempt 1 (`--max-budget-usd 1.00`) exited `1` with `Error: Exceeded USD budget (1)`. Attempt 2 (`--max-budget-usd 1.50`) exited `0` in `25.1 s` and emitted the raw `23,948`-character JSON spec directly to stdout without a CLI cost envelope, so exact planner spend lies in `($1.00, $1.50]` rather than a single penny figure.

## Key Takeaways & Limitations

1. **System-prompt cache overhead dominates tiny tasks:** On a 1-turn Opus planning call, base prompt caching alone (`~40K` tokens) eats most of the `$1.00` budget before planning even begins.
2. **Opus produced richer geometry/shaders (+31 vs 25 geometries, +43% more GLSL lines)**, yet cost `2.75×` Sonnet solo and missed an explicit numeric delta-clamp regex check.
3. **Limitation — no live WebGL screenshot grading:** Playwright/Chromium was not installed in this environment (`pw-missing`), so visual beauty, FPS, and shader compilation errors in a real GPU driver were **not** tested. Code was verified structurally and via `node --check` only.
4. **Single run per arm (`n=1`):** Sufficient to prove the cost floor / amortization math; not a multi-seed visual quality ranking.
