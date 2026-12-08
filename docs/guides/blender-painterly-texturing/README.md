# Painterly 3D surfaces in Blender guide (T5)

Open `guide.html` directly in a browser (no build step or external server required). It teaches three complementary Blender painterly workflows plus an optional Compositor and channel-packing comparison:

- **Ryan King Art** — [*Ucupaint for Beginners! (Free Blender Texture Painting Addon)*](https://www.youtube.com/watch?v=i89WJ-ap4C4) (`i89WJ-ap4C4`, non-destructive PBR `Color`/`Roughness`/`Normal` stacks, multi-channel `Noise` `Source: Layer Factor`, `32-bit float` bump scratches, `Line`-stroke `Rivets` with `Color Ramp` alpha, and `Bake All Channels` / `Enable Baked Outside`)
- **Craft Reaper** — [*Complete Guide of Hand Painting Game Assets in Blender with Ucupaint*](https://www.youtube.com/watch?v=5nwoGU_ZmhY) (`5nwoGU_ZmhY`, unlit `Emission` setup with linear blending off and `Standard` view transform, Edit Mode `Face Masking`, baked `Mask Edge Detect` for `Alpha Lock` cavities, external `Quick Edit` 2D projection round-trips, `RGB Curves` variants, and `Save As` game bakes)
- **SouthernShotty** — [*This Material Makes Any Texture Painterly*](https://www.youtube.com/watch?v=AVf8bPOulkI) (`AVf8bPOulkI`, live Blender 5.2+ Shader Editor `Closure` + `25`-iteration `Repeat Zone` Kuwahara pre-pass via `Filter_Base` -> `Degree Pass` -> `Stylized_Filter`)
- **SouthernShotty** — [*NEW Painterly Filter in Blender is AMAZING!*](https://www.youtube.com/watch?v=9mQMGIa96wg) (`9mQMGIa96wg`, optional Blender 5.2+ Compositor `Paint Filter` with `Position` tracking, `Linked Copy` scenes, `Shader AOV` eye masks, and `#floor(frame/8)` boil)

## Retained material

- `guide.html`: the self-contained lesson (dark theme, inline SVG route diagram, Try / Check / If stuck disclosures, Ucupaint `v3.0.2` compatibility notes, Compositor `Paint Filter` and Source 2 *Deadlock* `citadel_overlay.vfx` study-only comparison, operator lookup table, and an optional proposed 2K stylized shield exercise).
- `evidence/`: six CLI-selected source frames visually inspected from `i89WJ-ap4C4` (`1:00`, `40:45`), `5nwoGU_ZmhY` (`15:02`, `29:38`), and `AVf8bPOulkI` (`16:41`, `24:48`). File sizes and SHA-256 hashes are recorded in `provenance.json`.
- `provenance.json`: source video and transcript hashes, verified evidence hashes, static repository checks (`ucupaint` `64f829b` `v3.0.2`, `SourceIO` `cc9f7af` `v6.1.0`), and execution/review boundaries.

## Verification & limits

- **Artifact checks:** HTML parse, local relative asset/fragment link checks, evidence SHA-256 verification, and `pre-commit` on the directory files.
- **Not executed here:** Neither Blender nor Ucupaint was launched for this guide; `Bake All Channels` / `Enable Baked Outside` in `i89WJ-ap4C4` (`41:37–44:40`), `Emission` / `Linear Color Blending` / `Alpha Lock` / `RGB Curves` in `5nwoGU_ZmhY` (`31:56–34:46`), and all of `9mQMGIa96wg` are transcript-verified without extracted keyframes; the optional 2K stylized shield exercise is proposed rather than executed. No browser viewport preview or learner usability test has been run yet.
- Digest breakdowns live in the Git-ignored workspace at `vb-workspace/notes/digests/2026-12-07/video_*.md`.
