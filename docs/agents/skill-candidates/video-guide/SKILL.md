---
name: video-guide
description: Create or revise a Depot-aligned, strict-CSP HTML learning guide from a video, including description-link/prior-art research, challenged claims, generalized takeaways, and falsifiable spike proposals.
---

# Video guide

Produce a reusable, responsive, offline-readable HTML learning guide aligned with GrungeBytes Depot's visual, voice, CSP, and evidence standards.

## Project entry

In Video Buddy, read `AGENTS.md`, `docs/agents/video-guide-authoring.md`, `docs/agents/video-guide-user-pathways.md`, `docs/templates/video-guide.md`, and `docs/templates/video-guide-depot.html`. Project guidance takes precedence over the bundled references under `references/`.

Use the CLI for all mechanical extraction (`uv run video-buddy --json ingest <url>` and `uv run video-buddy --json finalize <id>`). Reuse existing workspace artifacts before re-fetching.

## HTML deliverable & Depot bar

Start from `docs/templates/video-guide-depot.html` wired to shared assets under `docs/guides/assets/` (`theme.css`, `vb-bar.css`, `guide-visual.css`, `guide-visual.js`, `prompts.css`, `prompts.js`).

- Strict static CSP: zero `<style>`, inline `<script>`, `style=""`, `on*=`, `type="module"`, `localStorage`, or `fetch()`. Classic `<script defer src="...">` only.
- Plain sentence-case noun headings (`<title>`, `<h1>`–`<h4>`). No slogans, timing gimmicks, clickbait qualifiers, rhetorical questions in `<h1>`–`<h2>`, or ordinary words wrapped in boxed `<code>` chips inside headings.
- Visual-first flow: `.vb-bar`, sticky `.gd-subbar`, upfront interactive stage (`#sim-stage`), `.trace` claim/evidence cards, symptom → single fix `.fix-grid`, Adopt/Adapt/Spike/Skip `.decision-grid`, flat `.checklist`, sandbox-safe `.prompt-box`, and collapsed `<details>` for raw receipts/provenance.
- Self-a11y: `alt` on every `<img>`, `aria-label` on every `<nav>`, `type="button"` + `aria-pressed` on interactive buttons, `role="status"` live updates, readable at `375 px` and `200%` zoom.

## Critical challenge, prior-art research, and spike lens

1. Inspect keyframe pixels (`read_file`), not OCR or transcripts alone, before citing UI text, settings, metrics, or code.
2. Follow every non-sponsor link from `## Referenced Links` (`description_links`) and search for mentioned projects, repos, papers, and open/local prior art. Inspect public READMEs/licenses/benchmarks.
3. Never treat creator statements as fact. Label every load-bearing claim: **Demonstrated on screen**, **Creator claim (unverified)**, **Verified via primary source**, or **Tested via local spike**. Expose sponsors, hidden costs, and missing baselines.
4. State where each recommendation works, one changed condition where it breaks, and the alternative there.
5. Extract generalized/transferable ideas (`Adopt`, `Adapt`, `Generalize`, `Skip`), falsifiable **spikes** (hypothesis, smallest test, pass/fail criterion, timebox), and **research topics**.

## Verify before publishing

1. Run static validation: `uv run python tools/validate_guides.py --strict-depot --pages <guide.html> [--provenance <provenance.json>]`.
2. Run the Playwright CLI browser review and iterate loop: `node tools/review_guides_pw.mjs --round 1 --only <slug>__guide` (omit `--only` for a full sweep when shared `docs/guides/assets/` change; outside Video Buddy, use the workspace's Playwright or browser tool). Inspect rendered `1440×900` and `375×812` screenshots via `read_file`, fix visual/layout/interactive defects, re-run with bumped `--round <N+1>` until clean, and refresh `provenance.json` hashes + re-run step 1 after the final HTML edit.
3. Run `uv run pre-commit run --files <changed-files>`.
4. Record artifact checks, UI/browser observations (naming browser, viewports, and date — or marking uninspected), human reports, and spike/execution results separately.
