# Blender AI add-ons guide

Open `guide.html` directly. It teaches the test from NewCgi's *best Ai addons for blender*: an AI tool earns its place when it does a repetitive first pass in seconds and leaves you in control. It applies that test to six production stages: geometry clean-up, UV seams, background props, surfaces and materials, 2.5D depth, and video motion capture. Each featured add-on is shown with what its store page says about price, local versus online processing, OS, GPU and Blender version. A fit table and free or open alternatives help the reader choose one add-on to trial.

## Retained material

- `guide.html`: the lesson. It needs no external runtime.
- `evidence/`: four CLI-selected source frames (1:42, 4:39, 7:31, 11:13), visually inspected. Hashes are in `provenance.json`.
- `provenance.json`: source hashes, the researched pages (checked 2026-12-01) and the execution status.
- `trial/`: our optional headless UV unwrap trial. `trial/README.md` has the which-to-use-when guidance, findings, commands and the free and open alternatives to Auto Unwrap. `trial/results.md` has every result table; `trial/compare.html` is the visual comparison page, one self-contained file with its images embedded. `trial/research-judging.md` explains how results are judged, `trial/next-spikes.md` records both spike rounds, and `trial/findings-prompt.md` is a hand-off prompt. Outputs go to the ignored `trial/out/`.

Executed: the UV trial only. It covered 35 setups on three stand-in models, plus a composite, a two-layer lightmap check and a breadth check on 14 common test models: Blender's built-in unwrap methods tuned several ways, UVgami's OptCuts and xatlas engines, Mio3 UV and UniV as finishing passes, and Auto Unwrap 2 (a user-supplied purchase, kept in the ignored `trial/out/`), on Blender 4.5.9 and 5.2.5. An adversarial critic reviewed the measures and conclusions twice. No other featured add-on or AI model was installed. Prices are Superhive Cyber Sale prices that end 2 December 2026, and the fit column reflects this machine (Linux, Blender 4.5.9 LTS, RTX 3070 8 GB). No reader has used the guide yet.

The source-first note was finalized by the CLI into the ignored `vb-workspace/notes/`. Raw video and captions also stay in the ignored workspace.
