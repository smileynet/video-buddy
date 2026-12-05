---
id: "60"
title: "Make pre-commit available from the project environment"
status: done
blocked_by: []
priority: low
validation_criteria:
  - "uv run pre-commit --version succeeds after uv sync"
  - "tkt validate exits 0"
tags: ["pipeline"]
---
# Make pre-commit available from the project environment

## Problem

AGENTS.md requires `pre-commit` on changed files, but it is not installed in the project venv; builders ran it via `uv tool run pre-commit`.

Found during: building the four animation guides on 2026-12-02 (`docs/guides/ai-2d-dialogue-scenes/`, `ai-animation-ready-stills/`, `animation-principles-for-ai/`, `blender-2-5d-projection/`); all four builders hit this. Intent source: user request on 2026-12-02 to file the pipeline fixes as tickets.

## What to build

`uv run pre-commit run --files <paths>` works from a fresh `uv sync`.

## Acceptance criteria

- [x] pre-commit is a dev dependency (or AGENTS.md documents the supported invocation) and a fresh sync can run it.
- [x] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).

## Note — 2026-12-03

By: anonymous

<!-- tkt-note:v1 1894385-1796313135633727732 -->
The accepted environment proposal (docs/agents/research/ml-environment-proposal-2026-12.md) recommends documenting `uv tool run pre-commit run --files ...` in AGENTS.md rather than adding pre-commit to the lock. Separate fix: the pre-commit ruff hook rev (v0.13.0) lags the locked ruff (0.15.13).

## Resolution (2026-12-05)

pre-commit 4.7.0 added to the dev extra (lock adds pre-commit and 6 deps; packaging 26.2 -> 26.4 for virtualenv). AGENTS.md documents uv run pre-commit run --files. Separately aligned the ruff hook rev v0.13.0 -> v0.15.13 to match the lock and reformatted the 7 files that differed (style commit).

### Verification
1. ✓ uv run pre-commit --version succeeds after uv sync — "uv sync --frozen --extra gpu-ocr --extra dev then uv run --frozen pre-commit --version: pre-commit 4.7.0. uv lock --check: Resolved 113 packages. pre-commit run on all changed files: all hooks Passed (ruff check/format included); pytest 120 passed; GPU torch 2.12 still present in .venv."
2. ✓ tkt validate exits 0 — "tkt validate pass."
