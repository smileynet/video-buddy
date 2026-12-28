---
name: visual-moment-curation
description: Select, audit, optimize, and caption extracted video keyframes by inspecting actual image pixels. Use whenever choosing screenshots for a video guide or visual briefing, including low-frame podcasts, silent showcases, and non-English sources.
---

# Visual moment curation

Choose keyframe stills that teach or reveal something at a glance rather than decorating prose with talking heads.

## Selection rubric

1. **Inspect pixels directly.** Open candidate JPEGs in `vb-workspace/notes/media/<id>/` with `read_file`. Pick frames from visual inspection rather than filenames or OCR alone.
2. **Rank by visual signal.** Prefer (a) diagrams, benchmark charts, and comparisons; (b) UI demos, code/diffs, and editor states; (c) 3D renders, before/after shots, and iconic scenes over webcam talking heads or transition slides.
3. **Reject defects on sight.** Skip frames with wipe/fade glitches, blurred motion, stylized misspellings that distract from the point, or misleading B-roll (call out mismatches honestly if important).
4. **Target 2–3 moments per video.** Write one concise plain-English caption (what is shown and why it matters) plus descriptive `alt` text and the exact `?t=<sec>s` timestamp link.

## Edge cases

- **Podcast / low-frame video:** If the extractor kept only 1–2 frames, use those cleanly rather than inventing filler; `build_briefing.py` adapts the strip layout automatically.
- **Silent or music-only showcase:** Ground observations directly in inspected pixels, on-screen labels, and the description; state clearly that the video has no narration.
- **Non-English source:** Inspect on-screen labels carefully, translate takeaways into clear English, and preserve proper nouns accurately.

## Web and Git packaging

- Resize stills to max width `800 px`, `16:9` container (`object-fit: cover`), JPEG `quality=80` with `optimize=True` (target `45–130 KB` each, well under the `1024 KB` pre-commit limit).
- Wire thumbnails to a native `<dialog>` lightbox containing the full frame, caption, and direct YouTube timestamp link (`?t=<sec>s`).

## Completion criteria

- Every selected frame path was inspected with `read_file`, exists on disk, carries accurate `alt` text and timestamp, and stays crisp inside `1440×900` and `375×812` viewports.
