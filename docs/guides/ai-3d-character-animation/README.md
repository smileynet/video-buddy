# AI 3D character animation guide (G3)

Open `guide.html` directly in a browser. It teaches the three-tool animation split from Imaginate's [*Animating 3D models using AI*](https://www.youtube.com/watch?v=8DZr7wgc0sI) (`8DZr7wgc0sI`): keeping first-person arms separate while animating third-person characters by routing spell casts and fast deaths to Blender Python, idle torso and forward jog (rotated 8 ways) to NVIDIA Kimodo, and relaxed fingers to NVIDIA GEM-X, all anchored on one shared idle pose.

## Retained material

- `guide.html`: offline dark-themed guide (Body A comparison structure, inline SVG routing diagram, Try/Check/If-stuck disclosures, Kimodo/GEM-X licence and VRAM disclosures).
- `evidence/`: three CLI-selected source frames (`1:16`, `5:25`, `6:17`), visually inspected and SHA-256 recorded in `provenance.json`.
- `provenance.json`: source hashes, researched Kimodo/GEM-X metadata (`2026-12-13`), and verification boundaries.

## Verification & limits

- **Artifact checks:** HTML parse, relative link/`#fragment` resolution, evidence SHA-256 checks, and `pre-commit` on the guide directory.
- **Not executed here:** Neither Kimodo, GEM-X, Blender, nor Unity was run in this session. No live browser viewport check or reader trial has run yet.
