---
id: "78"
title: "Spike cpp-motion-guide depth/ids passes, FFmpeg splice, and ComfyUI/VACE schema"
status: done
blocked_by: ["72"]
priority: medium
validation_criteria:
  - "Spike report records local RTX 5070 depth/ids renders, visual inspection, and FFmpeg ffprobe check"
tags: ["diy-oss"]
---
﻿## Problem

`cth9191/cpp-motion-guide` ships `--pass depth` and `--pass ids` layers alongside `--pass guide`, which directly support local ControlNet/VACE video conditioning without cloud SaaS. We need to run those passes on the local RTX 5070, visually inspect extracted stills, test an `FFmpeg` splice + film-grain pass, and verify the ComfyUI `/prompt` + Wan 2.1 VACE API schema.

## Acceptance criteria

- [x] `python guide.py alpine --pass depth` and `--pass ids` run on the local RTX 5070 and extracted frame-60 JPEGs are visually inspected.
- [x] `FFmpeg` splice + film-grain/grade command runs and passes `ffprobe` (`h264`, `1920x1080`, `24/1`, `bt709`).
- [x] `docs/architecture/spikes/diy-local-video-depth-spike.md` records timings, visual observations, ComfyUI/Wan 2.1 VACE schema audit, and honest boundary (no multi-GB weights downloaded).

## Resolution (2026-12-16)

Completed local RTX 5070 alpine depth/ids renders, frame-60 visual inspection, FFmpeg bt709 splice test, and ComfyUI/VACE API schema audit without downloading multi-GB weights.

### Verification
1. ✓ Spike report records local RTX 5070 depth/ids renders, visual inspection, and FFmpeg ffprobe check — "Rendered alpine-depth.mp4 (1.428s, 957284B) and alpine-ids.mp4 (1.122s, 618128B) on RTX 5070; visually inspected all 3 frame-60 JPEGs; ffprobe verified h264 1920x1080 24/1 bt709 on splice_test.mp4; pre-commit passed."
