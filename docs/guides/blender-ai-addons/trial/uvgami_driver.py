"""Drive UVgami's asynchronous unwrap from a background (-b) Blender session.

UVgami runs its engine in subprocesses and advances through bpy.app.timers callbacks.
Background Blender has no event loop, so those callbacks never fire. This module
captures them and calls them in a loop until the add-on's session ends.

UVgami Engine License: running the engine from a script is "automated commercial use"
when the purpose is commercial. Use this driver only for personal or non-commercial
evaluation; for commercial work, run UVgami from its own panel.
"""

import time

import bpy

_queue = []  # [due_time, function]


def _register(function, first_interval=0.0, persistent=False):
    _queue.append([time.monotonic() + (first_interval or 0.0), function])


def _unregister(function):
    _queue[:] = [entry for entry in _queue if entry[1] is not function]


def _is_registered(function):
    return any(entry[1] is function for entry in _queue)


def install_timer_shim():
    bpy.app.timers.register = _register
    bpy.app.timers.unregister = _unregister
    bpy.app.timers.is_registered = _is_registered


def disable_drawing():
    """Stub the progress bar and live viewer: they only draw, and GPU drawing is unavailable in -b."""
    from bl_ext.user_default.uvgami.src.unwrap import progress_bar, unwrap, viewer

    for name in ("start", "update", "remove"):
        setattr(progress_bar.ProgressBar, name, lambda self, *a, **k: None)
    for name in (
        "set_snapshot",
        "clear_snapshot",
        "start_viewer_draw",
        "stop_viewer_draw",
    ):
        setattr(viewer, name, lambda *a, **k: None)
    unwrap.set_snapshot = lambda *a, **k: None


def pump(done, timeout=600.0, tick=0.05):
    """Run due timer callbacks until done() is true; returns seconds elapsed."""
    start = time.monotonic()
    while not done():
        if time.monotonic() - start > timeout:
            raise TimeoutError(f"UVgami did not finish within {timeout:.0f} s")
        now = time.monotonic()
        for entry in [e for e in _queue if e[0] <= now]:
            if entry not in _queue:
                continue
            result = entry[1]()
            if result is None:
                _unregister(entry[1])
            else:
                entry[0] = time.monotonic() + result
        time.sleep(tick)
    return time.monotonic() - start


def manager():
    from bl_ext.user_default.uvgami.src.unwrap.manager import manager as m

    return m


def preferences():
    return bpy.context.preferences.addons["bl_ext.user_default.uvgami"].preferences
