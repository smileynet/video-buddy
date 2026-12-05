# OCR spike, wider check: RapidOCR against EasyOCR on 262 real frames

Date: 2026-12-05. Follow-up to ticket 63 ([ocr-rapidocr-results.md](ocr-rapidocr-results.md)), recorded on ticket 62. **Verdict: the ticket 63 result holds at scale. Where the two engines disagree, RapidOCR is right about 2.3 times as often as EasyOCR, mostly because EasyOCR misses text that RapidOCR reads. RapidOCR also emits more junk (icons read as letters). Adopt RapidOCR on the CPU as the full-frame engine.** This spike changes no production code.

## Why

Ticket 63 scored 20 hand-labelled lines. That is enough to rank the engines on those lines but not to trust a swap across the kinds of frames the app sees. This check runs both engines over every saved frame of ten workspace videos and labels a sample of the places where they disagree.

## Protocol

- **Frames:** all 262 JPEGs saved under `vb-workspace/notes/media/<id>/` for ten videos: G2EGrci6E6A, x1qwuKq9c4Y, dRDU8HXVzi8, oiVnIoRoDV0, jHcgp-wG8QI, \_gAqfQwHQs4, gij7lpQv-qo, Igcb3alhVFU, YtULPT1aBWM, Cj1-tg6BNbE. They cover Blender, game-map, music, AI tool and talking-head tutorials.
- **Engines** ([run_frames.py](ocr-rapidocr/wide/run_frames.py)):
  - EasyOCR as the app runs it: English, GPU, default `readtext`, detections at confidence ≤ 0.3 dropped.
  - RapidOCR 3.10 with PP-OCRv6 small detection and recognition, ONNX Runtime CPU, orientation classifier off, default text score.
- **Regions** ([compare.py](ocr-rapidocr/wide/compare.py)): boxes from both engines that sit on the same line and touch or nearly touch are grouped into one region. Each region is then:
  - *agree*: same text after removing whitespace;
  - *differ*: both engines read something different;
  - *rapidocr_only* or *easyocr_only*: only one engine found anything there.
- **Sample:** 80 regions drawn with a fixed seed, round-robin across the ten videos (8 per video): 30 *differ*, 30 *rapidocr_only*, 20 *easyocr_only*. Each was cropped onto a sheet with no engine text and labelled from the image alone ([labels.json](ocr-rapidocr/wide/labels.json)). Icons, pixel art and blur were labelled as no text. Eight unreadable crops were excluded.
- **Scoring** ([score_labels.py](ocr-rapidocr/wide/score_labels.py)): case and whitespace ignored. A region with text counts as *usable* when the character error rate is at most 0.2. A no-text region is correct when the engine returned nothing. Category results are scaled up by each category's size to estimate totals.
- **Files:** raw engine outputs are [easyocr-frames.json.gz](ocr-rapidocr/wide/easyocr-frames.json.gz) and [rapidocr-frames.json.gz](ocr-rapidocr/wide/rapidocr-frames.json.gz). The sample with both engines' text is in [sample.json](ocr-rapidocr/wide/sample.json).

## Results

Of 11,409 regions, the engines agree on 3,404 (30%). The other 8,005 are where a choice of engine changes the note.

| Category | Regions | What the labels show |
|---|---|---|
| agree | 3,404 | not labelled |
| differ | 3,294 | RapidOCR usable on 23 of 27 text regions (14 exact); EasyOCR on 14 (5 exact). Character errors: RapidOCR 38 of 388, EasyOCR 108 of 388. |
| rapidocr_only | 4,338 | 22 of 26 were real text that EasyOCR missed entirely; RapidOCR read 15 of them usably. The other 4 were icons RapidOCR turned into letters. |
| easyocr_only | 373 | 13 of 17 were icons or texture that EasyOCR turned into letters. 4 were real text RapidOCR missed (EasyOCR read 2 usably). |

Estimated over all 8,005 disagreement regions:

| | Right | Junk text emitted | Real text missed |
|---|---|---|---|
| RapidOCR | ~5,400 | ~900 | ~90 |
| EasyOCR | ~2,300 | ~510 | ~3,670 |

Examples of what EasyOCR missed and RapidOCR read: `Grease Pencil`, `Coding agent setup`, `TARREN MILL`, `Set Camera`, and most of `User Perspective (1) Scene Collection | Cube.004`. The junk differs by engine: EasyOCR's is mostly single characters from icons (`0`, `2`, `L`, `@`). RapidOCR's is fewer but longer, such as `W82` from an icon, a CJK character from a box, and runs like `nnNntnAtA` from pixel-art texture.

## Cost

| Engine | Device | Model load | 262 frames | Per frame | Boxes found |
|---|---|---|---|---|---|
| EasyOCR | RTX 3070 | 4.2 s | 168.7 s | 0.64 s | 9,054 |
| RapidOCR | CPU | 1.0 s | 313.5 s | 1.2 s | 13,769 |

RapidOCR on the CPU takes about twice as long as EasyOCR on the GPU. For a typical intake of 20 to 40 frames that is 25 to 50 s, with no GPU, torch or cuDNN dependency. Ticket 63 measured RapidOCR's CUDA provider separately.

## What this means for video-buddy

- **Swap the engine:** RapidOCR should replace EasyOCR for full-frame OCR. The biggest gain is coverage: EasyOCR drops most small UI labels that RapidOCR reads.
- **Filter junk:** RapidOCR's junk includes repeated-letter runs from textures, so a plain length filter won't catch it. A score threshold or a check for non-word character runs is worth tuning in ticket 62; it is not a reason to keep EasyOCR.
- **Keep Tesseract for crops:** ticket 63 found RapidOCR weak on tight crops. Nothing here tests crops.

## Limits

- **Agent labels:** the labels were made by the agent (Claude) from the crops, not by a person. Nobody has checked them.
- **Known category:** the labeller saw no engine text, but sample IDs were grouped by category, so it knew which kind of disagreement each crop came from.
- **Small sample:** 72 scored regions. The totals are scaled estimates; with 22 to 27 labelled regions per category, each category's rate carries roughly ±10 to 20 points of sampling uncertainty.
- **Agreement not checked:** regions where both engines return the same wrong text count as *agree* and are not measured.
- **Region grouping:** grouping by line and proximity sometimes joins neighbouring labels, which can count a partial read as *differ*.
- **One configuration each:** EasyOCR at the app's settings, RapidOCR at its defaults on the CPU.
