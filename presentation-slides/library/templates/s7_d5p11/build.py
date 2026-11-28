"""Blank design template: flow network on a map. Regions sit on a pale world map as bubbles sized by their own volume, and arcs join them,
each arc's weight and tone set by the band of flow it carries, so the map itself is the network. A then and now pair of totals
leads to one large multiple, and two keys read the regions and the bands. Form taken from a professional deck (cross-border data flows),
made cleaner: then and now side by side, one tonal ramp for the bands, arcs that stop at the bubble edge.
All words live in CONTENT; draw() holds layout only. Takes 4 to 7 regions and up to 16 arcs.
Needs qkit.py in this folder and maps.py in the skill tool folder. All editable PowerPoint, no pictures."""
import math

from qkit import (BLUE, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, curve, group, make, named, plain, rule, tidy_footer, write)
from maps import world_map  # noqa: E402
from pptx.enum.dml import MSO_LINE  # noqa: E402

# band: tone and weight in points; the last band is the widest
BANDS = [("B9D9EA", 1.0), ("8FC1DC", 1.75), ("5E9FC6", 3.0), (BLUE, 5.0), (NAVY, 8.0)]


def reg(tag, name, lon, lat, size):
    return {"tag": tag, "name": name, "lon": lon, "lat": lat, "size": size}


REGIONS = [reg("R1", "Region name one", -98, 40, 0.5), reg("R2", "Region name two", 12, 49, 1.0), reg("R3", "Region name three", 100, 32, 0.72),
           reg("R4", "Region name four", -60, -14, 0.26), reg("R5", "Region name five", 46, 24, 0.12), reg("R6", "Region name six", 22, -8, 0.08),
           reg("R7", "Region name seven", 134, -26, 0.1)]
# from, to, band (0 to 4), bend: how far the arc bows, up if positive
ARCS = [(0, 1, 4, 0.18), (0, 2, 3, 0.95), (1, 2, 3, 0.2), (0, 3, 3, -0.3), (1, 4, 2, -0.2), (2, 4, 1, -0.28), (1, 5, 2, -0.3), (3, 1, 1, -0.3),
        (2, 6, 2, 0.3), (5, 2, 1, -0.3), (3, 5, 0, -0.35), (0, 6, 0, -1.0)]
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "lead": "Lead line goes here, to name what the arcs carry",
    "then": {"label": "Year one", "value": "XX", "unit": "Unit of the total"},
    "now": {"label": "Year two", "value": "XXX", "unit": "Unit of the total"},
    "multiple": {"value": "XXx", "line": "Short line on what grew and over what period"},
    "size_note": "Bubble size shows volume inside the region",
    "regions": REGIONS,
    "arcs": ARCS,
    "band_head": "Flow band",
    "band_unit": "Unit goes here",
    "bands": ["Under XX", "XX to XX", "XX to XX", "XX to XX", "Over XX"],
    "region_head": "Regions",
    "readings": ["Flows double | on the busiest route, then the rest says what the arcs show on the map",
                 "One region leads | on volume, then the rest says what the bubbles show here",
                 "Smaller links grow | fastest, then the rest says what comes next year"],
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           regions=REGIONS[:4], arcs=[a for a in ARCS if a[0] < 4 and a[1] < 4])
ALT2 = dict(CONTENT, regions=REGIONS[:5], arcs=[a for a in ARCS if a[0] < 5 and a[1] < 5], bands=CONTENT["bands"])

STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              lead="A longer lead line goes here, to name what the arcs carry and in what unit",
              then={"label": "A longer year label", "value": "Rs 125 Cr", "unit": "A longer unit of total"},
              now={"label": "A longer year label", "value": "Rs 1,250 Cr", "unit": "A longer unit of total"},
              multiple={"value": "125x", "line": "A longer line on what grew, over what period and on what base"},
              size_note="A longer note on what the bubble size shows here",
              regions=[dict(r, name="A longer region name") for r in REGIONS], band_unit="A longer unit name",
              bands=["Under 1,250", "1,250 to 2,500", "2,500 to 5,000", "5,000 to 20,000", "Over 20,000"])

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Lead line 75. Year label 20, total 12, unit 24. Multiple 5, its line 60. Size note 50.
Region tag 3, region name 22. Three readings at 90 each. Band name 16. Band unit 20.
regions: lon and lat place each bubble; size runs 0 to 1 and sets its width. arcs: from, to, band 0 to 4, bend. A positive bend bows the arc upward, a negative one downward.
Each arc is its own editable line, in a group with no text. Each region is one group with its bubble and tag. Country shapes are named Map <country>.
To change the counts, start from the alt file: slide 2 has 4 regions, slide 3 has 5. The main file has 7."""

# grid, inches
BOUNDS = (-140, -50, 160, 74)
MAP_W = 7.56
K = MAP_W / (BOUNDS[2] - BOUNDS[0])
MAP_H = (BOUNDS[3] - BOUNDS[1]) * K
HEAD_H = 0.52
MAP_Y = TOP + HEAD_H + 0.72
NOTE_Y = BOTTOM - 1.0        # the row of readings under the map
MID_X = L + MAP_W + 0.16        # the multiple column
MID_W = 1.72
KEY_X = MID_X + MID_W + 0.2
KEY_W = (R_ - KEY_X - 0.2) / 2


def at(r):
    return L + (r["lon"] - BOUNDS[0]) * K, MAP_Y + (BOUNDS[3] - r["lat"]) * K


def rad(r):
    return 0.09 + 0.5 * r["size"]


def bow(a, b, ra, rb, bend):
    """A bowed line between two bubbles, cut to stop at each edge."""
    (x0, y0), (x1, y1) = a, b
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    d = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / d, -(x1 - x0) / d
    if ny > 0:
        nx, ny = -nx, -ny                  # the normal always points up the page
    cx, cy = mx + nx * bend * 2, my + ny * bend * 2
    pts = []
    for i in range(41):
        t = i / 40
        x = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * cx + t * t * x1
        y = (1 - t) ** 2 * y0 + 2 * t * (1 - t) * cy + t * t * y1
        if math.hypot(x - x0, y - y0) >= ra - 0.02 and math.hypot(x - x1, y - y1) >= rb - 0.02:
            pts.append((x, y))
    return pts


def totals(s, c):
    """Then and now, side by side, with an arrow: one total does not sit on the other."""
    g = group(s, "Totals")
    y = TOP + HEAD_H + 0.02
    write(s, L, TOP + 0.02, MAP_W, 0.4, [(c["lead"], 1, True)], "Lead line", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    rule(g, L, TOP + 0.46, L + MAP_W, TOP + 0.46, "Lead rule", color=NAVY, w=1.5)
    w = 2.1
    for k, (key, ink) in enumerate((("then", BLUE), ("now", NAVY))):
        x = L + k * (w + 0.62)
        t = c[key]
        write(g, x, y - 0.02, w, 0.3, [(t["label"], 1, False)], f"Total {k + 1} label", color=ink, floor=MIN_PT, anchor=MIDDLE)
        write(g, x, y + 0.24, w, 0.48, [(t["value"], 1, True)], f"Total {k + 1} number", pt=22, color=ink, floor=H_PT, anchor=MIDDLE)
    a = rule(g, L + w + 0.08, y + 0.45, L + w + 0.5, y + 0.45, "Totals arrow", color=NAVY, w=1.25)
    ln = a.line._get_or_add_ln()
    ln.append(ln.makeelement(__import__("pptx").oxml.ns.qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))
    write(g, L + 2 * w + 0.72, y + 0.24, MAP_W - 2 * w - 0.72, 0.42, [(c["now"]["unit"], 1, False)], "Totals unit", color=INK, floor=MIN_PT, anchor=MIDDLE,
          align=PP_ALIGN.RIGHT)


def network(s, c):
    rs = c["regions"]
    m = world_map(s, L, MAP_Y, MAP_W, fill="E3E8EB", bounds=BOUNDS)
    m.name = "Map"
    ga = group(s, "Arcs")
    order = sorted(c["arcs"], key=lambda a: a[2])           # the widest arcs lie on top
    for i, (a, b, band, bend) in enumerate(order):
        tone, wt = BANDS[band]
        pts = bow(at(rs[a]), at(rs[b]), rad(rs[a]), rad(rs[b]), bend)
        sh = curve(ga, pts, f"Arc {i + 1} {rs[a]['tag']} to {rs[b]['tag']}", color=tone, w=wt, head=False)
        if band == 0:
            sh.line.dash_style = MSO_LINE.DASH
    for i, r in enumerate(rs):
        g = group(s, f"Region {i + 1}")
        x, y = at(r)
        d = 2 * rad(r)
        named(box(g, x - d / 2, y - d / 2, d, d, fill="4FA6D8", line=WHITE, lw=1.25, kind=MSO_SHAPE.OVAL), f"Region {i + 1} bubble")
        if d >= 0.5:
            write(g, x - d / 2, y - 0.17, d, 0.34, [(r["tag"], 1, True)], f"Region {i + 1} tag", pt=H_PT if d > 0.7 else 12, color=NAVY, floor=MIN_PT, anchor=MIDDLE,
                  align=PP_ALIGN.CENTER)
        else:
            write(g, x + d / 2 + 0.08, y - 0.14, 0.42, 0.28, [(r["tag"], 1, True)], f"Region {i + 1} tag", color=NAVY, floor=MIN_PT, anchor=MIDDLE)


def multiple(s, m, note):
    g = group(s, "Multiple")
    y0 = TOP + 0.02
    named(box(g, MID_X, y0, MID_W, BOTTOM - y0, fill=NAVY), "Multiple fill")
    mid = (y0 + BOTTOM) / 2
    write(g, MID_X + 0.08, mid - 1.9, MID_W - 0.16, 1.0, [(m["value"], 1, True)], "Multiple number", pt=54, color=WHITE, floor=40, anchor=MIDDLE,
          align=PP_ALIGN.CENTER)
    write(g, MID_X + 0.16, mid - 0.86, MID_W - 0.32, 1.2, [(m["line"], 1, False)], "Multiple line", color=WHITE, floor=MIN_PT, align=PP_ALIGN.CENTER)
    write(g, MID_X + 0.16, mid + 0.5, MID_W - 0.32, 0.7, [(note, 1, False)], "Size note", color=WHITE, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)


def keys(s, c):
    y0 = TOP + 0.02
    g = group(s, "Region key")
    write(g, KEY_X, y0, KEY_W, 0.4, [(c["region_head"], 1, True)], "Region key heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    rule(g, KEY_X, y0 + 0.44, KEY_X + KEY_W, y0 + 0.44, "Region key rule", color=NAVY, w=1.5)
    rs = c["regions"]
    top = y0 + 0.86 if False else y0 + 0.54
    p = (BOTTOM - y0 - 0.84) / max(len(rs), 5)
    top = y0 + 0.84
    for i, r in enumerate(rs):
        y = top + i * p
        write(g, KEY_X, y, KEY_W, 0.28, [(r["tag"], 1, False)], f"Region key tag {i + 1}", color=BLUE, floor=MIN_PT, anchor=MIDDLE)
        write(g, KEY_X, y + 0.25, KEY_W, 0.44, [(r["name"], 1, False)], f"Region key name {i + 1}", color=INK, floor=MIN_PT)
    x = KEY_X + KEY_W + 0.2
    g = group(s, "Band key")
    write(g, x, y0, KEY_W, 0.4, [(c["band_head"], 1, True)], "Band key heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    rule(g, x, y0 + 0.44, x + KEY_W, y0 + 0.44, "Band key rule", color=NAVY, w=1.5)
    write(g, x, y0 + 0.48, KEY_W, 0.3, [(c["band_unit"], 1, False)], "Band key unit", color=INK, floor=MIN_PT, anchor=MIDDLE)
    top = y0 + 0.84
    p = (BOTTOM - top) / len(c["bands"])
    for i, t in enumerate(c["bands"]):
        y = top + i * p
        tone, wt = BANDS[i]
        ln = rule(g, x, y + 0.2, x + KEY_W, y + 0.2, f"Band key line {i + 1}", color=tone, w=wt)
        if i == 0:
            ln.line.dash_style = MSO_LINE.DASH
        write(g, x, y + 0.27, KEY_W, 0.3, [(t, 1, False)], f"Band key name {i + 1}", color=INK, floor=MIN_PT, anchor=MIDDLE)


def readings(s, rs):
    g = group(s, "Readings")
    n = len(rs)
    gut = 0.24
    w = (MAP_W - (n - 1) * gut) / n
    for i, t in enumerate(rs):
        x = L + i * (w + gut)
        rule(g, x, NOTE_Y, x + w, NOTE_Y, f"Reading {i + 1} rule", color=NAVY, w=1.5)
        tb = write(g, x, NOTE_Y + 0.08, w, BOTTOM - NOTE_Y - 0.08, [(plain(t), 1, False)], f"Reading {i + 1}", color=INK, floor=MIN_PT)
        bold_leads(tb, [t])


def draw(slide, content):
    named(box(slide, 0, TOP - 0.02, 13.333, BOTTOM - TOP + 0.06, fill=WHITE), "Content backdrop")
    totals(slide, content)
    network(slide, content)
    readings(slide, content["readings"])
    multiple(slide, content["multiple"], content["size_note"])
    keys(slide, content)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d5p11", draw, CONTENT, "s7_d5p11.pptx", NOTES)
    make("s7_d5p11", draw, [ALT, ALT2], "s7_d5p11_alt.pptx", NOTES)
    make("s7_d5p11", draw, STRESS, "s7_d5p11_stress.pptx", NOTES)
