"""Run UniV finishing tools after a base unwrap, through Blender's interface, then save.

UniV 4.0 skips registration in background (-b) mode, so run Blender with a window on an
off-screen X display, as for Auto Unwrap:

    xvfb-run -a blender5 out/assets.blend -P univ_runner.py -- out/univ_quadrify.blend quadrify
    xvfb-run -a blender5 out/assets.blend -P univ_runner.py -- out/univ_quad_orient.blend quadrify orient

Then measure the saved UVs headless:

    blender5 -b out/univ_quadrify.blend -P uv_trial.py -- existing:univ_quadrify

The base unwraps match uv_trial.py: border-only Minimum Stretch (50 iterations) for the
cloth and Smart UV Project (66°) for the crate. After the UniV steps, islands are packed
axis-aligned, as uv_trial.py does after Mio3 UV steps.
"""

import functools
import os
import sys
import time

import addon_utils
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uv_trial  # helpers only: its main() runs only as a script

ARGS = sys.argv[sys.argv.index("--") + 1 :]
OUT, STEPS = ARGS[0], ARGS[1:]
BASES = {"cloth": "boundary", "hard_surface": "smart"}
timings = {}
noops = {}


def uv_editor():
    win = bpy.context.window_manager.windows[0]
    area = max(win.screen.areas, key=lambda a: a.width * a.height)
    area.type = "IMAGE_EDITOR"
    area.ui_type = "UV"
    return win, area


def run():
    win, area = uv_editor()
    region = next(r for r in area.regions if r.type == "WINDOW")
    for name, base in BASES.items():
        obj = bpy.data.objects[name]
        with bpy.context.temp_override(window=win, area=area, region=region):
            uv_trial.edit_all(obj)
            if not obj.data.uv_layers:
                obj.data.uv_layers.new(name="UVMap")
            t0 = time.perf_counter()
            if base == "boundary":
                uv_trial.boundary_slim(obj, 50)
            else:
                uv_trial.smart_project(66)
            t1 = time.perf_counter()
            for step in STEPS:
                bpy.ops.mesh.select_all(action="SELECT")
                uv_trial.select_all_uv(obj)
                if step == "quadrify":
                    # Keep the base seams: compare reshaping islands, not re-cutting them.
                    op = functools.partial(bpy.ops.uv.univ_quadrify, mark_seam=False)
                elif step == "orient":
                    op = bpy.ops.uv.univ_orient
                else:
                    raise SystemExit(f"unknown UniV step {step!r}")
                try:
                    uv_trial.run_changing(obj, f"UniV {step}", op)
                except (
                    RuntimeError
                ) as err:  # a no-op is a result: report it, keep going
                    print(f"UNIV_NOOP {name} {step}: {err}", flush=True)
                    noops.setdefault(name, []).append(step)
            bpy.ops.mesh.select_all(action="SELECT")
            uv_trial.pack(rotate_method="CARDINAL")
            timings[name] = {
                "base_s": round(t1 - t0, 3),
                "finish_s": round(time.perf_counter() - t1, 3),
            }
            bpy.ops.object.mode_set(mode="OBJECT")
    print("UNIV_TIMINGS", timings, flush=True)
    print("UNIV_NOOPS", noops, flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True)
    bpy.ops.wm.quit_blender()


addon_utils.enable("bl_ext.blender_org.univ", default_set=True)
bpy.app.timers.register(run, first_interval=2.0)
