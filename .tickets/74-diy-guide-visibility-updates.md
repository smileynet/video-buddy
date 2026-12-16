---
id: "74"
title: "Promote commercial-safe DIY routes and cross-links in existing guides"
status: done
blocked_by: []
priority: medium
validation_criteria:
  - "Updated guides pass tools/validate_guides.py and pre-commit"
tags: ["diy-oss"]
---
﻿## Problem

In `spatial-3d-from-photos-and-plans/guide.html` and `agent-code-review-and-invariants/guide.html`, key commercial-safe DIY routes (`COLMAP + gsplat + SuperSplat`, `build123d + rhino3dm`) and license splits (`Semgrep Rules v1.0` vs. `ast-grep`/`Opengrep`) are tucked inside collapsed details instead of visible upfront tables. Related Blender/3D guides (`blender-ai-addons`, `claude-blender-to-threejs`) also lack pointers to code-first CAD and splat capture.

## Acceptance criteria

- [x] `spatial-3d-from-photos-and-plans/guide.html` visible route table includes `COLMAP + gsplat + SuperSplat` and `build123d + rhino3dm`.
- [x] `agent-code-review-and-invariants/guide.html` visible route table distinguishes `Semgrep Rules v1.0` from `ast-grep` (MIT) and `Opengrep` (LGPL-2.1).
- [x] `blender-ai-addons/guide.html` and `claude-blender-to-threejs/guide.html` include light cross-links to programmatic CAD and splat capture.
- [x] `tools/validate_guides.py` and `pre-commit` pass on all modified files.

## Resolution (2026-12-16)

Added DIY OSS comparison rows and cross-links across four guides.

### Verification
1. ✓ Updated guides pass tools/validate_guides.py and pre-commit — "Added COLMAP+gsplat+SuperSplat and build123d+rhino3dm rows to spatial-3d-from-photos-and-plans, ast-grep/Opengrep vs Semgrep License row to agent-code-review-and-invariants, and OSS CAD/splat pointers to blender-ai-addons and claude-blender-to-threejs; validated 4 pages + 2 provenance files via tools/validate_guides.py and pre-commit."
