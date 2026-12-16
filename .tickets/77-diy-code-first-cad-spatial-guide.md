---
id: "77"
title: "Author code-first-cad-and-spatial-walkthroughs guide with companions"
status: done
blocked_by: ["74", "76"]
priority: medium
validation_criteria:
  - "Companion scripts run cleanly and guide passes validate_guides.py and pre-commit"
tags: ["diy-oss"]
---
﻿## Problem

`spatial-3d-from-photos-and-plans/guide.html` contrasts short waitlist/hosted promos (`Cartesian`, `ChatGPT Sites`). Learners need a dedicated practical guide with runnable companion scripts showing how to build `.3dm`, `.ifc`, and audited `.glb` outputs via open local code-first tools (`build123d`, `rhino3dm`, `ifcopenshell.api`, `COLMAP + gsplat + SuperSplat`, `openPlan3D`, `OSMnx`).

## Acceptance criteria

- [x] Clean companion scripts from the CAD/BIM spike are saved and verified under `docs/guides/code-first-cad-and-spatial-walkthroughs/companion/`.
- [x] `docs/guides/code-first-cad-and-spatial-walkthroughs/` (`guide.html`, `README.md`, `provenance.json`) is authored with honest Tested vs. Researched boundaries.
- [x] `spatial-3d-from-photos-and-plans/guide.html` cross-links to the new guide, and `tools/validate_guides.py` + `pre-commit` pass.

## Resolution (2026-12-16)

Published code-first-cad-and-spatial-walkthroughs guide with verified Python/Blender companion scripts and cross-linked from spatial-3d-from-photos-and-plans.

### Verification
1. ✓ Companion scripts run cleanly and guide passes validate_guides.py and pre-commit — "Executed all 3 companion scripts (build123d_to_3dm.py, ifc_wall_window.py, blender_audit_glb.py) outputting verified .step/.stl/.3dm/.ifc/.glb; validated 2 HTML pages + 2 provenance manifests via tools/validate_guides.py; pre-commit (including ruff check/format) passed."
