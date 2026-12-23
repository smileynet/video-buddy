# Meta Muse Video 2 workflow, pricing, and open alternatives

Synthesizes three Muse Video 2 videos (`VNbNPngTN_I`, `OdyRCvcYy9g`, `MAkBpsgcjeY`) into one strict-CSP, Depot-aligned HTML learning guide ([guide.html](guide.html)).

## Contents

- `guide.html` — interactive 4-stage workflow & pricing guide using shared assets in `../assets/`.
- `evidence/` — 6 pixel-verified source frames supporting the pricing, UI-contradiction, and upscaling callouts.
- `provenance.json` — exact byte lengths and SHA-256 digests for `guide.html` and all 6 evidence images.

## Verification

```powershell
uv run python tools/validate_guides.py --strict-depot --pages docs/guides/meta-muse-video-2-workflow/guide.html --provenance docs/guides/meta-muse-video-2-workflow/provenance.json
```

Not executed here: paid Meta/Higgsfield API renders, Topaz Starlight 2.7, LTX-2.5 local runs, and live browser visual inspection.
