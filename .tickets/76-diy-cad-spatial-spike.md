---
id: "76"
title: "Spike build123d, rhino3dm, ifcopenshell, and headless Blender export"
status: in_progress
blocked_by: []
priority: medium
validation_criteria:
  - "Spike report records verified .3dm, .ifc, and .glb outputs without modifying pyproject.toml"
tags: ["diy-oss"]
---
﻿## Problem

Before authoring a code-first CAD and spatial guide, we need live execution evidence on Windows 11 / Python 3.11+ verifying `build123d` (`.step`/`.stl`), `rhino3dm` (native `.3dm` round-trip), `ifcopenshell` (`ifcopenshell.api` wall+opening+window `.ifc`), and headless Blender `.stl` -> `.glb` audit without polluting `video-buddy`'s `pyproject.toml`.

## Acceptance criteria

- [ ] Isolated `uv run --with ...` probes run against `build123d`, `rhino3dm`, `ifcopenshell`, and headless `blender`.
- [ ] `docs/architecture/spikes/diy-cad-spatial-spike.md` records exact package versions, timings, verified bounding-box/semantic assertions, and any caveats.
- [ ] `pyproject.toml` and `uv.lock` remain untouched and `pre-commit` passes.
