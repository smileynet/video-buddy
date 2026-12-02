"""Character sheet: four views and four poses per role, tiled into one image.

    blender -b -P turnaround.py -- [role ...]      (default: every role in cartoon.CHARACTERS)
Writes out/turnaround_<role>.png.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cartoon

OUT = cartoon.HERE / "out"
VIEWS = [
    ("front", 0, "idle", "closed"),
    ("three-quarter", 35, "idle", "closed"),
    ("side", 90, "idle", "closed"),
    ("back", 180, "idle", "closed"),
    ("talk", 0, "gesture", "open"),
    ("shout", 0, "gesture", "shout"),
    ("point", 20, "point", "closed"),
    ("walk", 25, "walk_a", "closed"),
]

for role in cartoon.script_args() or list(cartoon.CHARACTERS):
    cartoon.new_scene(360, 480, sky=(0.93, 0.94, 0.96))
    cartoon.add_sun((50, 0, 30))
    who = cartoon.Character(role)
    bpy = cartoon.bpy
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    bpy.context.collection.objects.link(cam)
    cam.location = (0, -6.2, 1.25)
    cam.rotation_euler = (cartoon.math.radians(90), 0, 0)
    cam.data.lens = 50
    bpy.context.scene.camera = cam
    paths = []
    for frame, (label, facing, pose, mouth) in enumerate(VIEWS, start=1):
        who.set_facing(facing, frame)
        who.set_pose(pose, frame)
        who.set_mouth(mouth, frame)
    for obj in [who.root, *who.pivots.values(), *who.mouths.values()]:
        cartoon.constant(obj)
    for frame, (label, *_rest) in enumerate(VIEWS, start=1):
        paths.append(
            cartoon.render_still(
                OUT / f"turn_{role}_{frame:02d}.png", frame, note=f"{role} · {label}"
            )
        )
    sheet = cartoon.tile(paths, OUT / f"turnaround_{role}.png", cols=4)
    print(f"SHEET {sheet}")
