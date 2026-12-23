# Video intake, prior-art research, and Depot guide proposal (2026-12-23)

Scope: End-to-end test of Video Buddy's upgraded GrungeBytes Depot-aligned workflow (`docs/guides/assets/`, CLI `description_links` extraction, `claims-and-spikes` companion prompt, and `tools/validate_guides.py --strict-depot`) across 17 submitted YouTube URLs — **16 ingested, pixel-inspected, primary-source verified, and finalized** into `vb-workspace/notes/`, plus **1 members-only video** skipped cleanly (`nai-69JPPWI`).

Companion interactive HTML review page: [docs/guides/proposals/2026-12-23.html](../../guides/proposals/2026-12-23.html)

---

## 1. Full 17-video intake inventory

| # | Video ID | Channel | Title | Len | Upload | Transcript | Note path (`vb-workspace/notes/...`) | Priority / cluster |
| - | --- | --- | --- | - | --- | --- | --- | --- |
| 1 | `BayOupeBCAU` | Shipbench | *WILD 3D Games People Have Built With AI + three.js* | 8:34 | 2026-12-15 | Captions | `wild-3d-games-people-have-built-with-ai-three-js.md` | **Priority deep research** · AI 3D / Three.js |
| 2 | `SNiOGPa752Q` | Matt Wolfe | *GPT-6.3 Astra is WAY Better Than I Expected!* | 25:08 | 2026-12-15 | Whisper | `gpt-6-3-astra-is-way-better-than-i-expected.md` | **Priority deep research** · Omni-modal & agents |
| 3 | `nai-69JPPWI` | — | *Unavailable (members-only)* | — | — | — | *(not created; requires channel `Student` membership)* | Access-gated (skipped) |
| 4 | `rvDt8avl7b4` | jakedaniel | *I spent three months working on a physics-based survival game* | 4:24 | 2026-12-17 | Captions | `i-spent-three-months-working-on-a-physics-based-survival-game.md` | Stylized rendering & physics |
| 5 | `-jcZ_h6n7xE` | Nightshoal (`ProFactor`) | *I Let Astra 6.3 Overhaul My Game’s Graphics \| Nightshoal in Godot* | 1:30 | 2026-12-20 | No speech (Whisper hallucinated) | `i-let-astra-6-3-overhaul-my-game-s-graphics-nightshoal-in-godot.md` | Godot 4 / shader overhaul (Ticket #26 fixture) |
| 6 | `z00kdqnPkmw` | The PrimeTime | *XQC is better at prompting than you* | 15:38 | 2026-12-22 | Captions | `xqc-is-better-at-prompting-than-you.md` | Agent orchestration & cost reality |
| 7 | `oxlEq4b1Xro` | Zeel Jain (`KnowAI`) | *I tested Astra 6.3 vs Opus 5.5 for a Video Editing Challenge* | 12:48 | 2026-12-19 | Captions | `i-tested-astra-6-3-vs-opus-5-5-for-a-video-editing-challenge.md` | Model evals & video editing |
| 8 | `BDE_vHWeMAI` | PEXT | *Why Obsidian Just Went to War With Big Tech ?* | 1:43 | 2026-12-08 | Captions | `why-obsidian-just-went-to-war-with-big-tech.md` | Local-first context ownership |
| 9 | `VNbNPngTN_I` | Affiliation | *Meta Muse Video 2 Has Mastered Realistic AI Video (Full Workflow)* | 11:57 | 2026-12-22 | Captions | `meta-muse-video-2-has-mastered-realistic-ai-video-full-workflow.md` | Meta Muse Video 2 |
| 10 | `OdyRCvcYy9g` | Dan Kieft | *Meta Muse Video 2 Makes The Most Realistic AI Video I’ve Ever Seen* | 17:20 | 2026-12-17 | Captions | `meta-muse-video-2-makes-the-most-realistic-ai-video-i-ve-ever-seen.md` | Meta Muse Video 2 |
| 11 | `MAkBpsgcjeY` | Theoretically Media | *Meta Muse Video 2 Is Basically Sora 3 (AI Film Breakdown)* | 16:44 | 2026-12-18 | Captions | `meta-muse-video-2-is-basically-sora-3-ai-film-breakdown.md` | Meta Muse Video 2 / AI film post |
| 12 | `MZNovNlP-kY` | James Layne | *Meta Muse Can Do WAY More Than You Think (5 Advanced Tips)* | 31:26 | 2026-12-11 | Captions | `meta-muse-can-do-way-more-than-you-think-5-advanced-tips.md` | Personal VM agents & security |
| 13 | `yHTCaBaFWxI` | Maitis | *21 Crazy Things Meta Muse Can Do That ChatGPT & Claude Can’t (Full Test)* | 13:40 | 2026-12-18 | Captions | `21-crazy-things-meta-muse-can-do-that-chatgpt-claude-can-t-full-test.md` | Personal VM agents & security |
| 14 | `sUJ54frcMSs` | Busy Works Beats | *GPT-6.3 Astra Just Killed DAWs & Suno? (Zero-DAW Music Era Begins)* | 14:03 | 2026-12-12 | Captions | `gpt-6-3-astra-just-killed-daws-suno-zero-daw-music-era-begins.md` | Local audio-to-MIDI & MRT3 |
| 15 | `vNAoyxIgBmg` | Lex Clips | *How to program with Claude Code \| Anthropic Engineering Team and Lex Fridman* | 6:41 | 2026-12-21 | Captions | `how-to-program-with-claude-code-anthropic-engineering-team-and-lex-fridman.md` | Dispatcher UI & parallel agents |
| 16 | `gOAEHPpU0jg` | camwing | *background paintings are way cooler than you think* | 30:38 | 2026-12-23 | Captions | `background-paintings-are-way-cooler-than-you-think.md` | Multiplane & 2.5D art craft |
| 17 | `GLvFTMtw4Jk` | Lenny's Podcast | *How to scale intent, quality, and artistry with AI \| Katie Dill (Stripe)* | 21:48 | 2026-09-25 | Machine captions (garbled) | `how-to-scale-intent-quality-and-artistry-with-al-katie-dill-stripe.md` | Design-system CLIs & editorial gates |

*Note on `nai-69JPPWI`:* YouTube returned `This video is available to this channel's members on level: Student (or any higher level)`. No access bypass was attempted.

---

## 2. Priority deep-research dossiers

### A. `BayOupeBCAU` — Shipbench: *WILD 3D Games People Have Built With AI + three.js*

All 15 selected keyframes (of 209 extracted) were inspected pixel-by-pixel, and every non-sponsor description link was followed and verified (2026-12-23).

**Located repos, live demos, and commercial conflicts:**
- **`Token-Gremlin/gremlin-church`** (`https://github.com/Token-Gremlin/gremlin-church`, **MIT**): Procedural Gothic cathedral in Three.js decomposed into `Pipeline`, `Controls`, `PlanarReflection`, and `Soundscape`. Same author published `natural-disasters`, `realistic-forest`, and `summer-haven`. *CLI correlation catch:* auto-matched `src/main.js` (0.82) to `frame_00139485.jpg` — confirmed **false positive** (that frame is `COLD SIGNAL` FPS title screen).
- **`winchxyz/navis`** (`https://github.com/winchxyz/navis`): Single-HTML flooded Gothic cathedral (procedural rose window, marble, caustics, echoing Web Audio, zero external assets). *License not verified in search snippets — inspect `LICENSE` before any reuse.*
- **`apimodels/claude-fable-5-2-prompts`** (`https://github.com/apimodels/claude-fable-5-2-prompts`): 145 community Fable 5.2 prompts (EN/ZH-CN), including "The Finisher" pattern. **Commercial conflict:** operated by `apimodels.app`, a third-party API proxy/reseller (~`$4.80/$24` vs. Anthropic list `$8/$40`, creating privacy/ToS routing risk).
- **`TripoGrowthLab/awesome-opus-5-5-prompts`** (`https://github.com/TripoGrowthLab/awesome-opus-5-5-prompts`, **MIT**): ~114–123 stars, 14 languages synced from CMS. **Vendor bias:** curated by commercial 3D vendor Tripo AI.
- **Meng To Souls-like tutorial** (`https://www.youtube.com/watch?v=znEcf7Mxt7U`): Verified 3-day build using **Fable 5.2 coordinator + parallel Opus 5.5 threads** in Claude Code + Seedream + Tripo AI (not Fable 5.2 solo).
- **Live demos verified reachable:** `https://vivarium-12.vercel.app/` (Cloud Forest Vivarium), `https://formula.mindblown.ai/` (Formula racer). Community hubs: `https://madewiththreejs.com`, `https://threejs.cc`.
- **Open/local prior art:** MakeHuman + Quaternius (CC0 rigged assets), headless Blender 5.2 `bpy` → `.glb`, `cth9191/blender-to-web` (MIT).
- **Pricing baseline (checked 2026-12-23):** Opus 5.5 `$4/$20` (`$0.20` cache read); Fable 5.2 `$8/$40` (`$0.20` cache read); GPT-6.3 Astra `$8/$40` (`<272K`) / **`$16/$60` (`>272K`)**; Hi3D Pro `~$19.90/mo` (free tier blocks downloads/commercial); Tripo Pro `~$20/mo` (free tier non-commercial/attribution).

**Key challenged claims:**
- *`@xikhar` 24h game:* Polished sumi-e HUD/climbing frames verified (`0:04–0:16`), but no playable URL, bill, or Blender breakdown.
- *`@KscYusuf` Cold Signal "one-prompt 3D FPS":* Frame `2:19` shows title/controls screen only — no combat proof, hides 2h iteration loop + MCP credit cost.
- *Cathedral of Ice (Fable `$81.10 / 1h56m` vs. Opus `$45.97 / 3h11m`):* Only the Opus receipt (`$45.97 / 3h 11m 26s`) appears in keyframes, and visible whale-ice clipping appears in the lower split.
- *Riding a Lightning Bolt:* Telemetry (`-77 MV`, `×390`, `0.310 s`) and **`182 min · $17.57 real API cost`** verified on screen (`4:47–4:55`), but it is a single simulation, not a playable game.
- *Formula Racing "one-shotted":* Live URL exists, zero prompt-count/physics/netcode proof.

### B. `SNiOGPa752Q` — Matt Wolfe: *GPT-6.3 Astra is WAY Better Than I Expected!*

All 15 selected keyframes (of 200 extracted) were inspected pixel-by-pixel; Whisper transcript was used because YouTube captions were absent. Explicitly non-sponsored.

**Located repos, projects, and open/local prior art:**
- **`Forward-Future/scarlet`** (`https://github.com/Forward-Future/scarlet`, **MIT**): Open-source cross-platform AI video editor (Matthew Berman & contributors). *Speedup claim (25–40%) lacks a published benchmark table.*
- **Google Doc link dump** (`docs.google.com/document/d/14vkuTAig2fsup-SE_j97V4NFKn9G2cqAubP987O1dFo/...`): Referenced via search for BuseyBench/demo context.
- **Featured demos:** `Aftershock` (`spawn.co/@mattshumer/...`), `FretSight` (Bilawal Sidhu — live guitar tracking + Suno bass/drum sync + AR), `Even Realities G2` (~36 g camera-free Micro LED smart glasses).
- **Apache 2.0 open-weights omni-modal prior art:**
  - **Qwen3-Omni (Alibaba, Apache 2.0)** — 30B open-weights native text/image/audio/video.
  - **MiniCPM-o 4.5 (OpenBMB, Apache 2.0)** — edge full-duplex continuous video + audio.
  - **Gemini 3 (Google, proprietary)** — beat Astra in Peter Yang's golf swing review and Matt Berman's editing preference.

**Key challenged claims:**
- **Pricing cliff omitted:** Launch specs (`$8/$40`, Dec 11, 2026, Persistent mode up to 24h) verified, **but >272K context jumps to `$16/$60` across the entire request**.
- **Hallucination rate understated:** "Slightly more likely to guess" hides **AA-Omniscience hallucination rate rising +5 pts to 64%** (vs. Fable 5.2 at **59%**).
- **AA Intelligence Index & Terminal-Bench 4.1:** Verified — Index `64` (`~$6.13/task`) vs. Fable 5.2 `65` (`~$26.54/task`); Terminal-Bench 4.1 `67.3%` launch / `66.2%` AA max-effort vs. Fable 5.2 `65.8%`.
- **`Aftershock` "one-shotted" contradiction:** Frame `14:08` (`frame_00848475.jpg`) shows both the "one-shotted" claim and disclosure of **OpenAI early access**; video later notes **301 Codex sessions and 400+ updates**.
- **BuseyBench #1 (8.1 vs 7.4):** Self-benchmark with 3 AI judges; **3.1× slower** (`16m 40s` vs. `5m 25s`) for `+0.7` pts.
- **Hidden cost reality checks:** Dual-arm Rubik's Cube run burned **`$597` API** and 7h motor cooldown even with 74 cached skills (508 reuses); Matt's "barely put a dent" reflects a `$200/mo` Pro plan masking metered cost.
- **Conflict notes:** Matt Shumer had OpenAI early access; Thomas Ricord (`Afterlight`) works at OpenAI.

---

## 3. Notable repos, tools, and prior art from the other 14 videos

| Video ID | Located repos / primary projects | Open / local prior art surfaced |
| --- | --- | --- |
| `BDE_vHWeMAI` | `kepano/interoperable` (MIT), `interoperable.md`, `interoperable-context.org` (Dec 7, 2026 corporate letter) | Steph Ango's *File over app*, Ink & Switch Local-First, `AGENTS.md`, Agent Skills, MCP |
| `VNbNPngTN_I`, `OdyRCvcYy9g`, `MAkBpsgcjeY` | Meta `muse-video-2.0` / `muse-image-2.0` (`dev.meta.ai/models/muse-video`, launched Dec 16, 2026, `$0.08/s` output + symmetric input billing, native 720p), Seedream 5.5, *CENSUS* short | **LTX-2 / LTX-2.5** (open weights, native audio, `<$10M` community license, ~32 GB+ VRAM), **Wan 2.2** (Apache 2.0), **HunyuanVideo 1.5** (8.3B, ~14 GB VRAM offloaded), Adobe Podcast Enhance, Valhalla Supermassive, DaVinci Resolve |
| `MZNovNlP-kY` | `facebookincubator/muse-gadget-sdk` (ESP32-C5 bridge), Tailscale, Home Assistant, Grok Build (SpaceX acquired Cursor, rebranded Nov 30, 2026) | Least-privilege HA users + Tailscale ACLs, headless Linux/Xvfb worker isolation |
| `yHTCaBaFWxI` | `wobsoriano/portal-muse` (Apache 2.0 core), `wobsoriano/muse-gadget-psp` (Apache 2.0, C on PSP-3000), Autolane (`goautolane.com`) | **n8n** (Sustainable Use License), Home Assistant + local LLM/MCP, Tailscale + narrow MCP bridges |
| `sUJ54frcMSs` | **Google Magenta RealTime 3 (MRT3)** (`github.com/magenta/magenta-realtime`, Apache 2.0; `huggingface.co/google/magenta-realtime-3`, CC-BY-4.0, 2.3B full-duplex A2A, 48 kHz) | **Spotify Basic Pitch**, **NeuralNote v2** (`DamRsn/NeuralNote`), **`muscriptor.cpp`** (`audiohacking/muscriptor.cpp`, C++/ggml) |
| `rvDt8avl7b4` | Melek & Keyser (*ACM SPM '07* internal burning deformations), Max (1988) & Sloan/Cohen (2000) horizon maps | Lucas Pope dithering (8×8 Bayer + blue noise), Godot 4 `CompositorEffect` |
| `-jcZ_h6n7xE` | `profactor.itch.io/nightshoal` (free/PWYW Godot 4 demo) | `2Retr0/GodotOceanWaves`, `tessarakkt/godot4-oceanfft`, `Ocean3D-Org/ocean3d-lite` (MIT), `alozionn/ocean-renderer-godot-csharp` (MIT), `LesusX/Water-Shader` (MIT) |
| `z00kdqnPkmw` | Linear sponsor, Claude Fable 5.2 (`$8/$40` std, `$16/$80` fast) | Non-SMPL mocap note: **WHAM** inherits SMPL commercial restrictions; **GVHMR** is non-commercial/health-only; evaluate MediaPipe (Apache 2.0) |
| `oxlEq4b1Xro` | `zeeljain.com/youtube/gpt-astra-vs-claude-opus` (unindexed raw receipts) | List-price baseline: Astra `$8/$40` (`$16/$60` >272K) vs. Opus 5.5 `$4/$20` (`$0.20` cache read) |
| `vNAoyxIgBmg` | Lex #507 transcript (`lexfridman.com/boris-cherny-katelyn-lesse-transcript`), Claude Code Projects UI mockup & Claude Tag | `git worktree` + `tmux`, `tkt` coordinator pattern, OpenHands (MIT) |
| `gOAEHPpU0jg` | ATLA, *Cowboy Bebop*, *Simpsons*, Disney CAPS history | **Blender 5.2.2 LTS** (GPL, Grease Pencil + 2.5D), OpenToonz / Tahoma2D (BSD), Krita wrap-around (`Shift+W`) |
| `GLvFTMtw4Jk` | Stripe Press *Built to Grow* (Stephanie Friedman), C4D 56-tile campfire grid | **`shadcn/ui` CLI** (MIT), **W3C DTCG Design Tokens + Style Dictionary** (Apache 2.0), `tools/validate_guides.py --strict-depot` |

---

## 4. Consolidated claims vs. verification ledger (high-impact catches)

| Video | Headline claim | Verdict | Primary evidence / contradiction |
| --- | --- | --- | --- |
| `OdyRCvcYy9g`, `VNbNPngTN_I` | "Muse Video 2 is 1 credit/sec — 7× cheaper than Seedance 2.5" | **Contradicted** | Crossed-out Higgsfield UI buttons show **2.75× promo discount** (`82.5→30`, `220→80`, `46.75→17` credits); regular rate is **2.75 cr/s**. Meta API bills **`$0.08/s` output AND input video** on edits/continuations. Also `VNbNPngTN_I` pricing card shows Unlimited **Seedance 2.6**, not Muse Video 2. |
| `OdyRCvcYy9g` | "Extend video cannot take other references" | **Contradicted** | Own UI screenshot (`2:43`) displays **`Add references — Up to 20 images`** inside `Extend video`. |
| `OdyRCvcYy9g` | "Meta's first AI video model" | **Contradicted** | Preceded by Emu Video (2023), Movie Gen (2024), and Muse Video preview (Jul 2026). |
| `MAkBpsgcjeY` | Blender viewport at `7:29` | **Misleading label** | Frame reads **`CENSUS \| GPT Image rendering`** — an AI mockup, not an actual `.blend` scene. |
| `z00kdqnPkmw` | "Not the money that makes xQc able to do this" | **Contradicted** | Frame `14:01` shows **`Extra spend of $10,000.00 -> $5,484.00`** + `MAGNIFIC`, plus nested agents drifting onto an older version of the game without Git checkpoints. |
| `SNiOGPa752Q` | `Aftershock` "one-shotted" | **Contradicted** | Frame `14:08` shows OpenAI early access; video later discloses **301 Codex sessions & 400+ updates**. |
| `SNiOGPa752Q` | GPT-6.3 Astra `$8/$40` & slight guess risk | **Omitted traps** | Context **`>272K` jumps to `$16/$60`** for the whole request; AA-Omniscience hallucination rate hits **64%** (vs. Fable 5.2 **59%**). |
| `sUJ54frcMSs` | "DAWs/Suno/Melodyne killed" + Suno stem clip at `5:18` | **Contradicted** | Pixels at `5:18` show `[MusicMaker] PreviewB.flp` (`153.847` BPM) with 17 synth/pattern tracks, not a Suno audio stem. Commercial sample chops still risk Content ID regardless of watermark. |
| `yHTCaBaFWxI` | "Self-driving Tesla lunch" & "Self-typing iPhone" (`Full Test`) | **Omitted stack** | Frame `0:14` shows **`autolane`** delivery OS; frame `12:07` discloses custom **iPad computer-use server + Tailscale + MCP (`get_screen`/`issue_actions`)**. Compilation of X clips, not controlled tests. |
| `MZNovNlP-kY` | Broad HA + Tailscale + `Always allow` + Full Disk Access | **Security risk** | Dashboard exposes **`Front Door Lock`**, **`Gate`**, and **`Backdoor Grate`** — direct indirect prompt-injection → physical-access hazard. Also shows `James · Ultra`, not Pro, and `$20/$16` is `+25%`, not `30%`. |
| `oxlEq4b1Xro` | Opus 5.5 swept 4–0, "both got facts right" | **Biased + fact miss** | `n=1`, single judge, home-field harness, `20×` effective `$/M` variance from caching (`$13.85/M` vs. `$0.70/M`). Both repeated simplified Comet "square windows" myth (primary crack origin: rivet holes near rectangular roof ADF cutout). |
| `BDE_vHWeMAI` | "Local folder = zero login, zero API key" | **Misleading** | Confuses **offline storage** with **offline inference** — cloud agents still transmit files over APIs/logins. |
| `GLvFTMtw4Jk` | "John Ruskin wrote in 1850" & "Design System CLI beat MCP" | **Minor err / unverified** | *The Stones of Venice* published **1851–1853** (Vol. II in **1853**). Stripe CLI adherence claim lacks public benchmark or repo. |
| `gOAEHPpU0jg` | "Generative AI can never provide precise control" | **Overstated** | True for pure text prompts, contradicted by 3D-conditioned shot plates (e.g., Stripe's C4D → 56-tile campfire renders in `GLvFTMtw4Jk`). *Emperor's New Groove* is 11th full-CAPS feature (12th incl. *Little Mermaid* test). |
| `rvDt8avl7b4` | Horizon map shadow & dithering hurts/helps compression | **Undisclosed traps** | `1:48` green mask also hits dead tree trunks/slopes; RGB8 `region ID` caps at 256 meshes and corrupts under MSAA/sRGB; dithering *hurts* H.264/VP9 compression and shimmers. |
| `-jcZ_h6n7xE` | Visual overhaul & `1:20` bow-to-rock wave | **Unverifiable here** | Zero `AFTER` or `1:20` frames extracted (keyframe sampling blind spot); no FPS/cost disclosed. |

---

## 5. Proposed updates to existing guides (`docs/guides/index.html`)

Verified directly against `docs/guides/index.html`:

1. **`docs/guides/gpt-astra-fal-3d-prototype/guide.html`** *(update)*
   - Add GPT-6.3 Astra pricing cliff (`$16/$60` >272K), 64% AA-Omniscience hallucination caveat, real build cost receipts from `BayOupeBCAU` (`$8.43`–`$81.10`), `Nightshoal` (`-jcZ_h6n7xE`) Godot 4 overhaul case study, and `Aftershock` 301-session reality check.
2. **`docs/guides/claude-blender-to-threejs/guide.html`** *(update)*
   - Contrast spec-driven 250-part Blender → Three.js (`cth9191/blender-to-web`) against `BayOupeBCAU`'s zero-asset procedural repos (`gremlin-church`, `navis`) and `SNiOGPa752Q`'s 6,404-object Sagrada Familia.
3. **`docs/guides/threejs-greybox-ai-video/guide.html`** *(update)*
   - Cross-link Stripe's demonstrated C4D clay → 56-tile AI campfire grid (`GLvFTMtw4Jk`) as real studio proof of 3D-conditioned control (countering `gOAEHPpU0jg`), plus Zeel Jain's `n=1` caching/still-vs-motion warning (`oxlEq4b1Xro`).
4. **`docs/guides/gossip-goblin-ai-filmmaking/guide.html`** & **`docs/guides/ai-2d-dialogue-scenes/guide.html`** *(light cross-links)*
   - Link out to the proposed Meta Muse Video 2 guide (`VNbNPngTN_I` + `OdyRCvcYy9g` + `MAkBpsgcjeY`) for 15s+extension chunking and free audio rescue (Adobe Podcast Enhance + room tone + Valhalla Supermassive).
5. **`docs/guides/blender-2-5d-projection/guide.html`** *(update)*
   - Add multiplane depth separation, oversized panoramic canvas rationale, and Krita wrap-around seam check from `gOAEHPpU0jg` (plus *Cowboy Bebop* loop-seam diagnostic).
6. **`docs/guides/suno-v6-daw-and-midi/guide.html`** *(update)*
   - Add a local open-source audio-to-MIDI comparison table: **Spotify Basic Pitch**, **NeuralNote v2**, and **`muscriptor.cpp`** vs. Suno MIDI vs. GPT-6.3 Astra (`sUJ54frcMSs`), plus Content ID warning on sample chops.
7. **`docs/guides/deepseek-superagent/guide.html`** & **`docs/guides/claude-code-hidden-features/guide.html`** *(update)*
   - Add Anthropic's status-bucketed triage queue (`Waiting on you / Working / Idle / Resolved`) and one-sentence escalation rubric (`vNAoyxIgBmg`), plus Git worktree checkpoint warning (`z00kdqnPkmw`).
8. **`docs/guides/ai-game-mcp-workflow/guide.html`** & **`docs/guides/ai-game-characters-and-rigs/guide.html`** *(add callouts)*
   - Add SMPL/GVHMR licensing trap (vs. Apache 2.0 MediaPipe / CC0 MakeHuman+Quaternius), domain-vocabulary prompting (`BVH`, `TLAS/BLAS`, `POM`, `horizon map`), and the xQc `$10K` swarm spend / drift cautionary receipt (`z00kdqnPkmw`).

---

## 6. Proposed new Depot-aligned guides (sentence-case noun titles)

All follow `docs/templates/video-guide-depot.html`, strict static CSP, and `tools/validate_guides.py --strict-depot`:

| Proposed guide slug & title | Placement | Source videos | Core learner decision & interactive component |
| --- | --- | --- | --- |
| **`meta-muse-video-2-workflow`**<br>*Meta Muse Video 2 workflow, real pricing, and open alternatives* | AI 2D animation / Video hub | `VNbNPngTN_I`, `OdyRCvcYy9g`, `MAkBpsgcjeY` | Decide between Muse Video 2 (720p, `$0.08/s` output + input billing), Seedance 2.5/2.6, and local LTX-2.5 / Wan 2.2 / HunyuanVideo 1.5; interactive **promo-vs-regular cost & 3× retake calculator** (static JS) + audio rescue chain. |
| **`threejs-ai-build-cost-and-architecture`**<br>*Cost and architecture trade-offs for AI-built Three.js scenes* | AI 3D game dev hub | `BayOupeBCAU` (+ cross-link `SNiOGPa752Q`) | Choose zero-asset procedural (`gremlin-church`) vs. Blender `bpy`/CC0 `.glb` vs. paid 3D MCPs (Hi3D/Tripo); `.trace` receipt ledger & Fable-planner/Opus-worker routing diagram. |
| **`omni-modal-models-and-persistent-agents`**<br>*Native audio-video models and persistent coding loops with GPT-6.3 Astra* | Coding agents & the web | `SNiOGPa752Q`, `oxlEq4b1Xro` | Pick when native A/V (`Astra`, `Gemini 3`, Apache 2.0 `Qwen3-Omni`/`MiniCPM-o 4.5`) beats transcript+keyframe pipelines; interactive **pricing-cliff & cache-variance explorer** + `Deadfall`-style playtest bot pattern. |
| **`agent-sandboxes-and-context-ownership`**<br>*Personal agent sandboxes, least-privilege ACLs, and local-first context* | Coding agents & the web | `BDE_vHWeMAI`, `MZNovNlP-kY`, `yHTCaBaFWxI` | Separate offline storage from offline inference; lock down HA/Tailscale/SSH agents against prompt injection; adopt `worker-status.py` two-check done gates. |
| **`stylized-low-palette-godot-rendering`**<br>*Channel-packed outlines, palette LUTs, and horizon maps in Godot 4* | 3D texturing / Game dev | `rvDt8avl7b4` (+ `-jcZ_h6n7xE` water prior art) | Build low-palette stylized scenes without MSAA/sRGB ID corruption, 256-mesh caps, or unstabilized dithering shimmer; interactive RGB8 channel-pack visualizer. |
| **`design-system-clis-and-editorial-gates`**<br>*Opinionated design-system CLIs and editorial gates for AI-generated UI* | Coding agents & the web | `GLvFTMtw4Jk` (+ `video-buddy` Depot validator) | Decide when a CLI starter template + strict static validator (`--strict-depot`) outperforms prose/MCP docs; before/after drift comparator. |
| **`local-audio-to-midi-and-realtime-jamming`**<br>*Local open audio-to-MIDI and real-time audio-to-audio jamming* | Music craft / Suno v6 hub | `sUJ54frcMSs` | Choose Spotify Basic Pitch, NeuralNote v2, or `muscriptor.cpp` over paid LLM calls, plus Google Magenta MRT3 (`Apache 2.0` / `CC-BY-4.0`) for live jamming. |

---

## 7. Prioritized falsifiable spikes

1. **S1 · Native audio-video QA vs. `video-buddy` transcript + keyframes** *(ties directly to Ticket #26 and `-jcZ_h6n7xE`)*
   - **Hypothesis:** Native A/V models catch ≥2× more temporal/visual defects than 15 sampled keyframes on silent/comparison clips.
   - **Smallest test:** Run `-jcZ_h6n7xE` (`0:30–0:52`, `1:15–1:30`), `oxlEq4b1Xro` Round 4 (`9:57–11:10`), and 1 UI-lag clip across `video-buddy` (15 frames), dense 2 fps frames, Gemini 3, GPT-6.3 Astra (`<272K`), and local Qwen3-Omni/MiniCPM-o.
   - **Pass/fail:** ≥80% recall on 15-event rubric, ≤10% false timestamps, ≤`$0.25`/clip. **Timebox:** 2–3 h (≤`$10` API).
2. **S2 · Model-routing cost benchmark on Three.js diorama** (`BayOupeBCAU`)
   - **Hypothesis:** Fable/Astra planner + Opus 5.5 workers hits ≥90% blind visual score of pure Fable 5.2 at ≤0.60× cost and ≥45 FPS.
   - **Smallest test:** Same lighthouse-in-storm prompt across Opus solo, Fable solo, and hybrid in empty Vite+Three.js repo (`$20`/run cap, headless Chromium `1280×720`). **Timebox:** 3 h.
3. **S3 · CLI starter template vs. prose/MCP docs adherence** (`GLvFTMtw4Jk`)
   - **Hypothesis:** Opinionated template CLI (`video-guide-depot.html` + `--strict-depot`) yields 100% first-pass strict conformance vs. ≥1/3 drift on docs-only.
   - **Smallest test:** 3 fresh agent runs per arm authoring a 1-section guide; score via `validate_guides.py --strict-depot`. **Timebox:** 60 min.
4. **S4 · Local audio-to-MIDI F1 & cost benchmark** (`sUJ54frcMSs`)
   - **Hypothesis:** Local `muscriptor.cpp` / `Basic Pitch` matches or beats GPT-6.3 Astra on note F1 at `$0` marginal cost.
   - **Smallest test:** 3×30 s clean/polyphonic stems evaluated on onset+pitch F1 and latency. **Timebox:** 90 min.
5. **S5 · Muse Video 2 character-sheet & promo/API billing audit** (`VNbNPngTN_I`, `OdyRCvcYy9g`, `MAkBpsgcjeY`)
   - **Hypothesis:** 2-face sheet beats headless 3-panel sheet on identity drift; verify whether Meta API bills `previous_video` input seconds symmetrically on edits/extensions.
   - **Smallest test:** 3 seeds × 10 s A/B + 1 billed 10 s edit invoice inspection (`~$5–$8`). **Timebox:** 60 min.
6. **S6 · `gremlin-church` (MIT) zero-asset performance ceiling** (`BayOupeBCAU`)
   - **Smallest test:** Clone, run in throttled Chromium, measure cold load (`<2 s`), draw calls, JS heap, median/p95 frame time (`<25 ms`). **Timebox:** 60 min.
7. **S7 · Dispatcher triage queue vs. 4 raw terminal tabs** (`vNAoyxIgBmg`)
   - **Hypothesis:** Status-bucketed coordinator cuts human context switches ≥40% with 0 missed shared-file conflicts and ≤25% wall-clock overhead. **Timebox:** 2 matched ticket batches.
8. **S8 · Least-privilege HA + Tailscale ACL + file-watcher done gate** (`MZNovNlP-kY`)
   - **Pass/fail:** `light.turn_on` returns 200 while `lock.unlock` and lateral SSH are denied; SSH JSONL watcher cuts polling tokens ≥90% with 0 false-done calls. **Timebox:** 60 min.
9. **S9 · Godot 4 RGB8 bitfield/ID corruption + horizon map vs. CSM benchmark** (`rvDt8avl7b4`)
   - **Smallest test:** Toggle MSAA/sRGB/bilinear and >255 meshes on RGB8 G-buffer; compare baked horizon map vs. 4-cascade CSM frame ms. **Timebox:** 90 min.
10. **S10 · Pre-publish cross-file consistency linter** (`SNiOGPa752Q`)
    - **Smallest test:** Seed 10 numeric/date/cost mismatches into a scratch note+guide copy; pass if recall ≥9/10, precision ≥8/10, `<$0.15`/run. **Timebox:** 45 min.

---

## 8. Additional research topics

- **WebGPU vs. WebGL2 fallback matrix** (Three.js TSL across Chrome/Firefox/Safari/iGPU).
- **Commercial licensing of AI 3D MCP assets** (Hi3D, Tripo, local Hunyuan3D/TRELLIS) inside MIT repositories.
- **Non-SMPL commercially clean video-to-mocap stacks** (beyond WHAM/GVHMR licensing traps).
- **Real-world VRAM & accuracy parity** of Apache 2.0 omni-modal models (`Qwen3-Omni`, `MiniCPM-o 4.5`) vs. Astra/Gemini 3.
- **Muse Secure VM / Sentinel security model** and prompt-injection resilience of MCP `get_screen`/`issue_actions` mobile bridges.
- **Exact `winchxyz/navis` license & `kepano/interoperable` signatory split** (OSS vs. commercial closed-source signers).
- **Chapter-aware & motion-peak keyframe extraction** for silent comparison videos (`-jcZ_h6n7xE`, Ticket #26).
- **Local temporal-flicker upscaler benchmarks** (Real-ESRGAN / SeedVR vs. Topaz Proteus / Starlight 2.7).
- **AI sample-chop copyright & Content ID risk** vs. stem/MIDI re-synthesis.

---

## 9. Workflow retro (real 17-video test of upgraded pipeline)

What worked well:
- **`description_links` extraction & grouping** immediately separated GitHub/MIT repos (`gremlin-church`, `navis`, `scarlet`, `interoperable`, `magenta-realtime`, `portal-muse`) from affiliate/Skool funnels (`affiliationhq.com`, `dankieft.com`, `skool.com/genlab`, `outskill`).
- **Pixel-level frame inspection** caught decisive contradictions transcripts completely hid: crossed-out `2.75 cr/s` Muse Video 2 buttons, `Extend video` allowing 20 images, xQc's `$10K → $5,484` spend, `Aftershock`'s OpenAI early-access disclosure, `PreviewB.flp` (not Suno), `autolane` curbside delivery, and the `CENSUS | GPT Image rendering` mockup.
- **Strict `--strict-depot` validation** enforces CSP, heading hygiene, and accessibility mechanically on every new guide/proposal.

Small bugs / friction to capture as follow-up tickets (not changed in this task):
1. **Leading-hyphen video IDs in CLI:** `finalize -jcZ_h6n7xE` fails `argparse` unless passed as `finalize -- -jcZ_h6n7xE`. Fix by sanitizing/parsing positional IDs or documenting `--`.
2. **Keyframe storage documentation drift:** Frames actually save to `vb-workspace/notes/media/<id>/`, while `intermediates/frames_<id>/` holds only `frames_meta.json` — clarify this in `AGENTS.md` / prompts.
3. **Silent/no-speech video handling:** Whisper hallucinated `¶¶ / Transcribed by ESO` on `-jcZ_h6n7xE`, and uniform sampling missed all `AFTER` frames. Add VAD/silence guard + chapter/diff peak sampling (Ticket #26).
4. **OCR skipped on key UI frames (`vNAoyxIgBmg` `3:23`):** `should_ocr: false` skipped the entire Projects UI mockup, reinforcing why pixel inspection remains mandatory.
5. **False-positive repo correlation (`BayOupeBCAU`):** `gremlin-church/src/main.js` matched `COLD SIGNAL` FPS title screen at `0.82` — always verify matched frames visually.
6. **Gated content:** `nai-69JPPWI` cleanly exited with a members-only error; consider explicit `"access_gated"` classification in batch logs.
