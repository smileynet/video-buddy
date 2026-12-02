# Starter: a 10-second cartoon test, checked on stills

This is an optional companion to [the guide](../guide.html). It is our own small build of the guide's steps 3–7, not the creator's skill or assets. In 10 seconds it has two code-drawn characters, one street built to the five-item checklist, six camera shots joined by whips, a word-timed acting table, and checks that run on stills before the render.

You need Blender 4.2 or later (tested with 4.5.9 LTS), with the `blender` command on your PATH. A GPU helps but isn't required. Nothing else is needed: the scripts use only Blender's bundled Python and numpy. Optionally, `ffmpeg` joins the frames into a video.

## Run it

Run these from this folder. Everything is written to `out/`, which Git ignores.

```bash
blender -b -P turnaround.py
```

The character sheet shows four views and four poses for each role: `out/turnaround_otis.png` and `out/turnaround_mortimer.png`.

```bash
blender -b -P motion_sheet.py
```

The motion sheet is one still per shot, in `out/motion_sheet.png`, with one `CHECK` line per shot. The script exits with status 1 if any check fails:
- **Head crop:** the shot's subject must be fully in frame, and anyone else must be fully in or fully out.
- **Sun:** the camera must not look into the sunlight.

```bash
blender -b -P measure.py -- --save-reference out/reference.json out/shot_0?.png
```

This saves the brightness and colour range of stills you're happy with. Then check new stills or render frames against that range:

```bash
blender -b -P measure.py -- --reference out/reference.json out/frames/frame_0020.png
```

```bash
blender -b -P render.py
```

This renders numbered PNG frames to `out/frames/`. Frames already on disk are skipped, so a stopped render resumes where it left off. Use `-- --percent 50` for a quicker draft.

```bash
ffmpeg -framerate 24 -i out/frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p out/starter_short.mp4
```

## What to edit

| To change… | Edit |
| --- | --- |
| Camera moves, timing, lens, sun direction, where characters stand | `shots.json` (times in seconds; gaps between shots become whips) |
| Who changes pose, face or mouth, and on which word | `acting.json` (the acting table) |
| A character's colours, hat or prop, or a new role | `CHARACTERS` in `cartoon.py` |
| Poses | `Character.POSES` in `cartoon.py` |
| The location: hero prop, smaller things, sign, distant depth, moving things | `build_workshop_street()` in `cartoon.py` |

To work as the creator does, ask Claude Code for one change, rerun the sheet and give it short notes. Only render once the sheet has no notes left.

## How the look is made

These are our choices; the video doesn't show its technique.
- **Ink lines:** each part has an inverted-hull outline, a slightly larger flipped shell that is drawn only from behind.
- **Colour:** two-tone cel shading, with a lit colour and a blue-tinted shadow.
- **Mouths:** separate mouth "drawings" (closed, open, shout) are swapped on keyframes, like the creator's face changes.

## Status

Run on 1 December 2026 on Linux with Blender 4.5.9 LTS, Eevee and an RTX 3070:
- **Turnaround sheets** rendered for both roles in about 5 s.
- **Motion sheet:** all six shot checks print `ok`, and the script exits with status 0.
- **Full render:** 241 frames at 540×960 in about 25 s.
- **Resume:** after one frame was deleted, a rerun rendered only that frame, in about 2 s.
- **Brightness and colour:** the measured render frames at each shot's middle fall inside the range from the motion-sheet stills.
- **Loop:** the first and last frames measure almost the same (mean brightness 190.6 and 191.0).

The review rounds found problems that the checks then had to cover:
- The ink was too thin, poses swung toward the camera, and the brush was too small to read.
- The wing blocked the lens, and the glasses stuck out past the head in three-quarter view.
- The crop check missed non-subject characters. Shot 5 passed every check while showing only a wall; only looking at the sheet caught that.
- The first brightness reference was skewed by the dark label band.

Kept in `evidence/`, all from this run: the Otis turnaround, the final motion sheet, and a strip of every tenth render frame.

Not covered: voice, captions, sound, motion blur, a real story script, more than one location, or anyone else's machine. Nobody has used it to make their own short yet.
