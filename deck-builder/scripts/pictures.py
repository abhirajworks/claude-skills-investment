"""Pictures to look at.

  python pictures.py deck <deck.pptx or .pdf> [folder]   PDF, one picture for each page, and one overview picture
  python pictures.py photos <folder> <out.jpg>           one sheet with every photo, its name, size and source, to ask the user once
                                                         (source and licence come from photos.tsv in that folder: file, source, licence)
"""
import os
import re
import sys

import fitz
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine


def font(n):
    try:
        return ImageFont.truetype("arial.ttf", n)
    except OSError:
        return ImageFont.load_default(n)


def to_pdf(pptx):
    """PowerPoint makes the PDF, or LibreOffice when there is no PowerPoint."""
    sys.path.insert(0, os.path.dirname(engine.tool("x")))
    import render_check as R
    pdf = os.path.splitext(os.path.abspath(pptx))[0] + ".pdf"
    if os.path.exists(pdf):
        os.remove(pdf)
    fd = R.lock()
    try:
        R.export_pdf(os.path.abspath(pptx), pdf)
    finally:
        os.close(fd)
        os.remove(R.LOCK)
    if not os.path.exists(pdf):
        raise SystemExit("STOP: no PDF was made. This PC needs PowerPoint or LibreOffice.")
    return pdf


def deck(path, folder=None):
    pdf = to_pdf(path) if path.lower().endswith(".pptx") else path
    folder = folder or os.path.splitext(os.path.abspath(path))[0] + "_pages"
    os.makedirs(folder, exist_ok=True)
    for f in os.listdir(folder):
        if re.fullmatch(r"(page_\d+|overview_\d+)\.png", f):
            os.remove(os.path.join(folder, f))
    d = fitz.open(pdf)
    small = []
    for i, p in enumerate(d, 1):
        px = p.get_pixmap(dpi=110)
        px.save(os.path.join(folder, f"page_{i:03d}.png"))
        im = Image.frombytes("RGB", (px.width, px.height), px.samples)
        im.thumbnail((620, 480))
        small.append(im)
    for k in range(0, len(small), 20):
        part = small[k:k + 20]
        h = max(x.height for x in part) + 34
        sh = Image.new("RGB", (4 * 632 + 12, ((len(part) + 3) // 4) * h + 12), (150, 155, 160))
        dr = ImageDraw.Draw(sh)
        for j, im in enumerate(part):
            x, y = 12 + j % 4 * 632, 6 + j // 4 * h
            dr.text((x, y + 2), str(k + j + 1), fill="white", font=font(20))
            sh.paste(im, (x, y + 28))
        sh.save(os.path.join(folder, f"overview_{k // 20 + 1}.png"))
    print(f"{len(d)} pages in {folder}")
    return folder


def photos(folder, out):
    info = {}
    t = os.path.join(folder, "photos.tsv")
    if os.path.isfile(t):
        for ln in open(t, encoding="utf-8"):
            c = ln.rstrip("\n").split("\t")
            info[c[0]] = c[1:]
    fs = sorted(f for f in os.listdir(folder) if f.lower().endswith((".jpg", ".jpeg", ".png")))
    if not fs:
        raise SystemExit("STOP: no photos in that folder")
    sh = Image.new("RGB", (3 * 660 + 20, ((len(fs) + 2) // 3) * 470 + 20), "white")
    dr = ImageDraw.Draw(sh)
    for i, f in enumerate(fs):
        im = Image.open(os.path.join(folder, f)).convert("RGB")
        size, mb = im.size, os.path.getsize(os.path.join(folder, f)) / 1e6
        im.thumbnail((640, 370))
        x, y = 20 + i % 3 * 660, 20 + i // 3 * 470
        sh.paste(im, (x, y))
        src = info.get(f, ["no source written"])
        bad = "" if max(size) >= 3840 else "  TOO SMALL"
        dr.text((x, y + 376), f"{i + 1}. {f}{bad}", fill=(180, 20, 20) if bad else (20, 30, 50), font=font(20))
        dr.text((x, y + 402), f"{size[0]} x {size[1]} pixels, {mb:.1f} MB", fill=(70, 80, 90), font=font(16))
        dr.text((x, y + 424), "  ".join(src)[:80], fill=(70, 80, 90), font=font(16))
    sh.save(out)
    print("saved", out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "deck":
        deck(a[1], a[2] if len(a) > 2 else None)
    elif len(a) == 3 and a[0] == "photos":
        photos(a[1], a[2])
    else:
        print(__doc__)
        sys.exit(2)
