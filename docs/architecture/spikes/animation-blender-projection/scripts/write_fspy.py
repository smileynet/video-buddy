"""Write a version-1 .fspy project for a one-point-perspective painting.

Assumptions (Adaptation): principal point placed at the vanishing point so the
back wall stays frontal; eye height 1.6 m; horizontal FOV given on the command line.
Usage: write_fspy.py IMAGE VP_JSON HFOV_DEG OUT.fspy
"""

import json
import math
import struct
import sys
from pathlib import Path
from PIL import Image

img, vpj, hfov, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
w, h = Image.open(img).size
vx, vy = json.loads(Path(vpj).read_text())["vp"]
aspect = w / h
rel = (vx / w, vy / h)
# invert the importer's mapping (addon.py) from image-plane coords to relative coords
if aspect <= 1:
    pp = ((2 * rel[0] - 1) * aspect, 1 - 2 * rel[1])
else:
    pp = (2 * rel[0] - 1, (1 - 2 * rel[1]) / aspect)
eye = 1.6
rows = [[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, eye], [0, 0, 0, 1]]
state = {
    "cameraParameters": {
        "principalPoint": {"x": pp[0], "y": pp[1]},
        "horizontalFieldOfView": math.radians(hfov),
        "cameraTransform": {"rows": rows},
        "imageWidth": w,
        "imageHeight": h,
    },
    "calibrationSettingsBase": {"referenceDistanceUnit": "Meters"},
}
blob = json.dumps(state).encode()
data = Path(img).read_bytes()
Path(out).write_bytes(
    struct.pack("<IIII", 2037412710, 1, len(blob), len(data)) + blob + data
)
print(json.dumps({"pp": pp, "w": w, "h": h, "bytes": 16 + len(blob) + len(data)}))
