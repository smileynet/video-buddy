# G3 review-checklist trial with a fresh reader (ticket 56)

Date: 2026-12-02. Cost: local, free. Guide under test: [`docs/guides/animation-principles-for-ai/`](../../guides/animation-principles-for-ai/guide.html), section 5 "Review a clip against the principles" and the "Keep handy" table.

Claim tested: G3's review checklist lets a reader spot principle violations in a clip and pick the right lever.

## Disposition: revise (keep the checklist, three lines reworded)

The checklist worked for a fresh agent reader on synthetic clips. It found 5 of 7 planted problems, chose the guide's lever for each, and raised no false alarm on the clean clip. The miss and the reader's confusions point at specific wording, and three checklist lines were revised. The claim is **Tested only under these conditions**: an agent reader, not a human, on simple synthetic clips, not real AI video. A human reader on real AI clips is still unresolved; that work is ticket 21 / 46.

## Setup

- **Clips.** Three 4.0 s clips, 640×360, 24 fps, 96 frames, no audio. They were rendered with our own generator ([`animation-checklist-trial/make_clips.py`](animation-checklist-trial/make_clips.py); Pillow, then FFmpeg 8.0.1 libx264, Linux). Each shows a small orange blob character with eyes, feet and a tail, hopping or sliding across a room. The clips are synthetic stand-ins for AI takes; no video model was used.

  | File | Variant | sha256 |
  |---|---|---|
  | `clip1.mp4` | push-in: the clean hop plus 3 planted problems | `dfe46451…6eda` |
  | `clip2.mp4` | clean: anticipation, eased arc, volume-preserving squash, lagging tail, blinks, static camera | `4b0e3778…e186` |
  | `clip3.mp4` | glide: 4 planted problems | `e984057a…4bba` |

- **Answer key.** Written before the reader started and never shown to it: [`animation-checklist-trial/answer_key.md`](animation-checklist-trial/answer_key.md).
- **Reader.** A fresh Claude subagent, the same model as the author, with no conversation context. Its brief allowed it only the G3 guide folder and the three clips, with no web access. It was told a clip "may have several problems, or none", but not how many were planted. It was asked for one line per problem (timestamp, what, principle, level, fix), a verdict per clip, and feedback on the guide.
- **Separation.** The author's checks (below) are kept apart from the reader's responses. The reader's working files (contact sheets, crops, its own tracking scripts) were left in the session scratchpad and not retained.

## Reader results, scored against the key

| Planted problem | Clip | Found? | Principle | Lever / level |
|---|---|---|---|---|
| Constant-speed glide | 3 | yes, 0–4 s | slow in & out ✓ | rhythm words ("short bursts… never a constant speed"), prompt ✓ |
| Straight slide, skating feet | 3 | yes, 0–4 s | arcs ✓ | "plants and pushes off, no sliding", prompt ✓ |
| Rigid, lockstep tail | 3 | yes, 0–4 s | follow-through ✓ | name the trailing part, prompt ✓ |
| No anticipation | 3 | no | — | Reader judged that the wind-up check didn't apply to a clip that starts mid-motion. The key had already marked this item "arguably". |
| Unmotivated push-in | 1 | yes, 0–4 s | staging ✓ | "static locked camera", prompt ✓ |
| Pupils staring into the lens | 1 | **no** | — | missed |
| Body volume swells in the air | 1 | yes, 1.08–2.1 s | squash & stretch ✓ | "keeps the same size and volume", prompt; then reference ✓ (equivalent to the table's lever) |

- **Strict score:** 5 of 7 found. If the debatable anticipation item is excluded, it found 5 of 6.
- **Clean clip:** no problems reported, verdict "upscale as-is". Correct.
- **Extra reports on the faulty clips:**
  - Clip 3, "rigid soft thing, no squash". This is defensible, and matches the guide's "rigid soft things" row.
  - Clip 1, "head near the frame edge at apex". This is a consequence of the zoom and the swelling; the reader flagged it as lower confidence.
- **Format:** every reported problem had a timestamp, a principle and a level. That is the guide's "you've got it when" criterion.
- **Wall time** (from the reader's `date +%s`): clip 1 64 s, clip 2 20 s, clip 3 12 s. Clip 1 includes writing the measurement scripts it reused for the others. Agent timing says nothing about the guide's "about five minutes per clip" for a human.

## What the reader said about the guide (its words, condensed)

**Helped:**
- The contact-sheet command covered each 4 s clip exactly, and its even spacing matched the guide's "constant speed" diagram.
- "Does anything change volume?" prompted it to measure body area, which caught the swelling.
- "Does the camera move for a reason?" caught the push-in.
- The "breath or blink" line gave a clear pass for the clean clip's hold.
- The table rows mapped directly onto clip 3.

**Unclear or missing:**
1. Nothing warns that a camera zoom makes the subject look like it grows. It had to measure a fixed background object to separate zoom from swelling. A cropped background rectangle also nearly read as "garbled text".
2. "On twos, or on smooth ones?" reads as pass/fail, but doesn't say whether smooth ones is a defect or a style choice. The contact sheet at 6 fps also can't show it.
3. Holds and clip boundaries: it couldn't tell whether one blink in 1.25 s is enough, and the wind-up check is unclear when a clip starts mid-motion. Nothing checks the start and end frames before stitching.
4. "Fix at the cheapest level" doesn't help decide whether a problem comes from the reference or the prompt.
5. The guide doesn't say which checks the contact sheet can and cannot answer.

**Adaptations:** it couldn't play video. It used contact sheets, full-rate frame sheets, crops and its own per-frame numeric tracking (area, centre, bounds). It also noted that a human would have to eyeball this, which is probably not enough to separate clip 1's zoom from its swelling.

## Author checks (separate from the reader)

- The guide's contact-sheet command (`fps=6,scale=320:-1,tile=6x4`) on each clip produced 24 tiles covering the whole 4 s. The author used it to confirm that each planted problem is visible.
- The lens stare is subtle in our render. Pupils are 8 px dots, centred (clip 1) versus offset 4 px along the direction of travel (clips 2 and 3). The miss may partly reflect the stimulus rather than the checklist alone.

## Changes made to G3

- **Weight line:** "Compare its size with something fixed in the background, so a zoom isn't mistaken for swelling." (feedback 1)
- **Timing line:** "Smooth ones isn't a fault in itself; it matters when you want a hand-drawn feel. Step through every frame to tell, since the contact sheet samples too sparsely." (feedback 2, 5)
- **Read line:** "Check the pupils in a close crop; they are easy to miss at preview size." (the miss)
- **Section intro and Status paragraph:** the trial result with its conditions. `provenance.json` lists the run; `README.md` no longer says no reader has used the guide.

**Not changed:** feedback 3 (blink sufficiency, mid-motion starts, start and end frames) and feedback 4 (reference versus prompt). Each comes from a single reader on synthetic clips, and is left for the human-reader trial.

## Limitations

- **One reader.** It is an agent of the same model family as the author, so it is not independent of how the guide was written. It also measured pixels numerically, which a human wouldn't do.
- **Synthetic clips.** Problems are clean and isolated, with no AI artefacts (shimmer, identity drift, garbled text). Real AI clips are harder and noisier.
- **Untested principles.** Squash and stretch, slow in/out, arcs, follow-through, staging and anticipation were planted. Solid drawing, appeal, secondary action, exaggeration, pose to pose and timing were not.
- **Untested levers.** No lever was tested on a video model; this trial only checks that the reader picked the lever the guide prescribes.

## Retained material

- `animation-checklist-trial/clip1.mp4`, `clip2.mp4`, `clip3.mp4`: the clips (about 150 KB).
- `animation-checklist-trial/make_clips.py`: the generator.
- `animation-checklist-trial/answer_key.md`: the key.
