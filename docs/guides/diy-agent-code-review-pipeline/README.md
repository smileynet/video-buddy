# DIY Agent Code Review Pipeline (`REVIEW.md` + `diy_review.py` → `reviewdog` RDJSON)

Step-by-step Body B implementation walkthrough pairing deterministic pre-commit / invariant gates (`pre-commit`, `ast-grep`, `Opengrep`, `tach`, `Hypothesis`) with a stdlib-only diff-scoped Finder→Verifier review harness emitting `reviewdog` RDJSON.

## Files

- [`guide.html`](guide.html) — Self-contained dark-blue Body B walkthrough.
- [`companion/diy_review.py`](companion/diy_review.py) — Diff-scoped Finder→Verifier harness (`--dry-run`, `--mock-findings`, `--finder-cmd`, `--verifier-cmd`).
- [`companion/REVIEW.example.md`](companion/REVIEW.example.md) — Minimal default-branch `REVIEW.md` starter policy.
- [`provenance.json`](provenance.json) — Open-source research references and local test/dry-run verification ledger.

## Verification

```powershell
uv run pytest tests/test_diy_review.py tests/test_invariants.py tests/test_validate_guides.py
uv run python docs/guides/diy-agent-code-review-pipeline/companion/diy_review.py --base HEAD~1 --dry-run
uv run python tools/validate_guides.py --pages docs/guides/diy-agent-code-review-pipeline/guide.html --provenance docs/guides/diy-agent-code-review-pipeline/provenance.json
```
