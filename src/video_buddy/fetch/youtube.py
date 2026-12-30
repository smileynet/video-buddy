from __future__ import annotations

from datetime import datetime, timezone
import re
import sys
from urllib.parse import parse_qs, urlparse

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .yt_dlp_opts import apply_youtube_auth

try:
    import yt_dlp
except ImportError:  # pragma: no cover - dependency should exist in normal installs
    yt_dlp = None

HTTP_TIMEOUT = 30
_CAPTIONS_RETRY = Retry(
    total=3,
    backoff_factor=1,
    status_forcelist=(429, 500, 502, 503, 504),
    allowed_methods=frozenset({"GET"}),
    respect_retry_after_header=True,
)
_captions_session = requests.Session()
_captions_session.mount("https://", HTTPAdapter(max_retries=_CAPTIONS_RETRY))

VIDEO_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{11}$")
INSTAGRAM_HOSTS = ("instagram.com", "www.instagram.com", "m.instagram.com")
INSTAGRAM_REEL_PATTERN = re.compile(r"^/(?:reel|reels|p)/([A-Za-z0-9_-]{6,32})(?:/|$)")
REPO_URL_PATTERNS = [
    re.compile(
        r"https?://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)"
        r"(?:/(?:tree|blob)/[A-Za-z0-9_.-/]+)?"
    ),
    re.compile(
        r"https?://gitlab\.com/([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+)"
        r"(?:/(?:-/tree|-/blob)/[A-Za-z0-9_.-/]+)?"
    ),
    re.compile(
        r"https?://bitbucket\.org/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)"
        r"(?:/src/[A-Za-z0-9_.-/]+)?"
    ),
]
DESCRIPTION_URL_PATTERN = re.compile(r"https?://[^\s<>\"'`]+")
_TRAILING_URL_PUNCT = ".,;:!?)]}>'\""
_REPO_HOSTS = (
    "github.com",
    "gitlab.com",
    "bitbucket.org",
    "codeberg.org",
    "huggingface.co",
    "sr.ht",
)
_PAPER_HOSTS = (
    "arxiv.org",
    "doi.org",
    "openreview.net",
    "semanticscholar.org",
    "dl.acm.org",
    "ieeexplore.ieee.org",
)
_SOCIAL_OR_SPONSOR_HOSTS = (
    "patreon.com",
    "skool.com",
    "discord.gg",
    "discord.com",
    "x.com",
    "twitter.com",
    "instagram.com",
    "tiktok.com",
    "ko-fi.com",
    "buymeacoffee.com",
    "linkedin.com",
    "linktr.ee",
)
_AFFILIATE_QUERY_KEYS = frozenset({"utm_source", "ref", "aff", "affiliate", "via"})


def _classify_description_link(url: str, domain: str, query: str) -> str:
    host = domain.lower()
    if host.startswith("www."):
        host = host[4:]

    def _matches_host(candidates: tuple[str, ...]) -> bool:
        return any(host == c or host.endswith(f".{c}") for c in candidates)

    if _matches_host(_REPO_HOSTS):
        return "repo"
    if _matches_host(_PAPER_HOSTS):
        return "paper"
    if (
        host.startswith(("docs.", "developer."))
        or "readthedocs" in host
        or "wiki" in host
        or host == "learn.microsoft.com"
        or host == "developer.mozilla.org"
        or host.endswith(".mdn.io")
    ):
        return "docs"
    if host in ("youtube.com", "youtu.be", "m.youtube.com"):
        return "video"
    query_keys = {k.lower() for k in parse_qs(query)}
    if _matches_host(_SOCIAL_OR_SPONSOR_HOSTS) or (query_keys & _AFFILIATE_QUERY_KEYS):
        return "social_or_sponsor"
    return "project"


def _normalize_description_url(raw_url: str) -> str:
    url = raw_url.rstrip(_TRAILING_URL_PUNCT)
    # Handle unbalanced trailing closing paren left after stripping outer prose parens.
    while url.endswith(")") and url.count(")") > url.count("("):
        url = url[:-1].rstrip(_TRAILING_URL_PUNCT)
    return url


def extract_description_links(description: str | None) -> list[dict]:
    """Extract, deduplicate, and classify HTTP(S) links from a video description."""
    if not description:
        return []

    links: list[dict] = []
    seen: set[str] = set()
    for line in description.splitlines():
        matches = list(DESCRIPTION_URL_PATTERN.finditer(line))
        if not matches:
            continue
        context_text = DESCRIPTION_URL_PATTERN.sub("", line)
        context_text = re.sub(r"\s+", " ", context_text).strip(" -|:•\t")
        if len(context_text) > 120:
            context_text = context_text[:117].rstrip() + "..."
        for match in matches:
            url = _normalize_description_url(match.group(0))
            if not url:
                continue
            parsed = urlparse(url)
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                continue
            norm_key = f"{parsed.scheme.lower()}://{parsed.netloc.lower()}{parsed.path}"
            if parsed.query:
                norm_key += f"?{parsed.query}"
            norm_key = norm_key.rstrip("/")
            if norm_key in seen:
                continue
            seen.add(norm_key)
            domain = parsed.netloc.lower()
            links.append(
                {
                    "url": url,
                    "domain": domain,
                    "kind": _classify_description_link(url, domain, parsed.query),
                    "context": context_text,
                }
            )
    return links


def extract_video_id(url: str) -> str:
    if not url:
        raise ValueError("URL cannot be empty")

    parsed = urlparse(url)
    video_id = None

    if parsed.netloc in ("youtu.be", "www.youtu.be"):
        path_id = parsed.path.lstrip("/")
        if path_id:
            video_id = path_id.split("/")[0].split("?")[0]
    elif parsed.netloc in ("youtube.com", "www.youtube.com", "m.youtube.com"):
        if parsed.path == "/watch":
            params = parse_qs(parsed.query)
            if "v" in params:
                video_id = params["v"][0]
        elif parsed.path.startswith("/embed/"):
            video_id = parsed.path.split("/")[2].split("?")[0]
        elif parsed.path.startswith("/shorts/"):
            video_id = parsed.path.split("/")[2].split("?")[0]

    if video_id and VIDEO_ID_PATTERN.match(video_id):
        return video_id

    raise ValueError(f"Invalid YouTube URL: {url}")


def extract_instagram_id(url: str) -> str | None:
    if not url:
        return None
    parsed = urlparse(url)
    if parsed.netloc.lower() in INSTAGRAM_HOSTS:
        match = INSTAGRAM_REEL_PATTERN.match(parsed.path)
        if match:
            return match.group(1)
    return None


def detect_video_source(url: str) -> tuple[str, str] | None:
    try:
        return ("youtube", extract_video_id(url))
    except ValueError:
        reel_id = extract_instagram_id(url)
        if reel_id:
            return ("instagram", reel_id)
        return None


def parse_vtt(vtt_content: str | None) -> list[dict]:
    if not vtt_content:
        return []

    captions = []
    lines = vtt_content.strip().split("\n")
    timestamp_pattern = re.compile(
        r"(\d{2}):(\d{2}):(\d{2})\.(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})\.(\d{3})"
    )

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        match = timestamp_pattern.match(line)
        if not match:
            i += 1
            continue

        start = (
            int(match.group(1)) * 3600
            + int(match.group(2)) * 60
            + int(match.group(3))
            + int(match.group(4)) / 1000
        )
        end = (
            int(match.group(5)) * 3600
            + int(match.group(6)) * 60
            + int(match.group(7))
            + int(match.group(8)) / 1000
        )
        text_lines = []
        i += 1
        while i < len(lines):
            text_line = lines[i].strip()
            if not text_line or timestamp_pattern.match(text_line):
                break
            if not text_line.isdigit() and "-->" not in text_line:
                text_lines.append(text_line)
            i += 1

        if text_lines:
            text = re.sub(r"<[^>]+>", "", "\n".join(text_lines)).strip()
            if text:
                captions.append(
                    {
                        "start": start,
                        "duration": round(end - start, 3),
                        "text": text,
                    }
                )

    return captions


def fetch_metadata(url: str, cookies_from_browser: str | None = None) -> dict:
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": False,
        "skip_download": True,
        "ignore_no_formats_error": True,
    }
    apply_youtube_auth(ydl_opts, cookies_from_browser)

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    return {
        "video_id": info.get("id"),
        "source": (detect_video_source(url) or ("youtube", ""))[0],
        "url": info.get("webpage_url") or url,
        "title": info.get("title"),
        "channel": info.get("channel") or info.get("uploader"),
        "channel_id": info.get("channel_id"),
        "description": info.get("description"),
        "thumbnail": info.get("thumbnail"),
        "duration": info.get("duration"),
        "upload_date": info.get("upload_date"),
        "view_count": info.get("view_count"),
    }


def fetch_captions(
    url: str, cookies_from_browser: str | None = None
) -> tuple[list[dict], bool]:
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "writesubtitles": True,
        "writeautomaticsub": True,
        "subtitleslangs": ["en", "en-US", "en-GB"],
        "ignore_no_formats_error": True,
    }
    apply_youtube_auth(ydl_opts, cookies_from_browser)

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    subtitles = info.get("subtitles") or {}
    auto_captions = info.get("automatic_captions") or {}
    # Uploaded tracks can carry a name suffix (e.g. "en-ehkg1hFWq8A"), so fall
    # back to any "en-" key; auto-caption "en-xx" keys are machine translations.
    manual_langs = ["en", "en-US", "en-GB"] + sorted(
        lang for lang in subtitles if lang.startswith("en-")
    )
    caption_url = _first_vtt_url(subtitles, manual_langs) or _first_vtt_url(
        auto_captions, ["en", "en-US", "en-GB", "en-orig"]
    )
    if not caption_url:
        return [], False

    try:
        response = _captions_session.get(caption_url, timeout=HTTP_TIMEOUT)
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"Warning: Failed to fetch captions: {exc}", file=sys.stderr)
        return [], False

    captions = parse_vtt(response.text)
    return captions, bool(captions)


def _first_vtt_url(tracks: dict, langs: list[str]) -> str | None:
    for lang in langs:
        for fmt in tracks.get(lang) or []:
            # Long videos list an HLS playlist of VTT segments first; a single
            # request returns the #EXTM3U index, which has no cues.
            if fmt.get("ext") == "vtt" and not str(
                fmt.get("protocol") or ""
            ).startswith("m3u8"):
                return fmt.get("url")
    return None


def extract_source_repos(
    description: str | None, captions: list[dict] | None
) -> list[dict]:
    if not description and not captions:
        return []

    texts = []
    if description:
        texts.append(description)
    if captions:
        texts.append(" ".join(cap.get("text", "") for cap in captions))
    combined = "\n".join(texts)
    lower = combined.lower()
    code_keywords = [
        "source code",
        "example project",
        "repository",
        "repo",
        "github",
        "clone",
        "follow along",
        "code from",
        "available on",
        "project on",
    ]
    likely_code = any(keyword in lower for keyword in code_keywords)

    seen: dict[str, dict] = {}
    for pattern in REPO_URL_PATTERNS:
        for match in pattern.finditer(combined):
            full_url = match.group(0).rstrip(")")
            owner_repo = match.group(1)
            if owner_repo in seen:
                continue

            provider = "unknown"
            if "github.com" in full_url:
                provider = "github"
            elif "gitlab.com" in full_url:
                provider = "gitlab"
            elif "bitbucket.org" in full_url:
                provider = "bitbucket"

            base_url = full_url.split("/tree/")[0].split("/blob/")[0].split("/src/")[0]
            seen[owner_repo] = {
                "url": base_url,
                "provider": provider,
                "owner_repo": owner_repo,
                "likely_code": likely_code,
            }

    return list(seen.values())


def fetch_video(url: str, cookies_from_browser: str | None = None) -> dict:
    detected = detect_video_source(url)
    if detected is None:
        raise ValueError(f"Unsupported video URL: {url}")
    source, detected_id = detected
    metadata = fetch_metadata(url, cookies_from_browser=cookies_from_browser)
    if not metadata.get("video_id"):
        metadata["video_id"] = detected_id
    metadata["source"] = source
    metadata["url"] = metadata.get("url") or url
    if source == "youtube":
        captions, has_captions = fetch_captions(
            url, cookies_from_browser=cookies_from_browser
        )
    else:
        captions, has_captions = [], False
    source_repos = extract_source_repos(
        metadata.get("description"),
        captions if has_captions else None,
    )
    description_links = extract_description_links(metadata.get("description"))
    return {
        **metadata,
        "has_captions": has_captions,
        "captions": captions,
        "source_repos": source_repos,
        "description_links": description_links,
        "cookies_from_browser": cookies_from_browser or "",
        "fetched_at": datetime.now(timezone.utc).isoformat(),
    }
