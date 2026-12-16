---
id: "72"
title: "Adopt REVIEW.md, tools/validate_guides.py, and invariant tests"
status: done
blocked_by: []
priority: high
validation_criteria:
  - "REVIEW.md, tools/validate_guides.py, tests/test_validate_guides.py, and tests/test_invariants.py pass pytest and pre-commit"
tags: ["diy-oss"]
---
﻿## Problem

`video-buddy` lacks a repo-root `REVIEW.md` (separating build conventions in `AGENTS.md` from review-only invariants and exclusions) and keeps HTML/link/anchor/SHA-256 guide validation in an ad-hoc scratch script rather than a tested repo tool. Pure invariant tests for core `video_buddy` utilities also need explicit coverage.

## Acceptance criteria

- [x] Repo-root `REVIEW.md` exists and captures `video-buddy`-specific invariants and skip paths.
- [x] `tools/validate_guides.py` checks HTML tag balance, raw Markdown leaks, relative links/anchors/images, and `provenance.json` SHA-256/byte integrity.
- [x] `tests/test_validate_guides.py` and `tests/test_invariants.py` pass under `uv run pytest`.
- [x] `pre-commit` passes on all added files.

## Resolution (2026-12-16)

Added repo-root REVIEW.md, stdlib tools/validate_guides.py, and unit/invariant tests.

### Verification
1. ✓ REVIEW.md, tools/validate_guides.py, tests/test_validate_guides.py, and tests/test_invariants.py pass pytest and pre-commit — "11 passed in pytest (tests/test_validate_guides.py + tests/test_invariants.py), validate_guides.py OK on 4 HTML pages and 3 provenance files, pre-commit passed"
