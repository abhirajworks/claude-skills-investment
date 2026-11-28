"""Blank design template: bubble priority map. Initiatives sit as bubbles on two banded axes (impact up, time to value across),
bubble size shows scale and fill shows type. Shaded zones name the plays, and each zone is read out on the right with a tag,
heading and text, above a navy closing block. Form taken from a professional deck (initiative prioritisation), made cleaner: no label
collisions, nothing cut at the edge, zones named in the margin. All words live in CONTENT; draw() holds layout only.
Needs qkit.py in this folder. All editable PowerPoint, no pictures."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, group, make, named, plain, rule, tidy_footer, write)
from kit import RED, _width, lines_needed  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

RTINT = "FDE8E6"
CAT_FILL = ["A9D0E7", "5E9FC6", BLUE, NAVY]
ZONE_FILL = {"blue": "A9D0E7", "pale": "EEF5FA", "red": "FEF1EF"}
ZONE_TAG = {"blue": BLUE, "pale": NAVY, "red": RED}
NAME = "Initiative name"


def b(x, y, size, cat, pos="r", label=NAME):
    return {"label": label, "x": x, "y": y, "size": size, "cat": cat, "pos": pos}


ZT = "Short supporting line goes here, to say what the bubbles in this zone share, what to do with them first and what that frees up"
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "y_axis": {"title": "Vertical axis heading", "bands": ["Low", "Medium", "High"]},
    "x_axis": {"title": "Horizontal axis heading", "bands": ["Fast (band one)", "Medium (band two)", "Slow (band three)"]},
    "legend": {"title": "Fill shows type", "cats": ["Type one", "Type two", "Type three", "Type four"],
               "size_title": "Bubble size", "small": "Smaller", "large": "Larger"},
    "x_ticks": ["0", "2", "4", "6", "8", "10", "12"],
    "y_ticks": ["0", "1", "2", "3", "4", "5", "6"],
    "zones": [
        {"tag": "A", "name": "Quick wins", "style": "blue", "x": [0.0, 1.5], "y": [2.0, 3.0], "text": "Quick wins sit here: high impact and fast to land, so start with them and use what they free up to fund the rest"},
        {"tag": "B", "name": "Big structural moves", "style": "pale", "x": [2.0, 3.0], "y": [2.0, 3.0], "text": "Big moves sit here: high impact but slow, so plan them now, name an owner and set the first milestone this quarter"},
        {"tag": "C", "name": "Fast but painful", "style": "red", "x": [0.0, 1.5], "y": [0.0, 1.0], "text": "Fast but painful moves sit here: low impact, so use them only if cash is short, and say what they cost the team"},
    ],
    "bubbles": [
        b(0.62, 2.45, 0.9, 0, "r", label="Collect overdue bills"), b(0.98, 2.1, 0.35, 3, "r", label="Tighten pay terms"),
        b(0.42, 0.5, 0.6, 0, "r", label="Write off old stock"), b(1.0, 0.22, 0.3, 1, "r", label="Factor invoices"),
        b(2.3, 2.72, 0.3, 1, "r", label="Weekly cash call"), b(2.72, 2.20, 1.0, 3, "l", label="Merge warehouses"),
        b(1.66, 2.42, 0.25, 0, "r", label="Batch smaller runs"), b(0.38, 1.50, 0.45, 2, "r", label="Cut slow stock"), b(1.45, 1.72, 0.45, 2, "r", label="Price review"), b(2.25, 1.22, 0.7, 1, "r", label="Fewer product lines"),
        b(1.72, 0.78, 0.3, 2, "r", label="Sell idle assets"), b(2.30, 0.42, 0.5, 1, "r", label="Dual sourcing"),
    ],
    "close": {"heading": "What it means", "text": "Start with the quick wins this quarter, use the cash they free up to fund the big moves, and keep the painful ones in reserve"},
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           zones=CONTENT["zones"][:2], bubbles=CONTENT["bubbles"][:2] + CONTENT["bubbles"][4:])
ALT2 = dict(CONTENT, legend=dict(CONTENT["legend"], cats=["Type one", "Type two", "Type three"]),
            zones=[dict(z) for z in CONTENT["zones"]] + [{"tag": "D", "name": "Zone heading four", "style": "pale", "x": [1.5, 2.0], "y": [0.0, 1.0],
                                        "text": "Short supporting line goes here, over two lines"}],
            bubbles=[dict(x, cat=min(x["cat"], 2)) for x in CONTENT["bubbles"]] + [])
for z in ALT2["zones"]:
    z["text"] = "Short supporting line goes here, to say what the zone shares"

LONGZ = "A longer supporting line goes here, to say what the bubbles in this zone share, what to do first and why"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              y_axis={"title": "A longer vertical axis heading", "bands": ["Lower band", "Middle band", "Higher band"]},
              x_axis={"title": "A longer horizontal axis heading", "bands": ["A longer band one", "A longer band two", "A longer band three"]},
              zones=[dict(z, name="A longer zone heading", text=LONGZ) for z in CONTENT["zones"]],
              bubbles=[dict(x, label="A longer initiative name") for x in CONTENT["bubbles"]],
              close={"heading": "A longer closing heading", "text": "A longer closing line goes here, to say which zone to start with, what it frees up, by when and who owns it"})

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Axis titles 32. Legend names 14. Bubble label 26, set over two lines.
Zone heading 24, zone text 110 with 3 zones, 60 with 4 zones. Closing heading 26, closing text 130.
Bubbles: x runs 0 to 3 from the first tick to the last, y the same from foot to top; ticks are spread evenly, so set tick labels to your scale. size runs 0 to 1. cat picks the fill from the legend, 0 to 3.
pos puts the label to the right (r), left (l), top (t) or bottom (b) of the bubble; change it if two labels touch.
Zones: x and y give the shaded area in the same units; style blue, pale or red. Keep red for the one zone to avoid.
To change the number of zones, start from the alt file: slide 2 has 2 zones, slide 3 has 4. Each bubble is one group with its label."""

# grid, inches
PX0, PX1 = L + 0.72, 8.95
PY0, PY1 = TOP + 0.5, BOTTOM - 0.66
RX = 9.45                                   # right column


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.04) * pt * 1.2 / 72 + 0.08


def px(v):
    return PX0 + v / 3 * (PX1 - PX0)


def py(v):
    return PY1 - v / 3 * (PY1 - PY0)


def dia(size):
    return 0.26 + 0.46 * size


def axes(s, c):
    g = group(s, "Axes")
    xt, yt = c.get("x_ticks", []), c.get("y_ticks", [])
    # a continuous scale: faint dotted grid at each tick, solid axes on the left and foot
    for k, t in enumerate(xt):
        v = 3 * k / (len(xt) - 1)
        if 0 < k:
            rule(g, px(v), PY0, px(v), PY1, f"Axis grid column {k}", color=PALE, w=0.75, dots=True)
        rule(g, px(v), PY1, px(v), PY1 + 0.06, f"Axis tick column {k + 1}", color=NAVY, w=1.0)
        write(g, px(v) - 0.3, PY1 + 0.06, 0.6, 0.26, [(t, 1, False)], f"Axis tick label column {k + 1}", color=INK, floor=MIN_PT,
              align=PP_ALIGN.CENTER, anchor=MIDDLE)
    for k, t in enumerate(yt):
        v = 3 * k / (len(yt) - 1)
        if 0 < k:
            rule(g, PX0, py(v), PX1, py(v), f"Axis grid row {k}", color=PALE, w=0.75, dots=True)
        rule(g, PX0 - 0.06, py(v), PX0, py(v), f"Axis tick row {k + 1}", color=NAVY, w=1.0)
        write(g, PX0 - 0.42, py(v) - 0.13, 0.32, 0.26, [(t, 1, False)], f"Axis tick label row {k + 1}", color=INK, floor=MIN_PT,
              align=PP_ALIGN.RIGHT, anchor=MIDDLE)
    rule(g, PX0, PY0, PX0, PY1, "Axis vertical", color=NAVY, w=1.5)
    rule(g, PX0, PY1, PX1, PY1, "Axis horizontal", color=NAVY, w=1.5)
    hgt = PY1 - PY0
    tb = write(g, L, PY0, 0.3, hgt, [(c["y_axis"]["title"] + "  →", 1, True)], "Axis vertical title",
               color=NAVY, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    tb.text_frame._txBody.find(qn("a:bodyPr")).set("vert", "vert270")
    tb.text_frame.auto_size = None
    write(g, PX0, PY1 + 0.34, PX1 - PX0, 0.28, [(c["x_axis"]["title"] + "  →", 1, True)], "Axis horizontal title", color=NAVY,
          floor=MIN_PT, align=PP_ALIGN.CENTER, anchor=MIDDLE)


def tag(g, x, y, z, name):
    d = 0.38
    sh = named(box(g, x, y, d, d, fill=ZONE_TAG[z["style"]], kind=MSO_SHAPE.OVAL, paras=[(z["tag"], 1, True)], pt=H_PT, color=WHITE,
                   inset=0, floor=H_PT), name)
    sh.text_frame.margin_top = sh.text_frame.margin_bottom = 0
    return sh


def zones(s, zs):
    for i, z in enumerate(zs):
        g = group(s, f"Zone {i + 1}")
        x0, x1, y0, y1 = px(z["x"][0]), px(z["x"][1]), py(z["y"][1]), py(z["y"][0])
        named(box(g, x0 + 0.02, y0 + 0.02, x1 - x0 - 0.04, y1 - y0 - 0.04, fill=ZONE_FILL[z["style"]]), f"Zone {i + 1} area")
        tag(g, x0 + 0.12, y0 + 0.12, z, f"Zone {i + 1} tag")


def bubble(s, i, bb):
    role = f"Bubble {i + 1}"
    g = group(s, role)
    d = dia(bb["size"])
    cx, cy = px(bb["x"]), py(bb["y"])
    fill = CAT_FILL[bb["cat"] % 4]
    named(box(g, cx - d / 2, cy - d / 2, d, d, fill=fill, line=WHITE, lw=1.0, kind=MSO_SHAPE.OVAL), f"{role} circle")
    w, h = 1.32, 0.52
    pos = bb.get("pos", "r")
    if pos == "r":
        x, y, al = cx + d / 2 + 0.06, cy - h / 2, PP_ALIGN.LEFT
    elif pos == "l":
        x, y, al = cx - d / 2 - 0.06 - w, cy - h / 2, PP_ALIGN.RIGHT
    elif pos == "t":
        x, y, al = cx - w / 2, cy - d / 2 - h - 0.01, PP_ALIGN.CENTER
    else:
        x, y, al = cx - w / 2, cy + d / 2 + 0.01, PP_ALIGN.CENTER
    write(g, x, y, w, h, [(bb["label"], 1, False)], f"{role} label", color=INK, floor=MIN_PT, align=al, anchor=MIDDLE)


def legend(s, lg):
    """Both keys on one line above the plot: fill types from the left, size ending on the plot's right edge."""
    g = group(s, "Legend")
    y, x = TOP, PX0
    tw = _width(lg["title"], BODY_PT, True) + 0.1
    write(g, x, y, tw, 0.32, [(lg["title"], 1, True)], "Legend title", color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    x += tw + 0.1
    for k, t in enumerate(lg["cats"]):
        named(box(g, x, y + 0.07, 0.18, 0.18, fill=CAT_FILL[k], line=WHITE, lw=0.75, kind=MSO_SHAPE.OVAL), f"Legend key {k + 1}")
        tw = _width(t, BODY_PT, False) + 0.08
        write(g, x + 0.23, y, tw, 0.32, [(t, 1, False)], f"Legend name {k + 1}", color=INK, floor=MIN_PT, anchor=MIDDLE)
        x += 0.23 + tw + 0.06
    keys = [(lg["small"], 0.14), (lg["large"], 0.27)]
    w = _width(lg["size_title"], BODY_PT, True) + 0.1 + sum(d + 0.05 + _width(t, BODY_PT, False) + 0.14 for t, d in keys)
    rule(g, x + 0.06, y + 0.06, x + 0.06, y + 0.26, "Legend divider", color=PALE, w=1.0)
    x += 0.2
    tw = _width(lg["size_title"], BODY_PT, True) + 0.1
    write(g, x, y, tw, 0.32, [(lg["size_title"], 1, True)], "Legend size title", color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    x += tw
    for k, (t, d) in enumerate(keys):
        named(box(g, x, y + (0.32 - d) / 2, d, d, fill=CAT_FILL[1], line=WHITE, lw=0.75, kind=MSO_SHAPE.OVAL), f"Legend size key {k + 1}")
        x += d + 0.05
        tw = _width(t, BODY_PT, False) + 0.08
        write(g, x, y, tw, 0.32, [(t, 1, False)], f"Legend size name {k + 1}", color=INK, floor=MIN_PT, anchor=MIDDLE)
        x += tw + 0.06


def right(s, c):
    w = R_ - RX
    ch = tall(c["close"]["text"], BODY_PT, w) + 0.6
    zy0, zy1 = TOP, BOTTOM - ch - 0.2
    zs = c["zones"]
    zh = (zy1 - zy0) / len(zs)
    for i, z in enumerate(zs):
        gz = group(s, f"Zone {i + 1} readout")
        yy = zy0 + i * zh
        tag(gz, RX, yy + 0.0, z, f"Zone {i + 1} readout tag")
        write(gz, RX + 0.52, yy, w - 0.52, 0.38, [(z["name"], 1, True)], f"Zone {i + 1} readout heading", pt=H_PT,
              color=RED if z["style"] == "red" else NAVY, floor=MIN_PT, anchor=MIDDLE)
        write(gz, RX, yy + 0.46, w, zh - 0.54, [(z["text"], 1, False)], f"Zone {i + 1} readout text", color=INK, floor=MIN_PT)
        if i < len(zs) - 1:
            rule(gz, RX, yy + zh - 0.1, R_, yy + zh - 0.1, f"Zone {i + 1} readout rule", color=PALE, w=0.75)
    gc = group(s, "Closing block")
    cy = BOTTOM - ch + 0.1
    rule(gc, RX, cy, R_, cy, "Closing rule", color=NAVY, w=2.25)
    write(gc, RX, cy + 0.1, w, 0.36, [(c["close"]["heading"], 1, True)], "Closing heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    write(gc, RX, cy + 0.48, w, BOTTOM - cy - 0.48, [(c["close"]["text"], 1, False)], "Closing text", color=INK, floor=MIN_PT)


def draw(slide, content):
    named(box(slide, 0, TOP - 0.02, 13.333, BOTTOM - TOP + 0.06, fill=WHITE), "Content backdrop")
    zones(slide, content["zones"])
    axes(slide, content)
    for i, bb in enumerate(content["bubbles"]):
        bubble(slide, i, bb)
    legend(slide, content["legend"])
    right(slide, content)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d4p36", draw, CONTENT, "s7_d4p36.pptx", NOTES)
    make("s7_d4p36", draw, [ALT, ALT2], "s7_d4p36_alt.pptx", NOTES)
    make("s7_d4p36", draw, STRESS, "s7_d4p36_stress.pptx", NOTES)
