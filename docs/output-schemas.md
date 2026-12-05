# `--json` output schemas

Every implemented CLI verb emits structured JSON on stdout when called with `--json`.

Current schema version: `1.0`

## Common success shape

```json
{
  "schema_version": "1.0",
  "verb": "fetch",
  "scope": "dQw4w9WgXcQ",
  "path": "/abs/path/to/artifact",
  "warnings": []
}
```

Common fields:
- `schema_version`
- `verb`
- `scope`
- `path`
- `warnings`

Optional fields used by some verbs:
- `written`
- `outputs`
- `steps`
- `counts`
- verb-specific extras

## Common error shape

When `--json` is set and the command fails, stdout receives:

```json
{
  "schema_version": "1.0",
  "error": "human-readable error message"
}
```

stderr still receives the normal `Error: ...` line.

## `init`

```json
{
  "schema_version": "1.0",
  "verb": "init",
  "scope": "/abs/path/to/workspace",
  "path": "/abs/path/to/workspace",
  "warnings": []
}
```

## `fetch`

```json
{
  "schema_version": "1.0",
  "verb": "fetch",
  "scope": "dQw4w9WgXcQ",
  "path": "/abs/path/to/vb-workspace/intermediates/video_dQw4w9WgXcQ.json",
  "warnings": [],
  "written": ["/abs/path/to/vb-workspace/intermediates/video_dQw4w9WgXcQ.json"]
}
```

Article/paper fetch uses `scope = <source_id>` and `article_<source_id>.json`.

## `transcribe`

Single target:

```json
{
  "schema_version": "1.0",
  "verb": "transcribe",
  "scope": "dQw4w9WgXcQ",
  "path": "/abs/path/to/vb-workspace/intermediates/transcript_dQw4w9WgXcQ.json",
  "warnings": [],
  "written": ["/abs/path/to/vb-workspace/intermediates/transcript_dQw4w9WgXcQ.json"]
}
```

Batch form adds:

```json
{
  "outputs": [
    {"scope": "id1", "path": "..."},
    {"scope": "id2", "path": "..."}
  ],
  "written": ["...", "..."]
}
```

## `diarize` and `transcribe --diarize`

Install the optional local CPU backend:

```bash
uv sync --extra diarization
```

Add speaker labels to an existing workspace transcript without retranscribing:

```bash
uv run --extra diarization video-buddy --json diarize zcLPGC-tvgk --num-speakers 2
```

For a newly fetched video, use `transcribe <id> --diarize`. Both commands accept:

- `--num-speakers N`: known speaker count; omit for automatic clustering.
- `--speaker-threshold FLOAT`: clustering threshold in `(0, 1]` (default `0.5`);
  larger values infer fewer speakers when the count is unspecified.
- `--diarization-threads N`: local CPU thread count (default `2`).
- `--media-file PATH`: reuse a specific local audio/video file with one target.
- `--segmentation-model PATH` and `--embedding-model PATH`: custom ONNX models.
- The usual workspace/model-cache overrides and `--video-json`.

The command automatically reuses a retained `notes/media/<id>/<id>.*` video.
Otherwise it downloads temporary audio. FFmpeg converts the input to mono audio
at the model's sample rate. The default public Sherpa-ONNX pyannote segmentation
and NeMo English TitaNet embedding models are downloaded on first use to
`<model_cache>/diarization/`; no account token is required. The default embedding
model is intended for English; use an appropriate custom model for other languages.
See the [upstream models and API](https://k2-fsa.github.io/sherpa/onnx/speaker-diarization/index.html).

The `diarize` success envelope matches `transcribe`, with `verb = "diarize"`.
The existing `intermediates/transcript_<id>.json` is atomically replaced only
after successful diarization. Text, segment timing, word timing, and existing v2
metadata are preserved. Its content becomes a v2 transcript:

```json
{
  "schema_version": "2.0",
  "metadata": {
    "diarization": {
      "engine": "sherpa-onnx",
      "assignment": "temporal-overlap",
      "speaker_count": 2,
      "num_speakers": 2,
      "threshold": 0.5,
      "segmentation_model": "sherpa-onnx-pyannote-segmentation-3-0",
      "embedding_model": "nemo_en_titanet_small.onnx"
    }
  },
  "speaker_turns": [
    {"start": 0.0, "end": 2.0, "speaker": "SPEAKER_00"},
    {"start": 2.0, "end": 5.0, "speaker": "SPEAKER_01"}
  ],
  "segments": [
    {
      "start": 0.0,
      "duration": 3.0,
      "text": "A segment spanning a speaker change.",
      "speaker": "SPEAKER_00",
      "speakers": ["SPEAKER_00", "SPEAKER_01"]
    }
  ]
}
```

Speaker IDs are anonymous and ordered by first appearance, not inferred names.
`speaker` selects the speaker with the greatest total temporal overlap;
`speakers` lists every intersecting speaker in descending overlap order. Unmatched
segments have `speaker = "UNKNOWN"` and `speakers = []`. Aligned words receive
the same fields individually. Acoustic turns retain overlap and silence boundaries.
Without aligned words, mixed transcript segments remain intact: no text is guessed
or split at estimated word positions. Rendered notes retain labels and mark these
mixed segments. Automated speaker clustering and boundaries may need review.

## `frames`

```json
{
  "schema_version": "1.0",
  "verb": "frames",
  "scope": "dQw4w9WgXcQ",
  "path": "/abs/path/to/vb-workspace/intermediates/frames_dQw4w9WgXcQ/frames_meta.json",
  "warnings": [],
  "written": ["/abs/path/to/vb-workspace/intermediates/frames_dQw4w9WgXcQ/frames_meta.json"]
}
```

## `correlate`

```json
{
  "schema_version": "1.0",
  "verb": "correlate",
  "scope": "dQw4w9WgXcQ",
  "path": "/abs/path/to/vb-workspace/intermediates/frames_dQw4w9WgXcQ/frames_meta.json",
  "warnings": [],
  "written": ["/abs/path/to/vb-workspace/intermediates/frames_dQw4w9WgXcQ/frames_meta.json"]
}
```

## `render`

```json
{
  "schema_version": "1.0",
  "verb": "render",
  "scope": "dQw4w9WgXcQ",
  "path": "/abs/path/to/vb-workspace/intermediates/note_dQw4w9WgXcQ.md",
  "warnings": [],
  "written": ["/abs/path/to/vb-workspace/intermediates/note_dQw4w9WgXcQ.md"]
}
```

Companion prompt files are written under `intermediates/agent-prompts/`.

## `extract-concepts`

```json
{
  "schema_version": "1.0",
  "verb": "extract-concepts",
  "scope": "dQw4w9WgXcQ",
  "path": "/abs/path/to/vb-workspace/intermediates/concept_result_dQw4w9WgXcQ.json",
  "warnings": [],
  "written": ["/abs/path/to/vb-workspace/intermediates/concept_result_dQw4w9WgXcQ.json"]
}
```

## `finalize`

```json
{
  "schema_version": "1.0",
  "verb": "finalize",
  "scope": "dQw4w9WgXcQ",
  "path": "/abs/path/to/vb-workspace/notes/my-note.md",
  "warnings": [],
  "written": ["/abs/path/to/vb-workspace/notes/my-note.md"]
}
```

## `ingest`

```json
{
  "schema_version": "1.0",
  "verb": "ingest",
  "scope": "dQw4w9WgXcQ",
  "path": "/abs/path/to/vb-workspace/intermediates/note_dQw4w9WgXcQ.md",
  "warnings": [],
  "needs_agent_fill": true,
  "steps": [
    {"verb": "fetch", "scope": "dQw4w9WgXcQ", "path": "..."},
    {"verb": "transcribe", "scope": "dQw4w9WgXcQ", "path": "..."},
    {"verb": "frames", "scope": "dQw4w9WgXcQ", "path": "..."},
    {"verb": "correlate", "scope": "dQw4w9WgXcQ", "path": "..."},
    {"verb": "render", "scope": "dQw4w9WgXcQ", "path": "..."}
  ]
}
```

Article/paper ingest omits the video-only inner steps.

## `digest fetch`

```json
{
  "schema_version": "1.0",
  "verb": "digest.fetch",
  "scope": "/abs/path/to/manifest.json",
  "path": "/abs/path/to/manifest.json",
  "warnings": [],
  "counts": {
    "total": 1,
    "succeeded": 1,
    "failed": 0,
    "no_captions": 0,
    "already_in_notes": 0
  }
}
```

## `digest transcribe`

```json
{
  "schema_version": "1.0",
  "verb": "digest.transcribe",
  "scope": "/abs/path/to/manifest.json",
  "path": "/abs/path/to/manifest.json",
  "warnings": [],
  "counts": {
    "transcribed": 3
  }
}
```

## `digest compile`

```json
{
  "schema_version": "1.0",
  "verb": "digest.compile",
  "scope": "2026-05-17",
  "path": "/abs/path/to/vb-workspace/notes/digests/digest-2026-05-17.md",
  "warnings": [],
  "digest_path": "/abs/path/to/vb-workspace/notes/digests/digest-2026-05-17.md",
  "groups": ["AI Engineer"],
  "missing_summaries": []
}
```

## `digest`

Convenience command (`digest run`) emits:

```json
{
  "schema_version": "1.0",
  "verb": "digest",
  "scope": "2026-05-17",
  "path": "/abs/path/to/vb-workspace/notes/digests/digest-2026-05-17.md",
  "warnings": [],
  "manifest": "/abs/path/to/manifest.json",
  "digest_path": "/abs/path/to/vb-workspace/notes/digests/digest-2026-05-17.md",
  "counts": {"...": "..."},
  "groups": ["AI Engineer"],
  "missing_summaries": []
}
```

## `models list`

```json
{
  "schema_version": "1.0",
  "verb": "models.list",
  "scope": "/abs/path/to/model/cache",
  "path": "/abs/path/to/model/cache",
  "warnings": [],
  "whisper_models": ["base", "small"],
  "easyocr_en_cached": true
}
```

## `models install` / `models remove`

```json
{
  "schema_version": "1.0",
  "verb": "models.install",
  "scope": "/abs/path/to/model/cache",
  "path": "/abs/path/to/model/cache",
  "warnings": []
}
```

`models.remove` has the same shape with `verb = "models.remove"`.

## `backends list`

```json
{
  "schema_version": "1.0",
  "verb": "backends.list",
  "scope": "backends",
  "path": "backends",
  "warnings": [],
  "backends": [
    {"name": "local", "available": true, "reason": "ready"}
  ]
}
```

## `backends deploy`

```json
{
  "schema_version": "1.0",
  "verb": "backends.deploy",
  "scope": "homelab",
  "path": "homelab",
  "warnings": [],
  "available": true,
  "reason": "ready"
}
```

This document reflects the implemented contract, not the full design intent in `SPEC.md`.
