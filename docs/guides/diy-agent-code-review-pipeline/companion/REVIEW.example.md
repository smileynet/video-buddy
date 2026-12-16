# REVIEW.md (Starter Template)

Keep generation instructions in `CLAUDE.md` / `AGENTS.md`. Keep review-only invariants and noise exclusions here, and merge this file to your default branch.

## Flag as important

- State/invariant violations (for example, updating primary records without updating dependent caches or indexes).
- Missing authorization checks, unvalidated inputs, or secret/token leakage in logs or command flags.
- Currency/unit assumptions (for example, multiplying zero-decimal currencies such as JPY by `100`).
- New APIs or state transitions lacking a test or rollback path.

## Skip (handled elsewhere)

- Formatting, import sorting, and line length (handled by `ruff` / `prettier` / `pre-commit`).
- Generated output directories (for example, `src/gen/`, `dist/`, `vendor/`).
