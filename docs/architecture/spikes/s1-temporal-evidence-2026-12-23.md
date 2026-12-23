# Spike S1: Ordered keyframes vs. dense frames vs. native video on silent and motion-heavy clips

Date: 2026-12-23 · Ties to Ticket #26 (`26-spike-temporal-evidence.md`) and 2026-12-23 proposal Spike `S1`.

## Verdict

- **Retain** `video-buddy`'s 15-frame uniform sampler only for dialogue-anchored overview notes on slide/UI videos.
- **Escalate** automatically to **dense ordered frames (`1–2 fps`) + timestamped contact sheet** (or native video input when available) whenever **(a)** a video has no speech / silent music, or **(b)** a claim asserts motion smoothness, temporal transitions, before/after wipes, or transient VFX frames.
- **Disposition on hosted APIs:** External native-video APIs (**Gemini 3**, **GPT-6.3 Astra**) and local 30B **Qwen3-Omni** remain **untested** in this run because `GEMINI_API_KEY` / `OPENAI_API_KEY` are absent from `.env.local` and the local RTX 5070 has `12 GB` VRAM.

## Environment & Inputs

- **Host:** Windows 11, Python 3.13 (`uv`), `yt-dlp 2026.11.23`, `ffmpeg` (Lavc63.24.100), RTX 5070 (`12,227 MiB` total VRAM).
- **Clip 1 (`-jcZ_h6n7xE`, Nightshoal silent Godot overhaul, 90 s):** `.scratch/s1-spike/nightshoal.mp4` (`23,241,789` B, 720p).
- **Clip 2 (`oxlEq4b1Xro` Round 4 slice `9:57–11:10`, 73 s):** `.scratch/s1-spike/oxl_r4.mp4` (`34,942,821` B, 720p).
- **Arms evaluated:**
  - **Arm 1 — Baseline `video-buddy` 15 keyframes:** `vb-workspace/notes/media/{-jcZ_h6n7xE,oxlEq4b1Xro}/` (existing ingested JPGs).
  - **Arm 2 — Dense `2 fps` ordered frames + `4×4` contact sheet:** `nightshoal_a` (`44` frames, `2.36 MB`), `nightshoal_b` (`60` frames, `2.00 MB`), `oxl_r4` (`146` frames, `4.06 MB`), plus `oxl_r4_sheet.jpg` (`156 KB`).
  - **Arm 3 — Native video input via `read_file` (`VideoOptions`):** `nightshoal.mp4` (`30–90 s`, `1 fps`, `60` frames rendered visually in one call). *Note:* `oxl_r4.mp4` returned `[video ... omitted: unavailable]` in the harness media reader across multiple retries, so Round 4 ground truth relies on Arm 2 (`oxl_r4_sheet.jpg` + full-res `f_056.jpg`, `f_090.jpg`, `f_125.jpg`).

## Frozen 15-Event Rubric & Recall Table

| # | Clip | Event / visual claim checked | Arm 1 (15 kf) | Arm 2 (2 fps / sheet) | Arm 3 (`VideoOptions` on `nightshoal`) |
| - | --- | --- | --- | --- | --- |
| 1 | Nightshoal | `0:31–0:32` wide harbor `BEFORE` framing | **Miss** (none in `0:21–0:53`) | Hit | **Hit** |
| 2 | Nightshoal | `0:33–0:35` split wipe `BEFORE → AFTER` at identical camera | **Miss** | Hit | **Hit** |
| 3 | Nightshoal | `0:36–0:37` full `AFTER` teal water, multi-directional waves, dock foam | **Miss** | Hit | **Hit** |
| 4 | Nightshoal | `0:38–0:43` close-up village island recognizability preserved (`BEFORE`/`AFTER`) | **Miss** | Hit | **Hit** |
| 5 | Nightshoal | `0:44–0:51` close-up lighthouse island warm lighting & coastal foam (`BEFORE`/`AFTER`) | **Miss** | Hit | **Hit** |
| 6 | Nightshoal | `0:52–0:58` `BEFORE` daylight-to-sunset clock sweep (`07:10–19:10`) | Partial (`0:54–0:55` only) | Hit | **Hit** |
| 7 | Nightshoal | `0:59–1:01` `BEFORE` night lighthouse beam (`20:40–03:30`) | **Miss** | Hit | **Hit** |
| 8 | Nightshoal | `1:03–1:09` `AFTER` daylight-to-sunset pink/gold speculars (`06:00–18:40`) | **Miss** | Hit | **Hit** |
| 9 | Nightshoal | `1:10–1:14` `AFTER` night lighthouse beam on rougher waves | **Miss** | Hit | **Hit** |
| 10 | Nightshoal | `1:15–1:19` `BEFORE` storm (gentle ripples, light rain) | **Miss** | Hit | **Hit** |
| 11 | Nightshoal | `1:20–1:24` `AFTER` storm tall whitecap wave pitches the boat | **Miss** | Hit | **Hit** |
| 12 | Nightshoal | `1:25–1:29` `AFTER` wave rolls from boat into rocky island (`1:26–1:27`) | **Miss** | Hit | **Hit** |
| 13 | `oxl_r4` | Video A (`Opus 5.5`) vs. Video B (`Astra 6.3`) arena/aurora framing | Hit (`9:57`, `10:51`) | Hit (`sheet`, `f_056`) | *Untested (omitted)* |
| 14 | `oxl_r4` | `Astra 6.3` `0:03` vs. `0:04` choppy/repeated jump-clash comparison inset | **Miss** | **Hit** (`sheet` bottom row 3) | *Untested (omitted)* |
| 15 | `oxl_r4` | Ice/glass shatter burst vs. stray cracked-glass overlay VFX (`sheet` row 3–4, `f_090`) | **Miss** | **Hit** (`sheet` + `f_090`) | *Untested (omitted)* |

### Summary Scores

- **Arm 1 (`video-buddy` 15 keyframes):** **1.5 / 15** (~10% full recall; **0 / 12** full hits on `AFTER`, sunset, night, or storm in Nightshoal; **0** false timestamps on captured frames, but massive silent-clip blind spot).
- **Arm 2 (dense `2 fps` ordered stills + `4×4` contact sheet):** **15 / 15** (100% event recall across both clips; **~8.4 MB** extracted stills total; `ffmpeg` extraction runtime `~6.7 s`).
- **Arm 3 (`read_file` native video `VideoOptions`):** **12 / 12** on `nightshoal.mp4` (`100%` where loaded; `0 / 3` on `oxl_r4.mp4` due to harness media omission).

## Verified Ground-Truth Findings on Both Source Claims

1. **Nightshoal (`-jcZ_h6n7xE`):** Creator's visual overhaul and `1:20` storm-wave persistence claims are **visually confirmed** across the same camera angles (`BEFORE` vs. `AFTER`). Notice the headline `1:20` wave spans `1:20–1:28`: it lifts and pitches the boat (`1:21–1:24`) and drives a continuous foam crest toward the rocky island (`1:25–1:27`). (FPS, lower quality presets, and API cost remain undisclosed in the video itself.)
2. **Astra vs. Opus Round 4 (`oxlEq4b1Xro`):** The contact sheet reveals Zeel's side-by-side **`0:03` vs. `0:04` Astra freeze/chop** comparison panel, the floating airborne knockback (`f_090`), and the cracked-ice/glass shatter dome — confirming those critique claims were grounded in real rendered frames, not solely narration. Still-frame `f_056.jpg` confirms why judging from one pretty still (`Video B` aurora lake) hides animation defects.

## Limitations & Untested Paths

- `read_file` `VideoOptions` returned `omitted: unavailable` on `oxl_r4.mp4` (`33.3 MB`) even after retries, whereas `nightshoal.mp4` (`22.2 MB`) succeeded once in the same session. Native harness video reading is currently **size/load-sensitive** and cannot replace deterministic `ffmpeg` fallback.
- Hosted native-video APIs (**Gemini 3**, **GPT-6.3 Astra**) and local **Qwen3-Omni 30B** were not run (no API keys in `.env.local`; 12 GB VRAM cap).
- Whisper hallucination on silent `-jcZ_h6n7xE` remains an ingestion bug to pair with VAD/chapter-aware dense sampling.

## Cost / Acquisition Summary

- Clip download + slicing (`yt-dlp` Python API + `ffmpeg`): `~31 s` wall clock, `$0` API cost, `~58 MB` temporary scratch MP4s (`.scratch/`).
- Dense `2 fps` extraction + `4×4` contact sheet: `~7 s` wall clock, `$0` API cost, `~8.6 MB` JPGs.
- Native `video-buddy` 15-frame baseline missed `~90%` of the rubric events on these two comparison clips.
