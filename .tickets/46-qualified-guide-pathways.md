---
id: "46"
title: "Preserve exact learner returns and qualified UI evidence in reusable guide guidance"
status: done
blocked_by: []
validation_criteria:
  - "Portable video-guide guidance covers task entry, shared answers, source detours and named return paths"
  - "Guide verification distinguishes artifact checks, human functionality reports and learner outcomes"
---

# Preserve exact learner returns and qualified UI evidence in reusable guide guidance

## What to build

Intent: user accepted session retrospective recommendations in Learning Library on 31 October 2026. Ticket 13 implemented a bounded static conceptual reader with shared answers and named test/lookup returns. No learning effectiveness was validated.

Read docs/agents/skill-candidates/video-guide/SKILL.md and its references, docs/agents/video-guide-authoring.md and docs/agents/video-guide-user-pathways.md. Preserve task-led entry, whole-approach context, expandable Try/Check/If stuck, shared-answer identity, source detours and named exact returns as conditional guide patterns. Separate optional builds from teaching and research/evidence management from learner pathways. Establish permitted browser capabilities before promising verification. Record artifact checks, actual UI observations, human functionality reports and learner outcomes separately. Apply in the owning portable skill candidate; do not add source acquisition or runtime infrastructure.

## Acceptance criteria

- [x] Portable guidance covers named return destinations and reusable answer identity when a guide has detours.
- [x] Capability and evidence examples distinguish blocked tool execution, human reports and unvalidated learning.
- [x] Existing guide contracts remain intact and relevant documentation/pre-commit checks pass.

## Resolution (2026-12-05)

Done in e9dbd3f. Portable skill candidate (SKILL.md, references/authoring.md, references/user-pathways.md) and the project copies gain: task-led entry, shared answers with one named home, source detours ending in a named return to the exact origin, optional builds and research bookkeeping kept out of the learner path, and honest persistence statements (pathways); a capabilities-first rule and four separate evidence kinds (artifact checks, UI observations, human functionality reports, learner outcomes) with blocked-tool, blocked-execution, human-report and unvalidated-learning examples (authoring); matching checklist lines. Additions only; portable and project copies still differ only in link paths. Learning Library (D:/code/learning-library) was not reachable from this machine, so its ticket 13 reader was not inspected; the brief's description was used.

### Verification
1. ✓ Portable video-guide guidance covers task entry, shared answers, source detours and named return paths — "docs/agents/video-guide-user-pathways.md and the portable references/user-pathways.md: new 'Detours, shared answers and exact returns' section covering task-led entry, shared-answer identity, source detours and named return paths"
2. ✓ Guide verification distinguishes artifact checks, human functionality reports and learner outcomes — "docs/agents/video-guide-authoring.md and portable references/authoring.md: new 'Capabilities and evidence records' section separating artifact checks, UI observations, human functionality reports and learner outcomes, with examples"
