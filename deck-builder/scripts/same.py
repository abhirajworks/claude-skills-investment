"""Prove that only the pages you meant to change have changed.

  python same.py old.pdf new.pdf --changed 5,9          old pages 5 and 9 were changed
  python same.py old.pdf new.pdf --changed 5 --added 6,12     new pages 6 and 12 are new
  python same.py old.pdf new.pdf --changed 5 --removed 7      old page 7 was taken out

Both files are PDFs made on this PC. Page numbers in --changed and --removed are OLD, in --added NEW.
It compares the picture, the words and the speaker notes of every other page. A number may change only if it is a page number that moved
exactly as the pages moved, and the rest of the page must look the same. Any other change is a fault."""
import argparse
import os
import re
import sys

import fitz
from PIL import Image, ImageChops


def nums(t):
    return {int(x) for x in re.findall(r"\d+", t or "")}


def pic(p):
    x = p.get_pixmap(dpi=60)
    return Image.frombytes("RGB", (x.width, x.height), x.samples)


def lines_of(p):
    """Every line of words with its place."""
    out = []
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"]).strip()
            if t:
                out.append((t, fitz.Rect(l["bbox"])))
    return out


def hide_bars(p, im):
    """Blanks the strip at the top right where flow.py adds the section bars."""
    z, w = 60 / 72, p.rect.width
    im.paste((255, 255, 255), (int(w * 0.5 * z), 0, im.width, int(0.36 * 72 * z)))
    return im


def moved_only(p, q, page, bars=False):
    """True if each line that differs has only page numbers changed as the pages moved, and nothing else on the page changed."""
    a, b = lines_of(p), lines_of(q)
    if bars:
        a, b = ([(t, r) for t, r in z if not (r.y1 < 0.36 * 72 and r.x0 > p.rect.width * 0.5)] for z in (a, b))
    H = p.rect.height
    toc = any(re.fullmatch(r"(table of )?(contents|agenda|index)", t, re.I) for t, _ in a)
    if len(a) != len(b):
        return False
    x, y = pic(p), pic(q)
    if bars:
        x, y = hide_bars(p, x), hide_bars(q, y)
    for (t, r), (u, s) in zip(a, b):
        if t == u:
            continue
        d1, d2 = re.findall(r"\d+", t), re.findall(r"\d+", u)
        if re.sub(r"\d+", "#", t) != re.sub(r"\d+", "#", u) or len(d1) != len(d2):
            return False
        here = (t.isdigit() and (toc or r.y0 > H * 0.88)) or re.search(r"\bp(?:p|ages?)?\b\.?\s*#", re.sub(r"\d+", "#", t), re.I)
        if not here or any(m != n and page.get(int(m)) != int(n) for m, n in zip(d1, d2)):
            return False
        z = 60 / 72
        for im in (x, y):
            for k in (r, s):
                im.paste((255, 255, 255), (int(k.x0 * z) - 3, int(k.y0 * z) - 2, int(k.x1 * z) + 4, int(k.y1 * z) + 3))
    return ImageChops.difference(x, y).convert("L").point(lambda v: 255 if v > 24 else 0).getbbox() is None


def notes(pdf):
    """The speaker notes of the deck beside the PDF, or None."""
    f = os.path.splitext(pdf)[0] + ".pptx"
    if not os.path.isfile(f):
        return None
    from pptx import Presentation
    return [s.notes_slide.notes_text_frame.text if s.has_notes_slide and s.notes_slide.notes_text_frame else "" for s in Presentation(f).slides]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old")
    ap.add_argument("new")
    for a in ("--changed", "--added", "--removed"):
        ap.add_argument(a, default="")
    ap.add_argument("--bars", action="store_true", help="section bars were added at the top right: leave that strip out, compare all the rest")
    a = ap.parse_args()
    o, n = fitz.open(a.old), fitz.open(a.new)
    ch, ad, rm = nums(a.changed), nums(a.added), nums(a.removed)
    left = [i for i in range(1, len(o) + 1) if i not in rm]
    right = [i for i in range(1, len(n) + 1) if i not in ad]
    if len(left) != len(right):
        raise SystemExit(f"STOP: page counts do not fit. Old {len(o)} less {len(rm)} removed is {len(left)}. "
                         f"New {len(n)} less {len(ad)} added is {len(right)}.")
    same, moved, bad = 0, [], []
    page = dict(zip(left, right))
    no, nn = notes(a.old), notes(a.new)
    if no is None or nn is None or len(no) != len(o) or len(nn) != len(n):
        no = None
        print("the speaker notes were NOT compared: put each deck beside its PDF, with the same name")
    for i, j in zip(left, right):
        if i in ch:
            continue
        box = ImageChops.difference(pic(o[i - 1]), pic(n[j - 1])).convert("L").point(lambda v: 255 if v > 24 else 0).getbbox()
        t1, t2 = o[i - 1].get_text().split(), n[j - 1].get_text().split()
        if no and no[i - 1] != nn[j - 1]:
            bad.append((i, j, "the speaker notes are different"))
            continue
        if t1 == t2 and box is None:
            same += 1
            continue
        dif = [(x, y) for x, y in zip(t1, t2) if x != y]
        (moved if moved_only(o[i - 1], n[j - 1], page, a.bars) else bad).append((i, j, dif[:6] or "the picture is different, the words are the same"))
    print(f"{same} pages are the same in picture and words" + (" and speaker notes" if no else ""))
    print(f"{len(moved)} pages where only page numbers moved, as the pages moved. Read them:")
    for m in moved:
        print(f"  old {m[0]} new {m[1]}: {m[2]}")
    print(f"{len(bad)} OTHER pages changed" + (": THIS IS A FAULT" if bad else ""))
    for m in bad:
        print(f"  old {m[0]} new {m[1]}: {m[2]}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
