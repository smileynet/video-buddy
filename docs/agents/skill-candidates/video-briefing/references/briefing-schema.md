# Briefing schema and UX contract

Reference for `tools/build_briefing.py` and `docs/guides/video-briefing-*/`.

## Item JSON schema

Each batch JSON is an array of objects matching:

```json
{
  "video_id": "GLvFTMtw4Jk",
  "url": "https://www.youtube.com/watch?v=GLvFTMtw4Jk",
  "theme": "craft-cinema",
  "clean_title": "Plain sentence-case declarative title",
  "channel": "Lenny's Podcast · Katie Dill (Stripe)",
  "duration_sec": 1308,
  "duration_label": "22 min",
  "watch_verdict": "watch",
  "watch_verdict_label": "Watch full",
  "watch_reason": "One plain sentence saying why to watch full or why this summary is enough.",
  "high_level_summary": "Two to three crisp, jargon-free sentences giving the real takeaway upfront.",
  "key_ideas": [
    {
      "heading": "Plain sentence-case idea heading",
      "paragraph": "Short 3–4 sentence paragraph in everyday language.",
      "bullets": [
        { "lead": "Short lead-in", "text": "Concrete point or example." }
      ],
      "callout": { "label": "Short context", "value": "56 passes", "note": "Brief context" }
    }
  ],
  "caveat": "Single plain-English note if sponsored or missing proof; null otherwise.",
  "frames": [
    {
      "source_path": "vb-workspace/notes/media/GLvFTMtw4Jk/frame_00951271.jpg",
      "timestamp_sec": 951,
      "timestamp_label": "15:51",
      "caption": "One concise sentence describing what is shown and why it matters.",
      "alt": "Accessible visual description of the frame."
    }
  ]
}
```

Include 1–2 `key_ideas` per video (each with 2–4 bullets; `callout` may be `null`). Write declarative titles and headings with plain sentence-case nouns. Keep `video_id`, frame filenames, and pipeline terms out of reader-facing prose.

## Theme keys and neon accents

| Key | Label | Accent | Scope |
|---|---|---|---|
| `ai-coding` | AI & Coding | `#2ee8ff` (cyan) | Models, coding workflows, benchmarks, memory, tooling |
| `3d-games` | 3D & Games | `#c084fc` (violet) | Game engines, worlds, 3D generation, shaders, animation |
| `security` | Security | `#39ff8f` (acid mint) | Hacking, security agents, embedded hardware demos |
| `craft-cinema` | Craft & Cinema | `#ff5c8a` (coral) | Design, animation craft, color/lighting, filmmaking |
| `work-writing` | Work & Writing | `#ffb22e` (amber) | Productivity, work habits, writing voice, AI communication |
| `big-picture` | Big Picture | `#60a5fa` (sky blue) | Health, economics, demographics, history, current events |

## Verdict calibration

Keep verdicts selective so the page genuinely saves viewing time:
- **`watch` (`Watch full`, ~25–30%):** Strong visual payoff, demo, narrative craft, or candid primary postmortem worth watching end-to-end.
- **`skim` (`Core ideas here`, ~55–65%):** The summary and 1–2 deep-dive ideas capture the substance.
- **`reference` (`Follow-along`, ~10–15%):** Hands-on tutorial, repository tour, or step-by-step guide best opened alongside active work.

## Reader-state contract

- **Mark read (`data-read-id`):** Marks a video reviewed, removes it from `Watch later`, and hides it while `Hide read` is on (default ON).
- **Watch later (`data-queue-id`):** Moves the card out of its unreviewed theme section into `#watch-later-section`, adds a link to the top left-rail group, and updates the live count/runtime. Removing restores the card to its original theme section in order.
- **Reviewed (`data-verdict-filter="read"`):** Reveals cleared videos regardless of `Hide read`; `Reset read` clears all read marks.
- **Persistence:** Wrap `window.localStorage` reads/writes in `try / catch` so state persists on LAN/Tailscale origins and degrades silently to in-memory sets under strict sandbox CSP with zero console errors.
- **Cross-device sync:** Static pages include a **Sync** dialog (`#s=2.<readIds>.<wlIds>` link + JSON export/import) and emit `vb:state-change` / listen for `vb:apply-state` and `vb:sync-status` without embedding `fetch()`. Run `tools/serve_briefing.py` for automatic LAN/local cross-device sync backed by `vb-workspace/briefings/<date>/state.json`.
