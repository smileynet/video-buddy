# 2.5D projected Blender set guide

Open `guide.html` directly. It teaches the method from Pat & Purry Draw Stuff's *How to make 2.5D Blender scenes with Projection Mapping (no AI)*. You split a painting into transparent layers, match the camera with fSpy, project each layer onto simple boxes with an emission shader, use flat cards where you can, add one animated element, and move a duplicate camera while the projection camera stays locked. It includes a decision table (flat card, projected box or real edge), camera-move limits, and free alternatives to the creator's paid tools.

## Retained material

- `guide.html`: the lesson. It needs no external runtime; video and reference links go online.
- `evidence/`: nine source frames extracted at exact timestamps (1:18, 1:25, 2:30, 5:12, 6:38, 7:17, 11:45, 14:00, 16:38) and visually inspected. Hashes are in `provenance.json`.
- `provenance.json`: source hashes, researched references (checked 2026-12-02) and executed checks.
- `starter/`: our optional headless Blender script, which builds a toy projected set and renders the camera-move limits. Its renders go to the ignored `starter/out/`. Two small JPGs from its run are kept in `starter/evidence/`.

Executed on Linux with Blender 4.5.9 LTS: the starter end to end. A headless Chromium check at desktop and mobile widths found no broken images, console errors or horizontal overflow, and confirmed keyboard disclosures and in-page anchors work. Also checked there: that the Images as Planes operator is built in, and that Blender treats GIF as a movie format. On 5 December 2026 (ticket 54), steps 3–8 were run headless on a real painting in Blender 4.5.9 and 5.2.5 LTS with the fSpy importer 1.0.3 and Ucupaint 3.0.2; see `docs/architecture/spikes/animation-blender-projection-results.md` and its visual review page. Ticket 71 then ran 180 variants of door thickness, chair cards, doorway reveals, floor/wall extension (mirror padding, unwarped flats, LaMa outpainting) and floor normal maps on the same painting; see `docs/architecture/spikes/animation-blender-projection-variants.md`. Not tested: the fSpy app (that run used a script-written `.fspy`), Blenspy, the add-ons' panels, hand-painted hidden areas, straightened small-object flats and Moho. No reader has tried the guide yet.

Sibling guides from the same digest: [`../ai-2d-dialogue-scenes/`](../ai-2d-dialogue-scenes/), [`../ai-animation-ready-stills/`](../ai-animation-ready-stills/) and [`../animation-principles-for-ai/`](../animation-principles-for-ai/). The breakdown with visual notes is in the ignored workspace at `vb-workspace/notes/digests/2026-12-02/video_G2EGrci6E6A.md`. Raw video and the transcript also stay in the ignored workspace.
