---
id: "57"
title: "Restore YouTube downloads by bumping the locked yt-dlp"
status: in_progress
blocked_by: []
priority: high
validation_criteria:
  - "real ingest of one YouTube URL succeeds without --with"
  - "tkt validate exits 0"
tags: ["pipeline"]
---
# Restore YouTube downloads by bumping the locked yt-dlp

## Problem

The locked yt-dlp (2026.03.17 in `uv.lock`) now gets HTTP 403 from YouTube. `uv run` without `--frozen` under uv 0.13.10 also re-resolves the whole lock (revision 3 → 5), so builders used `uv run --frozen --with "yt-dlp[default]>=2026.11"` as a per-run override. AGENTS.md notes 403s usually mean yt-dlp needs updating.

Found during: building the four animation guides on 2026-12-02 (`docs/guides/ai-2d-dialogue-scenes/`, `ai-animation-ready-stills/`, `animation-principles-for-ai/`, `blender-2-5d-projection/`); all four builders hit this. Intent source: user request on 2026-12-02 to file the pipeline fixes as tickets.

## What to build

`uv run video-buddy ingest <youtube-url>` downloads audio/video with the project lock alone, with no per-run `--with` override.

## Acceptance criteria

- [ ] `uv.lock` pins a yt-dlp release that downloads a current YouTube video (record version and test URL).
- [ ] Only the yt-dlp entry (and its required deps) changes in the lock diff; no unrelated re-resolution.
- [ ] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).

## Proposal (2026-12-02, after two adversarial review passes; awaiting user decision)

Finding: `uv.lock` has been stale since 943f0dd. The `whisperx` extra was never locked, so `uv lock --upgrade-package yt-dlp` also resolves whisperx. Because uv resolves universally, whisperx's pins (torch 2.8, transformers 4.57 → huggingface-hub 0.36, tokenizers 0.22) would then apply to every install. The local `.venv` is already off-lock: it has torch 2.8 / triton 3.4, where the lock pins torch 2.12 cu13.

Recommended:
1. Add `[tool.uv] conflicts = [[{ extra = "whisperx" }, { extra = "gpu-ocr" }]]` to pyproject, then run `uv lock --upgrade-package yt-dlp`. Measured twice (author and critic): on Python 3.11–3.13, the base, dev, gpu-ocr+dev and ocr-cpu exports change only yt-dlp (2026.3.17 → 2026.11.23). The only other changes are Python 3.10-only markers. `uv lock --check` passes. Cost: whisperx and EasyOCR cannot share one environment, and `--all-extras` errors. Document this in AGENTS.md, README and ADR 0010, and fix ADR 0010's non-existent `--extra whisper` in the same edit.
2. Verify in a separate environment first: `UV_PROJECT_ENVIRONMENT=<scratch>/venv-gpuocr uv sync --frozen --extra gpu-ocr --extra dev`. Then run pytest, a real `fetch` of G2EGrci6E6A without `--with`, `frames` with EasyOCR on, and a short `transcribe`, each as its own command with `--backend local`. Only after that passes, re-sync the real `.venv`; an exact sync removes the working torch 2.8 cu12 stack, and no lock reproduces it.
3. Drift guard: make `uv lock --check && uv run --frozen pytest -q` the project's one speed-mode `check` command, and document `uv run --locked` in AGENTS.md. Do not put `UV_LOCKED` in the mise env: an empty value fails to parse, it collides with UV_FROZEN, and it blocks `uv add`.
4. Fallback if the cu13 stack fails on this machine: a full relock (A), which gives gpu-ocr the proven torch 2.8 cu12 stack but caps HF at 0.36 for everyone; or move whisperx into an isolated worker (D), like crisperwhisper_worker.py.
5. User environment, the user's choice: add `uv = "0.13.10"` to ~/.config/mise/config.toml. A project mise.toml would need `mise trust` in every new worktree.
6. Ticket 60: document `uv tool run pre-commit run --files ...` (no lock change); the pre-commit ruff rev (v0.13.0) vs locked ruff (0.15.13) skew is a separate fix.
Follow-ups: raise `requires-python` to >=3.11 (yt-dlp 2026.11.23 dropped 3.10); decide on D.

## Update (2026-12-02, later): superseded by the environment proposal

See `docs/agents/research/ml-environment-proposal-2026-12.md`. Dropping the unused `whisperx` extra (WhisperX moves to its own `workers/whisperx/` uv project, if built) lets `uv lock --upgrade-package yt-dlp` change only yt-dlp on Python 3.11 and later, in a 201-line lock diff. No `conflicts` declaration is needed. The separate-venv GPU smoke test still applies. Awaiting the user's decision.
