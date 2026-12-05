---
id: "60"
title: "Make pre-commit available from the project environment"
status: in_progress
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

- [ ] pre-commit is a dev dependency (or AGENTS.md documents the supported invocation) and a fresh sync can run it.
- [ ] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).

## Note — 2026-12-03

By: anonymous

<!-- tkt-note:v1 1894385-1796313135633727732 -->
The accepted environment proposal (docs/agents/research/ml-environment-proposal-2026-12.md) recommends documenting `uv tool run pre-commit run --files ...` in AGENTS.md rather than adding pre-commit to the lock. Separate fix: the pre-commit ruff hook rev (v0.13.0) lags the locked ruff (0.15.13).
