---
id: "73"
title: "Build and test DIY diff-scoped Finder-Verifier review harness"
status: done
blocked_by: []
priority: high
validation_criteria:
  - "diy_review.py passes unit tests and dry-run against a real video-buddy commit diff"
tags: ["diy-oss"]
---
﻿## Problem

Builders who prefer rolling their own PR review instead of paying for Claude Code Review Team/Enterprise need a concrete, vendor-neutral Python harness implementing diff-scoped Finder->Verifier review over `REVIEW.md` with `reviewdog` RDJSON output.

## Acceptance criteria

- [x] `docs/guides/diy-agent-code-review-pipeline/companion/diy_review.py` extracts scoped diffs, builds Finder+Verifier prompts from `REVIEW.md`, filters false positives/nits/pre-existing findings, and emits `reviewdog` RDJSON (`-f=rdjson`).
- [x] `docs/guides/diy-agent-code-review-pipeline/companion/REVIEW.example.md` is provided.
- [x] `tests/test_diy_review.py` passes and `--base HEAD~1 --dry-run` succeeds on `video-buddy`.

## Resolution (2026-12-16)

Implemented diy_review.py, REVIEW.example.md, and unit/dry-run tests.

### Verification
1. ✓ diy_review.py passes unit tests and dry-run against a real video-buddy commit diff — "3 passed in tests/test_diy_review.py, --base HEAD~1 --dry-run emitted valid scoped JSON on video-buddy, pre-commit passed"
