# Agent code review & invariants guide

Open `guide.html` directly in a browser. It synthesizes [Anthropic's *Claude Code Review, explained*](https://www.youtube.com/watch?v=ghg9q7ptPtg) (`ghg9q7ptPtg`, Dec 10, 2026) and [Jonathan Blow on *Why LLMs Can't Reason About Code*](https://www.youtube.com/watch?v=aDiFBrINouA&t=35s) (`aDiFBrINouA`, Dec 10, 2026): drawing the leaf-vs-invariant boundary, tuning code review on three outcome metrics to prevent 50-round intent drift, gating findings behind Finder + Verifier consensus, and steering reviews with `REVIEW.md`.

## Retained material

- `guide.html`: offline dark-themed guide with upfront Team/Enterprise vs. local/OSS route table, inline SVG workflow diagram, Try / Check / If stuck blocks, and copyable `REVIEW.md` starter.
- `evidence/`: eight CLI-selected source frames—six from `ghg9q7ptPtg` (`1:39`, `2:18`, `4:01`, `4:44`, `5:05`, `5:42`) and two definition cards from `aDiFBrINouA` (`0:41`, `10:05`), all visually inspected and SHA-256 recorded in `provenance.json`.
- `provenance.json`: source JSON/transcript hashes, Whisper fallback note (`aDiFBrINouA`), researched `REVIEW.md` / `The-PR-Agent/pr-agent` (MIT) citations (`2026-12-14`), and verification boundaries.

## Verification & limits

- **Artifact checks:** HTML parse, relative link/`#fragment` resolution, evidence SHA-256 checks, and `pre-commit` on the guide directory.
- **Not executed here:** Neither managed Claude Code Review (Team/Enterprise), local `/code-review`, nor `PR-Agent` was run on a live PR here. No live browser viewport check or reader trial has run yet.
