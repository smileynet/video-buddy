---
id: "69"
title: "Fix standards findings in the uncommitted diarization work"
status: open
blocked_by: []
---
# Fix standards findings in the uncommitted diarization work

Axis: Standards (code review 2026-12-05). Severity: advisory (none blocking). Source state: uncommitted working tree on `main` over 2ede98a; review packet `.scratch/review-2026-12-05/` (git-ignored).

## Problem

Standards review of the uncommitted diarization work (`src/video_buddy/transcribe/diarization.py`, `src/video_buddy/cli.py`) against AGENTS.md, the user standing rules and the app smell rubric:

1. Silent fallback (advisory): `diarization.py` ~252 `cookies_from_browser=source.get("cookies_from_browser") or None` ignores `context.config.youtube.cookies_from_browser`, which every other caller uses (cli.py ~579, ~744, ~829). Trigger: cookies set only in config, no retained media, cookie-gated video: the temporary audio download fails where `transcribe` succeeds.
2. Trust boundary (advisory): `_download` (`diarization.py` ~22-34) fetches ONNX models from GitHub releases with no pinned sha256; a changed asset is cached and used silently.
3. Duplicated code / data clump (advisory): `diarization.py` ~95-98 repeats `cli.py::_validate_diarization_args`; the `0.5` threshold default appears three times (`_add_diarization_args`, `detect_speakers`, `diarize_video` `options.get("threshold", 0.5)`); six diarization params travel through three functions via untyped `**options`.
4. Docs (advisory): AGENTS.md "Current command availability" does not list `diarize`, `transcribe --diarize` or `fetch --download-video`.
5. Nits: `speaker` / `speaker_count` are derived values stored next to their source with an `"UNKNOWN"` sentinel for `speakers == []`; new cli.py helpers `_diarize_path` and `_validate_diarization_args` lack type hints; `sherpa-onnx>=1.12.14` resolves to 2.0.3 (major jump) with API compatibility unchecked.

## Acceptance criteria

- [ ] Reproduce each finding and mark it confirmed, rejected or obsolete with evidence before changing code (item 1 was confirmed by reading the code on 2026-12-05; the rest are reviewer hypotheses).
- [ ] Diarization audio download uses the same cookie resolution as other commands, covered by a test.
- [ ] Downloaded diarization models are verified against pinned sha256 digests and recorded in transcript metadata.
- [ ] One default and one validation site for diarization options (CLI is the trust boundary).
- [ ] AGENTS.md command list includes the new commands/flags that land.
- [ ] Relevant tests and `pre-commit` on changed files pass (AGENTS.md Verification).
