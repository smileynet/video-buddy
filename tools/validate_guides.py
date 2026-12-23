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
HEADING_TAGS = frozenset({"h1", "h2", "h3", "h4"})
INTERACTIVE_DATA_ATTRS = frozenset(
    {"data-set-scene", "data-hub-filter", "data-ba-view"}
)
RAW_MD_PATTERN = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|^#{1,6}\s)", re.MULTILINE)
BANNED_HEADING_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("timing gimmick", re.compile(r"\b10-second\b", re.IGNORECASE)),
    ("editorial qualifier", re.compile(r"\bwithout burning\b", re.IGNORECASE)),
    ("hype qualifier", re.compile(r"\bactually ship\b", re.IGNORECASE)),
    ("hype qualifier", re.compile(r"\bdisgustingly good\b", re.IGNORECASE)),
    ("clickbait phrase", re.compile(r"\bsecret workflow\b", re.IGNORECASE)),
    ("clickbait phrase", re.compile(r"\bnew ai video meta\b", re.IGNORECASE)),
    (
        "imperative pitch slogan",
        re.compile(r"\bpick\b[^.!?]{1,40}\.\s*see\b", re.IGNORECASE),
    ),
)
_CODE_TOKEN_RE = re.compile(r"[./_:=-]|^--")


class GuideHTMLValidator(HTMLParser):
    """Parse an HTML page and collect IDs, links, assets, leaks, and Depot lint data."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.ids: set[str] = set()
        self.links: list[str] = []
        self.images: list[str] = []
        self.stylesheets: list[str] = []
        self.script_srcs: list[str] = []
        self.leaks: list[str] = []
        self._skip_depth = 0

        # Depot strict-mode inspection records
        self.is_depot_styled = False
        self.style_tag_count = 0
        self.inline_script_count = 0
        self.module_script_count = 0
        self.non_deferred_script_srcs: list[str] = []
        self.inline_style_attrs: list[str] = []
        self.event_handler_attrs: list[str] = []
        self.img_missing_alt: list[str] = []
        self.nav_missing_label = 0
        self.buttons_missing_type: list[str] = []
        self.buttons_missing_aria_pressed: list[str] = []
        self.has_vb_bar = False
        self.has_gd_subbar = False
        self.has_gd_hero = False
        self.has_status_live_region = False
        self.has_interactive_controls = False
        self.headings: list[tuple[str, str]] = []
        self.heading_codes: list[tuple[str, str]] = []
        self._active_title_or_heading: str | None = None
        self._heading_buf: list[str] = []
        self._in_heading_code = False
        self._heading_code_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): v for k, v in attrs}
        if elem_id := attr_map.get("id"):
            self.ids.add(elem_id)

        class_tokens = set((attr_map.get("class") or "").split())
        if tag == "body" and "gd-page" in class_tokens:
            self.is_depot_styled = True
        if "vb-bar" in class_tokens:
            self.has_vb_bar = True
        if "gd-subbar" in class_tokens:
            self.has_gd_subbar = True
        if "gd-hero" in class_tokens:
            self.has_gd_hero = True
        if (attr_map.get("role") or "").strip().lower() == "status":
            self.has_status_live_region = True

        if tag == "style":
            self.style_tag_count += 1

        if tag == "script":
            src = attr_map.get("src")
            script_type = (attr_map.get("type") or "").strip().lower()
            if script_type == "module":
                self.module_script_count += 1
            if src:
                self.script_srcs.append(src)
                if "defer" not in attr_map:
                    self.non_deferred_script_srcs.append(src)
            else:
                self.inline_script_count += 1

        if tag == "link":
            rel = (attr_map.get("rel") or "").lower()
            href = attr_map.get("href")
            if href and "stylesheet" in rel.split():
                self.stylesheets.append(href)
                if "assets/theme.css" in href.replace("\\", "/"):
                    self.is_depot_styled = True

        if "style" in attr_map:
            self.inline_style_attrs.append(tag)
        for key in attr_map:
            if key.startswith("on") and len(key) > 2:
                self.event_handler_attrs.append(f"{tag}[{key}]")

        if tag == "img":
            src = attr_map.get("src") or ""
            if src:
                self.images.append(src)
            if "alt" not in attr_map:
                self.img_missing_alt.append(src or "<img without src>")

        if tag == "nav" and not (
            attr_map.get("aria-label") or attr_map.get("aria-labelledby")
        ):
            self.nav_missing_label += 1

        if tag == "button" and (INTERACTIVE_DATA_ATTRS & set(attr_map)):
            self.has_interactive_controls = True
            marker = next(iter(sorted(INTERACTIVE_DATA_ATTRS & set(attr_map))))
            if (attr_map.get("type") or "").lower() != "button":
                self.buttons_missing_type.append(marker)
            if "aria-pressed" not in attr_map:
                self.buttons_missing_aria_pressed.append(marker)

        if tag in HEADING_TAGS or tag == "title":
            self._active_title_or_heading = tag
            self._heading_buf = []
        if tag == "code" and self._active_title_or_heading in HEADING_TAGS:
            self._in_heading_code = True
            self._heading_code_buf = []

        if tag in SKIP_TEXT_TAGS:
            self._skip_depth += 1
        if tag not in VOID_TAGS:
            self.stack.append(tag)
        if tag == "a" and (href := attr_map.get("href")):
            self.links.append(href)

    def handle_endtag(self, tag: str) -> None:
        if tag == "code" and self._in_heading_code:
            code_text = " ".join("".join(self._heading_code_buf).split())
            if self._active_title_or_heading:
                self.heading_codes.append((self._active_title_or_heading, code_text))
            self._in_heading_code = False
            self._heading_code_buf = []

        if tag == self._active_title_or_heading:
            text = " ".join("".join(self._heading_buf).split())
            self.headings.append((tag, text))
            self._active_title_or_heading = None
            self._heading_buf = []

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
        if self._active_title_or_heading is not None:
            self._heading_buf.append(data)
        if self._in_heading_code:
            self._heading_code_buf.append(data)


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


def _check_local_asset(page: Path, ref: str, kind: str, errors: list[str]) -> None:
    if ref.startswith(("http://", "https://", "data:")):
        return
    clean_ref = ref.partition("#")[0].partition("?")[0]
    if not clean_ref:
        return
    target = (page.parent / clean_ref).resolve()
    if not target.is_file():
        errors.append(f"{page}: missing {kind} {ref!r}")


def _check_depot_parser(page: Path, parser: GuideHTMLValidator) -> list[str]:
    errors: list[str] = []
    if parser.style_tag_count:
        errors.append(
            f"{page}: [depot] forbidden <style> tag(s) ({parser.style_tag_count}); use external CSS"
        )
    if parser.inline_script_count:
        errors.append(
            f"{page}: [depot] forbidden inline <script> tag(s) ({parser.inline_script_count}); use deferred external JS"
        )
    if parser.module_script_count:
        errors.append(
            f'{page}: [depot] forbidden type="module" script(s) ({parser.module_script_count}); use classic deferred JS'
        )
    for src in parser.non_deferred_script_srcs:
        errors.append(f"{page}: [depot] script {src!r} missing defer attribute")
    if parser.inline_style_attrs:
        errors.append(
            f'{page}: [depot] forbidden inline style="" attribute(s) on {sorted(set(parser.inline_style_attrs))}'
        )
    if parser.event_handler_attrs:
        errors.append(
            f"{page}: [depot] forbidden inline event handler(s): {sorted(set(parser.event_handler_attrs))}"
        )

    for tag, text in parser.headings:
        for reason, pattern in BANNED_HEADING_PATTERNS:
            if pattern.search(text):
                errors.append(f"{page}: [depot] banned {reason} in <{tag}>: {text!r}")
        if tag in {"h1", "h2"} and "?" in text:
            errors.append(
                f"{page}: [depot] rhetorical question mark in <{tag}>: {text!r}"
            )

    for tag, code_text in parser.heading_codes:
        if code_text and not _CODE_TOKEN_RE.search(code_text):
            errors.append(
                f"{page}: [depot] ordinary word wrapped in <code> inside <{tag}>: {code_text!r}"
            )

    for img_src in parser.img_missing_alt:
        errors.append(f"{page}: [depot] <img> missing alt attribute: {img_src!r}")
    if parser.nav_missing_label:
        errors.append(
            f"{page}: [depot] <nav> missing aria-label/aria-labelledby ({parser.nav_missing_label})"
        )
    for attr in parser.buttons_missing_type:
        errors.append(
            f'{page}: [depot] interactive button ({attr}) missing type="button"'
        )
    for attr in parser.buttons_missing_aria_pressed:
        errors.append(
            f"{page}: [depot] interactive button ({attr}) missing aria-pressed"
        )
    if not parser.has_vb_bar:
        errors.append(f"{page}: [depot] missing .vb-bar top return bar")
    if not parser.has_gd_subbar:
        errors.append(f"{page}: [depot] missing .gd-subbar sticky navigation bar")
    if not parser.has_gd_hero:
        errors.append(f"{page}: [depot] missing .gd-hero hero container")
    if parser.has_interactive_controls and not parser.has_status_live_region:
        errors.append(
            f'{page}: [depot] interactive controls present without a role="status" live region'
        )
    return errors


def validate_depot_conformance(pages: list[Path]) -> list[str]:
    """Validate strict GrungeBytes Depot CSP, heading-voice, and a11y rules."""
    errors: list[str] = []
    for page in pages:
        try:
            parser = parse_html_file(page)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{page}: {exc}")
            continue
        errors.extend(_check_depot_parser(page, parser))
    return errors


def validate_html_pages(
    pages: list[Path],
    *,
    strict_depot: bool = False,
) -> list[str]:
    """Validate HTML structure, relative images/assets, links, anchors, and Depot rules."""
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
            _check_local_asset(page, src, "image", errors)
        for href in parser.stylesheets:
            _check_local_asset(page, href, "stylesheet", errors)
        for src in parser.script_srcs:
            _check_local_asset(page, src, "script", errors)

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

        if strict_depot or parser.is_depot_styled:
            errors.extend(_check_depot_parser(page, parser))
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
    parser.add_argument(
        "--no-workspace-hashes",
        action="store_true",
        help="Skip comparing provenance source hashes against local vb-workspace files",
    )
    parser.add_argument(
        "--strict-depot",
        action="store_true",
        help="Enforce strict Depot CSP, heading-voice, and self-a11y rules on all checked pages",
    )
    args = parser.parse_args(argv)

    discovered_pages, discovered_prov = discover_guides_and_provenance(args.guides_root)
    pages = args.pages if args.pages is not None else discovered_pages
    if args.provenance is not None:
        provenance = args.provenance
    elif args.pages is not None:
        provenance = []
    else:
        provenance = discovered_prov

    intermediates = None if args.no_workspace_hashes else args.intermediates_dir
    errors = validate_html_pages(pages, strict_depot=args.strict_depot)
    errors.extend(
        validate_provenance_files(provenance, intermediates_dir=intermediates)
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
