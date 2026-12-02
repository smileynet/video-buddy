---
id: "49"
title: "Test whether declaring each reference's role changes Seedance output"
status: cancelled
blocked_by: []
spec: "apply-build"
priority: medium
validation_criteria:
  - "docs/architecture/spikes/animation-reference-roles-results.md exists with a disposition"
  - "tkt validate exits 0"
tags: ["animation-guides"]
---
# Test whether declaring each reference's role changes Seedance output

## What to build

A bounded verdict on this guide claim: Declaring reference roles ("image 1 is precise expression reference…", dRDU8HXVzi8 @ 12:48) and limiting a 3D clay take to camera path only ("Camera path… ONLY… take nothing from its look", zakFNEOPq0M @ 08:40; Bf_ZGWc5l1o @ 06:17) improves fidelity. Used in G1 step 6 and G2 step 8.

**Cost class:** Paid-small (~$5–15).

## Method

Same reference set with and without role definitions; a white-clay camera clip with and without the look exclusion. ≥3 takes per arm. Score identity consistency, clay-look leakage and camera-path adherence (blind rating plus simple trajectory comparison).

## Decision this unblocks

Whether the role roll-call is mandatory or optional in G1/G2, and what wording to recommend.

## Context

Intent source: user request on 2026-12-02 ("File all as tickets") after the four animation guides were built from the 2026-12-02 animation digest. Guides: `docs/guides/ai-2d-dialogue-scenes/` (G1), `docs/guides/ai-animation-ready-stills/` (G2), `docs/guides/animation-principles-for-ai/` (G3), `docs/guides/blender-2-5d-projection/` (G4); each has `README.md` and `provenance.json` with sources, researched prices (dated 2026-12-02) and what was executed. Every generation-quality claim in G1–G3 is currently the creator's, not ours.

Spike rules: prototype code and raw outputs stay out of production code; record exact model/host/version, prompts, seeds, settings, cost and failures; use the guide's evidence labels (Source / Docs / Adaptation / Tested). Paid generation needs the user's explicit OK and account before spending; re-check prices first. Credentials follow AGENTS.md (`.env.local`, report presence only). Do not use the flamingdragon GPU without a benchctl lock check and user OK.

## Acceptance criteria

- [ ] `docs/architecture/spikes/animation-reference-roles-results.md` records setup, raw-output locations, measurements, limitations and a keep / revise / unresolved disposition.
- [ ] Each affected guide claim is relabelled (Tested under stated conditions, revised, or left as Source with the gap stated) and its `provenance.json` lists the run.

## Out of scope

Production pipeline integration; unmeasured "winner" claims; spending beyond the stated cost class without asking.

## Cancellation

- Reason: superseded
- By: 61
- Note: Moved to media-helper ticket 68 (smileynet/media-helper): the user asked on 2026-12-02 to adapt the Seedance advice to ~/code/media-helper. Guide relabelling from its result is tracked in ticket 61.
- Date: 2026-12-02
