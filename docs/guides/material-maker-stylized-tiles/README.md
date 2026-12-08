# Material Maker stylized tiles guide (T2)

Open `guide.html` directly in a browser (no build step or external server required). It teaches NoPoly’s procedural *Deadlock*-style painted tile workflow from [*Making Deadlock Style Textures In Material Maker | Tutorial*](https://www.youtube.com/watch?v=XfMCpjomkSM) (`XfMCpjomkSM`), pairs it with his beginner stone-tile bridge [*How to make stylized stone tiles in Material Maker*](https://www.youtube.com/watch?v=8GkZK29U-1A) (`8GkZK29U-1A`), and closes the primary video’s Albedo-only scope gap by wiring `Normal Map`, `HBAO`, `Invert -> Depth`, and `Roughness` into `Static PBR Material` for Blender and Godot export (`../material-maker-to-blender-and-godot/guide.html`).

## Retained material

- `guide.html`: the self-contained lesson (dark theme, inline SVG signal-flow diagram, Do / Check / If this fails disclosures, free/commercial route comparison, Material Maker v1.8 node mechanics notes, Step 5 PBR + export bridge, node parameter lookup table, and an optional proposed `.ptex` + Blender test-plane exercise).
- `evidence/`: six CLI-selected source frames—four from `XfMCpjomkSM` (`0:37`, `3:06`, `5:47`, `6:54`) and two from `8GkZK29U-1A` (`8:16`, `12:23`)—visually inspected. File sizes and SHA-256 hashes are recorded in `provenance.json`.
- `provenance.json`: source video and transcript hashes, verified evidence hashes, static `RodZill4/material-maker` (`8ab66fa`, v1.8.0.0) repository checks, and execution/review boundaries.

## Verification & limits

- **Artifact checks:** HTML parse, balanced open/close tags, local relative asset/fragment link resolution, evidence SHA-256 verification, and `pre-commit` on the guide directory files.
- **Not executed here:** Neither Material Maker v1.8 nor Blender was launched for this guide; the Step 5 PBR/Roughness additions and the optional `.ptex` + Blender test-plane exercise are researched guidance / proposed steps, not executed builds. No browser viewport preview or learner usability test has been run yet.
- The primary source note lives in the Git-ignored workspace at `vb-workspace/notes/making-deadlock-style-textures-in-material-maker-tutorial.md`, and the beginner bridge breakdown at `vb-workspace/notes/digests/2026-12-07/video_8GkZK29U-1A.md`.
