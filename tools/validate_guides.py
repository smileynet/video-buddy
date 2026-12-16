"""Static validator for Video Buddy HTML learning guides and provenance manifests."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

VOID_TAGS = frozenset(
    {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }
)
SKIP_TEXT_TAGS = frozenset({"code", "pre", "script", "style"})
RAW_MD_PATTERN = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|^#{1,6}\s)", re.MULTILINE)


class GuideHTMLValidator(HTMLParser):
    """Parse an HTML page and collect element IDs, links, images, and raw Markdown leaks."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.ids: set[str] = set()
        self.links: list[str] = []
        self.images: list[str] = []
        self.leaks: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if elem_id := attr_map.get("id"):
            self.ids.add(elem_id)
        if tag in SKIP_TEXT_TAGS:
            self._skip_depth += 1
        if tag not in VOID_TAGS:
            self.stack.append(tag)
        if tag == "a" and (href := attr_map.get("href")):
            self.links.append(href)
        if tag == "img" and (src := attr_map.get("src")):
            self.images.append(src)

    def handle_endtag(self, tag: str) -> None:
        if tag in SKIP_TEXT_TAGS and self._skip_depth > 0:
            self._skip_depth -= 1
        if tag in VOID_TAGS:
            return
        if not self.stack or self.stack[-1] != tag:
            tail = self.stack[-4:]
            raise ValueError(f"Unbalanced closing tag </{tag}>; open tail={tail}")
        self.stack.pop()

    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0 and RAW_MD_PATTERN.search(data):
            self.leaks.append(data.strip()[:100])


def parse_html_file(path: Path) -> GuideHTMLValidator:
    """Parse an HTML file and assert balanced tags and zero raw Markdown leaks."""
    parser = GuideHTMLValidator()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    if parser.stack:
        raise ValueError(f"{path}: unclosed HTML tags {parser.stack}")
    if parser.leaks:
        raise ValueError(f"{path}: raw Markdown leak(s): {parser.leaks}")
    return parser


def validate_html_pages(pages: list[Path]) -> list[str]:
    """Validate HTML structure, relative images, links, and fragment anchors."""
    errors: list[str] = []
    parsed: dict[Path, GuideHTMLValidator] = {}

    for page in pages:
        try:
            parsed[page.resolve()] = parse_html_file(page)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{page}: {exc}")

    for page in pages:
        resolved = page.resolve()
        if resolved not in parsed:
            continue
        parser = parsed[resolved]
        for src in parser.images:
            if src.startswith(("http://", "https://", "data:")):
                continue
            target = (page.parent / src).resolve()
            if not target.is_file():
                errors.append(f"{page}: missing image {src!r}")

        for href in parser.links:
            if href.startswith(("http://", "https://", "mailto:")):
                continue
            if href.startswith("#"):
                frag = href[1:]
                if frag not in parser.ids:
                    errors.append(f"{page}: missing local anchor #{frag}")
                continue
            path_part, _, frag = href.partition("#")
            path_part, _, _query = path_part.partition("?")
            target = (page.parent / path_part).resolve()
            if not target.is_file():
                errors.append(f"{page}: missing relative link {href!r}")
                continue
            if frag:
                if target not in parsed:
                    try:
                        parsed[target] = parse_html_file(target)
                    except Exception as exc:  # noqa: BLE001
                        errors.append(f"{target}: {exc}")
                        continue
                if frag not in parsed[target].ids:
                    errors.append(f"{page}: missing cross-page anchor {href!r}")
    return errors


def validate_provenance_files(
    provenance_files: list[Path],
    *,
    intermediates_dir: Path | None = None,
) -> list[str]:
    """Validate provenance.json schema, evidence byte/SHA-256 hashes, and optional source hashes."""
    errors: list[str] = []
    for prov_path in provenance_files:
        try:
            data = json.loads(prov_path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{prov_path}: invalid JSON: {exc}")
            continue

        for entry in data.get("files", []):
            rel_path = entry.get("path", "")
            file_path = prov_path.parent / rel_path
            if not file_path.is_file():
                errors.append(f"{prov_path}: missing file {rel_path!r}")
                continue
            raw = file_path.read_bytes()
            if "bytes" in entry and len(raw) != entry["bytes"]:
                errors.append(
                    f"{prov_path}: byte length mismatch for {rel_path} "
                    f"(expected {entry['bytes']}, got {len(raw)})"
                )
            if "sha256" in entry:
                digest = hashlib.sha256(raw).hexdigest()
                if digest != entry["sha256"]:
                    errors.append(
                        f"{prov_path}: sha256 mismatch for {rel_path} "
                        f"(expected {entry['sha256']}, got {digest})"
                    )

        if intermediates_dir and intermediates_dir.is_dir():
            for src in data.get("sources", []):
                vid = src.get("video_id")
                if not vid:
                    continue
                for field, prefix in (
                    ("source_json_sha256", "video_"),
                    ("transcript_json_sha256", "transcript_"),
                ):
                    expected = src.get(field)
                    candidate = intermediates_dir / f"{prefix}{vid}.json"
                    if expected and candidate.is_file():
                        digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
                        if digest != expected:
                            errors.append(
                                f"{prov_path}: {field} mismatch for {vid} "
                                f"(expected {expected}, got {digest})"
                            )
    return errors


def discover_guides_and_provenance(guides_root: Path) -> tuple[list[Path], list[Path]]:
    """Discover all guide HTML files and provenance.json files under docs/guides."""
    html_pages = sorted(
        p
        for p in guides_root.rglob("*.html")
        if p.name in {"guide.html", "index.html"} and "companion" not in p.parts
    )
    provenance_files = sorted(guides_root.glob("*/provenance.json"))
    return html_pages, provenance_files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--guides-root",
        type=Path,
        default=Path("docs/guides"),
        help="Root directory containing learning guides (default: docs/guides)",
    )
    parser.add_argument(
        "--pages",
        nargs="*",
        type=Path,
        default=None,
        help="Optional explicit HTML paths to check instead of scanning all guides",
    )
    parser.add_argument(
        "--provenance",
        nargs="*",
        type=Path,
        default=None,
        help="Optional explicit provenance.json paths to check",
    )
    parser.add_argument(
        "--intermediates-dir",
        type=Path,
        default=Path("vb-workspace/intermediates"),
        help="Optional workspace intermediates dir for source/transcript hash checks",
    )
    args = parser.parse_args(argv)

    discovered_pages, discovered_prov = discover_guides_and_provenance(args.guides_root)
    pages = args.pages if args.pages is not None else discovered_pages
    provenance = args.provenance if args.provenance is not None else discovered_prov

    errors = validate_html_pages(pages)
    errors.extend(
        validate_provenance_files(provenance, intermediates_dir=args.intermediates_dir)
    )

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(
        f"OK: validated {len(pages)} HTML page(s) and {len(provenance)} provenance file(s)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
