# Spike report: cross-device briefing sync

Date: 2026-12-28
Environment: Windows 11, Node `v24.22.3`, Python 3.13 (`uv`), system Chrome headless via Playwright
Fixture: 62-video briefing store (`vb-workspace/briefings/2026-12-28/items.json`)

## Deciding question

Which persistence mechanism keeps **Mark read** and **Watch later** picks synced across separate machines and browsers while:
- passing strict static CSP validation (`validate_guides.py --strict-depot` and `tools/review_guides_pw.mjs` with zero console or HTTP errors),
- working on both Tailscale HTTPS and local LAN URLs (plus offline viewing), and
- leaving uncommitted changes in `D:\code\grey-matter`'s live `serve-hub.mjs` untouched?

## Options spiked

| Option | Fixture / test | Measured outcome | Strengths | Limits / risks |
|---|---|---|---|---|
| **1a. Standalone `video-buddy` sync server** (`tools/serve_briefing.py`) | Throwaway `spike_1a.py` + 2 isolated Playwright contexts | **Pass** — `466 ms` full 2-context sync round-trip; `45 B` state file; atomic temp-file + `os.replace` writes; zero `fetch()` in static files | Works immediately on LAN & localhost; zero edits to `grey-matter`; leaves static HTML hashes intact | Needs a separate port (e.g. `8766`) because Tailscale Serve `/` is already bound to `8765` |
| **1b. Hub-native `/api/state/<slug>/<key>`** (prototype of `serve-hub.mjs`) | Throwaway Node server mirroring `evaluateTailscaleAuth` | **Mixed** — Tailscale-authenticated `PUT`: **`200 OK`**; plain LAN `PUT` (no `Tailscale-User-Login` header): **`403 Forbidden`** | Reuses existing `sharktank.taileb70f7.ts.net` URL with zero extra port/process once upstreamed | Plain LAN mDNS writes fail `403` without separate LAN auth; `D:\code\grey-matter` currently has uncommitted edits on `serve-hub.mjs` |
| **2. Static URL-hash sync link + JSON backup** | 62 real video IDs + strict Monolith sandbox CSP test | **Pass** — `#s=2.<readIds>.<wlIds>` length: **`184` chars** (10 read + 5 watch later), **`604` chars** (40 + 10); `#s=1.<bitset>` length: `28` chars; strict-CSP hash preserved with **`0` console errors** | Works everywhere right now (existing `8765` hub, Tailscale, LAN, offline) with zero server changes | Manual copy/open when switching devices; bitset format breaks silently when new videos are appended or reordered |

## Key design findings

1. **ID-list hash (`#s=2.<readIds>.<wlIds>`) beats bitset (`#s=1...`) for growing playlists.** Bitsets stay 28 characters, but adding or reordering videos shifts bit positions and silently marks the wrong videos read. An ID list of only selected items is ~184 characters for 15 picks (~604 characters for 50 picks) and never misaligns as briefings grow.
2. **Event bridge keeps static pages strict-CSP clean.** Keeping `fetch()` completely out of `browse.js` (emitting `vb:state-change` and listening for `vb:apply-state` / `vb:sync-status`) prevents 404 console noise when opened from static servers, while allowing any live server (`tools/serve_briefing.py` or a future `serve-hub.mjs` endpoint) to inject a tiny `/_sync/client.js` script at response time without altering on-disk `provenance.json` SHA-256 hashes.
3. **Plain LAN vs. Tailscale auth gap.** Reusing `serve-hub.mjs`'s existing `Tailscale-User-Login` auth gate works cleanly on Tailscale HTTPS (`200 OK`) but rejects plain LAN writes (`403`), confirming why a standalone local/LAN server plus static sync link is the right immediate solution.

## Verdict: Adopt hybrid (1a + 2), defer 1b upstream

- **Adopt now in static page (`Option 2`):** One-click **Sync** dialog with copyable `#s=2.<readIds>.<wlIds>` sync link, `Export JSON` / `Import JSON`, automatic `#s=2.` merge on page load, and `vb:state-*` DOM event bridge.
- **Adopt now as repo tool (`Option 1a`):** `tools/serve_briefing.py` (stdlib Python, atomic JSON persistence in `vb-workspace/briefings/<slug>/state.json`, injected `/_sync/client.js`) for automatic zero-click sync across devices without touching `grey-matter`.
- **Upstream spec (`Option 1b`, deferred):** When `grey-matter` is clean, add an opt-in `GET/PUT /api/state/<slug>/<key>` handler protected by `evaluateTailscaleAuth` + `isAllowedOrigin` + 32 KB cap + atomic write, injecting the exact same `vb:state-*` bridge on served briefing HTML.
