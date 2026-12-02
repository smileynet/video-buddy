---
id: "47"
title: "Measure whether Seedance honours an \"on twos\" prompt"
status: cancelled
blocked_by: []
spec: "apply-build"
priority: medium
validation_criteria:
  - "docs/architecture/spikes/animation-on-twos-results.md exists with a disposition"
  - "tkt validate exits 0"
tags: ["animation-guides"]
---
# Measure whether Seedance honours an "on twos" prompt

## What to build

A bounded verdict on this guide claim: Albert Bozesan's prefix "2D character animation on twos, background on ones" (dRDU8HXVzi8 @ 19:39) makes characters hold each drawing for two frames. Used in G1 step 6 and G3's timing lever.

**Cost class:** Paid-small (~$5–15) plus local metric.

## Method

1. Build a local duplicate-frame metric: share of near-identical consecutive frames inside a character mask, background motion measured separately. Validate it first on known on-twos footage (Becker uDqjIdI4bF4 timing section) and on an ffmpeg frame-held clip.
2. Generate 3 takes with the prefix and 3 without, same references and seed policy, 480p draft.
3. Compare duplicate ratios; inspect by eye.

## Decision this unblocks

Whether G3's "on twos" lever stays a prompt lever, becomes Tested, or moves to "apply in the edit" (ffmpeg frame-holding, already shown in G3).

## Context

Intent source: user request on 2026-12-02 ("File all as tickets") after the four animation guides were built from the 2026-12-02 animation digest. Guides: `docs/guides/ai-2d-dialogue-scenes/` (G1), `docs/guides/ai-animation-ready-stills/` (G2), `docs/guides/animation-principles-for-ai/` (G3), `docs/guides/blender-2-5d-projection/` (G4); each has `README.md` and `provenance.json` with sources, researched prices (dated 2026-12-02) and what was executed. Every generation-quality claim in G1–G3 is currently the creator's, not ours.

Spike rules: prototype code and raw outputs stay out of production code; record exact model/host/version, prompts, seeds, settings, cost and failures; use the guide's evidence labels (Source / Docs / Adaptation / Tested). Paid generation needs the user's explicit OK and account before spending; re-check prices first. Credentials follow AGENTS.md (`.env.local`, report presence only). Do not use the flamingdragon GPU without a benchctl lock check and user OK.

## Acceptance criteria

- [ ] `docs/architecture/spikes/animation-on-twos-results.md` records setup, raw-output locations, measurements, limitations and a keep / revise / unresolved disposition.
- [ ] Each affected guide claim is relabelled (Tested under stated conditions, revised, or left as Source with the gap stated) and its `provenance.json` lists the run.

## Out of scope

Production pipeline integration; unmeasured "winner" claims; spending beyond the stated cost class without asking.

## Cancellation

- Reason: superseded
- By: 61
- Note: Moved to media-helper ticket 66 (smileynet/media-helper): the user asked on 2026-12-02 to adapt the Seedance advice to ~/code/media-helper. Guide relabelling from its result is tracked in ticket 61.
- Date: 2026-12-02
