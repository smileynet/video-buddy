# Spike S3: Opinionated Depot HTML template vs. docs-only first-pass adherence

Date: 2026-12-23 · Ties to 2026-12-23 proposal Spike `S3` (motivated by Katie Dill's Stripe Design System CLI talk, `GLvFTMtw4Jk`).

## Verdict

- **Adopt** template-first authoring (`docs/templates/video-guide-depot.html`) as the mandatory starting point for every new guide, **and** add structural Depot landmark checks to `tools/validate_guides.py --strict-depot` in a follow-up ticket.
- Static CSP/voice/a11y linting alone passed **100% of both arms (`6 / 6`)**, hiding real UX drift — whereas a **13-component structural audit** showed **100% adherence (`39 / 39` across 3 runs)** with the template versus **71.8% (`28 / 39`)** with docs only.

## Experiment Setup

- **Hypothesis:** Giving fresh agents the opinionated HTML starter (`docs/templates/video-guide-depot.html`) produces measurably higher first-pass Depot conformance than giving them the written authoring rules alone (`docs/agents/video-guide-authoring.md`).
- **Model & isolation:** Six fresh independent `flash` subagents (3 per arm). Every agent received the exact same source brief (`.scratch/s3-spike/brief.md`, derived from `BDE_vHWeMAI`) and identical output asset layout (`.scratch/s3-spike/assets/`). Subagents were **strictly forbidden** from running `validate_guides.py` to measure true first-pass output.
  - **Arm A (`docs-only-1..3`):** Read `brief.md` + `docs/agents/video-guide-authoring.md` only.
  - **Arm B (`template-1..3`):** Read `brief.md` + `docs/agents/video-guide-authoring.md` + `docs/templates/video-guide-depot.html`.

## First-Pass Results

| Run | Arm | Size | `--strict-depot` lint | Depot component fidelity (`13` landmarks) | Missing landmarks |
| --- | --- | --- | --- | --- | --- |
| `docs-only-1` | Docs only | `16,780 B` | Pass (`exit 0`) | `10 / 13` (77%) | `gd-subbar`, `gd-hero`, `checklist` |
| `docs-only-2` | Docs only | `18,947 B` | Pass (`exit 0`) | `10 / 13` (77%) | `gd-subbar`, `gd-hero`, `checklist` |
| `docs-only-3` | Docs only | `14,747 B` | Pass (`exit 0`) | `8 / 13` (62%) | `gd-subbar`, `gd-hero`, `checklist`, `role="status"`, `aria-pressed` |
| `template-1` | Template | `14,512 B` | Pass (`exit 0`) | **`13 / 13` (100%)** | *(none)* |
| `template-2` | Template | `14,550 B` | Pass (`exit 0`) | **`13 / 13` (100%)** | *(none)* |
| `template-3` | Template | `14,928 B` | Pass (`exit 0`) | **`13 / 13` (100%)** | *(none)* |

*13 landmarks audited:* `.vb-bar`, `.gd-subbar`, `.gd-hero`, `#sim-stage`, `.trace`, `.fix-grid`, `.decision-grid`, `.checklist`, `.prompt-box`, `data-copy=`, `role="status"`, `aria-pressed=`, `<details>`.

## What This Proves (and What It Doesn't)

1. **Templates eliminate layout drift without bloating output:** Template runs were actually **~12% smaller** on average (`14.7 KB` vs. `16.8 KB`) while hitting **every** shared Depot component (`100%` vs. `71.8%`). Docs-only runs consistently omitted `.gd-subbar`, `.gd-hero`, and `.checklist`, and `docs-only-3` also dropped interactive live-region/ARIA state (`role="status"`, `aria-pressed`).
2. **Written rules ARE enough for mechanical bans:** Because `video-guide-authoring.md` listed explicit CSP bans clearly, even docs-only runs hit `3/3` on `--strict-depot`. Where prose fails is **structural consistency** (knowing exact class names, sticky sub-bar layout, hero shell, and checklist markup).
3. **Validator blind spot surfaced:** `tools/validate_guides.py --strict-depot` does not yet assert core layout landmarks (`.vb-bar`, `.gd-subbar`, `.gd-hero`, `role="status"`). Adding a structural check would catch docs-only omissions mechanically.
4. **Limitation:** Visual rendering in a real browser (`375 px` and `1440 px`) was not inspected for these 6 scratch pages; scoring reflects static HTML validation and DOM landmark presence.
