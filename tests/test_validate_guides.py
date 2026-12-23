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


def test_strict_depot_catches_csp_heading_and_a11y_violations(
    tmp_path: Path,
) -> None:
    bad = tmp_path / "bad.html"
    bad.write_text(
        "<!doctype html><html><head><title>10-Second Guide</title>"
        "<style>body{color:red}</style>"
        "<script>alert(1)</script>"
        '<script type="module" src="x.js"></script>'
        "</head>"
        '<body class="gd-page">'
        '<nav><a href="#a">Link</a></nav>'
        '<h1 id="a" style="color:red">What Should You <code>Ship</code>?</h1>'
        '<img src="missing.png">'
        '<button data-set-scene="s1" onclick="go()">Go</button>'
        "</body></html>",
        encoding="utf-8",
    )
    errs = validate_html_pages([bad], strict_depot=True)
    joined = "\n".join(errs)
    assert "forbidden <style>" in joined
    assert "forbidden inline <script>" in joined
    assert 'forbidden type="module"' in joined
    assert 'forbidden inline style=""' in joined
    assert "forbidden inline event handler" in joined
    assert "timing gimmick" in joined
    assert "rhetorical question mark" in joined
    assert "ordinary word wrapped in <code>" in joined
    assert "missing alt attribute" in joined
    assert "missing aria-label" in joined
    assert 'missing type="button"' in joined
    assert "missing aria-pressed" in joined


def test_depot_html_starter_passes_strict_depot_check(tmp_path: Path) -> None:
    guide_dir = tmp_path / "sample-guide"
    guide_dir.mkdir()
    assets_src = ROOT / "docs/guides/assets"
    assets_dst = tmp_path / "assets"
    assets_dst.mkdir()
    for asset in assets_src.iterdir():
        if asset.is_file():
            (assets_dst / asset.name).write_bytes(asset.read_bytes())
    index = tmp_path / "index.html"
    index.write_text("<!doctype html><html><body></body></html>", encoding="utf-8")
    template = (ROOT / "docs/templates/video-guide-depot.html").read_text(
        encoding="utf-8"
    )
    # Replace placeholder title/heading tokens so generic check runs cleanly
    page = guide_dir / "guide.html"
    page.write_text(
        template.replace("{{Topic and scope}}", "Sample guide topic").replace(
            "{{Plain sentence-case noun title}}", "Sample guide topic"
        ),
        encoding="utf-8",
    )
    assert validate_html_pages([page], strict_depot=True) == []


def test_strict_depot_flags_missing_structural_landmarks(tmp_path: Path) -> None:
    page = tmp_path / "missing_landmarks.html"
    page.write_text(
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<title>Plain topic guide</title></head>"
        "<body class='gd-page'>"
        "<nav aria-label='Main'><a href='#top'>Top</a></nav>"
        "<h1 id='top'>Plain topic guide</h1>"
        "<button type='button' data-set-scene='s1' aria-pressed='true'>One</button>"
        "</body></html>",
        encoding="utf-8",
    )
    errs = "\n".join(validate_html_pages([page], strict_depot=True))
    assert "missing .vb-bar" in errs
    assert "missing .gd-subbar" in errs
    assert "missing .gd-hero" in errs
    assert 'without a role="status" live region' in errs
