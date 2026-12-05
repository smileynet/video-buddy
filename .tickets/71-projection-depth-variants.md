---
id: "71"
title: "Spike: depth, chair cards and surface extension for the 2.5D projection set"
status: done
blocked_by: []
spec: "apply-build"
priority: medium
validation_criteria:
  - "docs/architecture/spikes/animation-blender-projection-variants.md exists with a disposition"
  - "tkt validate exits 0"
tags: ["animation-guides"]
---
# Spike: depth, chair cards and surface extension for the 2.5D projection set

## What to build

A data-backed comparison of ways to make G4's projected set hold up under bigger camera moves, on the ticket 54 painting (Hammershøi, *Interior. Strandgade 30*). User request 2026-12-05: "run proposed spikes and potential variants, experiment with all possible combinations so we can explore best possible solutions from data".

**Cost class:** Local, free. A local LaMa ONNX model may be downloaded; no paid generation.

## Method

Full factorial in Blender 5.2.5 (subset re-run in 4.5.9) over:
- doors: zero-thickness card vs 4 cm slab;
- left leaf: fitted from a floor point vs constrained to the doorway width;
- doorway reveal: none, projected paint, flat colour;
- chair: painted on wall, single card, folded cards (legs, seat, back);
- floor/walls: projected (ticket 54 baseline), mirror-padded canvas, unwarped flats extended procedurally, LaMa-outpainted canvas.

Plus a normal-map check (emission + normal map; lit + normal map). Each configuration is rendered from the locked camera and 12 moves; per move, record edge smear, holes, magnified ("stretched") texture, revealed fill and synthesized area.

## Acceptance criteria

- [x] `docs/architecture/spikes/animation-blender-projection-variants.md` records setup, factors, per-factor effects, best configuration(s), limits and a disposition for G4 steps 1, 2, 4 and 8.
- [x] A self-contained visual review page shows the per-factor comparisons.
- [x] Affected G4 guide claims are relabelled or revised from the data, and `provenance.json` lists the run.

## Context

Follow-up to ticket 54 (`docs/architecture/spikes/animation-blender-projection-results.md`). Spike rules as ticket 54: scripts and raw outputs stay out of production code; record versions, settings and failures; evidence labels Source / Docs / Adaptation / Tested.

## Resolution (2026-12-05)

Full factorial run: 180 variants x 13 camera moves in Blender 5.2.5, 4 normal-map variants, 8-variant parity subset in 4.5.9 (metrics within 0.001 pct points). Disposition: step 1 keep + cut floor-standing objects (chair) to a single card; step 2 revise: extend floors/walls/ceiling past the frame (any extension cuts medium-move broken 8.4% -> 1.5%; LaMa outpaint of the projected canvas looks best, mirror padding duplicates the chair, unwarped flats +0.47/255 locked); step 4 keep cards, fit leaves to the doorway (large broken 18.1% -> 15.3%), thickness only for doors not near edge-on (slab +0.84/255 locked), skip reveals; step 8 revise limits: medium moves hold (~1.4% broken), 15 deg / 30% dolly / 35 deg still break (13-16%, magnification). Normal maps rejected for painted surfaces. Commit 5950730.

### Verification
1. ✓ docs/architecture/spikes/animation-blender-projection-variants.md exists with a disposition — "docs/architecture/spikes/animation-blender-projection-variants.md (commit 5950730) records setup, factors, metrics, main effects, ranking, parity, failures, reproduce steps, limits and a disposition table for G4 steps 1, 2, 4 and 8; self-contained review.html (1.27 MB, 13 embedded images, Chromium 1280/390: 0 broken images, 0 external refs, 0 console errors) sent to the user; results.json holds per-variant data; repo scripts rerun reproduce metrics, analysis.json, review.html and layer/surface textures byte-identically"
2. ✓ tkt validate exits 0 — "tkt validate exit 0 (status pass; warnings pre-existing on other tickets); guide.html steps 1, 2, 4 and limits relabelled Tested with review links, README and provenance.json (executed_checks + not_executed) updated; pre-commit passed on all 13 changed files; uv.lock unchanged"
