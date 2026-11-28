"""People on a map. Regions marked by rings on a world map, each joined to a panel of people shown as initials in rings.
Form taken from a professional deck. Initials replace photos. All words live in CONTENT; draw() holds layout only.
Any count per panel up to its limit. All editable PowerPoint: one named shape per country; each person is one group."""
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


STAGE_Y = 1.06
STAGE_B = FOOT_Y - G
PAD = 0.2
LONG_TITLE = "Action title states the finding in one full sentence and runs on to a second line, as a long finding will do on a real page"
LONG_SOURCE = "Source: add source, with the long form of a real line that names the filing, the model, the management call and the date, and states how the figures were adjusted and rounded for this page"
LINE = "Short supporting line goes here, with enough words to run on to a second line"
FOOT = "Short supporting line goes here, long enough to run across two full lines, with XX% and Rs XX Cr as the key numbers, so the page reads as filled"
LIMITS = "Limits, in characters. Title: up to 95, two lines at most. Source: up to 190, one line. Numbers: up to 22, for example Rs 1,250 to 1,500 Cr; numbers of one kind share one size. Next step: 45. Main risk: 150. "


def size_for(values, room, sizes=(HERO, MIDSIZE, HEAD)):
    """The largest kit size at which the longest value fits its slot."""
    for pt in sizes:
        if max(_width(v, pt, True) for v in values) <= room:
            return pt
    return sizes[-1]


def feet(s, c):
    if c.get("then"):
        foot(s, "Next step", L, 5.0, c["then"], PALEST, NAVY)
    if c.get("stop"):
        foot(s, "Main risk", L + 5.0 + G, R_ - L - 5.0 - G, c["stop"], RTINT, RED)


def base(**kw):
    d = dict(tracker="TEMPLATE TEST", title="Action title states the finding in one full sentence", source="Source: add source",
             then=dict(head="Next step heading", body="Short supporting line goes here with XX%"), stop=dict(head="Main risk heading", body=FOOT))
    d.update(kw)
    return d


def long_page(c):
    c["title"], c["source"] = LONG_TITLE, LONG_SOURCE
    return c


def build_all(name, draw, label_text, main, alts, long):
    def fn(s, d):
        draw(s, d["content"])
    bs.STRUCTURES[name] = fn

    def spec(c):
        return dict(structure=name, tracker=c["tracker"], title=c["title"], no_source=True, content=c)
    bs.build(bs.clean([spec(main)]), "Template test", label_text, os.path.join(HERE, f"{name}.pptx"))
    bs.build(bs.clean([spec(c) for c in alts]), "Template test", f"{label_text}, other counts", os.path.join(HERE, f"{name}_alt.pptx"))
    bs.build(bs.clean([spec(long)]), "Template test", f"{label_text}, stress test", os.path.join(HERE, f"{name}_stress.pptx"))
    for w in bs.STATE["warn"]:
        print(w)
    print("built")

from maps import world_map  # noqa: E402

BOUNDS = (-130, -45, 150, 72)
US = ["United States of America", "Canada"]
EU = ["France", "Germany", "Italy", "Spain", "United Kingdom", "Poland", "Sweden", "Norway"]
AS = ["India", "China", "Japan", "Australia", "Indonesia"]


def people(n):
    return [dict(initials="XX", name="First Last", role="Short role here") for _ in range(n)]


def placeholder(a=5, b=8, d=3):
    return base(
        regions=[dict(name="Region 1", spot=(-100, 42), countries=US, head="Heading for region one", people=people(a)),
                 dict(name="Region 2", spot=(12, 48), countries=EU, head="Heading for region two", people=people(b)),
                 dict(name="Region 3", spot=(100, 28), countries=AS, head="Heading for region three", people=people(d))],
    )


CONTENT = placeholder()
CONTENT["notes"] = (LIMITS + "Region ring: 9. Panel heading: 30. Initials: 3. Name: 18. Role: 20. The left panel holds 6 people, the right panel 5, the top panel 10. "
                    "To add or remove a person: do not redraw. Start from the alt file: slide 2 has 3, 4 and 2 people, slide 3 has 6, 10 and 5. Each person is one group, so copy or delete it. To mark another country, change its fill on the map.")


def stress():
    c = long_page(placeholder(6, 10, 5))
    for r in c["regions"]:
        r["head"] = "Longest heading for this region"
        for p in r["people"]:
            p.update(initials="XXX", name="Longest First Last", role="Longest role here")
    return c


SIDE = 2.75
TOP_H = 1.62
Y0 = STAGE_Y + TOP_H + G
MAP_X = L + SIDE + 2 * G
MAP_W = R_ - SIDE - 2 * G - MAP_X
K = MAP_W / (BOUNDS[2] - BOUNDS[0])
RING = 0.42
D = 0.46


def person(s, q, x, y, w, p):
    g = named(s.shapes.add_group_shape(), q)
    r = oval(g, f"{q} ring", x + D / 2, y, D / 2, fill=WHITE)
    words(r, [(p["initials"], 1, False)], BODY, NAVY)
    label(g, f"{q} name", x + D + 0.08, y - 0.23, w - D - 0.1, 0.46, [(p["name"], 1, False, WHITE), (p["role"], 1, False, WHITE)], BODY, WHITE)


def column(s, name, x, y, h, d):
    panel(s, f"{name} panel", x, y, SIDE, h, BLUE)
    label(s, f"{name} heading", x + G, y + 0.05, SIDE - 2 * G, 0.34, [(d["head"], 1, True)], BODY, WHITE)
    ps = d["people"]
    t = y + 0.4
    rh = (y + h - 0.04 - t) / max(len(ps), 3)
    for i, p in enumerate(ps):
        person(s, f"{name} person {i + 1}", x + G, t + (i + 0.5) * rh, SIDE - 2 * G, p)


def draw(s, c):
    a, b, d = c["regions"]
    panel(s, "Stage", L + SIDE + G, Y0, R_ - 2 * SIDE - L - 2 * G, STAGE_B - Y0, NAVY)
    hi = {n: PALE for r in c["regions"] for n in r["countries"]}
    my = Y0 + 0.08
    world_map(s, MAP_X, my, MAP_W, fill=BLUE, highlight=hi, bounds=BOUNDS, line=NAVY)
    column(s, "Region 1", L, STAGE_Y, STAGE_B - STAGE_Y, a)
    column(s, "Region 3", R_ - SIDE, Y0, STAGE_B - Y0, d)

    tx = L + SIDE + G
    tw = R_ - tx
    panel(s, "Region 2 panel", tx, STAGE_Y, tw, TOP_H, BLUE)
    label(s, "Region 2 heading", tx + G, STAGE_Y + 0.05, tw - 2 * G, 0.34, [(b["head"], 1, True)], BODY, WHITE)
    ps = b["people"]
    per = max((len(ps) + 1) // 2, 3)
    cw = (tw - 2 * G) / per
    for i, p in enumerate(ps):
        person(s, f"Region 2 person {i + 1}", tx + G + (i % per) * cw, STAGE_Y + 0.68 + (i // per) * 0.56, cw, p)

    for i, r in enumerate(c["regions"]):
        q = f"Region {i + 1} marker"
        g = named(s.shapes.add_group_shape(), q)
        x = MAP_X + (r["spot"][0] - BOUNDS[0]) * K
        y = my + (BOUNDS[3] - r["spot"][1]) * K
        if i == 0:
            rule(g, f"{q} leader", L + SIDE, y, x, y, WHITE)
        elif i == 1:
            rule(g, f"{q} leader", x, STAGE_Y + TOP_H, x, y, WHITE)
        else:
            rule(g, f"{q} leader", x, y, R_ - SIDE, y, WHITE)
        ring = oval(g, f"{q} ring", x, y, RING, fill=WHITE, line=NAVY, lw=1.5)
        words(ring, [(r["name"], 1, True)], BODY, NAVY)
    feet(s, c)
    pass
    finish(s, c)


if __name__ == "__main__":
    build_all("people_map", draw, "People map", CONTENT, [placeholder(3, 4, 2), placeholder(6, 10, 5)], stress())
