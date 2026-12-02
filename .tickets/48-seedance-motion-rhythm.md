---
id: "48"
title: "Compare constant-speed and described-gait motion prompts"
status: cancelled
blocked_by: []
spec: "apply-build"
priority: medium
validation_criteria:
  - "docs/architecture/spikes/animation-motion-rhythm-results.md exists with a disposition"
  - "tkt validate exits 0"
tags: ["animation-guides"]
---
# Compare constant-speed and described-gait motion prompts

## What to build

A bounded verdict on this guide claim: Simay's finding that "glides smoothly" yields conveyor-belt motion, "natural movement" yields photoreal rendering, and a style lock plus described gait ("alternating tripod gait… uneven rhythm, never constant speed") works (JOYoetswdQY @ 11:01–12:35). Used in G2 motion step and G3 slow-in/slow-out and timing levers.

**Cost class:** Paid-small (~$5–15).

## Method

Three prompt arms on one simplified 2D character reference, ≥3 takes each at 480p: (a) glides, (b) natural movement, (c) style lock + described gait. Measure speed variance from tracked centroid positions and style drift (CLIP photo-vs-drawing score and blind human rating).

## Decision this unblocks

Whether G3's motion levers and G2's "lock style, then describe motion" rule hold as written.

## Context

Intent source: user request on 2026-12-02 ("File all as tickets") after the four animation guides were built from the 2026-12-02 animation digest. Guides: `docs/guides/ai-2d-dialogue-scenes/` (G1), `docs/guides/ai-animation-ready-stills/` (G2), `docs/guides/animation-principles-for-ai/` (G3), `docs/guides/blender-2-5d-projection/` (G4); each has `README.md` and `provenance.json` with sources, researched prices (dated 2026-12-02) and what was executed. Every generation-quality claim in G1–G3 is currently the creator's, not ours.

Spike rules: prototype code and raw outputs stay out of production code; record exact model/host/version, prompts, seeds, settings, cost and failures; use the guide's evidence labels (Source / Docs / Adaptation / Tested). Paid generation needs the user's explicit OK and account before spending; re-check prices first. Credentials follow AGENTS.md (`.env.local`, report presence only). Do not use the flamingdragon GPU without a benchctl lock check and user OK.

## Acceptance criteria

- [ ] `docs/architecture/spikes/animation-motion-rhythm-results.md` records setup, raw-output locations, measurements, limitations and a keep / revise / unresolved disposition.
- [ ] Each affected guide claim is relabelled (Tested under stated conditions, revised, or left as Source with the gap stated) and its `provenance.json` lists the run.

## Out of scope

Production pipeline integration; unmeasured "winner" claims; spending beyond the stated cost class without asking.

## Cancellation

- Reason: superseded
- By: 61
- Note: Moved to media-helper ticket 67 (smileynet/media-helper): the user asked on 2026-12-02 to adapt the Seedance advice to ~/code/media-helper. Guide relabelling from its result is tracked in ticket 61.
- Date: 2026-12-02
