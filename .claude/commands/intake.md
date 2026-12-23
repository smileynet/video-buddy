# /intake

Argument: a single source URL.

Goal: produce a finalized, critically challenged note with agent-written sections and followed description links.

Workflow:
1. If the workspace does not exist yet, run `uv run video-buddy init`.
2. Run `uv run video-buddy --json ingest <url>`.
3. Inspect the JSON result.
   - `scope` is the source id you will reuse for later commands.
   - `path` is the draft note path.
   - `steps` shows which mechanical CLI steps already ran.
   - `needs_agent_fill = true` means the draft still needs prose.
4. Read the draft note named by `path` (including `## Referenced Links`) and inspect keyframe pixels in `vb-workspace/intermediates/frames_<scope>/` when visual claims, settings, or UI labels matter.
5. Read the companion prompts in `vb-workspace/intermediates/agent-prompts/` (including `claims-and-spikes`).
6. Follow non-sponsor description links and search for mentioned projects, repos, papers, and open/local prior art. Never assume creator claims are fact.
7. Fill these sections directly in the draft note:
   - Quick Summary
   - Key Concepts
   - Detailed Notes
   - Claims, Challenge & Spikes (verified vs. unverified claims, sponsor/cost caveats, followed links/repos/prior art, Adopt/Adapt/Generalize/Skip ideas, candidate spikes with pass/fail criteria, and research topics)
   - Timestamps refinement if useful
8. If you also produce `vb-workspace/intermediates/concepts_<scope>.json`, run `uv run video-buddy --json extract-concepts <scope>`.
9. Run `uv run video-buddy --json finalize <scope>`.
10. Return the final note path from the finalize payload. When authoring an HTML learning guide from the note, follow `docs/agents/video-guide-authoring.md`, start from `docs/templates/video-guide-depot.html`, and verify with `uv run python tools/validate_guides.py --strict-depot --pages <guide.html>`.

Constraints:
- Use the CLI for all mechanical steps.
- Keep source claims distinct from primary-source research and local spike results.
- If OCR is unavailable, continue when frame capture succeeded and note that OCR was skipped.
