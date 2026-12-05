# Claude Code habits guide

Open `guide.html` directly in a browser. It is a single page with no network dependency apart from the links out to the video and the Claude Code documentation. It teaches Gui Ferreira's NDC Oslo 2026 talk [What Claude Code Can Do That You Haven't Tried](https://www.youtube.com/watch?v=P3TCZ2xrvbo) as six topics, with Try / Check / If stuck help, *For your setup* notes from the documentation, and a command lookup table.

## Retained material

- `guide.html`: the authored lesson. The six-topic grouping, Try / Check / If stuck steps and *For your setup* notes are our additions; the rest follows the talk.
- `evidence/`: eight slides cropped from the 1080p source video at the times in their filenames (about 410 KB in total). `frames.json` records each crop box, source time and SHA-256. Kept in ordinary Git as small evidence assets with source attribution.
- The finalized Video Buddy source note (summary, detailed notes, timestamps, full transcript) is in the ignored workspace at `vb-workspace/notes/what-claude-code-can-do-that-you-haven-t-tried-gui-ferreira-ndc-oslo-2026.md`. Recreate it on a fresh checkout with `uv run video-buddy --json ingest https://www.youtube.com/watch?v=P3TCZ2xrvbo`, then fill and finalize per AGENTS.md.

The source video, transcript JSON and QA screenshots are not kept.

## What was checked (5 December 2026)

Commands and keybindings were checked against the Claude Code documentation at code.claude.com/docs. Differences from the talk are shown in the guide's *For your setup* notes. The ETH Zurich study the speaker cites was not checked.

Browser checks used headless Chromium 1255 driven by Playwright, serving this folder from a local HTTP server:

| Check | Outcome |
|---|---|
| Desktop layout, 1280 × 900 | No horizontal overflow; all 8 images load; screenshots reviewed by the agent: readable hierarchy, labelled Try / Check / If stuck blocks |
| Mobile layout, 390 × 844 | No horizontal overflow; all 8 images load; topic map and comparison columns stack; screenshots reviewed by the agent. Slide images are legible but small at this width; alt text carries their text |
| Skim path with panels closed | 0 of 24 disclosures open on load; every summary visible and carrying its action, check or recovery step |
| Keyboard | Skip link reaches *Start here*; tab order follows reading order; Enter opens and Space closes a disclosure; visible focus outline |
| Internal links and returns | No broken in-page anchors; a *Keep handy* row opens its topic, and the topic's footer returns to *Keep handy* |
| Source links | 36 timestamped YouTube links, all within the 54:12 video; the links were not fetched |
| Console | One 404 on the first desktop load that did not recur on reload, consistent with the browser's automatic favicon request; no guide asset failed |

Not checked: a real phone or Safari/Firefox, a screen reader, colour contrast with a measuring tool, and dark/light preference (the page is dark only). No reader has used the guide, so learning outcomes are unknown. None of the workflows the guide describes were run.
