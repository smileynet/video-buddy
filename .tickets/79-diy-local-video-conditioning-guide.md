---
id: "79"
title: "Author diy-local-ai-video-conditioning Body B guide"
status: in_progress
blocked_by: ["78"]
priority: medium
validation_criteria:
  - "Guide embeds inspected local alpine stills and passes validate_guides.py and pre-commit"
tags: ["diy-oss"]
---
﻿## Problem

Readers of `threejs-greybox-ai-video` who want to avoid Higgsfield/HappyWan credits need a Body B walkthrough showing how to feed local multi-pass grey-box renders (`guide`, `depth`, `ids`) into headless `ComfyUI` + `Wan 2.1 VACE` (`Apache-2.0`) at `480p` and splice shots with `FFmpeg`, with realistic 12 GB vs. 24 GB VRAM boundaries.

## Acceptance criteria

- [ ] Visually inspected `alpine` frame-60 stills (`guide`, `depth`, `ids`) are copied and SHA-256 recorded under `docs/guides/diy-local-ai-video-conditioning/evidence/` labeled as tested local renders.
- [ ] `docs/guides/diy-local-ai-video-conditioning/` (`guide.html`, `README.md`, `provenance.json`) is authored with honest partial-readiness disclosures.
- [ ] `tools/validate_guides.py` and `pre-commit` pass.
