# Starter: a toy projected set and its camera-move limits

This is an optional companion to [the guide](../guide.html). It is our own small example, not the creator's file. One Blender script builds a stand-in "painting" of a room corner, projects it back onto grey boxes from the same locked camera with an emission shader, then renders a duplicate camera after a small and a large move.

You need Blender 4.2 or later (tested with 4.5.9 LTS and 5.2.5 LTS on Linux), with `blender` on your PATH. No add-ons, no GPU and no fSpy: the script makes its own painting, so the projection camera is known exactly.

## Run it

From this folder:

```bash
blender -b -P projected_set.py
```

It writes to `out/`, which Git ignores:

- `painting.png`: the stand-in painting (Workbench, flat lighting with outlines).
- `move_00.png`: the projected boxes from the locked camera. They should be indistinguishable from the painting.
- `move_small.png`: the duplicate camera after a 6° orbit and a slight push-in. The illusion holds.
- `move_large.png`: after a 35° orbit. Paint smears onto surfaces the painting never showed.

## What it demonstrates

- Guide step 4: grey blocking geometry, with the projection camera never moved.
- Guide step 5: UVs projected through the camera (computed with `world_to_camera_view`, the same mapping as UV › Project from View with Bounds), subdivided faces, an emission shader, and the Standard view transform.
- Guide step 8: a duplicate camera that moves.

The cubes start with their own `UVMap`. The script makes the projected map the active render map; without that line the texture comes out scrambled. Our first run hit exactly this.

## Result on 2 December 2026

Blender 4.5.9 LTS, Linux, Cycles on CPU, 8 samples, 960×540. A full run took about 35 seconds. The locked-camera render differed from the painting by a mean of 0.42 out of 255 per channel, with a 99th-percentile difference of 4 (measured with Pillow and NumPy). `evidence/projection_contact.jpg` shows all four images and `evidence/large_move.jpg` the failure case.

Not covered: fSpy calibration, real painted layers, flat cards, alpha, animated elements and rendering an animation. No one other than the author has run it. Re-run with Blender 5.2.5 LTS on 5 December 2026: same output (locked-camera mean difference 0.416/255); 5.2.5 warns that `Material.use_nodes` is expected to be removed in Blender 6.0.
