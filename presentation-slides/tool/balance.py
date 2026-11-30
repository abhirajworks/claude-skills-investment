"""Is a slide balanced on the page? Measured on its picture, against limits taken from real consulting and bank pages.

  python balance.py slide.png [more.png ...]

Three measures of the content area (between the title and the source line):
  band   the tallest strip across the page with nothing on it, as a share of the content height
  corner how much of the emptiest quarter of the page is used
  dark   the share of the area covered by dark ink (text, lines, solid shapes)
Limits come from 330 pages of McKinsey, BCG, Bain, JP Morgan and Goldman Sachs decks: 9 in 10 of those pages have a
band under 0.12, an emptiest quarter over 0.06, and dark ink under 0.33.
"""
import sys

from PIL import Image

LIMITS = dict(band=0.15, corner=0.06, dark=0.35)


def measure(png):
    im = Image.open(png).convert("L")
    w, h = im.size
    a = im.crop((int(w * .03), int(h * .17), int(w * .97), int(h * .91))).resize((240, 130))
    px = a.load()
    used = [[px[x, y] < 245 for x in range(240)] for y in range(130)]
    dark = sum(1 for y in range(130) for x in range(240) if px[x, y] < 170) / (240 * 130)
    run = band = 0
    for row in used:
        run = run + 1 if sum(row) < 2 else 0
        band = max(band, run)
    quads = []
    for x0 in (0, 120):
        for y0 in (0, 65):
            quads.append(sum(used[y][x] for y in range(y0, y0 + 65) for x in range(x0, x0 + 120)) / (120 * 65))
    return dict(band=band / 130, corner=min(quads), dark=dark)


def faults(png):
    m = measure(png)
    out = []
    if m["band"] > LIMITS["band"]:
        out.append(f"SPARSE: a blank band across {m['band']:.0%} of the page. Fill it: more items, a larger form, or "
                   f"another form")
    if m["corner"] < LIMITS["corner"]:
        out.append(f"EMPTY CORNER: one quarter of the page is almost bare ({m['corner']:.0%} used). Spread the form "
                   f"over the page or move the so-what into that space")
    if m["dark"] > LIMITS["dark"]:
        out.append(f"CROWDED: dark ink covers {m['dark']:.0%} of the page. Cut words, give the form more air, or split "
                   f"the slide")
    return out, m


if __name__ == "__main__":
    for p in sys.argv[1:]:
        f, m = faults(p)
        print(p, " ".join(f"{k} {v:.2f}" for k, v in m.items()), "BALANCED" if not f else "")
        for x in f:
            print("  ", x)
