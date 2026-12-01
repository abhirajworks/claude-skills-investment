"""Turn a finished slide from the house drawing palette into a brand's colours. The forms stay the same.

  python rebrand.py standard file.pptx [more.pptx ...]      changes the files in place

Every blue becomes the brand's main hue and every red becomes the brand's accent hue. Each colour keeps its own
brightness (relative luminance), so light stays light, dark stays dark, and every text keeps the contrast it had.
Greys, white and black are not touched. Every text takes the brand's font. The template (background, footer) comes from the build step:
fill.py --brand <name> builds on that brand's template and then runs this."""
import colorsys
import sys

from pptx import Presentation
from pptx.oxml.ns import qn

BRANDS = {
    # main: the hue all blues take; accent: the hue all reds take; exact: fixed swaps for the base colours
    "standard": dict(main="1F4E79", accent="C8402F", exact={}, font="Calibri", title_font="Calibri"),   # navy and a muted red
    # add your own: "mybrand": dict(main="<hex>", accent="<hex>", exact={}, font="<font>", title_font="<font>"),
    # plus a folder tool/vendor/presentations/brands/mybrand with brand.json and template.potx
}


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _hex(r, g, b):
    return "".join(f"{max(0, min(255, round(x * 255))):02X}" for x in (r, g, b))


def lum(h):
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in _rgb(h)]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def kind(h):
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if b >= r + 12 and b >= g and (b - r) >= 12:
        return "main"
    if r >= g + 25 and r >= b + 25:
        return "accent"
    return None


def shift(h, target):
    """The colour h, moved to the hue of target, at the same relative luminance."""
    th, _, ts = colorsys.rgb_to_hls(*_rgb(target))
    _, l, s = colorsys.rgb_to_hls(*_rgb(h))
    s = min(1.0, max(s, 0.0))
    want = lum(h)
    lo, hi = 0.0, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if lum(_hex(*colorsys.hls_to_rgb(th, mid, s))) < want:
            lo = mid
        else:
            hi = mid
    return _hex(*colorsys.hls_to_rgb(th, (lo + hi) / 2, s))


def brand_of(brand):
    """the brand's hues: the table above, else its own brand.json (any brand folder the user adds works)."""
    if brand in BRANDS:
        return BRANDS[brand]
    import json
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor", "presentations", "brands", brand, "brand.json")
    j = json.load(open(p, encoding="utf-8"))
    f = j.get("fonts", {})
    return dict(main=j["primary"]["base"], accent=j.get("accent", {}).get("base", j["primary"]["base"]), exact={},
                font=f.get("body", "Calibri"), title_font=f.get("title", f.get("body", "Calibri")))


def rebrand_pptx(path, brand):
    b = brand_of(brand)
    cache = {}
    prs = Presentation(path)
    n = 0
    for s in prs.slides:
        for c in s._element.iter(qn("a:srgbClr")):
            v = c.get("val").upper()
            if v not in cache:
                k = kind(v)
                cache[v] = b["exact"].get(v) or (shift(v, b[k]) if k else v)
            if cache[v] != v:
                c.set("val", cache[v])
                n += 1
        if b.get("font"):
            for sh in s.shapes:
                title = sh.is_placeholder and sh.placeholder_format.type in (1, 3)      # title, centred title
                for lat in sh._element.iter(qn("a:latin"), qn("a:cs")):
                    if lat.get("typeface") in ("Calibri", "Calibri Light", "Cambria", b["font"], b["title_font"]):
                        lat.set("typeface", b["title_font"] if title else b["font"])
                if title:                                   # a title with no font set takes the brand's title font
                    for rpr in sh._element.iter(qn("a:rPr")):
                        if rpr.find(qn("a:latin")) is None:
                            lat = rpr.makeelement(qn("a:latin"), {"typeface": b["title_font"]})
                            pos = [k for k, c in enumerate(rpr) if c.tag in (qn("a:ln"), qn("a:solidFill"), qn("a:noFill"),
                                   qn("a:gradFill"), qn("a:effectLst"), qn("a:highlight"))]
                            rpr.insert(pos[-1] + 1 if pos else 0, lat)
    prs.save(path)
    return n


if __name__ == "__main__":
    for p in sys.argv[2:]:
        print(p, rebrand_pptx(p, sys.argv[1]))
