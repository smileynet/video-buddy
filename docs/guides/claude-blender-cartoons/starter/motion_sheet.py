"""Motion sheet: one still per shot (its middle frame), framing and sun checks, tiled on one page.

    blender -b -P motion_sheet.py
Writes out/shot_XX.png (clean), out/labelled_shot_XX.png, out/motion_sheet.png and prints one CHECK line per shot.
Exit status 1 when any check fails, so it can gate a render.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cartoon

OUT = cartoon.HERE / "out"
scene, characters, parts, shots = cartoon.build_short()
scene.render.resolution_percentage = 66
paths, failures = [], 0
for shot in shots:
    mid = (cartoon.seconds(shot["start"]) + cartoon.seconds(shot["end"])) // 2
    problems = []
    if cartoon.camera_faces_sun(mid):
        problems.append("camera faces the sun")
    for role, who in characters.items():
        state = cartoon.head_in_frame(who, mid)
        # The subject must be fully in frame; anyone else must be fully in or fully out.
        if state == "cropped" or (role == shot.get("subject") and state != "ok"):
            problems.append(f"{role} head {state}")
    failures += bool(problems)
    print(
        f"CHECK shot {shot['id']} frame {mid} {shot['move']}: {'; '.join(problems) or 'ok'}"
    )
    # Clean still for measure.py; a labelled copy for the sheet (the label band would skew brightness).
    cartoon.render_still(OUT / f"shot_{shot['id']:02d}.png", mid)
    note = f"shot {shot['id']} · {shot['move']} · {shot['start']}-{shot['end']}s"
    paths.append(
        cartoon.render_still(
            OUT / f"labelled_shot_{shot['id']:02d}.png", mid, note=note
        )
    )
print(f"SHEET {cartoon.tile(paths, OUT / 'motion_sheet.png', cols=3)}")
sys.exit(1 if failures else 0)
