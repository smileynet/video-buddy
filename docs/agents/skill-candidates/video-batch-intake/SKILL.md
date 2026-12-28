---
name: video-batch-intake
description: Intake 5+ YouTube URLs or playlists through the video-buddy CLI with canonical deduplication, metadata music filtering, overlapped GPU transcription and CPU frame extraction, and parallel subagent curation. Use when processing a batch of videos or appending a playlist to an existing briefing.
---

# Video batch intake

Run multi-video intake reliably on local hardware without VRAM contention, duplicate processing, or access-control bypasses.

## Steps

1. **Canonicalize and deduplicate.** Strip playlist parameters (`&list=...&index=...&pp=...`) down to `https://www.youtube.com/watch?v=<id>`. Skip video IDs already present in `vb-workspace/briefings/<date>/items.json` or finalized notes when appending.
2. **Classify ambiguous music links via metadata.** Pass `--skip-music` to `tools/batch_intake.py` (which checks `yt-dlp --dump-json` `categories`) instead of guessing from titles alone. Log skipped music links cleanly.
3. **Run overlapped extraction.** Invoke:
   `uv run --no-sync python tools/batch_intake.py --urls-file <urls.txt> --existing-items <items.json> --skip-music --ledger .scratch/batch_intake_ledger.json`
   The tool runs parallel `fetch` (`4` workers), then overlaps **sequential GPU Whisper `transcribe`** with **parallel CPU `frames` + OCR** (`3` workers), and finishes with `correlate` + `render`.
4. **Respect access gates.** Record members-only, sign-in, or bot-verification failures cleanly in the ledger and move on without attempting any bypass. If HTTP 403 breaks most fetches, upgrade `yt-dlp` once with `uv lock --upgrade-package yt-dlp`.
5. **Shard curation cleanly.** Group ready videos into batches of 4–6 and dispatch parallel subagents. Each subagent inspects keyframe pixels (`visual-moment-curation`), fills `vb-workspace/intermediates/note_<id>.md`, runs `uv run --no-sync video-buddy --json finalize <id>`, and writes a schema-valid batch JSON.

## Completion criteria

- Every URL in the input list is accounted for in the ledger as finalized, duplicate-skipped, music-skipped, or access-gated.
- Zero concurrent GPU Whisper jobs were launched.
- Every finalized batch JSON passes schema and frame-existence checks before building the briefing.
