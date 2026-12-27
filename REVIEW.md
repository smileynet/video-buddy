# Repository Code Review Policy (`REVIEW.md`)

This file governs automated and human PR/diff reviews. General build and workflow rules belong in `AGENTS.md`.

## Flag as important

1. **Compute backend isolation:** Reject any hardcoded machine names, user paths, or backend priorities in `src/video_buddy/` (backend selection must stay config-driven via `[[compute]]` entries).
2. **Dependency lock safety:** Flag additions to `pyproject.toml` or `uv.lock` that introduce conflicting `torch` or `huggingface-hub` pins (isolated ML engines belong in separate worker projects).
3. **Credential hygiene:** Flag any code or test that logs, prints, commits, or passes `.env.local` secret values in command arguments, JSON output, or tracked docs.
4. **CLI JSON contract:** Any new or modified `--json` CLI subcommand must emit machine-readable JSON on stdout without mixing unstructured prose into the JSON stream.
5. **Learning guide & provenance integrity:** Changes under `docs/guides/` must parse as valid HTML, contain zero raw Markdown leaks outside `<code>`/`<pre>`/`<script>`/`<style>`, resolve every relative link/`#fragment`/`<img>` asset, and match `provenance.json` file byte counts and SHA-256 hashes (run `uv run python tools/validate_guides.py`). HTML guide or `docs/guides/assets/` changes must also pass `node tools/review_guides_pw.mjs` with desktop (`1440×900`) and mobile (`375×812`) PNG inspection (or explicitly record why browser inspection was unavailable) and refreshed `provenance.json` hashes after final visual fixes.
6. **Exception & path safety:** Flag silent `except` blocks that swallow errors without logging/raising and unvalidated path joins that escape the configured `Workspace`.

## Skip (handled elsewhere)

- Formatting, import order, and lint rules enforced by `ruff` and `.pre-commit-config.yaml`.
- Secret scanning handled by `gitleaks` in `.pre-commit-config.yaml`.
- Local ignored artifacts under `vb-workspace/`, `.references/`, `.scratch/`, and binary JPEG evidence frames under `docs/guides/*/evidence/` (validate hashes only).
