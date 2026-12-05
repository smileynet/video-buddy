"""Rescore held-out crops from preserved boxes with S3's single-line rule (ascending x).

The first pass sorted crop boxes by (top y, x), which reordered fragments of one
line. No OCR rerun; the first-pass output is kept in attempts/.
"""

import json
import re
import sys
from pathlib import Path


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, char in enumerate(a):
        nxt = [i + 1]
        for j, other in enumerate(b):
            nxt.append(min(nxt[-1] + 1, row[j + 1] + 1, row[j] + (char != other)))
        row = nxt
    return row[-1]


path = Path(sys.argv[1])
data = json.loads(path.read_text())
for case in data["cases"]:
    boxes = sorted(case["raw"], key=lambda b: b["box"][0])
    text = re.sub(r"\s+", " ", " ".join(b["text"] for b in boxes)).strip()
    edits = distance(case["expected"], text)
    case.update(
        text=text,
        edits=edits,
        exact=text == case["expected"],
        cer=edits / len(case["expected"]),
        empty=not text,
    )
data["crop_order_rule"] = "ascending x (single-line ROIs); first pass kept in attempts"
path.write_text(json.dumps(data, indent=2) + "\n")
