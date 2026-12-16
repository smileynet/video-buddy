---
id: "73"
title: "Build and test DIY diff-scoped Finder-Verifier review harness"
status: in_progress
blocked_by: []
priority: high
validation_criteria:
  - "diy_review.py passes unit tests and dry-run against a real video-buddy commit diff"
tags: ["diy-oss"]
---
﻿## Problem

Builders who prefer rolling their own PR review instead of paying for Claude Code Review Team/Enterprise need a concrete, vendor-neutral Python harness implementing diff-scoped Finder->Verifier review over `REVIEW.md` with `reviewdog` RDJSON output.

## Acceptance criteria

- [ ] `docs/guides/diy-agent-code-review-pipeline/companion/diy_review.py` extracts scoped diffs, builds Finder+Verifier prompts from `REVIEW.md`, filters false positives/nits/pre-existing findings, and emits `reviewdog` RDJSON (`-f=rdjson`).
- [ ] `docs/guides/diy-agent-code-review-pipeline/companion/REVIEW.example.md` is provided.
- [ ] `tests/test_diy_review.py` passes and `--base HEAD~1 --dry-run` succeeds on `video-buddy`.
