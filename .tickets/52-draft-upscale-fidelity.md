---
id: "52"
title: "Check whether 480p drafts preview the upscaled result faithfully"
status: cancelled
blocked_by: []
spec: "apply-build"
priority: medium
validation_criteria:
  - "docs/architecture/spikes/animation-draft-upscale-results.md exists with a disposition"
  - "tkt validate exits 0"
tags: ["animation-guides"]
---
# Check whether 480p drafts preview the upscaled result faithfully

## What to build

A bounded verdict on this guide claim: Draft at 480p, then upscale only winners rather than re-rolling at high resolution (Ww7nSHLCmGg @ 09:17); G1's cost table relies on it.

**Cost class:** Paid-small (~$5–15).

## Method

Same prompt/seed: 480p draft → upscale, versus direct 720p/1080p generation. Compare motion/acting carry-over and timing changes (frame alignment), and record cost per route on the host used.

## Decision this unblocks

Keep the budget rule in G1 or add caveats to its cost table.

## Context

Intent source: user request on 2026-12-02 ("File all as tickets") after the four animation guides were built from the 2026-12-02 animation digest. Guides: `docs/guides/ai-2d-dialogue-scenes/` (G1), `docs/guides/ai-animation-ready-stills/` (G2), `docs/guides/animation-principles-for-ai/` (G3), `docs/guides/blender-2-5d-projection/` (G4); each has `README.md` and `provenance.json` with sources, researched prices (dated 2026-12-02) and what was executed. Every generation-quality claim in G1–G3 is currently the creator's, not ours.

Spike rules: prototype code and raw outputs stay out of production code; record exact model/host/version, prompts, seeds, settings, cost and failures; use the guide's evidence labels (Source / Docs / Adaptation / Tested). Paid generation needs the user's explicit OK and account before spending; re-check prices first. Credentials follow AGENTS.md (`.env.local`, report presence only). Do not use the flamingdragon GPU without a benchctl lock check and user OK.

## Acceptance criteria

- [ ] `docs/architecture/spikes/animation-draft-upscale-results.md` records setup, raw-output locations, measurements, limitations and a keep / revise / unresolved disposition.
- [ ] Each affected guide claim is relabelled (Tested under stated conditions, revised, or left as Source with the gap stated) and its `provenance.json` lists the run.

## Out of scope

Production pipeline integration; unmeasured "winner" claims; spending beyond the stated cost class without asking.

## Cancellation

- Reason: superseded
- By: 61
- Note: Moved to media-helper ticket 71 (smileynet/media-helper): the user asked on 2026-12-02 to adapt the Seedance advice to ~/code/media-helper. Guide relabelling from its result is tracked in ticket 61.
- Date: 2026-12-02
