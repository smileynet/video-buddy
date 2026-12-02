"""Press Auto Unwrap 2 on each trial asset through Blender's real interface, then save.

Auto Unwrap's unwrap is a modal operator driven by a window timer, so it cannot run in
background (-b) mode. Run Blender with a window on an off-screen X display instead:

    xvfb-run -a blender5 out/assets.blend -P au_runner.py -- out/auto_unwrap.blend
    xvfb-run -a blender5 out/assets.blend -P au_runner.py -- out/au_rec.blend \
        hard_surface=smart_uv:1 cloth=garment_seams

Then measure the saved UVs headless:

    blender5 -b out/auto_unwrap.blend -P uv_trial.py -- existing:auto_unwrap

Auto Unwrap's own defaults are used (Smart parts 8, PLAN seams, seam hiding 0.5).
Requires the add-on in the user scripts/addons of the active BLENDER_USER_RESOURCES.
"""

import os
import sys
import time

import addon_utils
import bpy

ASSETS = os.environ.get("TRIAL_ASSETS", "organic,hard_surface,cloth").split(",")
ARGS = sys.argv[sys.argv.index("--") + 1 :]
OUT = ARGS[0]
# Optional per-asset engine, e.g. hard_surface=smart_uv:1 cloth=garment_seams
# (operator in autounwrap.*, optional Parts count). Default: unwrap (Organic).
ENGINES = {k: v for k, v in (a.split("=", 1) for a in ARGS[1:])}
TIMEOUT = 900.0

state = {"i": 0, "started": None, "t0": 0.0, "timings": {}}


def view3d_override():
    win = bpy.context.window_manager.windows[0]
    area = next(a for a in win.screen.areas if a.type == "VIEW_3D")
    region = next(r for r in area.regions if r.type == "WINDOW")
    return {"window": win, "screen": win.screen, "area": area, "region": region}


def job():
    import auto_unwrap

    return auto_unwrap.CARD_JOB


def finish():
    print("AU_TIMINGS", state["timings"], flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    bpy.ops.wm.quit_blender()


def step():
    i = state["i"]
    if state["started"] is not None:
        name = state["started"]
        elapsed = time.monotonic() - state["t0"]
        if job()["busy"] and elapsed < TIMEOUT:
            return 0.5
        obj = bpy.data.objects[name]
        has_uv = "AutoUnwrap" in obj.data.uv_layers
        state["timings"][name] = round(elapsed, 2) if has_uv else None
        print(
            f"AU {name}: {elapsed:.1f}s uv={has_uv} status={bpy.context.scene.auto_unwrap.status!r}",
            flush=True,
        )
        state["started"] = None
        state["i"] = i = i + 1
    if i >= len(ASSETS):
        finish()
        return None
    name = ASSETS[i]
    obj = bpy.data.objects[name]
    for o in bpy.context.view_layer.objects:
        o.select_set(o is obj)
    bpy.context.view_layer.objects.active = obj
    op_name, _, parts = ENGINES.get(name, "unwrap").partition(":")
    if parts:
        bpy.context.scene.auto_unwrap.parts_count = int(parts)
    state["t0"] = time.monotonic()
    with bpy.context.temp_override(**view3d_override()):
        result = getattr(bpy.ops.autounwrap, op_name)("INVOKE_DEFAULT")
    print(f"AU {name}: invoke -> {result}", flush=True)
    # unwrap/smart_uv are modal; garment_seams returns FINISHED and works on an app
    # timer. Both keep CARD_JOB["busy"] set until the job ends.
    if result in ({"RUNNING_MODAL"}, {"FINISHED"}):
        state["started"] = name
        return 1.0
    state["timings"][name] = None
    state["i"] = i + 1
    return 0.1


addon_utils.enable("auto_unwrap", default_set=True)
bpy.app.timers.register(step, first_interval=2.0)
