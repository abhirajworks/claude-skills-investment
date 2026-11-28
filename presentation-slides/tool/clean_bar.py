"""The clean bar: one look-only test. It ignores charts, numbers and content.

Usage: python clean_bar.py deck1.pdf deck2.pdf ...   (first deck is ours)

Per content slide it measures:
- white: share of the slide that is white space
- empty_boxes: shapes that are large for the words inside them
- sizes: number of font sizes
- edges: number of different left edges of text blocks
- big: largest text size
Each deck gets the median per slide. Lower is cleaner, except white, where higher is cleaner.
"""
import collections
import json
import sys

import fitz
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
fitz.TOOLS.mupdf_display_errors(False)


def slide(p):
    r = p.rect
    if r.width <= r.height * 1.15:
        return None
    k = 960 / r.width
    d = p.get_text("dict")
    blocks = [b for b in d["blocks"] if "lines" in b]
    words = sum(len(s["text"].split()) for b in blocks for l in b["lines"] for s in l["spans"])
    if words < 45:
        return None
    z = 480 / r.width
    px = p.get_pixmap(matrix=fitz.Matrix(z, z), colorspace=fitz.csRGB, alpha=False)
    a = np.frombuffer(px.samples, dtype=np.uint8).reshape(px.height, px.stride)[:, :px.width * 3].reshape(px.height, px.width, 3).astype(np.int16)
    H = a.shape[0]
    body = a[int(H * 0.17):int(H * 0.93)]
    white = float((body.min(2) >= 226).mean())
    sizes = collections.Counter()
    tb = []
    for b in blocks:
        for l in b["lines"]:
            for s in l["spans"]:
                t = s["text"].strip()
                if t:
                    sizes[round(s["size"] * k)] += len(t)
                    tb.append(fitz.Rect(s["bbox"]))
    edges = {round(b["bbox"][0] * k / 6) for b in blocks if b["bbox"][1] > r.height * 0.15}
    empty = 0
    area = r.width * r.height
    for dr in p.get_drawings():
        q = dr["rect"]
        if not dr.get("fill") or q.width * q.height < area * 0.02 or q.width * q.height > area * 0.6:
            continue
        inside = sum((t & q).get_area() for t in tb if t.intersects(q))
        if inside and inside / (q.width * q.height) < 0.10:
            empty += 1
    return dict(white=white, empty_boxes=empty, sizes=len([1 for v in sizes.values() if v >= 8]), edges=len(edges), big=max(sizes) if sizes else 0, words=words)


def deck(path):
    d = fitz.open(path)
    rows = []
    for p in list(d)[:150]:
        try:
            m = slide(p)
        except Exception:
            m = None
        if m:
            rows.append(m)
    if not rows:
        return None
    out = {k: round(float(np.median([r[k] for r in rows])), 2) for k in rows[0]}
    out["slides"] = len(rows)
    out["slides_with_empty_boxes"] = round(sum(1 for r in rows if r["empty_boxes"]) / len(rows), 2)
    return out


def main():
    res = {}
    for f in sys.argv[1:]:
        res[f] = deck(f)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
