# AI game levels and spell VFX guide (G4)

Open `guide.html` directly in a browser. It combines Imaginate's Episode 1 ([*I Made Magic Spells for My Game With AI*](https://www.youtube.com/watch?v=hmOUrpNCoxA), `hmOUrpNCoxA`) and Episode 2 ([*I Designed a Map for My Game*](https://www.youtube.com/watch?v=cs2DxQdUD5M), `cs2DxQdUD5M`): code-generated gray-box levels with a `1 m / 3 m` height linter, layout-locked paint-overs, scripted Blender kits vs. polished Meshy props, and choosing between particles, UV-scrolling painted meshes, and recursive code lightning.

## Retained material

- `guide.html`: offline dark-themed guide (Body A structure, inline SVG workflow/decision map, Try/Check/If-stuck disclosures, free vs. hosted route comparison).
- `evidence/`: five CLI-selected source frames (`1:17` and `1:46` from `cs2DxQdUD5M`; `4:20`, `5:23`, and `5:47` from `hmOUrpNCoxA`), visually inspected and SHA-256 recorded in `provenance.json`.
- `provenance.json`: source hashes and verification boundaries.

## Verification & limits

- **Artifact checks:** HTML parse, relative link/`#fragment` resolution, evidence SHA-256 checks, and `pre-commit` on the guide directory.
- **Not executed here:** Unity, Blender, Meshy, and shader code were not executed in this session. No live browser viewport check or reader trial has run yet.
