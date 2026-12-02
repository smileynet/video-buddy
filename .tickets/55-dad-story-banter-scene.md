---
id: "55"
title: "Produce one Dad, Tell Me a Story banter scene through G4, G1 and G3"
status: cancelled
blocked_by: ["49", "54"]
spec: "apply-build"
priority: medium
validation_criteria:
  - "docs/architecture/spikes/animation-banter-scene-results.md exists with a disposition"
  - "tkt validate exits 0"
tags: ["animation-guides"]
---
# Produce one Dad, Tell Me a Story banter scene through G4, G1 and G3

## What to build

A bounded verdict on this guide claim: The three guides compose into one workflow for a recurring-cast series.

**Cost class:** Paid-medium (~$15–40), mostly local prep.

## Method

Build a projected living-room set (G4); make expression sheets for Raccoon Dad, Pip and Clover from `~/code/dad-tell-me-a-story` canon; composite two keyframes by hand (G1 steps 2–5); generate a 10–12 s two-angle scene with the Tarmac-style prefix and recorded or sample dialogue (G1 step 6); review with G3's checklist and record fixes.

## Decision this unblocks

Add a companion example to G1 labelled executed under stated conditions, and list where the guides failed to compose.

## Context

Intent source: user request on 2026-12-02 ("File all as tickets") after the four animation guides were built from the 2026-12-02 animation digest. Guides: `docs/guides/ai-2d-dialogue-scenes/` (G1), `docs/guides/ai-animation-ready-stills/` (G2), `docs/guides/animation-principles-for-ai/` (G3), `docs/guides/blender-2-5d-projection/` (G4); each has `README.md` and `provenance.json` with sources, researched prices (dated 2026-12-02) and what was executed. Every generation-quality claim in G1–G3 is currently the creator's, not ours.

Spike rules: prototype code and raw outputs stay out of production code; record exact model/host/version, prompts, seeds, settings, cost and failures; use the guide's evidence labels (Source / Docs / Adaptation / Tested). Paid generation needs the user's explicit OK and account before spending; re-check prices first. Credentials follow AGENTS.md (`.env.local`, report presence only). Do not use the flamingdragon GPU without a benchctl lock check and user OK.

## Acceptance criteria

- [ ] `docs/architecture/spikes/animation-banter-scene-results.md` records setup, raw-output locations, measurements, limitations and a keep / revise / unresolved disposition.
- [ ] Each affected guide claim is relabelled (Tested under stated conditions, revised, or left as Source with the gap stated) and its `provenance.json` lists the run.
- [ ] A G1 companion example (README, inputs, prompts, output stills) exists with its readiness stated, or the blocker is recorded.

## Out of scope

Production pipeline integration; unmeasured "winner" claims; spending beyond the stated cost class without asking.

## Cancellation

- Reason: superseded
- By: 61
- Note: Moved to media-helper ticket 73 (smileynet/media-helper): the user asked on 2026-12-02 to adapt the Seedance advice to ~/code/media-helper. Guide relabelling from its result is tracked in ticket 61.
- Date: 2026-12-02
