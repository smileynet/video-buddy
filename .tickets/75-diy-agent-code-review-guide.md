---
id: "75"
title: "Author diy-agent-code-review-pipeline Body B guide"
status: done
blocked_by: ["72", "73"]
priority: high
validation_criteria:
  - "Guide, README, provenance, and cross-link pass validate_guides.py and pre-commit"
tags: ["diy-oss"]
---
﻿## Problem

`agent-code-review-and-invariants/guide.html` teaches the Body A decision model, leaving readers without a step-by-step Body B walkthrough to wire Layer-0 deterministic tools (`ast-grep`, `tach`, `Hypothesis`, `pre-commit`) plus `REVIEW.md` and `diy_review.py` -> `reviewdog` RDJSON locally or in CI.

## Acceptance criteria

- [x] `docs/guides/diy-agent-code-review-pipeline/` (`guide.html`, `README.md`, `provenance.json`) exists and teaches the complete zero-SaaS setup with inline SVG diagram and Do/Why/Check/If-this-fails steps.
- [x] `agent-code-review-and-invariants/guide.html` links directly to the new Body B guide.
- [x] `tools/validate_guides.py` and `pre-commit` pass.

## Resolution (2026-12-16)

Published diy-agent-code-review-pipeline Body B walkthrough and linked from agent-code-review-and-invariants.

### Verification
1. ✓ Guide, README, provenance, and cross-link pass validate_guides.py and pre-commit — "Validated 2 HTML pages + 2 provenance manifests via tools/validate_guides.py; 14/14 tests passed in tests/test_diy_review.py, tests/test_invariants.py, and tests/test_validate_guides.py; pre-commit passed."
