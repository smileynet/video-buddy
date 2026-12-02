---
id: "61"
title: "Relabel the animation guides' claims from the media-helper spike results"
status: open
blocked_by: []
spec: "apply-build"
priority: medium
validation_criteria:
  - "all four guides' provenance.json list the media-helper results they rely on"
  - "tkt validate exits 0"
tags: ["animation-guides"]
---
# Relabel the animation guides' claims from the media-helper spike results

## What to build

The four animation guides state, for each generation claim, whether it was measured, under which conditions, and through which media-helper route.

## Context

Intent source: user request on 2026-12-02 to adapt the Seedance-related advice to `~/code/media-helper` rather than hosted Seedance. The spikes moved there as media-helper tickets 66–74 (smileynet/media-helper):

| Ticket | Spike | Replaces video-buddy |
|---|---|---|
| 66 | Holds on twos | 47 |
| 67 | Motion rhythm | 48 |
| 68 | Reference roles | 49 |
| 69 | Texture readiness | 50 |
| 70 | Turnaround methods | 51 |
| 71 | Preview tiers | 52 |
| 72 | Local image-to-video worker | 53 |
| 73 | Dad banter scene | 55 |
| 74 | Port findings into mh skills | (new) |

Those tickets cancel video-buddy 47–53 and 55. The video-buddy tickets that remain:
- 54: the G4 Blender spike;
- 56: the G3 checklist trial;
- 57–60: pipeline fixes.

Guides:
- `docs/guides/ai-2d-dialogue-scenes/` (G1)
- `docs/guides/ai-animation-ready-stills/` (G2)
- `docs/guides/animation-principles-for-ai/` (G3)
- `docs/guides/blender-2-5d-projection/` (G4)

Each guide's `provenance.json` records sources and evidence labels. Follow `docs/agents/video-guide-authoring.md`, "Evidence vocabulary": Source, Docs, Adaptation, Tested.

Start this work once media-helper ticket 74 is done, or relabel piecemeal as each spike result lands. tkt can't express cross-repo blockers, so this ticket stays open on the frontier. Check media-helper's board before claiming it.

## Acceptance criteria

- [ ] Every guide claim covered by a media-helper spike carries its result: Tested under stated conditions, revised, or Source with the gap stated. Each cites the media-helper results file.
- [ ] G1 and G2 gain a "For your setup: media-helper" route wherever a spike recommends one (`mh flows video`, `mh image gen`, or the deterministic `mh` route).
- [ ] Each guide's `provenance.json` lists the spike runs it now relies on.
- [ ] If the banter scene spike (media-helper ticket 73) produced an example, G1 links it as a companion labelled executed under stated conditions.
- [ ] pre-commit passes on changed files.
