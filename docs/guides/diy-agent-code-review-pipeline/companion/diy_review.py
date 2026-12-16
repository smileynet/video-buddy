"""Minimal diff-scoped Finder->Verifier PR review harness emitting reviewdog RDJSON."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
DIFF_FILE_RE = re.compile(r"^\+\+\+ b/(.+)$")

FINDER_LENSES: tuple[tuple[str, str], ...] = (
    (
        "invariants_and_logic",
        "Check state invariants, off-by-one/currency math, rollback paths, and silent exception swallowing.",
    ),
    (
        "security_and_boundaries",
        "Check auth/permission checks, secret leaks, path traversal, and untrusted input validation.",
    ),
    (
        "spec_and_tests",
        "Check whether the diff matches its stated intent and covers edge cases with tests.",
    ),
)

RDJSON_SEVERITY = {
    "critical": "ERROR",
    "high": "ERROR",
    "warning": "WARNING",
    "medium": "WARNING",
    "info": "INFO",
    "low": "INFO",
}


@dataclass(frozen=True, slots=True)
class CandidateFinding:
    """Structured finding emitted by a Finder and judged by a Verifier."""

    path: str
    line: int
    severity: str
    message: str
    lens: str = "general"
    verdict: str = "keep"
    reason: str = ""
    pre_existing: bool = False


def parse_changed_lines(diff_text: str) -> dict[str, set[int]]:
    """Map each modified file path to the set of added/changed 1-based line numbers."""
    changed: dict[str, set[int]] = {}
    current_file: str | None = None
    for raw_line in diff_text.splitlines():
        if raw_line.startswith("+++ "):
            match = DIFF_FILE_RE.match(raw_line)
            current_file = match.group(1) if match else None
            if current_file and current_file not in changed:
                changed[current_file] = set()
            continue
        if current_file is None:
            continue
        hunk = HUNK_RE.match(raw_line)
        if hunk:
            start = int(hunk.group(1))
            count = int(hunk.group(2) or "1")
            if count > 0:
                changed[current_file].update(range(start, start + count))
    return changed


def load_review_policy(review_md_path: Path | None) -> str:
    """Load repository REVIEW.md rules when present."""
    if review_md_path and review_md_path.is_file():
        return review_md_path.read_text(encoding="utf-8").strip()
    return "# REVIEW.md (default)\nFlag production bugs, broken invariants, and security gaps. Skip style nits."


def build_finder_prompt(
    lens_name: str,
    lens_goal: str,
    diff_text: str,
    review_policy: str,
) -> str:
    """Build a focused single-lens Finder prompt."""
    return (
        f"You are a focused code review Finder ({lens_name}).\n"
        f"Lens objective: {lens_goal}\n\n"
        "Repository REVIEW.md policy:\n"
        f"{review_policy}\n\n"
        "Inspect ONLY the changed diff below and surrounding context if available.\n"
        'Return JSON: {"findings": [{"path": str, "line": int, '
        '"severity": "high"|"medium"|"nit", "message": str, "lens": str}]}.\n\n'
        f"```diff\n{diff_text}\n```"
    )


def build_verifier_prompt(
    candidates: list[dict[str, Any]],
    diff_text: str,
    review_policy: str,
) -> str:
    """Build a skeptical Verifier prompt that filters false positives and nits."""
    payload = json.dumps(candidates, indent=2)
    return (
        "You are an independent code review Verifier.\n"
        "For each candidate finding below, re-read the referenced file and diff.\n"
        "Reject (verdict='drop') any finding that is:\n"
        "1) factually false,\n"
        "2) a style/formatting nit covered by linters or REVIEW.md Skip rules,\n"
        "3) pre-existing untouched code outside the diff.\n\n"
        f"Repository REVIEW.md policy:\n{review_policy}\n\n"
        f"Candidates:\n{payload}\n\n"
        f"Diff:\n```diff\n{diff_text}\n```\n\n"
        'Return JSON: {"verified": [{"path": str, "line": int, '
        '"severity": str, "message": str, "lens": str, '
        '"verdict": "keep"|"drop", "pre_existing": bool, "reason": str}]}.'
    )


def filter_verified_findings(
    raw_findings: list[dict[str, Any]],
    changed_lines: dict[str, set[int]],
) -> list[CandidateFinding]:
    """Keep only verified, non-nit, non-pre-existing findings inside the scoped diff."""
    kept: list[CandidateFinding] = []
    seen: set[tuple[str, int, str]] = set()
    for item in raw_findings:
        verdict = str(item.get("verdict", "keep")).lower()
        severity = str(item.get("severity", "medium")).lower()
        pre_existing = bool(item.get("pre_existing", False))
        path = str(item.get("path", "")).strip()
        line = int(item.get("line", 0) or 0)
        message = str(item.get("message", "")).strip()
        if verdict != "keep" or severity == "nit" or pre_existing:
            continue
        if not path or not message:
            continue
        allowed_lines = changed_lines.get(path)
        if allowed_lines is None:
            continue
        if line > 0 and allowed_lines and line not in allowed_lines:
            continue
        dedupe_key = (path, line, message)
        if dedupe_key in seen:
            continue
        seen.add(dedupe_key)
        kept.append(
            CandidateFinding(
                path=path,
                line=max(1, line),
                severity=severity,
                message=message,
                lens=str(item.get("lens", "general")),
                verdict=verdict,
                reason=str(item.get("reason", "")),
                pre_existing=pre_existing,
            )
        )
    return kept


def to_rdjson(
    findings: list[CandidateFinding],
    *,
    source_name: str = "diy-finder-verifier",
) -> dict[str, Any]:
    """Convert verified findings into reviewdog DiagnosticResult RDJSON."""
    diagnostics = [
        {
            "message": f"[{f.lens}] {f.message}",
            "location": {
                "path": f.path,
                "range": {"start": {"line": f.line, "column": 1}},
            },
            "severity": RDJSON_SEVERITY.get(f.severity, "WARNING"),
        }
        for f in findings
    ]
    return {"source": {"name": source_name}, "diagnostics": diagnostics}


def run_git_diff(base_ref: str, repo_root: Path) -> str:
    """Capture unified diff with zero context bloat on line numbers."""
    proc = subprocess.run(
        ["git", "diff", "--unified=3", f"{base_ref}..HEAD"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return proc.stdout


def invoke_json_command(cmd: str, prompt: str, cwd: Path) -> dict[str, Any]:
    """Run an external CLI command receiving prompt on stdin and returning JSON on stdout."""
    proc = subprocess.run(
        cmd,
        cwd=cwd,
        input=prompt,
        shell=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return json.loads(proc.stdout)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base", default="HEAD~1", help="Git base ref (default: HEAD~1)"
    )
    parser.add_argument("--repo", type=Path, default=Path("."), help="Repository root")
    parser.add_argument(
        "--review-md", type=Path, default=Path("REVIEW.md"), help="Path to REVIEW.md"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print scoped files, line counts, and prompts without calling an LLM",
    )
    parser.add_argument(
        "--mock-findings",
        type=Path,
        default=None,
        help="Optional JSON file with candidate/verifier findings to filter into RDJSON",
    )
    parser.add_argument(
        "--finder-cmd",
        default=None,
        help="Shell command reading Finder prompt on stdin and printing JSON findings",
    )
    parser.add_argument(
        "--verifier-cmd",
        default=None,
        help="Shell command reading Verifier prompt on stdin and printing JSON verified list",
    )
    args = parser.parse_args(argv)

    repo_root = args.repo.resolve()
    review_path = (
        args.review_md if args.review_md.is_absolute() else repo_root / args.review_md
    )
    policy = load_review_policy(review_path)
    diff_text = run_git_diff(args.base, repo_root)
    changed_lines = parse_changed_lines(diff_text)

    if args.dry_run:
        summary = {
            "base": args.base,
            "changed_files": {k: sorted(v) for k, v in changed_lines.items()},
            "finder_lenses": [name for name, _ in FINDER_LENSES],
            "review_md_loaded": review_path.is_file(),
        }
        print(json.dumps(summary, indent=2))
        return 0

    if args.mock_findings:
        raw = json.loads(args.mock_findings.read_text(encoding="utf-8"))
        items = raw.get("verified", raw.get("findings", []))
    elif args.finder_cmd and args.verifier_cmd:
        candidates: list[dict[str, Any]] = []
        for lens_name, lens_goal in FINDER_LENSES:
            prompt = build_finder_prompt(lens_name, lens_goal, diff_text, policy)
            out = invoke_json_command(args.finder_cmd, prompt, repo_root)
            candidates.extend(out.get("findings", []))
        v_prompt = build_verifier_prompt(candidates, diff_text, policy)
        v_out = invoke_json_command(args.verifier_cmd, v_prompt, repo_root)
        items = v_out.get("verified", [])
    else:
        print(
            "Provide --dry-run, --mock-findings, or both --finder-cmd and --verifier-cmd.",
            file=sys.stderr,
        )
        return 2

    verified = filter_verified_findings(items, changed_lines)
    print(json.dumps(to_rdjson(verified), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
