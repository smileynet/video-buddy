---
id: "66"
title: "Raise requires-python to 3.11"
status: done
blocked_by: ["57"]
priority: low
validation_criteria:
  - "uv lock --check passes with no Python 3.10-only lock entries"
  - "tkt validate exits 0"
tags: ["pipeline"]
---
# Raise requires-python to 3.11

## Problem

yt-dlp 2026.11.23 dropped Python 3.10, so the universal lock carries a separate 3.10 fork (older yt-dlp, onnxruntime 1.23.2, coloredlogs, humanfriendly, pyreadline3). Nobody runs 3.10 here (mise installs 3.12). Intent source: environment proposal accepted 2026-12-03 (order item 6).

## What to build

Set `requires-python = ">=3.11"`, relock, and check the remote worker hosts' Pythons still qualify.

## Acceptance criteria

- [x] The lock has no Python 3.10-only entries; the diff otherwise changes nothing (`uv lock --check` passes).
- [x] Configured remote backends' Python versions recorded as ≥ 3.11 (or the ticket notes which need upgrading).
- [x] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).

## Resolution (2026-12-04)

requires-python raised to >=3.11 (README updated); relocked. Only backend configured is local (Python 3.12.16); no remote hosts to upgrade.

### Verification
1. ✓ uv lock --check passes with no Python 3.10-only lock entries — "uv lock --check: Resolved 106 packages (was 119); uv.lock has 0 python_full_version < '3.11' markers; exports for base, dev, gpu-ocr+dev and ocr-cpu evaluated on Linux for Python 3.11/3.12/3.13 show no package differences vs HEAD. Scratch venv on Python 3.11.18: pytest 120 passed; pre-commit on changed files passed."
2. ✓ tkt validate exits 0 — "tkt validate status pass after close."
