---
id: "51"
title: "Compare three ways to build a character turnaround"
status: cancelled
blocked_by: []
spec: "apply-build"
priority: medium
validation_criteria:
  - "docs/architecture/spikes/animation-turnaround-results.md exists with a disposition"
  - "tkt validate exits 0"
tags: ["animation-guides"]
---
# Compare three ways to build a character turnaround

## What to build

A bounded verdict on this guide claim: One-shot front/side/back sheets drift; per-angle generation (Albert, dRDU8HXVzi8 @ 09:05) or Seedance quarter-turns from the front view (Simay, JOYoetswdQY @ 04:42) give consistent sheets. Used in G1 step 3 and G2 step 4.

**Cost class:** Paid-small (~$5–15).

## Method

From one front view, build a turnaround three ways: one-shot sheet, per-angle image generation, Seedance quarter-turn frame grabs. Score identity/detail consistency (feature-embedding similarity, palette histogram distance) and blind human ranking; record cost and time per method.

## Decision this unblocks

Which method G1/G2 recommend first, with cost per sheet.

## Context

Intent source: user request on 2026-12-02 ("File all as tickets") after the four animation guides were built from the 2026-12-02 animation digest. Guides: `docs/guides/ai-2d-dialogue-scenes/` (G1), `docs/guides/ai-animation-ready-stills/` (G2), `docs/guides/animation-principles-for-ai/` (G3), `docs/guides/blender-2-5d-projection/` (G4); each has `README.md` and `provenance.json` with sources, researched prices (dated 2026-12-02) and what was executed. Every generation-quality claim in G1–G3 is currently the creator's, not ours.

Spike rules: prototype code and raw outputs stay out of production code; record exact model/host/version, prompts, seeds, settings, cost and failures; use the guide's evidence labels (Source / Docs / Adaptation / Tested). Paid generation needs the user's explicit OK and account before spending; re-check prices first. Credentials follow AGENTS.md (`.env.local`, report presence only). Do not use the flamingdragon GPU without a benchctl lock check and user OK.

## Acceptance criteria

- [ ] `docs/architecture/spikes/animation-turnaround-results.md` records setup, raw-output locations, measurements, limitations and a keep / revise / unresolved disposition.
- [ ] Each affected guide claim is relabelled (Tested under stated conditions, revised, or left as Source with the gap stated) and its `provenance.json` lists the run.

## Out of scope

Production pipeline integration; unmeasured "winner" claims; spending beyond the stated cost class without asking.

## Cancellation

- Reason: superseded
- By: 61
- Note: Moved to media-helper ticket 70 (smileynet/media-helper): the user asked on 2026-12-02 to adapt the Seedance advice to ~/code/media-helper. Guide relabelling from its result is tracked in ticket 61.
- Date: 2026-12-02
