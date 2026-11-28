"""Flow map. Curved arrows, sized by flow, join labelled regions on a world map, with a hero number and named quotes beside it.
Form taken from a professional deck. All words live in CONTENT; draw() holds layout only.
Works for 3 to 5 regions. All editable PowerPoint: one named shape per country, each region and each flow is a named group."""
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

BOUNDS = (-130, -45, 150, 84)
SPOTS = [(-85, 40), (105, 44), (10, -2), (98, -24), (-72, -26)]
FLOWS = [(1, 0, 0.1, 3), (1, 2, 0.16, 2), (0, 2, -0.16, 1.5), (2, 3, -0.14, 1.5), (0, 4, 0.2, 1.5)]


def placeholder(n=4):
    return base(
        head="Heading for the map states what the arrows show",
        regions=[dict(name=f"Region {i + 1}", spot=SPOTS[i], value="XX% to XX%") for i in range(n)],
        flows=[dict(a=a, b=b, bend=k, weight=w, value="XX%") for a, b, k, w in FLOWS if a < n and b < n],
        hero=dict(number="Rs XX Cr", line="Heading states what this number means"),
        quotes=[dict(text="Short quote goes here, with enough words to run on over three lines of this panel, as a real one will", who="Role, type of company") for _ in range(2)],
    )


CONTENT = placeholder()
CONTENT["notes"] = (LIMITS + "Map heading: 60. Region name: 18. Flow value: 8. Hero line: 60. Quote: 110. Speaker: 36. "
                    "To add or remove a region: do not redraw. Start from the alt file: slide 2 has 3 regions, slide 3 has 5. Each region and each flow is one group; drag a region to move it. Arrow thickness is set by the weight of the flow.")


def stress():
    c = long_page(placeholder(5))
    for r in c["regions"]:
        r.update(name="Longest region name", value="Rs 1,250 to 1,500 Cr")
    c["hero"] = dict(number="Rs 1,250 to 1,500 Cr", line="Longest heading states what this number means here")
    for q in c["quotes"]:
        q.update(text="Longest quote goes here, with enough words to run on over three full lines of this panel, as a real one will do", who="Longest role, type of company")
    return c


SPLIT = L + 8.7
RX0 = SPLIT + G
MAP_W = 8.3
MAP_X = L + 0.2
MAP_Y = STAGE_Y + 0.46
K = MAP_W / (BOUNDS[2] - BOUNDS[0])
CAP_W, CAP_H = 2.1, 0.6


def at(spot):
    return MAP_X + (spot[0] - BOUNDS[0]) * K, MAP_Y + (BOUNDS[3] - spot[1]) * K


def curve(g, name, p, q, bend, weight):
    """A curved arrow from p to q, trimmed clear of both region labels. Returns its mid point."""
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = math.hypot(dx, dy)
    cx, cy = mx - dy * bend * 2, my + dx * bend * 2

    def b(t):
        return ((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * cx + t * t * q[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * cy + t * t * q[1])
    t0 = min(1.25 / d, 0.4)
    t1 = 1 - t0
    hw = weight * 0.022
    up, dn = [], []
    for i in range(31):
        t = t0 + (t1 - t0) * i / 30
        a, c2 = b(t), b(t + 0.01)
        ux, uy = c2[0] - a[0], c2[1] - a[1]
        u = math.hypot(ux, uy)
        nx, ny = -uy / u, ux / u
        up.append((a[0] + nx * hw, a[1] + ny * hw))
        dn.append((a[0] - nx * hw, a[1] - ny * hw))
    a, z = b(t1), b(t1 - 0.02)
    ux, uy = a[0] - z[0], a[1] - z[1]
    u = math.hypot(ux, uy)
    ux, uy = ux / u, uy / u
    hh = hw + 0.09
    tip = (a[0] + ux * 0.24, a[1] + uy * 0.24)
    freeform(g, name, up + [(a[0] - uy * hh, a[1] + ux * hh), tip, (a[0] + uy * hh, a[1] - ux * hh)] + dn[::-1], WHITE)
    return b(0.5)


def draw(s, c):
    H = STAGE_B - STAGE_Y
    panel(s, "Map panel", L, STAGE_Y, SPLIT - L, H, NAVY)
    panel(s, "Right panel", RX0, STAGE_Y, R_ - RX0, H, BLUE)
    world_map(s, MAP_X, MAP_Y, MAP_W, fill=BLUE, bounds=BOUNDS, line=NAVY)
    label(s, "Map heading", L + PAD, STAGE_Y + 0.08, SPLIT - L - 2 * PAD, 0.36, [(c["head"], 1, True)], HEAD, WHITE)
    regions = c["regions"]
    for i, f in enumerate(c["flows"]):
        q = f"Flow {i + 1}"
        g = named(s.shapes.add_group_shape(), q)
        m = curve(g, f"{q} arrow", at(regions[f["a"]]["spot"]), at(regions[f["b"]]["spot"]), f["bend"], f["weight"])
        tag = named(round_ends(box(g, m[0] - 0.33, m[1] - 0.34, 0.66, 0.28, fill=PALE, kind=MSO_SHAPE.ROUNDED_RECTANGLE)), f"{q} value")
        words(tag, [(f["value"], 1, False)], BODY, NAVY)
    for i, r in enumerate(regions):
        q = f"Region {i + 1}"
        x, y = at(r["spot"])
        g = named(s.shapes.add_group_shape(), q)
        cap = named(round_ends(box(g, x - CAP_W / 2, y - CAP_H / 2, CAP_W, CAP_H, fill=WHITE, kind=MSO_SHAPE.ROUNDED_RECTANGLE)), f"{q} label")
        words(cap, [(r["name"], 1, True, NAVY), (r["value"], 1, False, INK)], BODY, NAVY)

    x, w = RX0 + PAD, R_ - RX0 - 2 * PAD
    h = c["hero"]
    pt = size_for([h["number"]], w)
    label(s, "Hero number", x, STAGE_Y + 0.08, w, 0.62, [(h["number"], 1, True)], pt, WHITE)
    label(s, "Hero line", x, STAGE_Y + 0.7, w, 0.58, [(h["line"], 1, True)], HEAD, WHITE, anchor=MSO_ANCHOR.TOP)
    qs = c["quotes"]
    top = STAGE_Y + 1.34
    qh = (STAGE_B - 0.06 - top) / len(qs)
    for i, d in enumerate(qs):
        q = f"Quote {i + 1}"
        g = named(s.shapes.add_group_shape(), q)
        y = top + i * qh
        rule(g, f"{q} rule", x, y, x + w, y, PALE, 0.75)
        t = label(g, f"{q} text", x, y + 0.04, w, qh - 0.08, [(d["text"], 1, False, WHITE), (d["who"], 1, False, WHITE)], BODY, WHITE)
        for r in t.text_frame.paragraphs[0].runs:
            r.font.italic = True
    feet(s, c)
    pass
    finish(s, c)


if __name__ == "__main__":
    build_all("flow_map", draw, "Flow map", CONTENT, [placeholder(3), placeholder(5)], stress())
