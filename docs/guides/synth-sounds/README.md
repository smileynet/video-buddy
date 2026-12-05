# Twelve iconic synth sounds and how to rebuild them (M5)

Open `guide.html` directly; it needs no server or build step. It teaches the twelve sounds in *Every Iconic Synth Sound Explained (You've Heard All of These)* from the Synthesizers channel: supersaw, Reese bass, Juno pad, hoover, wobble bass, acid bass, synth brass, sequenced bass, G-funk lead, FM electric piano, orchestra hit and chiptune lead. Each card gives the recipe, the hardware and the records the video names, plus a "Try it" recipe for Surge XT, a free synth (our application, untested).

It belongs to the music craft guides: start at `../music-craft-hub/`. Related: `../arranging-music/` (M2) and `../suno-v6-prompting/`.

## Retained material

- `guide.html`: the lesson, with one SVG diagram of ours (the signal chain). Needs no external runtime; video links go to YouTube.
- `evidence/`: two source frames, visually inspected and resized to 960 px wide: the video's grid of all twelve sounds (2:36) and a sine/saw/impulse spectrum comparison (11:49, cropped to the panel). Hashes are in `provenance.json`.
- `provenance.json`: source, transcript hash, researched Surge XT and Vital facts (checked 2026-12-05) and the checks run.

Checks: artifact checks only (HTML parses, links and anchors resolve, pre-commit). No synth was run; the "Try it" recipes are built from Surge XT's manual and have not been played. No browser view was inspected and no reader has used the guide.

The source note was finalized by the CLI at `vb-workspace/notes/every-iconic-synth-sound-explained-you-ve-heard-all-of-these.md`, in the ignored workspace. The transcript is local Whisper output; the video had no YouTube captions. Whisper misspelled several names; the guide uses their usual spelling.
