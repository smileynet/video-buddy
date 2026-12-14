# Code grey-box AI video guide (Three.js + HyperFrames & C++ Motion Guide)

Open `guide.html` directly in a browser. It teaches Chase AI's five-step grey-box workflow across both [*Forget Blender. ThreeJS + Claude Is The NEW AI Video Meta*](https://www.youtube.com/watch?v=a23gfI0mVqw) (`a23gfI0mVqw`, Dec 10, 2026) and [*GPT 6.3 Astra + C++ = Disgustingly Good AI Videos*](https://www.youtube.com/watch?v=ezoixH2YtUQ) (`ezoixH2YtUQ`, Dec 14, 2026): replacing Blender blocking with either Three.js + `npx hyperframes` or the lightweight MIT C++ starter (`cth9191/cpp-motion-guide`), pairing empty location plates with character sheets in multi-ref HappyWan prompts, and using 480p triage + FFmpeg single-shot edits.

## Retained material

- `guide.html`: offline dark-themed guide sharing the `claude-blender-workflow` suite nav, `step-2-grey-box.md` transcription, *WHITEOUT* & *RISE* benchmark tables, `BENCHMARK.md` domain-DSL insight, and sponsored/credit disclosures.
- `evidence/`: nine CLI-selected source frames—five from `a23gfI0mVqw` (`5:31`, `6:01`, `8:19`, `11:12`, `11:58`) and four from `ezoixH2YtUQ` (`1:01`, `1:09`, `5:19`, `13:00`), all visually inspected and SHA-256 recorded in `provenance.json`.
- `provenance.json`: source hashes, Whisper caption-fallback note, `heygen-com/hyperframes` (Apache-2.0) and `cth9191/cpp-motion-guide` (MIT) checks (`2026-12-13` / `2026-12-14`), local RTX 5070 `alpine` smoke-test timings, and verification boundaries.

## Verification & limits

- **Executed locally (`2026-12-14`):** Cloned `cth9191/cpp-motion-guide` into `.references/cpp-motion-guide`, ran `python doctor.py` (Windows 11, Python 3.10.11, MSVC x64, FFmpeg + FFprobe ready), and ran `python guide.py alpine` on `NVIDIA GeForce RTX 5070` (`3.68 s` engine compile, `2.27 s` film compile, `2.081 s` cold / `1.723 s` warm for 120 1080p `bt709` frames).
- **Artifact checks:** HTML parse, relative link/`#fragment` resolution, evidence SHA-256 checks, and `pre-commit` on the guide directory.
- **Not executed here:** Neither `npx hyperframes`, Higgsfield MCP, HappyWan, nor the full 12-shot *WHITEOUT* / *RISE* agent runs were executed here. No live browser viewport check or reader trial has run yet.
