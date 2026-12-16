---
id: "77"
title: "Author code-first-cad-and-spatial-walkthroughs guide with companions"
status: in_progress
blocked_by: ["74", "76"]
priority: medium
validation_criteria:
  - "Companion scripts run cleanly and guide passes validate_guides.py and pre-commit"
tags: ["diy-oss"]
---
﻿## Problem

`spatial-3d-from-photos-and-plans/guide.html` contrasts short waitlist/hosted promos (`Cartesian`, `ChatGPT Sites`). Learners need a dedicated practical guide with runnable companion scripts showing how to build `.3dm`, `.ifc`, and audited `.glb` outputs via open local code-first tools (`build123d`, `rhino3dm`, `ifcopenshell.api`, `COLMAP + gsplat + SuperSplat`, `openPlan3D`, `OSMnx`).

## Acceptance criteria

- [ ] Clean companion scripts from the CAD/BIM spike are saved and verified under `docs/guides/code-first-cad-and-spatial-walkthroughs/companion/`.
- [ ] `docs/guides/code-first-cad-and-spatial-walkthroughs/` (`guide.html`, `README.md`, `provenance.json`) is authored with honest Tested vs. Researched boundaries.
- [ ] `spatial-3d-from-photos-and-plans/guide.html` cross-links to the new guide, and `tools/validate_guides.py` + `pre-commit` pass.
