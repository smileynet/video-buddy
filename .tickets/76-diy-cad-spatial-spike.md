---
id: "76"
title: "Spike build123d, rhino3dm, ifcopenshell, and headless Blender export"
status: done
blocked_by: []
priority: medium
validation_criteria:
  - "Spike report records verified .3dm, .ifc, and .glb outputs without modifying pyproject.toml"
tags: ["diy-oss"]
---
﻿## Problem

Before authoring a code-first CAD and spatial guide, we need live execution evidence on Windows 11 / Python 3.11+ verifying `build123d` (`.step`/`.stl`), `rhino3dm` (native `.3dm` round-trip), `ifcopenshell` (`ifcopenshell.api` wall+opening+window `.ifc`), and headless Blender `.stl` -> `.glb` audit without polluting `video-buddy`'s `pyproject.toml`.

## Acceptance criteria

- [x] Isolated `uv run --with ...` probes run against `build123d`, `rhino3dm`, `ifcopenshell`, and headless `blender`.
- [x] `docs/architecture/spikes/diy-cad-spatial-spike.md` records exact package versions, timings, verified bounding-box/semantic assertions, and any caveats.
- [x] `pyproject.toml` and `uv.lock` remain untouched and `pre-commit` passes.

## Resolution (2026-12-16)

Completed isolated CAD/BIM/Blender probes on Windows 11 Python 3.13.14 and documented results without modifying pyproject.toml.

### Verification
1. ✓ Spike report records verified .3dm, .ifc, and .glb outputs without modifying pyproject.toml — "Ran uv run --no-project --with build123d --with rhino3dm (0.14.0/9.2.0 -> 30252B .step, 8875B .3dm, [4.0,0.25,2.8]m bbox), --with ifcopenshell (0.9.0.post1 -> 4949B IFC4 with verified HasOpenings/FillsVoids), and Blender 5.2.5 LTS stl_import->glb (2132B, 32 tris); git diff pyproject.toml uv.lock empty; pre-commit passed."
