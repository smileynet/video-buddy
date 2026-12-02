---
id: "53"
title: "Qualify a local image-to-video route for 2D keyframe-to-clip"
status: cancelled
blocked_by: []
spec: "apply-build"
priority: low
validation_criteria:
  - "docs/architecture/spikes/animation-local-i2v-results.md exists with a disposition"
  - "tkt validate exits 0"
tags: ["animation-guides"]
---
# Qualify a local image-to-video route for 2D keyframe-to-clip

## What to build

A bounded verdict on this guide claim: The guides offer only hosted Seedance; the authoring guidance (docs/agents/video-guide-authoring.md) asks for relevant local alternatives to be weighed.

**Cost class:** Local compute (downloads; check free space first).

## Method

Qualify open image-to-video candidates (e.g. Wan 2.x, LTX-Video; confirm current releases) on the local RTX 3070 8 GB: licence/checkpoint terms, VRAM, seconds per clip, and style hold on G2's simplified reference. Use flamingdragon only after a benchctl lock check and user OK.

## Decision this unblocks

Add a local-route callout to G1/G2, or record "no qualified local route" with the blocker.

## Context

Intent source: user request on 2026-12-02 ("File all as tickets") after the four animation guides were built from the 2026-12-02 animation digest. Guides: `docs/guides/ai-2d-dialogue-scenes/` (G1), `docs/guides/ai-animation-ready-stills/` (G2), `docs/guides/animation-principles-for-ai/` (G3), `docs/guides/blender-2-5d-projection/` (G4); each has `README.md` and `provenance.json` with sources, researched prices (dated 2026-12-02) and what was executed. Every generation-quality claim in G1–G3 is currently the creator's, not ours.

Spike rules: prototype code and raw outputs stay out of production code; record exact model/host/version, prompts, seeds, settings, cost and failures; use the guide's evidence labels (Source / Docs / Adaptation / Tested). Paid generation needs the user's explicit OK and account before spending; re-check prices first. Credentials follow AGENTS.md (`.env.local`, report presence only). Do not use the flamingdragon GPU without a benchctl lock check and user OK.

## Acceptance criteria

- [ ] `docs/architecture/spikes/animation-local-i2v-results.md` records setup, raw-output locations, measurements, limitations and a keep / revise / unresolved disposition.
- [ ] Each affected guide claim is relabelled (Tested under stated conditions, revised, or left as Source with the gap stated) and its `provenance.json` lists the run.

## Out of scope

Production pipeline integration; unmeasured "winner" claims; spending beyond the stated cost class without asking.

## Cancellation

- Reason: superseded
- By: 61
- Note: Moved to media-helper ticket 72 (smileynet/media-helper): the user asked on 2026-12-02 to adapt the Seedance advice to ~/code/media-helper. Guide relabelling from its result is tracked in ticket 61.
- Date: 2026-12-02
