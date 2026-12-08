# Fast Blender trim-sheet mapping guide (T1)

Open `guide.html` directly in a browser (no build step or external server required). It teaches Technouveau™’s concept-first hard-surface texturing workflow from [*It's not difficult unless you make it difficult - Tutorial - T0047*](https://www.youtube.com/watch?v=Oz2alwiACy0) (`Oz2alwiACy0`, Blender 5.3.0), paired with the `Numpad 5` 2D-paint projection loop from [*The Quickest Texture Mapping Method in Blender 3D - Process - T0038*](https://www.youtube.com/watch?v=t4Srg_WdvLY) (`t4Srg_WdvLY`), and explicitly marks where concept projection ends and game-ready unwrapping begins (`../blender-game-ready-trim-sheets/guide.html`).

## Retained material

- `guide.html`: the self-contained lesson (dark theme, inline SVG flow diagram, Try / Check / If stuck disclosures, Blender 5.x add-on compatibility notes, a free built-in AO/noise node replacement for the unexpanded `Hull Shader Factors` group, and an optional proposed primitive sci-fi probe exercise).
- `evidence/`: six CLI-selected source frames from `Oz2alwiACy0` (`1:29`, `5:38`, `9:18`, `10:23`, `10:38`, `11:59`), visually inspected. File sizes and SHA-256 hashes are recorded in `provenance.json`.
- `provenance.json`: source video and transcript hashes, verified evidence hashes, Blender 5.x add-on static repository checks (`DreamUV` `aecc2b5`, `mio3_uv` `5a1a212`, `TexTools-Blender` `89cb4cf`), and execution/review boundaries.

## Verification & limits

- **Artifact checks:** HTML parse, local relative asset/fragment link checks, evidence SHA-256 verification, and `pre-commit` on the directory files.
- **Not executed here:** Neither Blender 5.x nor any add-on was launched for this guide; the free `Ambient Occlusion` + `Noise Texture` shader recipe and the optional primitive sci-fi probe example are researched guidance / proposed steps, not executed builds. No browser viewport preview or learner usability test has been run yet.
- The finalized primary source note lives in the Git-ignored workspace at `vb-workspace/notes/it-s-not-difficult-unless-you-make-it-difficult-tutorial-t0047.md`, and the companion breakdown at `vb-workspace/notes/digests/2026-12-07/video_t4Srg_WdvLY.md`.
