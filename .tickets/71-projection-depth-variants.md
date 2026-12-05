---
id: "71"
title: "Spike: depth, chair cards and surface extension for the 2.5D projection set"
status: in_progress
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

- [ ] `docs/architecture/spikes/animation-blender-projection-variants.md` records setup, factors, per-factor effects, best configuration(s), limits and a disposition for G4 steps 1, 2, 4 and 8.
- [ ] A self-contained visual review page shows the per-factor comparisons.
- [ ] Affected G4 guide claims are relabelled or revised from the data, and `provenance.json` lists the run.

## Context

Follow-up to ticket 54 (`docs/architecture/spikes/animation-blender-projection-results.md`). Spike rules as ticket 54: scripts and raw outputs stay out of production code; record versions, settings and failures; evidence labels Source / Docs / Adaptation / Tested.
