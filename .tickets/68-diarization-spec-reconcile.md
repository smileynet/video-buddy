---
id: "68"
title: "Reconcile the uncommitted in-app diarization work with its spec before committing"
status: open
blocked_by: []
---
# Reconcile the uncommitted in-app diarization work with its spec before committing

Axis: Spec (code review 2026-12-05). Severity: advisory. Source state: uncommitted working tree on `main` over 2ede98a; review packet `.scratch/review-2026-12-05/` (git-ignored).

## Problem

Uncommitted work adds `diarize` and `transcribe --diarize` using sherpa-onnx as a `diarization` extra (`src/video_buddy/transcribe/diarization.py`, `src/video_buddy/cli.py`, `src/video_buddy/render/note.py`, `docs/output-schemas.md`, tests). No ticket covers it, and it diverges from ticket 65, which plans "`workers/diarize/` as a uv worker project" with pyannote, "Only when a guide or digest needs speaker labels". The review found:

1. `cli.py` `_handle_transcribe`: with `--diarize`, `_diarize_path` runs after full transcription but before `output_path.write_text(...)`, so a diarization failure (e.g. extra not installed) discards the finished transcript.
2. `docs/transcript-schema.md` defines top-level `speakers[]` as `{id,label}` and requires `metadata.engine`; the code writes `speaker_turns`, per-segment `speakers` (list of strings), and v1 input yields metadata without `engine`. Schema doc not updated.
3. `render/note.py` ~206: the speaker branch skips the existing `duration > 0.02` filter and caption dedup, so diarized caption-engine transcripts can render duplicate lines.
4. Ticket 65's AC "recorded with model revision and licence terms" is not met: metadata stores model names/paths only; downloads are unverified.
5. Scope: `fetch --download-video` (cli.py ~451) and its test are outside the documented diarize contract; `tests/test_digest.py::test_find_breakdown_searches_digest_dates` duplicates upstream's `test_find_breakdown_prefers_given_day_then_searches_all_dates` (fda7f45).
6. Nit: diarization flags passed to `transcribe` without `--diarize` are silently ignored.

Matches documented contract: flags, defaults, `(0, 1]` threshold range, `verb="diarize"` envelope, atomic replace.

## Acceptance criteria

- [ ] Reproduce each finding above and mark it confirmed, rejected or obsolete with evidence before changing code (items 1 and 5's duplicate test were confirmed by reading the code on 2026-12-05; the rest are reviewer hypotheses).
- [ ] Decide with the user whether in-app sherpa-onnx diarization replaces, precedes or is dropped in favour of ticket 65's worker; record the decision in ticket 65.
- [ ] A diarization failure under `transcribe --diarize` leaves the transcript written (or the command fails before transcribing), covered by a test.
- [ ] `docs/transcript-schema.md` matches the emitted speaker fields, or the code matches the schema.
- [ ] Diarized and undiarized renders apply the same duration filter and dedup, covered by a test.
- [ ] `fetch --download-video` and the duplicate digest test are split out or removed from this change.
- [ ] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).
