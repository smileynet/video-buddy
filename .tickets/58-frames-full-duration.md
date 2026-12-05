---
id: "58"
title: "Make frame selection cover the whole video"
status: done
blocked_by: []
priority: medium
validation_criteria:
  - "frames on a 20+ min source selects frames past 10:00"
  - "tkt validate exits 0"
tags: ["pipeline"]
---
# Make frame selection cover the whole video

## Problem

`video-buddy frames` selected frames only from the first ~2 minutes, even with `--max-frames 60` (about 200 candidates extracted, all early). Three guide builders fell back to downloading the video and grabbing exact-timestamp frames with ffmpeg. Start with `src/video_buddy/frames/capture.py` and `tests/test_frames.py` (both have uncommitted local changes at filing time—check before editing).

Found during: building the four animation guides on 2026-12-02 (`docs/guides/ai-2d-dialogue-scenes/`, `ai-animation-ready-stills/`, `animation-principles-for-ai/`, `blender-2-5d-projection/`); all four builders hit this. Intent source: user request on 2026-12-02 to file the pipeline fixes as tickets.

## What to build

Selected frames span the full duration of long videos (e.g. 20–27 min sources) so on-screen prompts and settings late in a video are captured by the CLI.

## Acceptance criteria

- [x] A test shows selected frame timestamps distributed across the full duration for a long synthetic or fixture video.
- [x] A real run on one 20+ minute source (e.g. dRDU8HXVzi8) selects frames after the 10-minute mark.
- [x] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).

## Resolution (2026-12-05)

Frame selection now spans the full duration. tests/test_frames.py: 11 passed, incl. a spread-across-duration test. Real runs: x75TphEixkc (22 min) picked 8 of 15 frames past 10:00, last at 19:17; wzGXFMPoPtM (1h46m) picked frames up to 1:38:01. pre-commit passes on capture.py and test_frames.py.

### Verification
1. ✓ frames on a 20+ min source selects frames past 10:00 — "x75TphEixkc (22 min): 8 frames past 600 s; wzGXFMPoPtM: frames to 1:38:01"
2. ✓ tkt validate exits 0 — "tkt validate exit 0 (2026-12-05)"
