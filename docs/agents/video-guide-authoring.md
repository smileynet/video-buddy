# Author a practical video guide

Use this workflow when turning a video (or small source set) into a reusable learning guide aligned with GrungeBytes Depot's visual, voice, CSP, and evidence standards. Use [the Markdown content outline](../templates/video-guide.md) and [the Depot HTML starter](../templates/video-guide-depot.html). Learning from a guide and running a spike or implementation remain distinct activities.

## Required learning-guide output

Deliver teaching and application guides as responsive, offline-readable HTML by default, sharing the external stylesheet and script kit in `docs/guides/assets/`:

- `theme.css` (dark reading surface, typography, semantic color tokens, `prefers-reduced-motion`)
- `vb-bar.css` (top return bar `.vb-bar` linking back to `../index.html` with `vb-mark.svg`)
- `guide-visual.css` (sticky sub-bar, interactive stage, `.trace` claim/verdict cards, `.fix-grid`, `.decision-grid`, responsive `375 px` stacking)
- `guide-visual.js` (classic deferred script powering `[data-set-scene]`, `[data-hub-filter]`, `[data-ba-view]`, and native `<dialog>`)
- `prompts.css` and `prompts.js` (sandbox-safe copyable `.prompt-box` / `<pre data-copy="...">` blocks)

Complete the CLI's source-note contract (`ingest` → agent prose + `Claims, Challenge & Spikes` → `finalize`), then author the HTML guide and return its path as the primary deliverable.

## Strict static CSP & self-accessibility bar

Every new Depot-aligned guide must pass `uv run python tools/validate_guides.py --strict-depot --pages <guide.html>`:

- Zero `<style>` tags, zero inline `<script>` blocks, zero `style="..."` attributes, zero `on*=` event handlers, and zero `type="module"` scripts. Load only classic `<script defer src="...">` files.
- Zero `localStorage` or `fetch()` calls required to read core content. Copy buttons use the off-screen `textarea` + `execCommand('copy')` + selection fallback in `prompts.js`.
- Readable at `375 px` mobile width and `200%` zoom with zero horizontal overflow, visible focus outlines, `alt` text on every `<img>`, `aria-label` on every `<nav>`, and `type="button"` + `aria-pressed` on every interactive toggle (`role="status"` live updates).

## Neutral voice & heading hygiene

Mirror GrungeBytes Depot's interface guide (`brand.html#type`, `#words`, `#checks`):

- Use plain, descriptive **sentence-case noun headings** in `<title>` and `<h1>`–`<h4>`. Name the resource, topic, or decision directly.
- Omit slogans (`"Pick X. See Y."`), timing gimmicks (`"10-Second ..."`), clickbait qualifiers (`"Without Burning ..."`, `"Actually Ship"`, `"Secret Workflow"`, `"Disgustingly Good"`, `"New AI Video Meta"`), Title-Case display lines, and rhetorical questions in `<h1>`–`<h2>`.
- Never wrap ordinary English words in boxed `<code>` chips inside headings. Reserve `<code>` for literal paths, commands, extensions, flags, and syntax tokens in body copy; literal filenames in headings stay borderless via `guide-visual.css`.
- Pair troubleshooting directly with visuals or compact code diffs (**shown symptom → single plain fix**) instead of repetitive walls of bad/good prose pills.

## Critical challenge, prior-art research, and spike lens

Never treat a video creator's statement as verified fact. Every intake and guide pass must apply this critical lens:

1. **Follow description links & locate prior art:** Inspect every non-sponsor link in the note's `## Referenced Links` section (`description_links` from the CLI). Search the web for mentioned projects, GitHub/GitLab/Hugging Face repositories, papers, benchmarks, release notes, and open/local alternatives. When a repo is public, inspect its README, architecture, license, and open limitations before summarizing it.
2. **Challenge every load-bearing claim:** Label evidence status explicitly (for example on `.trace` cards):
   - **Demonstrated on screen** — verified directly in inspected frame pixels with timestamp.
   - **Creator claim (unverified)** — asserted by the speaker without inspectable proof.
   - **Verified via primary source** — confirmed against official docs, repo code, benchmark files, or paper (include check date/version).
   - **Tested via local spike** — reproduced locally with exact inputs, environment, and measured result.
   Surface sponsorships, affiliate links, hidden hardware/API costs, cherry-picked benchmarks, and missing baselines.
3. **Stress-test scope & failure modes:** For each recommendation, state where it works, change one assumption until it breaks, and name the alternative there.
4. **Generalize ideas (`Adopt` / `Adapt` / `Generalize` / `Skip`):** Look past the creator's specific tool stack to extract transferable principles or architecture patterns that can be reused across our own projects.
5. **Propose falsifiable spikes & research topics:**
   - A **spike** needs a clear hypothesis, the transferable idea being tested, the smallest reproducible experiment, target fixture/environment, timebox, and explicit adopt/reject pass/fail criterion.
   - A **research topic** names a deeper conceptual unknown, competing prior art, or missing primary source worth a dedicated follow-up investigation.

## Workflow

1. **Recover the source via the CLI.** Run `uv run video-buddy --json ingest <url>` (which extracts metadata, captions/Whisper transcript, frames, OCR, repo references, and classified `description_links`). Inspect extracted keyframe pixels (`read_file`), not OCR or transcript alone, before citing UI labels, numbers, settings, or code.
2. **Research referenced projects and prior art.** Follow `description_links`, locate repos/papers/docs, inspect licenses and constraints, and compare meaningful local/open alternatives against hosted routes.
3. **Challenge claims & fill the note.** Fill `Quick Summary`, `Key Concepts`, `Detailed Notes`, `Claims, Challenge & Spikes`, and refined `Timestamps` in `vb-workspace/intermediates/note_<id>.md`, then run `uv run video-buddy --json finalize <id>`.
4. **Synthesize the whole guide first.** Open on the learner's decision/task, a brief resource-first lede, and an upfront interactive stage (`#sim-stage`), inline SVG diagram, or crisp overview map before section details. Do not imitate a video's delayed reveal.
5. **Structure the body for two depths.** Put the main claim verdicts, visual symptom→fix cards, Adopt/Adapt/Spike/Skip decisions, scope limits, and flat checklist in the skim path. Put raw technical receipts, timestamps, license details, link tables, and provenance notes inside collapsed `<details>` drawers.
6. **Weigh route choices honestly.** Apply hard fit constraints first (task, privacy/local handling, platform, license), then compare setup/upkeep and total cost (subscriptions, retakes, GPU/VRAM, storage). Distinguish code licenses from model-weight terms.
7. **Validate & publish.** Run the three verification gates in order:
   1. Static validation: `uv run python tools/validate_guides.py --strict-depot --pages <guide.html> [--provenance <provenance.json>]`
   2. Playwright CLI browser review + PNG inspection loop (below): `node tools/review_guides_pw.mjs --round 1 --only <slug>__guide` (or full sweep when shared `docs/guides/assets/` change). After any final HTML edit, recompute `provenance.json` hashes and re-run step 1.
   3. `uv run pre-commit run --files <changed-files>`
   If browser inspection is unavailable, record that explicitly in the guide's `<details>` execution-boundary note rather than claiming UI verification.

## Browser review loop (Playwright CLI)

Run `tools/review_guides_pw.mjs` before publishing any new or revised HTML guide:

- **Targeted check (single/batch guide edits):** `node tools/review_guides_pw.mjs --round 1 --only <slug>__guide`
- **Full sweep (shared `docs/guides/assets/` changes):** `node tools/review_guides_pw.mjs --round 1` (covers all HTML pages under `docs/guides/` plus `docs/status.html`).
- **Zero-dependency runtime:** resolves `playwright` / `playwright-core` from `PLAYWRIGHT_MODULE`, `NODE_PATH`, or the existing local npm cache without adding `node_modules` to the repo, and launches `CHROME_BIN`, system Chrome (`channel: "chrome"`), or cached Playwright Chromium headless.

Automated checks run over loopback HTTP with strict Monolith CSP (`sandbox allow-scripts; default-src 'self'; frame-ancestors 'none'`) injected on Depot pages:

- Desktop (`1440×900`) and mobile (`375×812`) viewports.
- Console, page, HTTP (`>= 400`), and CSP errors.
- Broken images and aspect-ratio distortion (exempting intentional `object-fit: cover` and `object-fit: contain`).
- Horizontal overflow (`scrollWidth > innerWidth`) with offending element diagnostics.
- `.prompt-box` copy button vs. `<summary>` overlaps.
- Interactive controls: `[data-set-scene]` stage toggles, `[data-hub-filter]` filters, `.prompt-box button` copy confirmation under strict sandbox CSP, and `status.html` tabs.
- Presentation hygiene: raw Markdown/template tokens outside `<code>`/`<pre>`, empty headings, body font size `< 14 px`, duplicate DOM IDs, and sticky `.gd-subbar` height.

**Mandatory visual inspection and iterate loop:**

1. Open the captured PNGs in gitignored `.scratch/pw-review/round-<N>/shots/` (`_fold`, `_full`, `_stage2`) with an image-capable reader (`read_file`). Clean JSON counts alone do **not** constitute visual acceptance — pixel inspection catches odd-card orphan grids, badge wrapping, inline hyphenated-ID splits, and fold density.
2. Fix systemic CSS defects in `docs/guides/assets/guide-visual.css` and page-level defects in the guide HTML.
3. Bump `--round <N+1>` and re-run until clean. If two consecutive rounds fail to clear a defect, stop and reassess the root cause rather than tweaking blindly.
4. After the final visual HTML edit, recompute `provenance.json` (`bytes`, `sha256`), re-run `uv run python tools/validate_guides.py --strict-depot --pages <guide.html> --provenance <provenance.json>`, and record the exact browser, viewports, and check date inside the guide's `<details>` execution-boundary note.

## Evidence & readiness reporting

Record four evidence types separately and never let one stand in for another:

- **Artifact checks:** HTML parse, links/anchors/assets, `--strict-depot` CSP/voice/a11y checks, pre-commit, provenance hashes.
- **UI observations:** actual browser inspection with viewport and browser named.
- **Human functionality reports:** a person confirming disclosures, toggles, or links worked.
- **Learner outcomes / spike results:** measured task success or executed spike results under named inputs and hardware.

State partial readiness plainly (e.g., `"Repo README checked; local spike not yet executed"`). Do not claim `"verified"` without stating what was verified.
