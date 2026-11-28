"""Put the chosen slide and its alternatives on one picture, so the user picks with one look.

  python options.py --work <deal work folder> --slide <short name> --main <template id>

Reads every <slide>__<id>.png that fill.py made in the work folder. Writes <work>/<slide>_options.png.
The chosen form is large on top. The four alternatives sit under it, lettered B, C, D, E, two in a row.
A line at the foot says a custom design can be built for this data."""
import argparse
import glob
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "library", "templates")
NAVY, BLUE, INK, GREY, LINE = (11, 80, 120), (42, 124, 171), (31, 42, 48), (110, 125, 135), (185, 217, 234)


def font(size, bold=False):
    """Calibri on Windows; Carlito, DejaVu or Liberation on Linux and Mac; Pillow's own font as the last resort."""
    names = (["C:/Windows/Fonts/calibrib.ttf", "C:/Windows/Fonts/arialbd.ttf",
              "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", "/Library/Fonts/Arial Bold.ttf"] if bold else
             ["C:/Windows/Fonts/calibri.ttf", "C:/Windows/Fonts/arial.ttf",
              "/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/Library/Fonts/Arial.ttf"])
    for p in names:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--slide", default="slide")
    ap.add_argument("--main", required=True)
    a = ap.parse_args()
    names = {r["id"]: r["name"] for r in json.load(open(os.path.join(LIB, "templates.json"), encoding="utf-8"))}
    found = {}
    for p in sorted(glob.glob(os.path.join(a.work, f"{a.slide}__*.png"))):
        found[os.path.basename(p)[len(a.slide) + 2:-4]] = p
    if a.main not in found:
        raise SystemExit(f"STOP: no picture for the chosen form {a.main}. Found: {', '.join(found) or 'none'}")
    alts = [k for k in found if k != a.main][:4]
    W, M, G = 2400, 50, 30
    head = 70
    big = Image.open(found[a.main]).convert("RGB")
    bw = W - 2 * M
    bh = int(big.height * bw / big.width)
    sw = (bw - G) // 2
    sh = int(big.height * sw / big.width)
    rows_n = (len(alts) + 1) // 2
    foot = 90
    H = M + head + bh + rows_n * (G + head + sh) + foot + M
    sheet = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(sheet)

    def label(x, y, letter, text, tag):
        d.rectangle([x, y + 8, x + 54, y + 58], fill=NAVY)
        d.text((x + 16, y + 12), letter, font=font(40, True), fill="white")
        d.text((x + 70, y + 6), text, font=font(34, True), fill=INK)
        d.text((x + 70, y + 42), tag, font=font(22), fill=GREY)

    y = M
    label(M, y, "A", names.get(a.main, a.main), "Chosen form  |  " + a.main)
    y += head
    sheet.paste(big.resize((bw, bh)), (M, y))
    d.rectangle([M - 1, y - 1, M + bw, y + bh], outline=LINE, width=2)
    y += bh + G
    for i, k in enumerate(alts):
        x = M + (i % 2) * (sw + G)
        yy = y + (i // 2) * (G + head + sh)
        label(x, yy, "BCDE"[i], names.get(k, k)[:60], "Alternative  |  " + k)
        im = Image.open(found[k]).convert("RGB").resize((sw, sh))
        sheet.paste(im, (x, yy + head))
        d.rectangle([x - 1, yy + head - 1, x + sw, yy + head + sh], outline=LINE, width=2)
    y += rows_n * (G + head + sh) + 24
    d.line([M, y, W - M, y], fill=LINE, width=2)
    d.text((M, y + 18), "None of these? Ask for a custom design: a new form drawn for this data from what the library teaches.", font=font(30, True), fill=NAVY)
    out = os.path.join(a.work, f"{a.slide}_options.png")
    sheet.save(out)
    print("options", out, "| chosen:", a.main, "| alternatives:", ", ".join(alts) or "none")


if __name__ == "__main__":
    main()
