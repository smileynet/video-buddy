---
id: "72"
title: "Adopt REVIEW.md, tools/validate_guides.py, and invariant tests"
status: in_progress
blocked_by: []
priority: high
validation_criteria:
  - "REVIEW.md, tools/validate_guides.py, tests/test_validate_guides.py, and tests/test_invariants.py pass pytest and pre-commit"
tags: ["diy-oss"]
---
﻿## Problem

`video-buddy` lacks a repo-root `REVIEW.md` (separating build conventions in `AGENTS.md` from review-only invariants and exclusions) and keeps HTML/link/anchor/SHA-256 guide validation in an ad-hoc scratch script rather than a tested repo tool. Pure invariant tests for core `video_buddy` utilities also need explicit coverage.

## Acceptance criteria

- [ ] Repo-root `REVIEW.md` exists and captures `video-buddy`-specific invariants and skip paths.
- [ ] `tools/validate_guides.py` checks HTML tag balance, raw Markdown leaks, relative links/anchors/images, and `provenance.json` SHA-256/byte integrity.
- [ ] `tests/test_validate_guides.py` and `tests/test_invariants.py` pass under `uv run pytest`.
- [ ] `pre-commit` passes on all added files.
