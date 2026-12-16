---
id: "75"
title: "Author diy-agent-code-review-pipeline Body B guide"
status: in_progress
blocked_by: ["72", "73"]
priority: high
validation_criteria:
  - "Guide, README, provenance, and cross-link pass validate_guides.py and pre-commit"
tags: ["diy-oss"]
---
﻿## Problem

`agent-code-review-and-invariants/guide.html` teaches the Body A decision model, leaving readers without a step-by-step Body B walkthrough to wire Layer-0 deterministic tools (`ast-grep`, `tach`, `Hypothesis`, `pre-commit`) plus `REVIEW.md` and `diy_review.py` -> `reviewdog` RDJSON locally or in CI.

## Acceptance criteria

- [ ] `docs/guides/diy-agent-code-review-pipeline/` (`guide.html`, `README.md`, `provenance.json`) exists and teaches the complete zero-SaaS setup with inline SVG diagram and Do/Why/Check/If-this-fails steps.
- [ ] `agent-code-review-and-invariants/guide.html` links directly to the new Body B guide.
- [ ] `tools/validate_guides.py` and `pre-commit` pass.
