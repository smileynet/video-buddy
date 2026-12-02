"""Render the whole short to numbered PNG frames (resumable: existing frames are skipped).

    blender -b -P render.py -- [--percent 50] [--samples 16]
Writes out/frames/frame_####.png. Join them with ffmpeg if you want a video file.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cartoon

args = cartoon.script_args()
opt = dict(zip(args[::2], args[1::2]))
scene, *_ = cartoon.build_short()
scene.render.resolution_percentage = int(opt.get("--percent", 100))
if hasattr(scene, "eevee"):
    scene.eevee.taa_render_samples = int(opt.get("--samples", 16))
scene.render.use_overwrite = (
    False  # skip frames already on disk, so a stopped render resumes
)
scene.render.use_placeholder = True
scene.render.filepath = str(cartoon.HERE / "out" / "frames" / "frame_####")
cartoon.bpy.ops.render.render(animation=True)
