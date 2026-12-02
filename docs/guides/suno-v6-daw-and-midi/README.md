# Suno-to-DAW: Sounds, Stems, MIDI & Reproduction

Open [`guide.html`](guide.html) directly in any browser. It covers moving musical ideas out of Suno v6 and Suno Studio into your own DAW:

1. **Generate targeted snippets in `Create → Sounds`** — configuring `V6`, `One Shot` vs `Loop` (noting imperfect 8-bar loop edges), manual `BPM`, `Key` piano/scale picker, and chord/texture prompts.
2. **Extract stems and MIDI in Studio** — opening snippets via `... → Edit → Open in Studio → Multi-Track` (Premier plan · 50 credits), soloing clean melodic stems (`Keyboard`, `Synth`), running `Get MIDI`, and using `Remove Effects` if staying in Studio.
3. **Fix half-time BPM imports in your DAW** — declining project tempo overwrites, catching half-time header tags (e.g., `81 BPM` on `160 BPM` tracks), applying Ableton Live `Pitch and Time → x2` plus right-edge clip extension, and equivalent double-time commands in other DAWs.
4. **Decide when to replace AI audio 100%** — choosing between Suno Studio, `.mid` export, and full DAW re-tracking (using Suno strictly as a rough songwriter demo or high-`Weirdness` texture source when Remaster hits an audio ceiling or you need swing and arrangement overrides).

## Files

- `guide.html`: self-contained HTML guide (two inline SVGs, 3-option decision cards, expandable Try / Check / If stuck blocks, Keep handy table, and full source notes).
- `evidence/`: four visually inspected screenshots (`sounds-bpm-key.jpg`, `open-in-studio-multitrack.jpg`, `studio-stems-81bpm.jpg`, `studio-to-ableton-midi.jpg`). Exact dimensions, byte sizes, and SHA-256 checksums are recorded in `provenance.json`.
- `provenance.json`: source video URLs, upload dates, inspected frame checksums, and verification notes (`checked: "2026-12-01"`).

No external runtime or build step is required. No live DAW MIDI import or Suno Studio export was executed outside the documented sources.
