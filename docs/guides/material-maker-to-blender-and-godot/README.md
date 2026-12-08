# Material Maker to Blender & Godot: Full PBR Wiring and Export (T3)

Open `guide.html` directly in a browser (no build step or external server required). It teaches full PBR channel wiring (`Normal`, `HBAO`, `Invert -> Depth`, `Roughness`, `Metallic`, `Emission`) and engine export from Material Maker into Blender (`Principled BSDF` via `Node Wrangler`) and Godot 4 (`.tres` + packed `_orm.png`), picking up right where [T2 (`material-maker-stylized-tiles`)](../material-maker-stylized-tiles/guide.html) finishes at Albedo.

## Retained material

- `guide.html`: the self-contained lesson (dark theme, inline SVG height-to-export flow diagram, Try / Check / If this fails disclosures, `Static PBR Material` vs. `Dynamic` / `3D` contrast, export target & normal-convention lookup table, headless CLI flags, and an optional proposed CLI + Blender verification check).
- `evidence/`: eight CLI-selected source frames—three from `eNmRe2I8SiI` (`16:23`, `27:59`, `30:58`), three from `yKQRfrxJRLM` (`6:37`, `24:01`, `28:29`), and two from `JEEnCCququM` (`8:04`, `19:56`)—visually inspected. File sizes and SHA-256 hashes are recorded in `provenance.json`.
- `provenance.json`: source video hashes, caption/ASR corrections verified against frames, static `RodZill4/material-maker` (`8ab66fa`, v1.8.0.0) repository checks, and execution/review boundaries.

## Verification & limits

- **Artifact checks:** HTML parse, balanced open/close tags, local relative asset/fragment link resolution, evidence byte size & SHA-256 verification, and `pre-commit` on the guide directory files.
- **Not executed here:** Neither Material Maker v1.8, Blender, nor Godot was launched for this guide; the headless CLI export and Blender `Node Wrangler` check in the optional worked example are proposed/unexecuted steps. No browser viewport preview or learner usability test has been run yet.
- The enriched digest breakdowns live in the Git-ignored workspace at `vb-workspace/notes/digests/2026-12-07/video_eNmRe2I8SiI.md`, `video_yKQRfrxJRLM.md`, and `video_JEEnCCququM.md`.
