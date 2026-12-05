# Arrange a track so every part has room (M2)

Open `guide.html` directly; it needs no server or build step. It teaches the five arranging tips from Ear Opener's *Arranging Your Music 1: Techniques And Tips*: distinctive part shapes, separate ranges, instrument teams, staggered entries and drop-outs, and where to study arrangements. NoodleCafé's *The Entire Songwriting Process Explained in 250 Seconds* supplies the one-change-per-section rule and call and response. Each section has listening-based Try / Check / If stuck steps (our application), and there is an optional rearrangement exercise.

It belongs to the music craft guides: start at `../music-craft-hub/`. Song structure is in `../song-structure-and-songwriting/` (M1).

## Files

- `guide.html`: the lesson, with two of our SVG diagrams (range lanes, entry map). Styling is copied from the animation hub. Its only external links are the source videos and the dated DAW pages.
- `evidence/`: three CLI-selected Logic Pro frames from the Ear Opener video (`frames`, OCR on), visually inspected and resized to 960 px. Hashes are in `provenance.json`.
- `provenance.json`: sources, transcript hashes, researched DAW facts (checked 2026-12-05) and the checks run.

## Checks

Artifact checks only: the page parses, local links and anchors resolve (sibling music guides were being written in parallel at the time), and `pre-commit` passes on this folder. No arrangement was built or auditioned, nothing in the DAW table was installed, the layout has not been inspected in a browser, and no reader has used the guide yet.

Both source notes were finalized by the CLI in the ignored workspace: `vb-workspace/notes/arranging-your-music-1-techniques-and-tips.md` and `vb-workspace/notes/the-entire-songwriting-process-explained-in-250-seconds.md`. Neither video had YouTube captions (`has_captions: false`), so transcripts are local speech-to-text.
