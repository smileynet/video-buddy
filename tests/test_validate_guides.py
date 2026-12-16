from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from validate_guides import (  # noqa: E402
    validate_html_pages,
    validate_provenance_files,
)


def test_validate_html_pages_catches_raw_markdown_and_broken_anchor(
    tmp_path: Path,
) -> None:
    page = tmp_path / "guide.html"
    page.write_text(
        "<!doctype html><html><body><p>**bold leak**</p>"
        '<a href="#missing">bad</a></body></html>',
        encoding="utf-8",
    )
    errors = validate_html_pages([page])
    assert any("raw Markdown leak" in err for err in errors)

    clean_leak = tmp_path / "anchor.html"
    clean_leak.write_text(
        '<!doctype html><html><body><a href="#missing">bad</a></body></html>',
        encoding="utf-8",
    )
    errors_anchor = validate_html_pages([clean_leak])
    assert any("missing local anchor #missing" in err for err in errors_anchor)


def test_validate_html_pages_allows_code_blocks_and_valid_links(
    tmp_path: Path,
) -> None:
    img = tmp_path / "shot.jpg"
    img.write_bytes(b"fake-jpg")
    page = tmp_path / "guide.html"
    page.write_text(
        "<!doctype html><html><body>"
        '<h1 id="top">Title</h1>'
        "<pre><code>**inside code** `backticks`</code></pre>"
        '<img src="shot.jpg" alt="ok">'
        '<a href="#top">back</a>'
        "</body></html>",
        encoding="utf-8",
    )
    assert validate_html_pages([page]) == []


def test_validate_provenance_checks_sha256_and_bytes(tmp_path: Path) -> None:
    asset = tmp_path / "ev.jpg"
    payload = b"evidence-bytes"
    asset.write_bytes(payload)
    good_prov = tmp_path / "provenance.json"
    good_prov.write_text(
        json.dumps(
            {
                "files": [
                    {
                        "path": "ev.jpg",
                        "bytes": len(payload),
                        "sha256": hashlib.sha256(payload).hexdigest(),
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    assert validate_provenance_files([good_prov]) == []

    bad_prov = tmp_path / "bad_provenance.json"
    bad_prov.write_text(
        json.dumps({"files": [{"path": "ev.jpg", "bytes": 999, "sha256": "deadbeef"}]}),
        encoding="utf-8",
    )
    errs = validate_provenance_files([bad_prov])
    assert len(errs) == 2


def test_existing_diy_and_recent_guides_pass_validator() -> None:
    pages = [
        ROOT / "docs/guides/index.html",
        ROOT / "docs/guides/agent-code-review-and-invariants/guide.html",
        ROOT / "docs/guides/spatial-3d-from-photos-and-plans/guide.html",
        ROOT / "docs/guides/threejs-greybox-ai-video/guide.html",
    ]
    provenances = [
        ROOT / "docs/guides/agent-code-review-and-invariants/provenance.json",
        ROOT / "docs/guides/spatial-3d-from-photos-and-plans/provenance.json",
        ROOT / "docs/guides/threejs-greybox-ai-video/provenance.json",
    ]
    assert validate_html_pages(pages) == []
    assert validate_provenance_files(provenances) == []
