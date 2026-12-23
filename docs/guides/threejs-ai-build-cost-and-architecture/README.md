# Cost and architecture trade-offs for AI-built Three.js scenes

Synthesizes `BayOupeBCAU`, `SNiOGPa752Q`, and local Spike S2 into one strict-CSP, Depot-aligned HTML guide ([guide.html](guide.html)).

## Contents

- `guide.html` — interactive 4-stage architecture & cost guide using shared assets in `../assets/`.
- `evidence/` — 6 pixel-verified keyframes documenting receipts, omissions, and disclosures.
- `provenance.json` — exact byte lengths and SHA-256 hashes.

## Verification

```powershell
uv run python tools/validate_guides.py --strict-depot --pages docs/guides/threejs-ai-build-cost-and-architecture/guide.html --provenance docs/guides/threejs-ai-build-cost-and-architecture/provenance.json
```

Not executed here: live WebGL/Playwright rendering of Spike S2 outputs or browser visual inspection of this page.
