"""Ticket 64: score engine word timings against the by-construction reference.

Words are matched per clip by difflib on normalised text (lowercase, letters and
digits only), so ASR engines are scored only on words they got right; recall
is reported separately. Errors are absolute start/end differences in ms.

Usage: score.py FIXTURE_DIR RESULTS_DIR  (writes RESULTS_DIR/scores.json)
"""

import difflib
import json
import re
import statistics
import sys
from pathlib import Path


def norm(word):
    return re.sub(r"[^a-z0-9]", "", word.lower())


def pct(values, q):
    values = sorted(values)
    return values[min(len(values) - 1, int(round(q * (len(values) - 1))))]


def summarise(errors):
    return {
        "mean_ms": round(statistics.mean(errors), 1),
        "median_ms": round(statistics.median(errors), 1),
        "p90_ms": round(pct(errors, 0.9), 1),
        "max_ms": round(max(errors), 1),
        "within_50ms": round(sum(e <= 50 for e in errors) / len(errors), 3),
        "within_100ms": round(sum(e <= 100 for e in errors) / len(errors), 3),
        "within_200ms": round(sum(e <= 200 for e in errors) / len(errors), 3),
    }


fixture, results = Path(sys.argv[1]), Path(sys.argv[2])
reference = {
    c["clip"]: c["words"] for c in json.loads((fixture / "reference.json").read_text())
}
total = sum(len(v) for v in reference.values())
scores = {}
for path in sorted(results.glob("*.json")):
    if path.name == "scores.json":
        continue
    data = json.loads(path.read_text())
    starts, ends, matched, missing_time = [], [], 0, 0
    worst = []
    for clip, ref_words in reference.items():
        hyp = [w for w in data["clips"].get(clip, []) if norm(w["word"])]
        a, b = [norm(w["word"]) for w in ref_words], [norm(w["word"]) for w in hyp]
        for block in difflib.SequenceMatcher(
            a=a, b=b, autojunk=False
        ).get_matching_blocks():
            for k in range(block.size):
                r, h = ref_words[block.a + k], hyp[block.b + k]
                if h.get("start") is None or h.get("end") is None:
                    missing_time += 1
                    continue
                matched += 1
                ds, de = (
                    abs(h["start"] - r["start"]) * 1000,
                    abs(h["end"] - r["end"]) * 1000,
                )
                starts.append(ds)
                ends.append(de)
                worst.append((round(max(ds, de)), clip, r["word"]))
    worst.sort(reverse=True)
    scores[data["engine"]] = {
        "matched_words": matched,
        "reference_words": total,
        "matched_without_time": missing_time,
        "start": summarise(starts),
        "end": summarise(ends),
        "worst_words": worst[:5],
        "load_seconds": round(data["load_seconds"], 2),
        "run_seconds": round(data["run_seconds"], 2),
        "peak_torch_bytes": data.get("peak_torch_bytes"),
        "settings": data["settings"],
    }
(results / "scores.json").write_text(json.dumps(scores, indent=2) + "\n")
for name, s in scores.items():
    print(
        f"{name:15} matched {s['matched_words']:3}/{total}  start med {s['start']['median_ms']:6} "
        f"p90 {s['start']['p90_ms']:6} <=100ms {s['start']['within_100ms']:.2f} | end med "
        f"{s['end']['median_ms']:6} p90 {s['end']['p90_ms']:6} | run {s['run_seconds']}s"
    )
