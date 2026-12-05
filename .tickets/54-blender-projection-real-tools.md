---
id: "54"
title: "Run the 2.5D projection guide with real fSpy, Ucupaint and a real painting"
status: done
blocked_by: []
spec: "apply-build"
priority: medium
validation_criteria:
  - "docs/architecture/spikes/animation-blender-projection-results.md exists with a disposition"
  - "tkt validate exits 0"
tags: ["animation-guides"]
---
# Run the 2.5D projection guide with real fSpy, Ucupaint and a real painting

## What to build

A bounded verdict on this guide claim: G4's steps 3–5 (fSpy camera match, project from view, Ucupaint emission + alpha) work on current Blender; only the starter with a generated stand-in painting has been executed (Blender 4.5.9: 6° orbit held, 35° smeared). The fSpy importer install was blocked by permissions during the build.

**Cost class:** Local, free.

## Method

Install the official fSpy importer 1.0.3 and Ucupaint on Blender 4.5.9 LTS (and 5.x if available); run a hand-painted or AI-painted living-room still through all eight G4 steps; measure camera-move limits on that painting using `docs/guides/blender-2-5d-projection/starter/projected_set.py` as the baseline.

## Decision this unblocks

Whether G4 steps 3–5 become Tested, plus importer compatibility notes for 4.5/5.x.

## Context

Intent source: user request on 2026-12-02 ("File all as tickets") after the four animation guides were built from the 2026-12-02 animation digest. Guides: `docs/guides/ai-2d-dialogue-scenes/` (G1), `docs/guides/ai-animation-ready-stills/` (G2), `docs/guides/animation-principles-for-ai/` (G3), `docs/guides/blender-2-5d-projection/` (G4); each has `README.md` and `provenance.json` with sources, researched prices (dated 2026-12-02) and what was executed. Every generation-quality claim in G1–G3 is currently the creator's, not ours.

Spike rules: prototype code and raw outputs stay out of production code; record exact model/host/version, prompts, seeds, settings, cost and failures; use the guide's evidence labels (Source / Docs / Adaptation / Tested). Paid generation needs the user's explicit OK and account before spending; re-check prices first. Credentials follow AGENTS.md (`.env.local`, report presence only). Do not use the flamingdragon GPU without a benchctl lock check and user OK.

## Acceptance criteria

- [x] `docs/architecture/spikes/animation-blender-projection-results.md` records setup, raw-output locations, measurements, limitations and a keep / revise / unresolved disposition.
- [x] Each affected guide claim is relabelled (Tested under stated conditions, revised, or left as Source with the gap stated) and its `provenance.json` lists the run.

## Out of scope

Production pipeline integration; unmeasured "winner" claims; spending beyond the stated cost class without asking.

## Note — 2026-12-05

By: anonymous

<!-- tkt-note:v1 1036264-1796481077976151764 -->
2026-12-05: installs done on the user's instruction ('install all needed'). fSpy importer 1.0.3 (fSpy-Blender-1.0.3.zip, sha256 ac10ee2b…f207) and Ucupaint 3.0.2 (ucupaint-no-auto-update-3.0.2.zip as a Blender extension, sha256 0f3d42b8…eb2) installed and enabled headless in separate user folders via BLENDER_USER_RESOURCES: Blender 4.5.9 LTS at /tmp/claude-1000/-home-sam-code-video-buddy/3cca4f12-3928-40b9-9183-76f44902bb76/scratchpad/spike54/blender-user and Blender 5.2.5 LTS at /tmp/claude-1000/-home-sam-code-video-buddy/3cca4f12-3928-40b9-9183-76f44902bb76/scratchpad/spike54/blender-user-5.2. Both register cleanly; bpy.ops.fspy_blender.import_project exists in both. The user's normal Blender config is untouched. fSpy app 1.0.3 AppImage (sha256 2feaac48…770) is executable and libfuse2 is present; not launched. Scratch is tmpfs, so a reboot clears these folders. Still open: who makes the .fspy camera-match file (it needs the fSpy app's GUI), and the run itself.

## Resolution (2026-12-05)

G4 steps 3-8 run headless on a real painting in Blender 4.5.9 and 5.2.5 with fSpy importer 1.0.3 and Ucupaint 3.0.2. Disposition: keep the steps; tested importer and Ucupaint Emission+Alpha; revise step 8 to pair orbits with a push-in; fSpy app, portrait FOV handling and hand-painted step 1-2 unresolved. Commit 7cdb956.

### Verification
1. ✓ docs/architecture/spikes/animation-blender-projection-results.md exists with a disposition — "docs/architecture/spikes/animation-blender-projection-results.md (commit 7cdb956) records setup, scripts, raw-output locations, measurements (locked mean diff 2.58/255; coverage per move), limitations and keep/revise/unresolved disposition; review.html holds the visuals"
2. ✓ tkt validate exits 0 — "guide.html relabelled (importer, Ucupaint, locked match, step 8 push-in, limits, tools table, provenance list); provenance.json executed_checks lists the ticket 54 run and the 5.2.5 starter rerun; tkt validate exit 0; pre-commit passed on all changed files"
