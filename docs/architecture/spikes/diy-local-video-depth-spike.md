# Spike Report: Local RTX 5070 Multi-Pass Conditioning, FFmpeg Splice, and ComfyUI/VACE API Schema (Ticket 78)

**Date:** 2026-12-16
**Host environment:** Windows 11 x64, `NVIDIA GeForce RTX 5070` (12 GB VRAM), `Python 3.10.11` (`cpp-motion-guide` system toolchain), `MSVC x64`, `FFmpeg` / `FFprobe` (`Lavc63.24.100 libx264`).
**Weights boundary (honest partial-readiness):** No multi-GB `Wan 2.1 VACE` or `ComfyUI` checkpoints were downloaded or executed locally in this session. `guide`, `depth`, and `ids` passes and the `FFmpeg` splice/grain/BT.709 post-process ran live on the local RTX 5070; ComfyUI `/prompt` + `WanVideoVACEEncode` graph schemas were audited from upstream documentation.

## 1. Local RTX 5070 Multi-Pass Renders (`cpp-motion-guide`)

Executed inside `.references/cpp-motion-guide` (reusing the compiled CUDA/MSVC film engine):

| Pass | Command | Render Time (`120` frames) | Output MP4 | Size (bytes) |
| :--- | :--- | :--- | :--- | :--- |
| `guide` | `python guide.py alpine --pass guide` (baseline) | `2.081 s` cold / `1.723 s` warm | `renders/alpine/alpine-guide.mp4` | `2,697,772` |
| `depth` | `python guide.py alpine --pass depth` | `1.428 s` launch-to-MP4 | `renders/alpine/alpine-depth.mp4` | `957,284` |
| `ids` | `python guide.py alpine --pass ids` | `1.122 s` launch-to-MP4 | `renders/alpine/alpine-ids.mp4` | `618,128` |

## 2. Visual Inspection of Frame-60 Stills

Extracted frame `60` (`1920×1080`, `24 fps`) with `ffmpeg -vf "select=eq(n\,60)" -vframes 1 -q:v 2` into `.references/cpp-motion-guide/out/stills/` and inspected directly:

1. **`alpine-guide-f60.jpg` (`158,042` bytes):** Crisp stylized low-poly red-and-white propeller aircraft banking across layered snow-capped mountain ridges, foreground pine tree silhouettes, and a large warm pale sun on a teal-to-peach sky gradient. Clean frame without HUD text clutter.
2. **`alpine-depth-f60.jpg` (`55,707` bytes):** Monotonic inverse-depth grayscale luminance (`near = bright gray`, `far = black`). Foreground trees and aircraft fuselage/wings separate cleanly in bright mid-gray against progressively darker midground peaks and black far sky, usable directly as VACE `control_video` depth conditioning without running a second Depth-Anything estimator.
3. **`alpine-ids-f60.jpg` (`50,202` bytes):** Flat unshaded ID silhouette groups—hero aircraft isolated in solid warm gold, foreground ridge band in deep slate-blue, and distant peaks/sky in pure black (`#000000`). Thresholding or color-keying on the gold aircraft region yields crisp binary `control_masks` for subject replacement or relighting.

## 3. Bounded `FFmpeg` Splice, Film-Grain, and `bt709` Delivery Check

Command executed (trimmed 2 s from `alpine-guide.mp4` + 2 s from `alpine-depth.mp4`, concatenated with `noise=alls=4:allf=t+u` subtle temporal grain and explicit `bt709` tags):

```powershell
ffmpeg -y -ss 0.0 -t 2.0 -i .references/cpp-motion-guide/renders/alpine/alpine-guide.mp4 `
  -ss 2.0 -t 2.0 -i .references/cpp-motion-guide/renders/alpine/alpine-depth.mp4 `
  -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0,noise=alls=4:allf=t+u,format=yuv420p[v]" `
  -map "[v]" -c:v libx264 -r 24 -colorspace bt709 -color_primaries bt709 -color_trc bt709 `
  .references/cpp-motion-guide/out/splice_test.mp4
```

`ffprobe -v quiet -print_format json -show_streams` verified on `splice_test.mp4`:

- `codec_name`: `"h264"` (`profile`: `"High"`, `pix_fmt`: `"yuv420p"`)
- `width` × `height`: `1920` × `1080`
- `r_frame_rate` / `avg_frame_rate`: `"24/1"` (`nb_frames`: `"96"`, `duration`: `"4.000000"`)
- `color_space`: `"bt709"` (`color_range`: `"tv"`, bit rate `1,925,608` bps)

## 4. ComfyUI `/prompt` + `WanVideoVACEEncode` Schema Audit (Researched)

- **Headless submission contract:** ComfyUI accepts API-format JSON graphs via `POST http://127.0.0.1:8188/prompt` containing `{"client_id": "<uuid>", "prompt": {"<node_id>": {"class_type": "...", "inputs": {...}}}}`. Node edges encode as `["<source_node_id>", <output_slot_int>]`.
- **`kijai/ComfyUI-WanVideoWrapper` (`Apache-2.0`) VACE conditioning node (`WanVideo VACE Encode`):**
  - Core inputs: `vae`, `control_video` (receives `alpine-depth.mp4` frames resized/letterboxed to `832×480` or `480p`), optional `control_masks` (thresholded mask derived from `alpine-ids.mp4` aircraft ID), optional `ref_images`, and `prev_vace_embeds` for chained multi-segment extensions.
  - Guidance schedule inputs: `strength`, `vace_start_percent`, `vace_end_percent`.
  - Outputs: `vace_embeds` routed into the Wan sampler chain alongside T5/Qwen text prompt conditioning.
- **12 GB RTX 5070 hardware envelope:** `Wan 2.1 VACE 1.3B` (`Apache-2.0`) at `480p` (`832×480`) targets 8–12 GB GPUs; `Wan 2.1 14B` requires `24 GB+` VRAM or aggressive ComfyUI sequential/block offloading with sharp speed penalties. Keep resolution at `480p` for local testing before scaling/upscaling (`Real-ESRGAN` / `FFmpeg`).

## 5. Readiness Boundary for Ticket 79

- **Verified locally:** RTX 5070 sub-2-second multi-pass rendering (`guide`, `depth`, `ids`), frame-60 visual separation, and `FFmpeg` concat + grain + `h264`/`bt709` `1920×1080` `24/1` `ffprobe` output.
- **Researched / unexecuted here:** Live ComfyUI WebSocket/HTTP `/prompt` execution against downloaded `Wan 2.1 VACE 1.3B` weights was intentionally deferred to avoid multi-GB checkpoint downloads on the workspace drive.
