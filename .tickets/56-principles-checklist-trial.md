---
id: "56"
title: "Trial G3's review checklist with a fresh reader"
status: done
blocked_by: []
spec: "apply-build"
priority: medium
validation_criteria:
  - "docs/architecture/spikes/animation-checklist-trial-results.md exists with a disposition"
  - "tkt validate exits 0"
tags: ["animation-guides"]
---
# Trial G3's review checklist with a fresh reader

## What to build

A bounded verdict on this guide claim: G3's review checklist lets a reader spot principle violations in an AI clip and pick the right lever.

**Cost class:** Local, free.

## Method

A fresh agent (stand-in) and, if available, a human use only G3 to review three short clips: one known-good, two with planted violations (e.g. constant-speed motion, twinning, camera-facing pupils). Score violations found, lever chosen, time taken; keep reader responses separate from authoring checks.

## Decision this unblocks

Revise G3's checklist wording/order; feeds ticket 21's guide-versus-note usability work and ticket 46's learner-path guidance.

## Context

Intent source: user request on 2026-12-02 ("File all as tickets") after the four animation guides were built from the 2026-12-02 animation digest. Guides: `docs/guides/ai-2d-dialogue-scenes/` (G1), `docs/guides/ai-animation-ready-stills/` (G2), `docs/guides/animation-principles-for-ai/` (G3), `docs/guides/blender-2-5d-projection/` (G4); each has `README.md` and `provenance.json` with sources, researched prices (dated 2026-12-02) and what was executed. Every generation-quality claim in G1–G3 is currently the creator's, not ours.

Spike rules: prototype code and raw outputs stay out of production code; record exact model/host/version, prompts, seeds, settings, cost and failures; use the guide's evidence labels (Source / Docs / Adaptation / Tested). Paid generation needs the user's explicit OK and account before spending; re-check prices first. Credentials follow AGENTS.md (`.env.local`, report presence only). Do not use the flamingdragon GPU without a benchctl lock check and user OK.

## Acceptance criteria

- [x] `docs/architecture/spikes/animation-checklist-trial-results.md` records setup, raw-output locations, measurements, limitations and a keep / revise / unresolved disposition.
- [x] Each affected guide claim is relabelled (Tested under stated conditions, revised, or left as Source with the gap stated) and its `provenance.json` lists the run.

## Out of scope

Production pipeline integration; unmeasured "winner" claims; spending beyond the stated cost class without asking.

## Resolution (2026-12-02)

Fresh agent reader (given only docs/guides/animation-principles-for-ai/ and three synthetic 4 s clips) found 5/7 planted problems with the guide's principle/level/lever, 0 false alarms on the clean clip; missed a lens stare. Disposition: revise. Three checklist lines reworded; claim relabelled Tested under stated conditions (agent reader, synthetic clips); provenance.json lists the run. Commit 46b76f8. Human reader / real AI clips remain for 21/46.

### Verification
1. ✓ docs/architecture/spikes/animation-checklist-trial-results.md exists with a disposition — "docs/architecture/spikes/animation-checklist-trial-results.md records setup, retained clips + generator + answer key, scores, reader feedback kept separate from author checks, limitations and a revise disposition"
2. ✓ tkt validate exits 0 — "tkt validate -> status pass, exit 0 (pre-existing dangling external-ref warnings only)"
