# Prepare stills so AI animation keeps its style (Simay's method)

Open `guide.html` directly in a browser; no server or build step. It synthesises three Flick tutorials by Simay Ezer Pekcan into one ten-step method: fix problems in the still image (texture, turnarounds, backgrounds, continuity, colour and light) before spending video credits, then board, block in simple 3D, give every reference one job, write motion to the shot size, and hide cuts when stitching clips.

Sibling guides: [`../ai-2d-dialogue-scenes/`](../ai-2d-dialogue-scenes/README.md) (composited dialogue keyframes), [`../animation-principles-for-ai/`](../animation-principles-for-ai/) and [`../blender-2-5d-projection/`](../blender-2-5d-projection/).

## Retained material

- `guide.html`: the lesson, self-contained apart from video and reference links.
- `evidence/`: 11 inspected 1920×1080 source frames. Five from *2D AI Animation with Seedance* were CLI-selected; six from the other two videos were taken at exact timestamps with ffmpeg, because the CLI's frame selection covered only each video's first two minutes. Hashes and timestamps are in `provenance.json`.
- `provenance.json`: source and transcript hashes, researched pages (checked 2026-12-02), and what was executed.

## Status

Ready to read. Nothing was generated and no Flick account was used. The credit costs come from Flick's documentation; plan prices in dollars weren't readable without JavaScript. Checks run: HTML structure, local links and anchors, and headless Chromium screenshots at desktop and mobile widths. No reader has used the guide yet. Per-video source notes live in the ignored workspace under `vb-workspace/notes/digests/2026-12-02/`.
