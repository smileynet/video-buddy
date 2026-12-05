---
id: "35"
title: "Preserve useful low-edge code frames in frame selection"
status: open
blocked_by: ["28"]
tags: ["workflow-spikes"]
validation_criteria:
  - "Relevant frame selection tests pass, covering useful low-edge text and irrelevant/blank candidates"
  - "tkt validate exits 0"
---

# Preserve useful low-edge code frames in frame selection

## What to build

After review28 decides integration scope, fix the observed selection failure where all candidates have `should_include=false` and the initial quota rejects every frame. Preserve useful sparse code without admitting every blank screen. Compare a bounded fallback/subject-aware policy with the existing rank/hash/bucket behavior; do not promote ticket25's OCR prototype wholesale.

Evidence: `docs/architecture/spikes/subject-frame-seeking-results.md`, raw branch `codex/spike-subject-frame-seeking` commit `63082cff1f7f74e99d38dd4a955fa74364b30803`. Existing selector returned0frames on both59–63 and73–78second windows. Whole-image edge density stayed below2%. Forcing inclusion only was a post-hoc diagnostic, not an accepted implementation; it still missed revisions in some dense outputs.

## Acceptance criteria

- [ ] Reproduce the empty-selection failure with low-edge instructional evidence.
- [ ] Preserve required readable revisions without filling the budget with blank/irrelevant frames.
- [ ] Verify behavior at small budgets and for near-identical text revisions; report residual deduplication limitations.
- [ ] Run relevant frame tests and pre-commit on changed files; update documentation with the reviewed policy.

## Note — 2026-12-05

By: anonymous

<!-- tkt-note:v1 345020-1796477904349972600 -->
Code review 2026-12-05 (Spec axis, blocking for closing this ticket) of local commit 2ede98a "fix(frames): fill the frame budget when few frames pass the include gate" (not pushed). The commit fixes the 2-of-200 selection on light slide decks (4gMB2isuRVs now 23 at --max-frames 40) but does NOT meet this ticket's AC "Preserve required readable revisions without filling the budget with blank/irrelevant frames": the second pass in `select_frames` (src/video_buddy/frames/capture.py ~289-297, `for candidate in deferred: ... admit(candidate)`) admits any hash-distinct `should_include=false` frame, and `should_include` is also false for the brightness gate (`20.0 <= brightness <= 245.0`). Reproduced with stubbed scores (1 included, 10 low-edge text frames at brightness 200, 10 blank frames at brightness 252 / edge 0, distinct hashes, max_frames=16): HEAD~1 selects 8 (1 good, 7 text, 0 blank); 2ede98a selects 15 (1 good, 10 text, 4 blank). Also open from this ticket's ACs: only max_frames=8 is tested; no near-identical-revision test, no residual-dedup report, no docs update. Suggested repair: exclude `should_ocr=false` (or brightness-gated) candidates from the deferred pass, add the blank-frame and small-budget tests. Review packet: .scratch/review-2026-12-05/ (git-ignored).
