"""Group both engines' boxes into shared text regions and find disagreements.

Two boxes (from either engine) join a region when they overlap vertically by at
least half the smaller height and overlap or nearly touch horizontally (gap up
to one box height). Each engine's region text is its boxes sorted left to
right. Texts agree when equal after removing all whitespace.

Usage: compare.py EASYOCR_JSON RAPIDOCR_JSON MEDIA_ROOT OUT_DIR [SAMPLE_PER_VIDEO]
Writes OUT_DIR/regions.json, OUT_DIR/sample.json and labelling sheets
OUT_DIR/sheets/sheet_NN.png (image only, no engine text, so labels are blind).
"""

import json
import random
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw


def linked(a, b):
    ah, bh = a[3] - a[1], b[3] - b[1]
    v = min(a[3], b[3]) - max(a[1], b[1])
    if v < 0.5 * min(ah, bh):
        return False
    gap = max(a[0], b[0]) - min(a[2], b[2])
    return gap <= max(ah, bh)


def squash(text):
    return re.sub(r"\s+", "", text)


def regions_for(easy, rapid):
    items = [("easyocr", b) for b in easy] + [("rapidocr", b) for b in rapid]
    parent = list(range(len(items)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if linked(items[i][1]["box"], items[j][1]["box"]):
                parent[find(i)] = find(j)
    groups = {}
    for i, item in enumerate(items):
        groups.setdefault(find(i), []).append(item)
    regions = []
    for members in groups.values():
        box = [
            min(m[1]["box"][0] for m in members),
            min(m[1]["box"][1] for m in members),
            max(m[1]["box"][2] for m in members),
            max(m[1]["box"][3] for m in members),
        ]
        texts = {}
        for engine in ("easyocr", "rapidocr"):
            own = sorted(
                (m[1] for m in members if m[0] == engine), key=lambda b: b["box"][0]
            )
            texts[engine] = " ".join(b["text"] for b in own).strip()
        regions.append({"box": [round(v) for v in box], **texts})
    return regions


def main():
    easy = json.loads(Path(sys.argv[1]).read_text())["frames"]
    rapid = json.loads(Path(sys.argv[2]).read_text())["frames"]
    media, out = Path(sys.argv[3]), Path(sys.argv[4])
    per_video = int(sys.argv[5]) if len(sys.argv) > 5 else 7
    out.mkdir(parents=True, exist_ok=True)
    all_regions = []
    for frame in sorted(easy):
        for r in regions_for(easy[frame], rapid[frame]):
            a, b = squash(r["easyocr"]), squash(r["rapidocr"])
            r["frame"] = frame
            r["status"] = (
                "agree"
                if a == b
                else "easyocr_only"
                if not b
                else "rapidocr_only"
                if not a
                else "differ"
            )
            all_regions.append(r)
    (out / "regions.json").write_text(json.dumps(all_regions, indent=1) + "\n")

    # Fixed quota per disagreement type, drawn round-robin across videos so no
    # single video dominates; per_video caps each video's share of a type.
    rng = random.Random(64)
    quotas = {"differ": 30, "rapidocr_only": 30, "easyocr_only": 20}
    sample = []
    for status, quota in quotas.items():
        by_video = {}
        for r in all_regions:
            if r["status"] == status:
                by_video.setdefault(r["frame"].split("/")[0], []).append(r)
        for pool in by_video.values():
            rng.shuffle(pool)
        taken, turn = [], 0
        while len(taken) < quota and any(by_video.values()):
            for vid in sorted(by_video):
                pool = by_video[vid]
                if (
                    pool
                    and len(taken) < quota
                    and sum(t["frame"].startswith(vid) for t in taken) < per_video
                ):
                    taken.append(pool.pop())
            turn += 1
            if turn > 50:
                break
        sample += taken
    for i, r in enumerate(sample):
        r["id"] = f"{i:03d}"
    (out / "sample.json").write_text(json.dumps(sample, indent=1) + "\n")

    sheets = out / "sheets"
    sheets.mkdir(exist_ok=True)
    width, per_sheet = 1400, 6
    for s in range(0, len(sample), per_sheet):
        crops = []
        for r in sample[s : s + per_sheet]:
            im = Image.open(media / r["frame"]).convert("RGB")
            x0, y0, x1, y1 = r["box"]
            m = 12
            crop = im.crop(
                (
                    max(0, x0 - m),
                    max(0, y0 - m),
                    min(im.width, x1 + m),
                    min(im.height, y1 + m),
                )
            )
            scale = min(3.0, (width - 20) / crop.width, 160 / max(crop.height, 1))
            scale = (
                max(scale, 1.0)
                if crop.width * 1.0 <= width - 20
                else (width - 20) / crop.width
            )
            crop = crop.resize(
                (max(1, int(crop.width * scale)), max(1, int(crop.height * scale)))
            )
            crops.append((r["id"], crop))
        height = sum(c.height + 40 for _, c in crops) + 10
        sheet = Image.new("RGB", (width, height), (255, 255, 255))
        draw = ImageDraw.Draw(sheet)
        y = 10
        for rid, crop in crops:
            draw.text((10, y), f"#{rid}", fill=(200, 0, 0))
            sheet.paste(crop, (10, y + 16))
            y += crop.height + 40
        sheet.save(sheets / f"sheet_{s // per_sheet:02d}.png")
    counts = {}
    for r in all_regions:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print("regions", len(all_regions), counts, "sample", len(sample))


main()
