---
id: "50"
title: "Measure temporal flicker from textured versus simplified references"
status: cancelled
blocked_by: []
spec: "apply-build"
priority: medium
validation_criteria:
  - "docs/architecture/spikes/animation-texture-readiness-results.md exists with a disposition"
  - "tkt validate exits 0"
tags: ["animation-guides"]
---
# Measure temporal flicker from textured versus simplified references

## What to build

A bounded verdict on this guide claim: "A high-res image isn't a ready one": heavy texture boils/drifts in motion, simplified references animate cleaner (JOYoetswdQY @ 04:10; Bf_ZGWc5l1o @ 01:40 on-screen note). Used in G2 step 4 readiness test.

**Cost class:** Paid-small (~$5–15) plus local metric.

## Method

Same character and motion prompt from a heavily textured and a simplified reference, ≥3 takes each. Measure frame-to-frame high-frequency energy change inside the character; blind-rate texture boil.

## Decision this unblocks

Keep, quantify or revise G2's readiness test (and the related appeal/simplicity lever in G3).

## Context

Intent source: user request on 2026-12-02 ("File all as tickets") after the four animation guides were built from the 2026-12-02 animation digest. Guides: `docs/guides/ai-2d-dialogue-scenes/` (G1), `docs/guides/ai-animation-ready-stills/` (G2), `docs/guides/animation-principles-for-ai/` (G3), `docs/guides/blender-2-5d-projection/` (G4); each has `README.md` and `provenance.json` with sources, researched prices (dated 2026-12-02) and what was executed. Every generation-quality claim in G1–G3 is currently the creator's, not ours.

Spike rules: prototype code and raw outputs stay out of production code; record exact model/host/version, prompts, seeds, settings, cost and failures; use the guide's evidence labels (Source / Docs / Adaptation / Tested). Paid generation needs the user's explicit OK and account before spending; re-check prices first. Credentials follow AGENTS.md (`.env.local`, report presence only). Do not use the flamingdragon GPU without a benchctl lock check and user OK.

## Acceptance criteria

- [ ] `docs/architecture/spikes/animation-texture-readiness-results.md` records setup, raw-output locations, measurements, limitations and a keep / revise / unresolved disposition.
- [ ] Each affected guide claim is relabelled (Tested under stated conditions, revised, or left as Source with the gap stated) and its `provenance.json` lists the run.

## Out of scope

Production pipeline integration; unmeasured "winner" claims; spending beyond the stated cost class without asking.

## Cancellation

- Reason: superseded
- By: 61
- Note: Moved to media-helper ticket 69 (smileynet/media-helper): the user asked on 2026-12-02 to adapt the Seedance advice to ~/code/media-helper. Guide relabelling from its result is tracked in ticket 61.
- Date: 2026-12-02
