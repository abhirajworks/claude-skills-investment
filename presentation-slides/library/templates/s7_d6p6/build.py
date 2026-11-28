"""Blank design template: two flow maps side by side, period one against period two. Small coded region discs sit on an editable world map;
arcs between them grow thicker and darker with the size of the flow, and the top class turns red. A two row key on top names the regions and the five flow sizes.
The hero number states the growth; three points under each map say what changed.
Form taken from a professional deck (cross-border flows, two world maps), made better: one blue ramp in place of six unrelated line colours,
the growth number tied to the two periods, and points under each map so the maps are read, not just seen.
All words live in CONTENT; draw() holds layout only. Needs qkit.py in this folder and tool/maps.py. All editable PowerPoint."""
import math

from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP,
                  WHITE, Inches, Pt, bold_leads, box, bullets, group, make, named, plain, rgb, rule, tidy_footer, write)
from maps import world_map  # noqa: E402
from kit import _width, RED  # noqa: E402
from dkit import ground
from pptx.enum.dml import MSO_LINE  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

NODES = {"AA": (-100, 42), "BB": (8, 50), "CC": (102, 36), "DD": (-60, -14), "EE": (46, 20), "FF": (20, -6), "GG": (134, -26)}
REGIONS = [("AA", "Region one"), ("BB", "Region two"), ("CC", "Region three"), ("DD", "Region four"), ("EE", "Region five"),
           ("FF", "Region six"), ("GG", "Region seven")]
CLASSES = ["Below XX", "XX to XX", "XX to XX", "XX to XX", "Above XX"]
POINT = "Flows widen | short line on what this map shows and which link grew the most here"

# link: from, to, size class, bow (share of the chord; plus bows up on a left to right link, minus bows down)
ONE = [("AA", "BB", 2, .26), ("AA", "CC", 1, .27), ("BB", "CC", 1, .22), ("AA", "DD", 1, -.28), ("BB", "EE", 0, .30), ("BB", "FF", 0, -.30), ("EE", "FF", 0, -.34),
       ("CC", "GG", 1, .32), ("EE", "CC", 0, .34), ("DD", "FF", 0, .30)]
TWO = [("AA", "BB", 4, .26), ("AA", "CC", 3, .33), ("BB", "CC", 2, .22), ("AA", "DD", 3, -.26), ("BB", "EE", 3, .34), ("BB", "FF", 2, -.32), ("EE", "FF", 1, -.34),
       ("CC", "GG", 2, .34), ("EE", "CC", 1, .34), ("DD", "FF", 1, .30), ("DD", "GG", 0, -.04), ("FF", "GG", 1, .24)]

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "key_label": "Regions", "class_label": "Flow size, unit",
    "regions": REGIONS, "classes": CLASSES, "nodes": NODES,
    "maps": [{"heading": "Period one", "base": "100% = Rs XX Cr", "links": ONE, "points": ["Flows are thin | short line on what this map shows, which link led in the first period, how large it was and which regions were barely linked at all"]},
             {"heading": "Period two", "base": "100% = Rs XX Cr", "links": TWO, "points": ["One link leads | short line on which link grew the most and by how much against period one, which new links opened and what it means for the regions"]}],
    "hero": "XXx", "hero_line": "larger than in period one, by flow size",
}
ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           regions=REGIONS[:5], nodes={k: NODES[k] for k in ("AA", "BB", "CC", "DD", "EE")},
           maps=[{"heading": "Period one", "base": "100% = Rs XX Cr", "points": [POINT] * 2,
                  "links": [x for x in ONE if x[0] in ("AA", "BB", "CC", "DD", "EE") and x[1] in ("AA", "BB", "CC", "DD", "EE")]},
                 {"heading": "Period two", "base": "100% = Rs XX Cr", "points": [POINT] * 2,
                  "links": [x for x in TWO if x[0] in ("AA", "BB", "CC", "DD", "EE") and x[1] in ("AA", "BB", "CC", "DD", "EE")]}])
LONGP = "Lead words | a longer line on what this map shows, which link grew and why, in one line"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              key_label="Regions", class_label="Flow, longer",
              regions=[(c, "Longer name") for c, _ in REGIONS], classes=["Below 1,250", "1,250 to 2,500", "2,500 to 5,000", "5,000 to 9,500", "Above 9,500"],
              maps=[{"heading": "Period one, FY2005", "base": "100% = Rs 1,250 to 1,500 Cr", "links": ONE, "points": [LONGP] * 2},
                    {"heading": "Period two, FY2024", "base": "100% = Rs 1,250 to 1,500 Cr", "links": TWO, "points": [LONGP] * 2}],
              hero="11.5x", hero_line="larger than in period one, a longer line")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Region code 2, set inside its disc on both maps; region name 12 in the key. Size class 16. Map heading 24. Base line 30. Hero number 8, hero line 40. Points 80 each, one line, 2 a map.
Nodes: the region discs sit on the map at their place. Drag a disc to move it; the arcs are separate lines named by their two ends, so redraw or drag their ends to follow.
Arcs: five size classes. The thinnest is dotted, then each class is thicker and darker, and the top class is red, tied to the red growth number. To change a link's class, copy the line style from a key line with the format painter.
The map is one group of country shapes; recolour a country to stress it.
Start from the alt file for 5 regions with 2 points a map. The main file has 7 regions and 2 points a map."""

WIDTH = [(1.0, "5E6E7A", True), (1.75, "7FB3D3", False), (3.25, MID, False), (5.25, NAVY, False), (8.5, RED, False)]
BOUNDS = (-172, -57, 180, 84)
GAP = 0.44
MW = (R_ - L - GAP) / 2
VS = 1.50                   # the map is stretched north to south, as on a Miller or Mercator sheet
MH = MW * (BOUNDS[3] - BOUNDS[1]) / (BOUNDS[2] - BOUNDS[0]) * VS
NODE = 0.40

def proj(x0, y0, lon, lat):
    k = MW / (BOUNDS[2] - BOUNDS[0])
    return x0 + (lon - BOUNDS[0]) * k, y0 + (BOUNDS[3] - lat) * k * VS


def arc(s, a, b, cls, bow, name):
    (x1, y1), (x2, y2) = a, b
    d = math.hypot(x2 - x1, y2 - y1)
    nx, ny = (y2 - y1) / d, -(x2 - x1) / d                    # the normal to the chord
    if nx * 0 + ny > 0:
        nx, ny = -nx, -ny                                     # plus always bows up the page
    mx, my = (x1 + x2) / 2 + nx * bow * d * 2, (y1 + y2) / 2 + ny * bow * d * 2
    pts = [((1 - t) ** 2 * x1 + 2 * (1 - t) * t * mx + t * t * x2, (1 - t) ** 2 * y1 + 2 * (1 - t) * t * my + t * t * y2)
           for t in [i / 30 for i in range(31)]]
    p = [(Inches(u), Inches(v)) for u, v in pts]
    fb = s.shapes.build_freeform(p[0][0], p[0][1], scale=1.0)
    fb.add_line_segments(p[1:], close=False)
    sh = fb.convert_to_shape()
    sh.name = name
    sh.shadow.inherit = False
    sh.fill.background()
    w, col, dots = WIDTH[cls]
    sh.line.color.rgb = rgb(col)
    sh.line.width = Pt(w)
    if dots:
        sh.line.dash_style = MSO_LINE.DASH
    ln = sh._element.spPr.find(qn("a:ln"))
    ln.set("cap", "rnd")
    return sh


def key(s, c):
    """Two tight rows at the left: the region codes, then the flow sizes."""
    g = group(s, "Key")
    y = TOP - 0.02
    lw = 1.3
    write(g, L, y, lw, 0.3, [(c["key_label"], 1, True)], "Key region label", color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    x = L + lw
    for code, nm in c["regions"]:
        gi = group(g, f"Key region {code}")
        w1 = _width(code, BODY_PT, True) + 0.08
        write(gi, x, y, w1, 0.3, [(code, 1, False)], f"Key region {code} code", color=NAVY, floor=MIN_PT, anchor=MIDDLE)
        w2 = _width(nm, BODY_PT, False) + 0.08
        write(gi, x + w1, y, w2, 0.3, [(nm, 1, False)], f"Key region {code} name", color=INK, floor=MIN_PT, anchor=MIDDLE)
        x += w1 + w2 + 0.26
    y += 0.26
    write(g, L, y, lw, 0.3, [(c["class_label"], 1, True)], "Key size label", color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    x = L + lw
    for i, t_ in enumerate(c["classes"]):
        gi = group(g, f"Key size {i + 1}")
        wd, col, dots = WIDTH[i]
        kl = rule(gi, x, y + 0.13, x + 0.46, y + 0.13, f"Key size {i + 1} line", color=col, w=wd)
        if dots:
            kl.line.dash_style = MSO_LINE.DASH
        tw = _width(t_, BODY_PT, False) + 0.1
        write(gi, x + 0.54, y, tw, 0.3, [(t_, 1, False)], f"Key size {i + 1} text", color=INK, floor=MIN_PT, anchor=MIDDLE)
        x += 0.54 + tw + 0.3
    y += 0.29
    rule(g, L, y, R_, y, "Key rule", color=PALE, w=1.0)
    return y


def one_map(s, i, m, x0, y0, nodes, names, hero=None):
    role = f"Map {i + 1}"
    g = group(s, role)
    write(g, x0, y0 - 0.08, MW * 0.45, 0.34, [(m["heading"], 1, True)], f"{role} heading", pt=H_PT, color=NAVY, floor=MIN_PT)
    write(g, x0, y0 + 0.22, MW * 0.45, 0.3, [(m["base"], 1, False)], f"{role} base line", color=INK, floor=MIN_PT)
    my = y0 + 0.50
    mp = world_map(g, x0, my, MW, fill="DCE6EC", bounds=BOUNDS)
    mp.name = f"{role} countries"
    mp.top = Inches(my) + int((mp.top - Inches(my)) * VS)      # stretch north to south, keeping the region places in step
    mp.height = int(mp.height * VS)
    pos = {k: proj(x0, my, *v) for k, v in nodes.items()}
    for a, b, cls, bow in sorted(m["links"], key=lambda t: t[2]):
        if a in pos and b in pos:
            arc(g, pos[a], pos[b], cls, bow, f"{role} link {a} {b}")
    for k, (px, py) in pos.items():
        dot = box(g, px - NODE / 2, py - NODE / 2, NODE, NODE, fill=NAVY, line=WHITE, lw=1.25, kind=MSO_SHAPE.OVAL, paras=[(k, 1, True)], pt=BODY_PT, color=WHITE, floor=BODY_PT, inset=0.0)
        dot.text_frame.margin_left = dot.text_frame.margin_right = 0
        dot.text_frame.word_wrap = False
        named(dot, f"{role} region {k}")
    py = my + MH + 0.06
    rule(g, x0, py, x0 + MW, py, f"{role} points rule", color=BLUE, w=2.0)
    tb = write(g, x0, py + 0.07, MW, BOTTOM - py - 0.07, [(plain(t), 1, False) for t in m["points"]], f"{role} points", color=INK, floor=MIN_PT)
    bold_leads(tb, m["points"])
    bullets(tb, BLUE)
    if hero:
        gh = group(g, "Hero")
        lw = 1.95
        room = MW * 0.55 - lw - 0.1
        pt = HERO_PT if _width(hero[0], HERO_PT, True) + 0.1 <= room else HERO_PT if _width(hero[0], HERO_PT, True) + 0.1 <= room else 22
        hw = min(room, _width(hero[0], pt, True) + 0.24)
        write(gh, x0 + MW - lw - 0.1 - hw, y0 - 0.22, hw, 0.6, [(hero[0], 1, True)], "Hero number", pt=pt, color=RED, floor=pt,
              align=PP_ALIGN.RIGHT, anchor=MIDDLE)
        write(gh, x0 + MW - lw, y0 - 0.22, lw, 0.68, [(hero[1], 1, False)], "Hero line", color=INK, floor=MIN_PT, anchor=MIDDLE)


def draw(slide, content):
    ground(slide)
    y = key(slide, content)
    y0 = y + 0.12
    for i, m in enumerate(content["maps"][:2]):
        x0 = L + i * (MW + GAP)
        one_map(slide, i, m, x0, y0, content["nodes"], dict(content["regions"]), (content["hero"], content["hero_line"]) if i == 1 else None)
    rule(slide, L + MW + GAP / 2, y0, L + MW + GAP / 2, BOTTOM, "Map divider", color=PALE, w=0.75)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d6p6", draw, CONTENT, "s7_d6p6.pptx", NOTES)
    make("s7_d6p6", draw, [ALT], "s7_d6p6_alt.pptx", NOTES)
    make("s7_d6p6", draw, STRESS, "s7_d6p6_stress.pptx", NOTES)
