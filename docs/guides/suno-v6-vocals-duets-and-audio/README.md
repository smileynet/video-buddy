# Vocals, Duets & Audio-to-Band in Suno

Open [`guide.html`](guide.html) directly in any browser. It covers four vocal and audio-input workflows across Suno v6 and Suno Studio:

1. **Deterministic duets in Studio** — locking a solo song to `On Beat`, generating an opposite-gender `Cover`, aligning both stems with `Shift+Click`, deleting the duplicate music bed, and comping lines with `/` crossfades, second Studio vocal tracks, `A:`/`B:` lyric splits, and recursive vocal stem separation.
2. **Voice-to-full-band layering** — turning beatboxing, humming, sung riffs, and mouth percussion into `Drums`, `Guitar`, `Bass`, and `Percussion` Covers (`Copy to Main`), plus v6 Simple mode `Add audio` hum-to-instrument insertions.
3. **Vocal identity locking** — saving `Voices` (from songs, a cappella uploads, or non-vocal/`Suno speech` clips), reusing `Personas` and signature track voices (`Audio Influence` up to `100%` in v6), and training `Custom Models` (6+ catalog tracks, 100 credits).
4. **Optional third-party real-voice swap** — extracting lead stems with `Get Stems`, swapping timbre in Controlla Voice (`Instant Clone` `>15s` or `Studio Models`), and re-importing `.wav` vocals into Suno Studio with MP3-loss and pitch/key checks.

## Files

- `guide.html`: self-contained HTML guide (two inline SVGs, contrast comparison, expandable Try / Check / If stuck blocks, Keep handy table, and full source notes).
- `evidence/`: six visually inspected screenshots (`duet-cover-setup.jpg`, `duet-4track-align.jpg`, `duet-crossfade-comp.jpg`, `recursive-vocal-stems.jpg`, `controlla-voice-swap.jpg`, `studio-vocal-reimport.jpg`). Exact dimensions, byte sizes, and SHA-256 checksums are recorded in `provenance.json`.
- `provenance.json`: source video URLs, upload dates, inspected frame checksums, and verification notes (`checked: "2026-12-01"`).

No external runtime or build step is required. No live reader test or third-party Controlla Voice swap was executed outside the documented sources.
