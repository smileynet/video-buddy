---
id: "45"
title: "Publish the Claude Code learning guide as rich HTML"
status: done
blocked_by: []
priority: medium
validation_criteria:
  - "A rich responsive HTML guide for P3TCZ2xrvbo exists with local assets and source links"
  - "Desktop mobile keyboard and source-link checks have recorded outcomes or explicit blockers"
tags: ["workflow-spikes"]
---

# Publish the Claude Code learning guide as rich HTML

## What to build

Deliver the learning guide for Gui Ferreira's “What Claude Code Can Do That You Haven't Tried” as a rich, responsive HTML lesson, with a readable whole-approach overview, topic navigation, source evidence, expandable action/check/recovery help and an explicit execution-status note.

## Intent and starting context

User requested this video guide on October 28, 2026, then clarified: “Learning guides should be rich html.” The session finalized a Markdown source note but only updated the reusable skill after that correction. The HTML artifact remains outstanding; the format rule is already implemented.

Read `docs/agents/video-guide-authoring.md`, `docs/agents/video-guide-user-pathways.md`, `docs/templates/video-guide.md`, and `docs/guides/native-browser/README.md` plus `guide.html`. Use the tracked skill at `docs/agents/skill-candidates/video-guide/SKILL.md`. Source: https://www.youtube.com/watch?v=P3TCZ2xrvbo (NDC Conferences, uploaded October 28, 2026).

Reuse existing ignored workspace artifacts when present: source/transcript ID P3TCZ2xrvbo and the finalized note titled `what-claude-code-can-do-that-you-haven-t-tried-gui-ferreira-ndc-oslo-2026.md`. On a fresh checkout, recover through the CLI intake contract and the source URL rather than relying on those local files. Preserve source/researched/application distinctions. Publish the HTML and selected assets in the established guide location; use repository artifact-retention guidance when promoting media.

The browser tool rejected file-protocol preview in this session. Do not work around that policy denial; record any inspection blocker. No browser layout or learner-performance claim has been established for this guide.

## Acceptance criteria

- [x] An HTML lesson and required local assets are present in the established guide location and returned as the primary deliverable.
- [x] The overview, six teaching topics, source timestamps and action/check/recovery content retain source fidelity and clear provenance.
- [x] Required constraints and immediate recovery remain visible with optional panels closed.
- [x] Desktop/mobile layout, keyboard navigation/disclosures, source links and local assets have recorded check outcomes or specific unresolved blockers.
- [x] The finalized Markdown source note is linked as supporting material; authored guidance is distinguished from actually executed Claude workflows.

## Scope

Capture the remaining artifact work during wrap-up; do not start a new build during session close. No model benchmark, Claude installation, public hosting or tool integration is required.

## Resolution (2026-12-05)

Done in ec760cc. docs/guides/claude-code-hidden-features/guide.html is the primary deliverable: overview with the speaker's four buckets, six teaching topics, a Start here action, Try/Check/If stuck disclosures, For-your-setup notes from the Claude Code docs (checked 5 Dec 2026 by a docs subagent; e.g. 'slash code' is /goal, cost is /usage, /simplify uses four agents not three), a Keep handy lookup with topic links and returns, and a sources/execution section. Source recovered fresh via CLI ingest (the earlier workspace artifacts were not in this checkout), note filled and finalized. Eight slide crops in evidence/ with hashes in frames.json. No workflows executed; no learner outcomes.

### Verification
1. ✓ A rich responsive HTML guide for P3TCZ2xrvbo exists with local assets and source links — "guide.html + evidence/ (8 JPGs, ~410 KB) in docs/guides/claude-code-hidden-features/, with 36 timestamped source links and links to the Claude Code docs"
2. ✓ Desktop mobile keyboard and source-link checks have recorded outcomes or explicit blockers — "Headless Chromium 1255 via Playwright over a local HTTP server: 1280x900 and 390x844 have no horizontal overflow, 8/8 images load, 0/24 disclosures open on load with all summaries visible, skip link and Enter/Space disclosures work, no broken anchors, Keep handy to topic and back works, 36 timestamps within the video; one first-load 404 not reproduced on reload, consistent with the favicon request. Not checked: real phone, other browsers, screen reader, measured contrast. Recorded in the guide README."
