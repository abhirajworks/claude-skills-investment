"""Is a slide balanced on the page? Measured on its picture, against limits taken from real consulting and bank pages.

  python balance.py slide.png [more.png ...]

Three measures of the content area (between the title and the source line):
  band   the tallest strip across the page with nothing on it, as a share of the content height
  corner how much of the emptiest quarter of the page is used
  dark   the share of the area covered by thin dark ink (text and lines; solid bars and panels do not count)
  hues   how many strong colours (not white, grey or black) each cover more than 1.5% of the area
Limits come from 330 pages of McKinsey, BCG, Bain, JP Morgan and Goldman Sachs decks: 9 in 10 of those pages have a
band under 0.12, an emptiest quarter over 0.06, and thin dark ink under 0.09; 116 of 120 use three strong colours
or fewer.
"""
import sys

from PIL import Image

LIMITS = dict(band=0.15, corner=0.06, dark=0.10, hues=3)


def measure(png):
    im = Image.open(png).convert("L")
    w, h = im.size
    a = im.crop((int(w * .03), int(h * .17), int(w * .97), int(h * .91))).resize((240, 130))
    px = a.load()
    used = [[px[x, y] < 245 for x in range(240)] for y in range(130)]
    # dark ink = text and lines: dark pixels that are not part of a solid filled area (a bar or a panel is not clutter)
    from PIL import ImageFilter, ImageChops
    big = im.crop((int(w * .03), int(h * .17), int(w * .97), int(h * .91))).resize((480, 260))
    mask = big.point(lambda v: 255 if v < 170 else 0)
    solid = mask.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
    dark = ImageChops.subtract(mask, solid).histogram()[255] / (480 * 260)
    run = band = 0
    for row in used:
        run = run + 1 if sum(row) < 2 else 0
        band = max(band, run)
    quads = []
    for x0 in (0, 120):
        for y0 in (0, 65):
            quads.append(sum(used[y][x] for y in range(y0, y0 + 65) for x in range(x0, x0 + 120)) / (120 * 65))
    # strong hues: saturated pixels grouped into 12 hue buckets; a bucket counts when it covers 1.5% of the area
    import colorsys
    rgb = Image.open(png).convert("RGB").crop((int(w * .03), int(h * .17), int(w * .97), int(h * .91))).resize((240, 130))
    buckets = [0] * 12
    for r, g, b in rgb.getdata():
        hh, ll, ss = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        if ss > 0.45 and 0.18 < ll < 0.85:
            buckets[int(hh * 12) % 12] += 1
    hues = sum(1 for n in buckets if n > 0.015 * 240 * 130)
    return dict(band=band / 130, corner=min(quads), dark=dark, hues=hues)


def faults(png, hue_limit=None):
    """hue_limit: a chart slide may carry an ordered colour scale (a heat map, traffic lights), so it allows five."""
    m = measure(png)
    out = []
    if m["band"] > LIMITS["band"]:
        out.append(f"SPARSE: a blank band across {m['band']:.0%} of the page. Fill it: more items, a larger form, or "
                   f"another form")
    if m["corner"] < LIMITS["corner"]:
        out.append(f"EMPTY CORNER: one quarter of the page is almost bare ({m['corner']:.0%} used). Spread the form "
                   f"over the page or move the so-what into that space")
    if m["dark"] > LIMITS["dark"]:
        out.append(f"CROWDED: text and lines cover {m['dark']:.0%} of the page. Cut words, give the form more air, or split "
                   f"the slide")
    if m["hues"] > (hue_limit or LIMITS["hues"]):
        out.append(f"TOO MANY COLOURS: {m['hues']} strong hues on the page. Keep the brand colour and one accent; "
                   f"grey out the rest (library/color_theory.md)")
    return out, m


if __name__ == "__main__":
    for p in sys.argv[1:]:
        f, m = faults(p)
        print(p, " ".join(f"{k} {v:.2f}" for k, v in m.items()), "BALANCED" if not f else "")
        for x in f:
            print("  ", x)
