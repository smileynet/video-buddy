# Agent Instructions

## Primary workflow

This repo is intended to be used through an agent. The human gives you a source or a batch, and you drive the CLI.

Before either workflow:
1. Ensure the Python environment exists (`uv sync`; OCR is CPU RapidOCR in the base install). On an NVIDIA machine add `--extra cuda` for GPU transcription: it installs the CUDA 12 cuBLAS/cuDNN runtime CTranslate2 needs, independent of any system CUDA toolkit. Without it, `--device auto` falls back to CPU. `uv sync` drops extras you don't name, so repeat the ones in use (e.g. `--extra cuda --extra dev`).
2. Ensure the workspace exists. If `./vb-workspace/` is missing, run `uv run video-buddy init`.

## `/intake` end to end

User intent: turn one URL into one finished note.

Preferred linkage:
1. Run `uv run video-buddy --json ingest <url>`.
2. Read the JSON result:
   - `path` is the draft note path (or breakdown path if enriching).
   - `steps` records the mechanical pipeline that already ran.
   - `needs_agent_fill = true` means the draft still needs prose.
   - `enrichment = true` means an existing digest breakdown was found; enrich it in-place.
3. **If enrichment is false (normal intake):**
   a. Read the draft note in `vb-workspace/intermediates/note_<id>.md` (including `## Referenced Links`) and inspect keyframe pixels when visual claims, settings, or UI labels matter.
   b. Read the companion prompts in `vb-workspace/intermediates/agent-prompts/` (including `claims-and-spikes`).
   c. Follow non-sponsor description links and research referenced projects, repos, papers, and open/local prior art. Challenge creator claims instead of assuming them as fact.
   d. Fill these sections directly in the draft note:
      - Quick Summary
      - Key Concepts
      - Detailed Notes
      - Claims, Challenge & Spikes
      - Timestamps refinement when useful
   e. If you produced `vb-workspace/intermediates/concepts_<id>.json`, run `uv run video-buddy --json extract-concepts <id>`.
   f. Run `uv run video-buddy --json finalize <id>`.
   g. Return the final note path from the finalize payload.
4. **If enrichment is true (existing breakdown):**
   a. Read frame metadata from `vb-workspace/intermediates/frames_<id>/frames_meta.json`.
   b. Read the existing breakdown at `breakdown_path`.
   c. Replace the "Not yet processed" placeholder in Visual Notes with frame/OCR observations.
   d. Replace the "Not yet processed" placeholder in Source Code with correlation results.
   e. Return the breakdown path.

`ingest` already handles the mechanical branching:
- YouTube: fetch → transcribe → frames → correlate → render (or enrichment if breakdown exists)
- article/paper: fetch → render

## `/digest` end to end

User intent: turn a batch of YouTube URLs into a grouped digest with per-video breakdowns.

Linkage:
1. Run `uv run video-buddy --json digest run <urls.txt>` (or `digest fetch` + `digest transcribe` separately).
2. Read the manifest path from the JSON `path`.
3. For each manifest item:
   a. Check if a breakdown already exists at `vb-workspace/notes/digests/*/video_<id>.md`.
   b. If it exists: read its `## Summary` section and write to `vb-workspace/intermediates/summaries/video_<id>.md`.
   c. If new: read the transcript (from `vb-workspace/intermediates/transcript_<id>.json` or captions in `video_<id>.json`), write the breakdown to `vb-workspace/notes/digests/<date>/video_<id>.md`, and write the triage summary to `vb-workspace/intermediates/summaries/video_<id>.md`.
4. Run `uv run video-buddy --json digest compile <manifest.json> --date <YYYY-MM-DD>`.
5. Return the final digest path from the compile payload.

Post-digest actions (user-directed):
- **Enrich:** User says "enrich video X" or runs `/intake <url>`. Runs frames+correlate, agent edits breakdown in-place.
- **Cut:** User says "cut video X". Agent deletes the breakdown + transcript files and removes the entry from the digest note.

Digest is a transcript-based analysis workflow. Every video gets a full breakdown by default. The user cuts what's not worth keeping and optionally enriches select videos with visual processing.

## Agent-owned work

For batch watch-list briefings (5+ links or playlists), read [video-briefing](docs/agents/skill-candidates/video-briefing/SKILL.md) (paired with [video-batch-intake](docs/agents/skill-candidates/video-batch-intake/SKILL.md) and [visual-moment-curation](docs/agents/skill-candidates/visual-moment-curation/SKILL.md)) and use `tools/batch_intake.py` and `tools/build_briefing.py` backed by `vb-workspace/briefings/<date>/items.json`.

For teaching or applying a video, infer the reader’s goal and read [video-guide authoring guidance](docs/agents/video-guide-authoring.md), [the Markdown content outline](docs/templates/video-guide.md), and [the Depot-aligned HTML starter](docs/templates/video-guide-depot.html). Author HTML guides using the shared strict-CSP assets in `docs/guides/assets/` and validate with `uv run python tools/validate_guides.py --strict-depot --pages <guide.html>`, then run the Playwright visual/interactive review (`node tools/review_guides_pw.mjs --round 1 --only <slug>__guide`) and inspect the rendered desktop/mobile PNGs in `.scratch/pw-review/` before finalizing. Teach the source accurately while challenging claims, following description links/prior art, generalizing reusable ideas, and proposing falsifiable spikes and research topics. Keep proposed worked examples and tool experiments separate unless the source itself is a worked walkthrough. Where choices matter, weigh relevant hosted/local alternatives by fit, complexity and cost. Keep using the CLI for mechanical work.

The CLI handles the mechanical pipeline (including extracting and classifying `description_links`). The agent owns:
- Quick Summary
- Key Concepts
- Detailed Notes
- Claims, Challenge & Spikes (challenged claims, sponsor/cost caveats, followed links/repos/prior art, Adopt/Adapt/Generalize/Skip ideas, candidate spikes, research topics)
- per-video digest breakdowns (full analysis notes)
- per-video digest summaries (triage entries for the digest note)
- timestamp refinement when useful
- deciding whether OCR/correlation results are worth mentioning in the note
- editing breakdowns in-place during enrichment
- optional concept JSON generation when concept notes would help the user

## CLI contract

Use the CLI for all mechanical steps. Do not reimplement fetch, transcription, frame capture, correlation, rendering, concept file writes, or digest compilation in prompts.

Prefer `--json` so outputs stay machine-readable.

### Credentials

Before asking for provider access, load relevant credentials privately from the repo-root `.env.local` into the child process environment. This Git-ignored file is the project lookup location. In a linked worktree, check its `.env.local`, then the primary checkout's file (locate the checkout with `git worktree list --porcelain`). If absent, check existing HF CLI authentication and user mise TOML configuration before asking the user. Keep values out of command arguments, output, tracked files and reports. Report credential presence/authentication status only. HF model-download access does not establish Gemini or hosted DINO-X API access.

### Compute backends

Backend selection is config-driven via `[[compute]]` entries with `priority` and `capabilities`. Never hardcode machine names, Python paths, or priorities in source code. The system auto-selects the best available engine when `[whisper] engine = "auto"`.

Audio downloads produce webm format. Remote workers must convert to wav for engines that require it (CrisperWhisper worker handles this with ffmpeg).

YouTube download failures (HTTP 403) usually mean yt-dlp needs updating — YouTube periodically breaks older player client APIs. Bump it with `uv lock --upgrade-package yt-dlp` and check that the `uv.lock` diff touches nothing else.

Do not add engines whose torch or Hugging Face pins conflict with the app lock (WhisperX pins torch 2.8 and huggingface-hub < 1) as extras. They belong in their own uv worker project (ticket 62); `--whisper-engine whisperx` falls back to faster-whisper when WhisperX is absent.

Use these workspace paths, never invented ones:
- source JSON: `vb-workspace/intermediates/video_<id>.json` or `article_<source_id>.json`
- transcript JSON: `vb-workspace/intermediates/transcript_<id>.json`
- frames metadata: `vb-workspace/intermediates/frames_<id>/frames_meta.json`
- draft note: `vb-workspace/intermediates/note_<id>.md`
- companion prompts: `vb-workspace/intermediates/agent-prompts/`
- digest summaries: `vb-workspace/intermediates/summaries/video_<id>.md`
- digest breakdowns: `vb-workspace/notes/digests/<date>/video_<id>.md`
- digest transcripts: `vb-workspace/notes/digests/<date>/transcript_<id>.md`
- final notes: `vb-workspace/notes/`
- final digests: `vb-workspace/notes/digests/`

## Current command availability

Implemented now:
- `init`
- `models {list,install,remove}`
- `fetch`
- `transcribe`
- `frames`
- `correlate`
- `render`
- `extract-concepts`
- `finalize`
- `ingest`
- `digest {fetch,transcribe,compile,run}`
- `backends {list,deploy}`
- `status` (progress of current and recent runs, from any folder; use it to answer "how far along is it?")

Remote execution support exists for:
- Whisper via configured SSH backends
- CrisperWhisper via configured SSH backends (requires `crisperwhisper` capability)

## Verification

When code or docs change, run the relevant tests you touched and `pre-commit` on changed files (`uv run pre-commit run --files <paths>`; pre-commit is in the `dev` extra).

When HTML guides or `docs/guides/assets/` change, run `uv run python tools/validate_guides.py` (`--strict-depot` for Depot guides) and `node tools/review_guides_pw.mjs` (targeted `--only <slug>__guide` for single/batch guide edits, full sweep for shared CSS/JS edits), inspect the rendered `1440×900` and `375×812` PNGs in `.scratch/pw-review/`, and refresh `provenance.json` hashes after the final visual HTML edit.

When validating the user workflow, prefer a real end-to-end `/intake` or `/digest` style run over isolated unit checks.

## Committing

Finish every task with a commit and a push. Once verification passes, commit the files the task changed (Conventional Commits, e.g. `docs(guides): ...`), then push to `origin`. If the push is rejected, rebase on the remote branch and push again.
