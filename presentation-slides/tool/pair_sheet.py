"""Many slides beside their reference pages in one picture, worst match first. One look replaces twenty.

  python pair_sheet.py --ours deck.pptx --ref report.pdf --pages 3,7-9 --out check        writes check_1.jpg ...
  python pair_sheet.py --ours deck.pptx --out check                                        no reference: our slides only

--pages gives the reference page of each of our slides, in order. --per is the pairs on one picture (default 10).
--changed shows only the slides that differ from the last run with the same --out.
"like" is the share of the drawn area that matches. It only tells which slide to open first. It never says a slide is good.
"""
import argparse
import hashlib
import json
import os
import sys
import tempfile

import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
W, H, GAP, TOP = 640, 360, 8, 22


def pdf_of(path):
    if path.lower().endswith(".pdf"):
        return path
    import render_check
    out = os.path.join(tempfile.mkdtemp(prefix="pairs_"), "ours.pdf")
    fd = render_check.lock()
    try:
        render_check.export_pdf(os.path.abspath(path), out)
    finally:
        os.close(fd)
        os.remove(render_check.LOCK)
    if not os.path.isfile(out):
        raise SystemExit("ERROR: could not make pictures. It needs PowerPoint or LibreOffice.")
    return out


def picture(page):
    z = min(W / page.rect.width, H / page.rect.height)
    x = page.get_pixmap(matrix=fitz.Matrix(z, z), alpha=False)
    im = Image.new("RGB", (W, H), "white")
    im.paste(Image.frombytes("RGB", (x.width, x.height), x.samples), ((W - x.width) // 2, (H - x.height) // 2))
    return im


def like(a, b):
    p, q = [np.asarray(i.filter(ImageFilter.GaussianBlur(2)), float) for i in (a, b)]
    ink = (p.min(axis=2) < 243) | (q.min(axis=2) < 243)
    return 100 if not ink.any() else round(100 * (np.abs(p - q).max(axis=2)[ink] < 45).mean())


def main():
    from trace_page import page_list
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ours", required=True)
    ap.add_argument("--ref")
    ap.add_argument("--pages", default="all")
    ap.add_argument("--out", required=True)
    ap.add_argument("--per", type=int, default=10)
    ap.add_argument("--changed", action="store_true")
    a = ap.parse_args()
    ours = [picture(p) for p in fitz.open(pdf_of(a.ours))]
    refs = [None] * len(ours)
    if a.ref:
        doc = fitz.open(a.ref)
        nos = page_list(a.pages, len(doc))
        if len(nos) != len(ours):
            raise SystemExit(f"ERROR: {len(ours)} slides but {len(nos)} reference pages. Give one page for each slide.")
        refs = [picture(doc[n - 1]) for n in nos]
    mark = a.out + "_seen.json"
    old = json.load(open(mark)) if os.path.isfile(mark) else []
    now = [hashlib.md5(np.asarray(i.resize((160, 90))).tobytes()).hexdigest() for i in ours]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(now, open(mark, "w"))
    rows = [(like(o, r) if r else None, n) for n, (o, r) in enumerate(zip(ours, refs))]
    if a.changed:
        rows = [q for q in rows if q[1] >= len(old) or old[q[1]] != now[q[1]]]
    if a.ref:
        rows.sort()
    if not rows:
        print("nothing changed since the last run")
        return
    cell = W * (2 if a.ref else 1) + GAP
    font = ImageFont.load_default(16)
    for k in range(0, len(rows), a.per):
        part = rows[k:k + a.per]
        cols = min(2, len(part))
        high = -(-len(part) // cols)
        im = Image.new("RGB", (cols * cell, high * (H + TOP + GAP)), "#C9D1D8")
        d = ImageDraw.Draw(im)
        for i, (score, n) in enumerate(part):
            x, y = i % cols * cell, i // cols * (H + TOP + GAP)
            d.text((x + 4, y + 2), f"slide {n + 1}" + (f"   ours left, real right   like {score}%" if score is not None else ""), fill="black", font=font)
            im.paste(ours[n], (x, y + TOP))
            if refs[n]:
                im.paste(refs[n], (x + W, y + TOP))
        out = f"{a.out}_{k // a.per + 1}.jpg"
        im.save(out, quality=85)
        print("wrote", out)
    if a.ref:
        print("open first:", ", ".join(f"slide {n + 1} ({s}%)" for s, n in rows[:5]))


if __name__ == "__main__":
    main()
