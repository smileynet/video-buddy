# Claude + Blender 3D data documentary guide

Open `guide.html` directly. It explains the pipeline from Mr omi's *How to Make a 3D Documentary Using Claude (Full Workflow)*: chart looks trained in exact terms and frozen into Python templates, hard rules that keep Claude placing downloaded models and CC0 textures instead of modelling, sound effects mapped to events and edited by hand, and a reference-matched thumbnail. It also covers the buy-or-build choice and YouTube's inauthentic-content rule.

## Retained material

- `guide.html`: the authored lesson. It links to the source and needs no external runtime.
- `evidence/`: five CLI-selected source frames (0:05, 0:23, 0:27, 5:18, 7:43), visually inspected. Hashes are in `provenance.json`. Frames of a third-party reference thumbnail were not kept.
- `provenance.json`: source hashes, researched references (checked 2026-12-01) and executed checks.
- `starter/polyhaven_texture.py`: our Blender script that downloads a Poly Haven texture set and renders it on a plane. `starter/evidence/brick.jpg` is its output.

Executed: the starter on Linux with Blender 4.5.9 LTS (`blender -b -P polyhaven_texture.py -- red_brick_03 out/brick.png`). Its `textures/` cache and `out/` folder are ignored. No reader has tried the guide yet.

The source-first note was finalized by the CLI in the ignored workspace. Raw video and captions also stay there.
