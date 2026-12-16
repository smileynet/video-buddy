---
id: "80"
title: "Register DIY guides in hubs/index and run full validation suite"
status: in_progress
blocked_by: ["75", "77", "79"]
priority: high
validation_criteria:
  - "Index/hub links updated; validate_guides.py, pytest, pre-commit, and tkt validate pass"
tags: ["diy-oss"]
---
﻿## Problem

Once all three new DIY guides exist, `threejs-greybox-ai-video/guide.html`, `claude-blender-workflow/guide.html`, and `docs/guides/index.html` must link them cleanly and the entire test/validation/ticket suite must pass end-to-end.

## Acceptance criteria

- [ ] `threejs-greybox-ai-video/guide.html` and `claude-blender-workflow/guide.html` highlight `--pass depth`/`--pass ids` and link `diy-local-ai-video-conditioning`.
- [ ] `docs/guides/index.html` registers `diy-agent-code-review-pipeline`, `code-first-cad-and-spatial-walkthroughs`, and `diy-local-ai-video-conditioning`.
- [ ] `tools/validate_guides.py`, `uv run pytest`, `pre-commit`, `tkt sync-plan --fix`, and `tkt validate` all pass cleanly.
