"""Serve Video Buddy HTML briefings with automatic cross-device state sync.

Serves ``docs/`` cleanly with path-traversal protection and injects a tiny
classic deferred sync client (``/_sync/client.js``) into briefing HTML
responses so on-disk static files and ``provenance.json`` SHA-256 hashes stay
unchanged. Picks persist atomically to ``vb-workspace/briefings/<slug>/state.json``.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import re
import socket
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"
DEFAULT_STATE_DIR = ROOT / "vb-workspace" / "briefings"
SLUG_RE = re.compile(r"^[a-z0-9-]+$")
MAX_BODY_BYTES = 32 * 1024

SYNC_CLIENT_JS = """(() => {
  'use strict';
  const match = window.location.pathname.match(/\\/video-briefing-([a-z0-9-]+)\\//);
  if (!match) return;
  const slug = `video-briefing-${match[1]}`;
  const endpoint = `/api/briefing-state/${slug}`;
  let saveTimer = null;
  let ready = false;

  function setStatus(text, synced) {
    window.dispatchEvent(new CustomEvent('vb:sync-status', { detail: { text, synced } }));
  }

  function mergeAndApply(remote) {
    window.dispatchEvent(new CustomEvent('vb:apply-state', {
      detail: {
        read: Array.isArray(remote?.read) ? remote.read : [],
        queue: Array.isArray(remote?.queue) ? remote.queue : [],
        hideRead: typeof remote?.hideRead === 'boolean' ? remote.hideRead : undefined,
        mode: 'merge',
      },
    }));
  }

  function pushState(snapshot) {
    if (!ready) return;
    if (saveTimer) window.clearTimeout(saveTimer);
    saveTimer = window.setTimeout(() => {
      fetch(endpoint, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(snapshot),
      })
        .then((res) => {
          if (res.ok) setStatus('Auto-syncing across devices (saved)', true);
          else setStatus('Sync paused (server rejected save)', false);
        })
        .catch(() => setStatus('Sync paused (offline)', false));
    }, 120);
  }

  fetch(endpoint, { cache: 'no-store' })
    .then((res) => (res.ok ? res.json() : null))
    .then((data) => {
      if (data && data.ok && data.state) {
        const hasRemote = (data.state.read?.length || 0) > 0 || (data.state.queue?.length || 0) > 0;
        if (hasRemote) mergeAndApply(data.state);
      }
      ready = true;
      setStatus('Auto-syncing across devices', true);
    })
    .catch(() => {
      ready = true;
      setStatus('Saved in this browser (sync offline)', false);
    });

  window.addEventListener('vb:state-change', (ev) => {
    if (ev.detail && typeof ev.detail === 'object') pushState(ev.detail);
  });
})();
"""


def _sanitize_state(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        return {"read": [], "queue": [], "hideRead": True}
    read = sorted({str(x) for x in (payload.get("read") or []) if isinstance(x, str)})
    queue = sorted(
        {
            str(x)
            for x in (payload.get("queue") or [])
            if isinstance(x, str) and str(x) not in read
        }
    )
    hide_read = payload.get("hideRead")
    return {
        "read": read,
        "queue": queue,
        "hideRead": hide_read if isinstance(hide_read, bool) else True,
    }


def _atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp_name, path)
    finally:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)


def _state_file(state_dir: Path, slug: str) -> Path:
    # Map video-briefing-YYYY-MM-DD to vb-workspace/briefings/YYYY-MM-DD/state.json when possible.
    short = slug.removeprefix("video-briefing-")
    dated = state_dir / short
    if dated.is_dir():
        return dated / "state.json"
    return state_dir / slug / "state.json"


def _make_handler(docs_dir: Path, state_dir: Path) -> type[BaseHTTPRequestHandler]:
    docs_root = docs_dir.resolve()

    class BriefingHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            print(f"{self.address_string()} - {format % args}", flush=True)

        def _send_bytes(
            self, code: int, body: bytes, content_type: str, head_only: bool = False
        ) -> None:
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            if not head_only:
                self.wfile.write(body)

        def _send_json(self, code: int, data: dict[str, Any]) -> None:
            raw = (json.dumps(data, indent=2) + "\n").encode("utf-8")
            self._send_bytes(code, raw, "application/json; charset=utf-8")

        def do_HEAD(self) -> None:
            self._handle_get(head_only=True)

        def do_GET(self) -> None:
            self._handle_get(head_only=False)

        def _handle_get(self, head_only: bool) -> None:
            parsed = urlparse(self.path)
            path = unquote(parsed.path)

            if path == "/_sync/client.js":
                self._send_bytes(
                    200,
                    SYNC_CLIENT_JS.encode("utf-8"),
                    "text/javascript; charset=utf-8",
                    head_only=head_only,
                )
                return

            if path.startswith("/api/briefing-state/"):
                slug = path.removeprefix("/api/briefing-state/").strip("/")
                if not SLUG_RE.match(slug):
                    self._send_json(404, {"ok": False, "error": "Unknown briefing"})
                    return
                sf = _state_file(state_dir, slug)
                if sf.is_file():
                    try:
                        state = _sanitize_state(
                            json.loads(sf.read_text(encoding="utf-8"))
                        )
                    except Exception:  # noqa: BLE001
                        state = {"read": [], "queue": [], "hideRead": True}
                else:
                    state = {"read": [], "queue": [], "hideRead": True}
                self._send_json(200, {"ok": True, "slug": slug, "state": state})
                return

            rel = path.lstrip("/")
            if not rel:
                rel = "guides/index.html"
            target = (docs_root / rel).resolve()
            if not target.is_relative_to(docs_root) or not target.is_file():
                self._send_bytes(
                    404, b"Not found\n", "text/plain; charset=utf-8", head_only
                )
                return

            body = target.read_bytes()
            ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            if target.suffix.lower() == ".html":
                ctype = "text/html; charset=utf-8"
                if "video-briefing-" in target.parent.name:
                    text = body.decode("utf-8")
                    inject = '<script defer src="/_sync/client.js"></script>\n</body>'
                    if "</body>" in text:
                        text = text.replace("</body>", inject, 1)
                    else:
                        text += inject
                    body = text.encode("utf-8")
            elif target.suffix.lower() in {".js", ".mjs"}:
                ctype = "text/javascript; charset=utf-8"
            elif target.suffix.lower() == ".css":
                ctype = "text/css; charset=utf-8"
            elif target.suffix.lower() == ".svg":
                ctype = "image/svg+xml"
            self._send_bytes(200, body, ctype, head_only=head_only)

        def do_PUT(self) -> None:
            parsed = urlparse(self.path)
            path = unquote(parsed.path)
            if not path.startswith("/api/briefing-state/"):
                self._send_json(404, {"ok": False, "error": "Not found"})
                return
            slug = path.removeprefix("/api/briefing-state/").strip("/")
            if not SLUG_RE.match(slug):
                self._send_json(404, {"ok": False, "error": "Unknown briefing"})
                return
            origin = (self.headers.get("Origin") or "").strip()
            host = (self.headers.get("Host") or "").strip()
            if origin and host and origin not in {f"http://{host}", f"https://{host}"}:
                self._send_json(403, {"ok": False, "error": "Origin not allowed"})
                return
            ctype = (self.headers.get("Content-Type") or "").lower()
            if not ctype.startswith("application/json"):
                self._send_json(
                    415, {"ok": False, "error": "Expected application/json"}
                )
                return
            try:
                length = int(self.headers.get("Content-Length") or "0")
            except ValueError:
                self._send_json(400, {"ok": False, "error": "Invalid Content-Length"})
                return
            if length <= 0 or length > MAX_BODY_BYTES:
                self._send_json(413, {"ok": False, "error": "Payload out of bounds"})
                return
            try:
                raw = self.rfile.read(length).decode("utf-8")
                state = _sanitize_state(json.loads(raw))
            except Exception:  # noqa: BLE001
                self._send_json(400, {"ok": False, "error": "Invalid JSON body"})
                return
            sf = _state_file(state_dir, slug)
            _atomic_write_json(sf, state)
            self._send_json(200, {"ok": True, "slug": slug, "state": state})

    return BriefingHandler


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--host", default="0.0.0.0", help="Bind host (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port", type=int, default=8766, help="Bind port (default: 8766)"
    )
    parser.add_argument("--docs-dir", type=Path, default=DOCS_DIR)
    parser.add_argument("--state-dir", type=Path, default=DEFAULT_STATE_DIR)
    args = parser.parse_args()

    server = ThreadingHTTPServer(
        (args.host, args.port), _make_handler(args.docs_dir, args.state_dir)
    )
    hostname = socket.gethostname().lower()
    print(f"Briefing sync server listening on {args.host}:{args.port}", flush=True)
    print(
        f"Local:  http://127.0.0.1:{args.port}/guides/video-briefing-2026-12-28/guide.html",
        flush=True,
    )
    print(
        f"LAN:    http://{hostname}.local:{args.port}/guides/video-briefing-2026-12-28/guide.html",
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
