"""Score both engines on the blind-labelled disagreement sample and weight by category size.

Usage: score_labels.py SAMPLE_JSON LABELS_JSON REGIONS_JSON
Case-insensitive, whitespace removed. A region with text counts as 'usable'
when character error rate <= 0.2. A no-text region is correct when the engine
returned nothing.
"""

import json
import re
import sys
from collections import Counter, defaultdict


def squash(t):
    return re.sub(r"\s+", "", t).lower()


def dist(a, b):
    row = list(range(len(b) + 1))
    for i, ca in enumerate(a):
        nxt = [i + 1]
        for j, cb in enumerate(b):
            nxt.append(min(nxt[-1] + 1, row[j + 1] + 1, row[j] + (ca != cb)))
        row = nxt
    return row[-1]


sample = json.load(open(sys.argv[1]))
labels = json.load(open(sys.argv[2]))
sizes = Counter(r["status"] for r in json.load(open(sys.argv[3])))
per = defaultdict(lambda: defaultdict(Counter))

for r in sample:
    label = labels[r["id"]]
    if label == "?":
        per[r["status"]]["_"]["excluded"] += 1
        continue
    truth = squash(label)
    for engine in ("easyocr", "rapidocr"):
        out = squash(r[engine])
        c = per[r["status"]][engine]
        c["n"] += 1
        if not truth:
            c["notext_regions"] += 1
            c["correct" if not out else "false_text"] += 1
        else:
            c["text_regions"] += 1
            cer = dist(truth, out) / len(truth)
            c["exact"] += out == truth
            c["usable"] += cer <= 0.2
            c["missed"] += not out
            c["chars"] += len(truth)
            c["edits"] += min(dist(truth, out), len(truth))

print("category sizes:", dict(sizes))
for status in ("differ", "rapidocr_only", "easyocr_only"):
    print(
        f"\n== {status} (population {sizes[status]}; excluded {per[status]['_']['excluded']})"
    )
    for engine in ("easyocr", "rapidocr"):
        c = per[status][engine]
        print(
            f"  {engine:9} text regions {c['text_regions']:2}: exact {c['exact']:2} usable(CER<=.2) {c['usable']:2} "
            f"missed {c['missed']:2} char-err {c['edits']}/{c['chars']} | no-text regions {c['notext_regions']:2}: "
            f"correct {c['correct']:2} false text {c['false_text']:2}"
        )

# Weighted estimate over all disagreement regions: for each category, the share
# of labelled regions where the engine is usable/correct, times category size.
print(
    "\n== estimated over all",
    sum(sizes[s] for s in ("differ", "rapidocr_only", "easyocr_only")),
    "disagreement regions",
)
for engine in ("easyocr", "rapidocr"):
    good = bad_text = missed = 0.0
    for status in ("differ", "rapidocr_only", "easyocr_only"):
        c = per[status][engine]
        n = c["n"]
        if not n:
            continue
        good += sizes[status] * (c["usable"] + c["correct"]) / n
        bad_text += sizes[status] * c["false_text"] / n
        missed += sizes[status] * c["missed"] / n
    print(
        f"  {engine:9} right ~{good:5.0f}  false text ~{bad_text:5.0f}  missed real text ~{missed:5.0f}"
    )
