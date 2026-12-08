# Game-ready Blender trim sheets and clean UVs guide (T4)

Open `guide.html` directly in a browser (no build step or external server required). It teaches the production game-asset trim-sheet, decal-baking, and clean UV workflow combining:

- **NoPoly** — [*How to Make Game Assets in BLENDER Like The Pros With Trim Sheets!*](https://www.youtube.com/watch?v=ga89MuH_ubk) (`ga89MuH_ubk`, 2×2 grid trim strips, 45° beveled depth, vanilla Cycles `Diffuse` `Metallic=0` + `Emit` Metallic baking, `Viewport Render Image` UV layout)
- **Markom3D** — [*Make your Own DECALS/TRIM SHEETS - Start to finish in Blender*](https://www.youtube.com/watch?v=F-UqAcw7Uqw) (`F-UqAcw7Uqw`, free `Bool Tool` + `Node Wrangler`, `Z=0` depth ceiling, live Cycles black-bake troubleshooting, `GG` UV-safe decal slicing, `Face Project`, `Shrinkwrap`, and edge-loop trims)
- **On Mars 3D** — [*Blender 4.0: How to UV Unwrap Anything*](https://www.youtube.com/watch?v=XleO7DBm1Us) (`XleO7DBm1Us`, 4-step vanilla unwrap, `UV Grid` + `Display Stretch`, `Average Island Scale`, and rotation-locked `Pack Islands`)
- **Josh - Blender Bros** — [*Trim Sheets: A Complete Tutorial*](https://www.youtube.com/watch?v=sny8ot97Ixc) (`sny8ot97Ixc`, optional paid `HardOPS`/`Boxcutter`/`Substance Painter` comparison plus `Shift+G` `Co-planar` side-face cleanup, `Weighted Normal`, and `OpenGL`/`DirectX` normal guidance)

## Retained material

- `guide.html`: the self-contained lesson (dark theme, inline SVG 4-stage pipeline diagram, Try / Check / If stuck disclosures, Blender 5.x add-on compatibility matrix and `TexTools-Blender` deprecation warning, bake-pass lookup table, and an optional proposed 2K sci-fi trim strip exercise).
- `evidence/`: six CLI-selected source frames visually inspected from `ga89MuH_ubk` (`4:01`, `4:35`, `7:48`) and `F-UqAcw7Uqw` (`7:52`, `15:31`, `19:56`). File sizes and SHA-256 hashes are recorded in `provenance.json`.
- `provenance.json`: source video and transcript hashes, verified evidence hashes, Blender 5.x static add-on repository checks (`DreamUV` `aecc2b5`, `mio3_uv` `5a1a212`, `Blender-Texel-Density-Checker` `3737a8c`, `TexTools-Blender` `89cb4cf`), and execution/review boundaries.

## Verification & limits

- **Artifact checks:** HTML parse, local relative asset/fragment link checks, evidence SHA-256 verification, and `pre-commit` on the directory files.
- **Not executed here:** Neither Blender 5.x nor any add-on was launched for this guide; Cycles bake settings in `ga89MuH_ubk` (`4:36–7:00`) and post-bake slicing in `F-UqAcw7Uqw` (`22:37–29:25`) are transcript-verified without extracted keyframes, and the optional 2K trim-strip exercise is proposed rather than executed. No browser viewport preview or learner usability test has been run yet.
- Digest breakdowns live in the Git-ignored workspace at `vb-workspace/notes/digests/2026-12-07/video_*.md`.
