---
id: "78"
title: "Spike cpp-motion-guide depth/ids passes, FFmpeg splice, and ComfyUI/VACE schema"
status: in_progress
blocked_by: ["72"]
priority: medium
validation_criteria:
  - "Spike report records local RTX 5070 depth/ids renders, visual inspection, and FFmpeg ffprobe check"
tags: ["diy-oss"]
---
﻿## Problem

`cth9191/cpp-motion-guide` ships `--pass depth` and `--pass ids` layers alongside `--pass guide`, which directly support local ControlNet/VACE video conditioning without cloud SaaS. We need to run those passes on the local RTX 5070, visually inspect extracted stills, test an `FFmpeg` splice + film-grain pass, and verify the ComfyUI `/prompt` + Wan 2.1 VACE API schema.

## Acceptance criteria

- [ ] `python guide.py alpine --pass depth` and `--pass ids` run on the local RTX 5070 and extracted frame-60 JPEGs are visually inspected.
- [ ] `FFmpeg` splice + film-grain/grade command runs and passes `ffprobe` (`h264`, `1920x1080`, `24/1`, `bt709`).
- [ ] `docs/architecture/spikes/diy-local-video-depth-spike.md` records timings, visual observations, ComfyUI/Wan 2.1 VACE schema audit, and honest boundary (no multi-GB weights downloaded).
