"""Numbered panels on two tapering wedge axes, with an item list in each panel. A tall panel can span rows.
Form taken from a professional deck. All words live in CONTENT; draw() holds layout only.
Panels place themselves from a cell (column, row, column span, row span). All editable PowerPoint: each panel is one named group."""
import math
import os
import sys

TOOL = os.environ.get("PRESENTATION_SLIDES_TOOL") or next(  # finds the skill's tool folder on any PC
    (p for p in (os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * k, "tool")) for k in range(5))
     if os.path.isfile(os.path.join(p, "build_slides.py"))),
    os.path.join(os.path.expanduser("~"), ".claude", "skills", "presentation-slides", "tool"))
sys.path.insert(0, TOOL)
import build_slides as bs  # noqa: E402
from icons import icon  # noqa: E402
from kit import (BOT, L, R_, RED, RTINT, WHITE, Inches, MSO_ANCHOR, MSO_SHAPE, PP_ALIGN, Pt, _width, box, fill_tf, lines_needed, norm, rgb, text)  # noqa: E402
from pptx.enum.shapes import MSO_CONNECTOR  # noqa: E402
from pptx.enum.text import MSO_AUTO_SIZE  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tpl_common import lighten  # noqa: E402

# the design kit: 5 sizes, plus one display number
NAVY, BLUE, MID, PALE, PALEST, INK = "002E47", "005A84", "2E7AA6", "B9D9EA", "E6F1F7", "1F2A30"
SRC, BODY, HEAD, MIDSIZE, HERO = 9, 12, 16, 22, 32
G = 0.14                      # the one gutter, inches
FOOT_H, FOOT_Y = 0.66, 5.96
PILL_PAD, TAG_W = 0.07, 2.1


def mix(a, b, t):
    """Colour t of the way from a to b."""
    return "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02X}" for i in (0, 2, 4))


def ramp(n):
    """n flat steps from navy through blue to mid. All carry white text."""
    out = []
    for i in range(n):
        t = 2 * i / max(n - 1, 1)
        out.append(mix(NAVY, BLUE, t) if t <= 1 else mix(BLUE, MID, t - 1))
    return out


def named(sh, name):
    sh.name = name
    return sh


def hold(sh):
    """Text shrinks on overflow; the shape never grows over its neighbours."""
    sh.text_frame.word_wrap = True
    sh.text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    return sh


def round_ends(sh):
    sh.adjustments[0] = 0.5
    return sh


def label(s, name, x, y, w, h, paras, pt, color, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE):
    return hold(named(text(s, x, y, w, h, paras, pt=pt, color=color, inset=0.0, align=align, anchor=anchor, floor=pt), name))


def words(sh, paras, pt, color):
    """Fixed size text inside a shape, centred, with no margins."""
    tf = sh.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    fill_tf(tf, norm(paras), pt, color, PP_ALIGN.CENTER)
    return hold(sh)


def panel(s, name, x, y, w, h, fill):
    sh = named(box(s, x, y, w, h, fill=fill, kind=MSO_SHAPE.ROUNDED_RECTANGLE), name)
    sh.adjustments[0] = 0.12 / min(w, h)
    return sh


def oval(g, name, cx, cy, r, fill=None, line=None, lw=2.25):
    return named(box(g, cx - r, cy - r, 2 * r, 2 * r, fill=fill, line=line, lw=lw, kind=MSO_SHAPE.OVAL), name)


def rule(g, name, x1, y1, x2, y2, color, w=1.0):
    c = g.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(w)
    return named(c, name)


def freeform(s, name, pts, fill, line=None, lw=1.0):
    e = [(int(Inches(x)), int(Inches(y))) for x, y in pts]
    fb = s.shapes.build_freeform(e[0][0], e[0][1], scale=1.0)
    fb.add_line_segments(e[1:], close=True)
    sh = fb.convert_to_shape()
    sh.shadow.inherit = False
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    if line:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(lw)
    else:
        sh.line.fill.background()
    return named(sh, name)


def icon_named(g, name, kind, x, y, size, color, weight=1.75):
    ic = named(icon(g, kind, x, y, size, color=color, weight=weight), name)
    for k, sub in enumerate(ic.shapes):
        sub.name = f"{name} line {k + 1}"
    return ic


def foot(s, name, x, w, d, tint, solid):
    """Pale capsule holding a solid head pill and a line of text."""
    g = named(s.shapes.add_group_shape(), name)
    named(round_ends(box(g, x, FOOT_Y, w, FOOT_H, fill=tint, kind=MSO_SHAPE.ROUNDED_RECTANGLE)), f"{name} band")
    pill = round_ends(box(g, x + PILL_PAD, FOOT_Y + PILL_PAD, TAG_W, FOOT_H - 2 * PILL_PAD, fill=solid, kind=MSO_SHAPE.ROUNDED_RECTANGLE))
    words(named(pill, f"{name} heading"), [(d["head"], 1, True)], HEAD, WHITE)
    tx = x + PILL_PAD + TAG_W + G
    label(g, f"{name} text", tx, FOOT_Y + 0.03, x + w - FOOT_H / 2 - tx, FOOT_H - 0.06, [(d["body"], 1, False)], BODY, INK)


def finish(s, c):
    if c.get("notes"):
        s.notes_slide.notes_text_frame.text = c["notes"]
    # source, tracker and footer sit on the template margins
    src = named(text(s, L, BOT + 0.03, R_ - L, 0.22, [(c["source"], 1, False)], pt=SRC, color=INK, inset=0.0, floor=SRC), "Source")
    for r in src.text_frame.paragraphs[0].runs:
        r.font.italic = True
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text == c["tracker"].upper():
            sh.name = "Section tracker"
            sh.text_frame.margin_left = 0
    for sh in s.placeholders:
        if sh.has_text_frame and "Confidential" in sh.text_frame.text:
            t, w, h = sh.top, sh.width, sh.height
            sh.left, sh.top, sh.width, sh.height = Inches(R_) - w, t, w, h
            sh.text_frame.margin_right = 0
            for para in sh.text_frame.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(SRC)


ICONS = ["target", "users", "trending-up", "shield-check", "lightbulb", "globe"]
HEROES = ["XX%", "Rs XX Cr", "XXx", "Rs XX Cr", "XX%", "XXx"]
ORD = ["one", "two", "three", "four", "five", "six"]
LAYOUTS = {
    4: (2, 2, [(1, 1, 1, 1), (1, 0, 1, 1), (0, 0, 1, 1), (0, 1, 1, 1)]),
    5: (3, 2, [(2, 1, 1, 1), (2, 0, 1, 1), (1, 0, 1, 2), (0, 0, 1, 1), (0, 1, 1, 1)]),
    6: (3, 2, [(2, 1, 1, 1), (2, 0, 1, 1), (1, 0, 1, 1), (1, 1, 1, 1), (0, 0, 1, 1), (0, 1, 1, 1)]),
}
FOOT = "Short supporting line goes here, long enough to run across two full lines, with XX% and Rs XX Cr as the key numbers, so the page reads as filled"


def placeholder(n=5):
    cols, rows, cells = LAYOUTS[n]
    panels = []
    for i in range(n):
        tall = cells[i][3] > 1
        panels.append(dict(cell=cells[i], name=f"Heading {ORD[i]}", hero=HEROES[i], hero_label="short label goes here",
                           items=[f"{i + 1}.{k + 1}  Item line goes here with short detail" for k in range(12 if tall else 3)]))
    return dict(
        tracker="TEMPLATE TEST",
        title="Action title states the finding in one full sentence",
        source="Source: add source",
        cols=cols, rows=rows,
        panels=panels,
        then=dict(head="Next step heading", body="Short supporting line goes here with XX%"),
        stop=dict(head="Main risk heading", body=FOOT),
    )


CONTENT = placeholder()
CONTENT["notes"] = 'Limits, in characters. Title: up to 95 characters, two lines at most. Source: up to 190 characters, one line. Axis heading: 26. Axis low end: 12. Panel heading: 32. Hero number: 22, for example Rs 1,250 to 1,500 Cr; all hero numbers share one size. Hero label: 40. Item line: 48, one line each. A small panel holds 3 items, a tall panel 12. Next step: 45. Main risk: 150. To add or remove a panel: do not redraw. Start from the alt file: slide 2 has 4 panels, slide 3 has 6; this slide has 5 with one tall panel. Each panel is one group. To add an item, press Enter in the item list.'


def stress():
    c = placeholder(6)
    c["title"] = "Action title states the finding in one full sentence and runs on to a second line, as a long finding will do on a real page"
    c["source"] = "Source: add source, with the long form of a real line that names the filing, the model, the management call and the date, and states how the figures were adjusted and rounded for this page"
    heroes = ["Rs 1,250 to 1,500 Cr", "12.5%", "12.5% to 18.5%", "Rs 1,250 Cr", "11.5x to 14.5x", "Rs 1,250 to 1,500 Cr"]
    for i, (p, h) in enumerate(zip(c["panels"], heroes)):
        p.update(name="Longest heading runs across here", hero=h, hero_label="longest label", items=[f"{i + 1}.{k + 1}  Longest item line goes here with its detail" for k in range(3)])
    return c


# grid, inches
WEDGE = 0.46                  # wide end of each wedge
STAGE_Y = 1.06
GRID_X = L + WEDGE + G
GRID_B = FOOT_Y - G - WEDGE - G
NUM = 0.42
P = 0.14                      # padding inside every panel


def hero_pt(values, room):
    for pt in (HERO, MIDSIZE):
        if max(_width(v, pt, True) for v in values) <= room:
            return pt
    return HEAD


def axes(s, c):
    """Two wedges, wide where the axis is high, each with its heading set inside and the low end named at the thin tip."""
    vert = "{http://schemas.openxmlformats.org/drawingml/2006/main}bodyPr"
    # low end labels first: they sit on the page, clear of the wedge
    freeform(s, "Vertical axis wedge", [(L, STAGE_Y), (L + WEDGE, STAGE_Y), (L + WEDGE, GRID_B), (L + WEDGE - 0.04, GRID_B)], NAVY)

    y = FOOT_Y - G - WEDGE
    freeform(s, "Horizontal axis wedge", [(GRID_X, y), (R_, y), (R_, y + 0.04), (GRID_X, y + WEDGE)], NAVY)


def draw(s, c):
    cols, rows = c["cols"], c["rows"]
    ps = c["panels"]
    steps = ramp(len(ps))
    cw = (R_ - GRID_X - (cols - 1) * G) / cols
    rh = (GRID_B - STAGE_Y - (rows - 1) * G) / rows
    pt = hero_pt([p["hero"] for p in ps], cw - 2 * P)
    axes(s, c)
    for i, p in enumerate(ps):
        q = f"Panel {i + 1}"
        g = named(s.shapes.add_group_shape(), q)
        cc, rr, cs, rs = p["cell"]
        x = GRID_X + cc * (cw + G)
        y = STAGE_Y + rr * (rh + G)
        w = cs * cw + (cs - 1) * G
        h = rs * rh + (rs - 1) * G
        panel(g, f"{q} fill", x, y, w, h, steps[i])
        num = named(box(g, x + P, y + P, NUM, NUM, fill=WHITE, kind=MSO_SHAPE.OVAL), f"{q} number")
        words(num, [(str(i + 1), 1, True)], HEAD, NAVY)
        label(g, f"{q} heading", x + P + NUM + 0.1, y + P, w - 2 * P - NUM - 0.1, NUM, [(p["name"], 1, True)], HEAD, WHITE)
        hy = y + P + NUM
        hh = pt * 1.2 / 72 + 0.03
        label(g, f"{q} hero", x + P, hy, w - 2 * P, hh, [(p["hero"], 1, True)], pt, WHITE)
        label(g, f"{q} hero label", x + P, hy + hh - 0.03, w - 2 * P, 0.25, [(p["hero_label"], 1, False)], BODY, WHITE)
        ly = hy + hh + 0.22
        label(g, f"{q} items", x + P, ly, w - 2 * P, y + h - 0.02 - ly, [(t, 1, False) for t in p["items"]], BODY, WHITE, anchor=MSO_ANCHOR.TOP)
    if c.get("then"):
        foot(s, "Next step", L, 5.0, c["then"], PALEST, NAVY)
    if c.get("stop"):
        foot(s, "Main risk", L + 5.0 + G, R_ - L - 5.0 - G, c["stop"], RTINT, RED)
    pass
    finish(s, c)


def wedge_grid(s, d):
    draw(s, d["content"])


bs.STRUCTURES["wedge_grid"] = wedge_grid


def spec(c):
    return dict(structure="wedge_grid", tracker=c["tracker"], title=c["title"], no_source=True, content=c)


if __name__ == "__main__":
    bs.build(bs.clean([spec(CONTENT)]), "Template test", "Wedge grid", os.path.join(HERE, "wedge_grid.pptx"))
    bs.build(bs.clean([spec(placeholder(n)) for n in (4, 6)]), "Template test", "Wedge grid, 4 and 6 panels", os.path.join(HERE, "wedge_grid_alt.pptx"))
    bs.build(bs.clean([spec(stress())]), "Template test", "Wedge grid, stress test", os.path.join(HERE, "wedge_grid_stress.pptx"))
    for w in bs.STATE["warn"]:
        print(w)
    print("built")
