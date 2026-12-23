# Reader experience contract

Agent operations, CLI steps, and evidence bookkeeping live in [authoring guidance](video-guide-authoring.md). This document governs what readers see and do in a Video Buddy guide.

## Opening and navigation

- Open with the shared `.vb-bar` return link (`← All guides`), a plain sentence-case noun title, and a short resource-first lede stating the decision or concept the page helps with and its scope.
- Keep the top sticky sub-bar (`.gd-subbar`) compact with clear section links and optional interactive mode pills. Let it unstick below `1120 px` so wrapped navigation never obscures anchored headings.
- Lead with an interactive visual stage (`#sim-stage`), comparison, or overview diagram before diving into sections. Give readers the conclusion and key exceptions up front rather than copying a video's delayed reveal.

## Read at two depths

- **Skim path (visible without expanding drawers):** the headline decision, outcome pills, interactive stage/diagram, `.trace` claim-vs-evidence verdicts, visual symptom → single fix cards (`.fix-grid`), upfront **Adopt / Adapt / Spike / Skip** decisions (`.decision-grid`), scope limits ("where this breaks"), and a flat actionable checklist (`.checklist`).
- **Details path (collapsed `<details>`):** raw timestamps, full link tables, repo/license receipts, deeper rationale, extended troubleshooting, and provenance/execution status. Never hide a required paid plan, license restriction, hard hardware limit, or primary blocker inside a collapsed drawer.

## Visual-first clarity & accessibility

- Pair every status or tone color with a text badge, border, or heading (`Verified`, `Claim`, `Adapt`, `Spike`, `Skip`, `Check`). Color alone must never carry meaning.
- Expose `role="status"` live updates beside interactive stages, filter bars, and copy buttons. Give every toggle `type="button"` and `aria-pressed`, every `<img>` meaningful `alt` text (or `alt=""` if decorative), and every `<nav>` an `aria-label`.
- Keep all core reading content and disclosures usable without network access, downloads, or starter repo installs.

## Detours, shared answers, and exact returns

- Give shared answers (commands, definitions, recovery rules) one stable anchor and link to it instead of duplicating prose.
- Label links to external source moments, repos, or optional spike companions clearly with where they go and why. End internal detours with a named return to the exact originating section (e.g., `"Back to Claims ledger"` rather than `"Back"`).
- State plainly whether filters, open disclosures, or interactive state persist across reload or closing (standard static Depot guides keep state only inside the current open page).

## Honest claims & scope limits

- Distinguish **In the video** (demonstrated vs. claimed), **Primary source / repo**, **Adaptation / generalization**, and **Tested spike** using plain labels.
- For each recommendation, state where it works, one condition where it fails, and the alternative to use there.
- Keep copyable prompts inside `.prompt-box` with `<pre data-copy="...">` so readers can copy safely even in sandboxed or offline viewers.
