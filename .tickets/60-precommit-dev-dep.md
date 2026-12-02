---
id: "60"
title: "Make pre-commit available from the project environment"
status: open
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
