# 3D Earth documentaries with Claude & Blender guide

Open `guide.html` directly in a browser. It teaches Leverage Wolf's seven-step elevation-data documentary pipeline from [*How I Make 3D Earth Documentaries With Claude + Blender (Full Workflow)*](https://www.youtube.com/watch?v=Kub0f5EK_tc) (`Kub0f5EK_tc`): unfilmable geographic question → public-domain NOAA ETOPO 2022 grid + USGS citation rule → word-timestamped narration clock → 2–3s shot pacing → single-number sea-level plane → 90s stills gate → numbered PNG frames and ducked audio.

## Retained material

- `guide.html`: offline dark-themed guide sharing the `claude-blender-workflow` suite nav, Try/Check/If-stuck disclosures, and NOAA ETOPO 2022 `CC0-1.0` documentation.
- `evidence/`: five CLI-selected source frames (`1:10`, `1:51`, `3:28`, `3:40`, `5:43`), visually inspected and SHA-256 recorded in `provenance.json`.
- `provenance.json`: source hashes, NOAA ETOPO 2022 check (`2026-12-13`), and verification boundaries.

## Verification & limits

- **Artifact checks:** HTML parse, relative link/`#fragment` resolution, evidence SHA-256 checks, and `pre-commit` on the guide directory.
- **Not executed here:** No NOAA GeoTIFF download, Blender terrain render, or FFmpeg pass ran in this session; the packaged skill is in the creator's paid Skool community.
