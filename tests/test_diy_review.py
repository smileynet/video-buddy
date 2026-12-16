from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPANION_DIR = ROOT / "docs/guides/diy-agent-code-review-pipeline/companion"
sys.path.insert(0, str(COMPANION_DIR))

import diy_review  # noqa: E402

SAMPLE_DIFF = """\
diff --git a/src/checkout.py b/src/checkout.py
--- a/src/checkout.py
+++ b/src/checkout.py
@@ -10,2 +10,3 @@ def total_cents(price: int, currency: str) -> int:
-    return price * 100
+    if currency == "JPY":
+        return price * 100
+    return price * 100
"""


def test_parse_changed_lines_scopes_to_hunk_lines() -> None:
    changed = diy_review.parse_changed_lines(SAMPLE_DIFF)
    assert changed == {"src/checkout.py": {10, 11, 12}}


def test_filter_verified_findings_drops_nits_preexisting_and_out_of_diff() -> None:
    changed = diy_review.parse_changed_lines(SAMPLE_DIFF)
    raw = [
        {
            "path": "src/checkout.py",
            "line": 11,
            "severity": "high",
            "lens": "invariants_and_logic",
            "message": "JPY has no minor units; multiplying by 100 overcharges 100x.",
            "verdict": "keep",
            "pre_existing": False,
        },
        {
            "path": "src/checkout.py",
            "line": 11,
            "severity": "high",
            "lens": "invariants_and_logic",
            "message": "JPY has no minor units; multiplying by 100 overcharges 100x.",
            "verdict": "keep",
            "pre_existing": False,
        },
        {
            "path": "src/checkout.py",
            "line": 12,
            "severity": "nit",
            "message": "Prefer single quotes.",
            "verdict": "keep",
        },
        {
            "path": "src/checkout.py",
            "line": 10,
            "severity": "medium",
            "message": "Old untouched issue.",
            "verdict": "keep",
            "pre_existing": True,
        },
        {
            "path": "src/checkout.py",
            "line": 42,
            "severity": "high",
            "message": "Line 42 was not touched in this round.",
            "verdict": "keep",
        },
        {
            "path": "src/checkout.py",
            "line": 11,
            "severity": "high",
            "message": "Hallucinated claim rejected by verifier.",
            "verdict": "drop",
        },
    ]
    kept = diy_review.filter_verified_findings(raw, changed)
    assert len(kept) == 1
    assert kept[0].line == 11
    rdjson = diy_review.to_rdjson(kept)
    assert rdjson["source"]["name"] == "diy-finder-verifier"
    assert len(rdjson["diagnostics"]) == 1
    assert rdjson["diagnostics"][0]["severity"] == "ERROR"
    assert rdjson["diagnostics"][0]["location"]["range"]["start"]["line"] == 11


def test_diy_review_dry_run_on_repo(capsys) -> None:
    rc = diy_review.main(["--base", "HEAD~1", "--dry-run"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["review_md_loaded"] is True
    assert "invariants_and_logic" in payload["finder_lenses"]
