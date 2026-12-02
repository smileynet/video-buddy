# The 12 principles for directing and reviewing AI animation

Open `guide.html` directly. It teaches the 12 principles of animation from Alan Becker's *12 Principles of Animation (Official Full Series)*, with history and film examples from StudioBinder's *The 12 Principles of Animation Explained*. For each principle it gives the rule, how AI video clips typically break it, and a prompt, reference or edit lever. Examples come from Simay Ezer Pekcan (Flick) and Albert Bozesan (Curious Refuge). An optional review checklist helps the reader diagnose their own clip.

It belongs to a set of four AI 2D animation guides: `../ai-2d-dialogue-scenes/`, `../ai-animation-ready-stills/`, this one and `../blender-2-5d-projection/`.

## Retained material

- `guide.html`: the lesson, with three of our SVG diagrams. Needs no external runtime; video links go to YouTube.
- `evidence/`: thirteen frames from the Becker video, visually inspected and resized to 960 px. Eight were CLI-selected (`frames --ocr off`); five are exact-timestamp ffmpeg grabs. Hashes are in `provenance.json`. StudioBinder's film clips are cited by timestamp, not reproduced.
- `provenance.json`: sources, transcript hashes, the researched book facts (checked 2026-12-02) and the executed checks.

Executed: the guide's two FFmpeg review commands, on a 4-second excerpt of the Becker video (FFmpeg 8.0.1, Linux). Levers tagged "our application" are untested on any video model. A fresh agent reader tried the review checklist on three synthetic clips on 2026-12-02 (see `docs/architecture/spikes/animation-checklist-trial-results.md`); no human reader has used it yet.

The Becker source note was finalized by the CLI at `vb-workspace/notes/12-principles-of-animation-official-full-series.md`, in the ignored workspace. Raw video and transcripts also stay there. Transcripts are local Whisper output, because YouTube rate-limited the caption requests.
