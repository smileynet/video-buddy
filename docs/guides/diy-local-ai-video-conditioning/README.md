# DIY Local AI Video Conditioning (`--pass depth` / `--pass ids` + `Wan 2.1 VACE` + `FFmpeg bt709`)

Step-by-step Body B alternative to hosted Higgsfield/HappyWan restyling accompanying [`threejs-greybox-ai-video`](../threejs-greybox-ai-video/guide.html).

## Files

- [`guide.html`](guide.html) — Self-contained dark-blue Body B walkthrough.
- [`evidence/alpine-guide-f60.jpg`](evidence/alpine-guide-f60.jpg) — Tested local RTX 5070 `--pass guide` frame 60 still.
- [`evidence/alpine-depth-f60.jpg`](evidence/alpine-depth-f60.jpg) — Tested local RTX 5070 `--pass depth` frame 60 still.
- [`evidence/alpine-ids-f60.jpg`](evidence/alpine-ids-f60.jpg) — Tested local RTX 5070 `--pass ids` frame 60 still.
- [`provenance.json`](provenance.json) — Source, SHA-256 still evidence, RTX 5070 timings, and partial-readiness ledger.

## Verification

```powershell
uv run python tools/validate_guides.py --pages docs/guides/diy-local-ai-video-conditioning/guide.html --provenance docs/guides/diy-local-ai-video-conditioning/provenance.json
```
