"""Two fine line icons drawn as one, with one small part in the accent colour. Exported by avkit."""
from lxml import etree
from pptx.oxml.ns import qn

from fx_kit import rect
from icons import icon

INK, MID = "1E2227", "2F6FB3"


def two_tone(s, name, x, y, size, ink=INK, accent=MID, lit=(-1,), weight=1.5, fill=False):
    """A line icon with some of its strokes in the accent. lit: which strokes, counted from 0."""
    g = icon(s, name, x, y, size, color=ink, weight=weight)
    kids = list(g.shapes)
    for k in lit:
        if -len(kids) <= k < len(kids):
            sp = kids[k]._element.spPr
            ln = sp.find(qn("a:ln"))
            for c in ln.iter(qn("a:srgbClr")):
                c.set("val", accent)
            if fill and name not in OPEN:
                for tag in ("a:noFill", "a:solidFill"):
                    for old in sp.findall(qn(tag)):
                        sf = sp.makeelement(qn("a:solidFill"), {})
                        etree.SubElement(sf, qn("a:srgbClr"), val=accent)
                        sp.replace(old, sf)
    return g


OPEN = {"monitor-check", "sprout", "trending-up"}                 # lit parts that are lines, so they take colour but no fill
LIT = {"sprout": (0, 1, 2, 3), "trending-up": (0, 1), "clipboard-list": (0,), "monitor-check": (0,), "hand-coins": (3, 4), "network": (2,), "chart-column-big": (1,), "award": (1,), "trophy": (4,),
       "building-2": (2,), "truck": (3, 4), "landmark": (1,), "users": (3,), "coins": (3,), "target": (1,), "file-chart-column": (1,), "wallet": (0,),
       "banknote": (1,), "rocket": (3, 0), "crown": (0,), "layers": (0,), "route": (0, 2), "briefcase-business": (1,), "gem": (0,)}      # closed parts that look right when lit


def duo(s, a, b, x, y, size, ink=INK, accent=MID, ground="F0F1F3", weight=1.15, how="front", lit="b"):
    """Two fine line icons drawn as one: 'front' sets b before a at the lower left, 'over' sets a small above b.
    One small part is in the accent: a closed part of icon a or b (see LIT)."""
    if how == "front":
        icon(s, a, x + size * .30, y, size * .70, color=ink, weight=weight)
        z = size * .66
        bx, by = x, y + size - z * .96
        rect(s, bx - .01, by + z * .06, z * 1.0 + .02, z * .88, fill=ground, name="Icon gap")
    else:
        icon_a = size * .47
        two_tone(s, a, x + (size - icon_a) / 2, y - size * .07, icon_a, ink, accent, LIT.get(a, ()) if lit == "a" else (), weight, fill=True)
        z = size * .68
        bx, by = x + (size - z) / 2, y + size - z * .90
    two_tone(s, b, bx, by, z, ink, accent, LIT.get(b, ()) if lit == "b" else (), weight, fill=True)
