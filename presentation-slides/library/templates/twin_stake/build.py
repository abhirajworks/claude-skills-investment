"""Two halves closing on one stake line. A question loop with its lists on the left; a ring of icons with their labels on the right.
Form taken from a professional deck. All words live in CONTENT; draw() holds layout only.
Works for 4 or 6 ring icons. All editable PowerPoint: each ring item and each question is one named group."""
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


ORD = ["one", "two", "three", "four", "five", "six"]
ICONS = ["sprout", "compass", "handshake", "gem", "lightbulb", "shield-check"]
Q = ["Question one here?", "Question two here?"]


def placeholder(n=4):
    pts = ["Short point goes here, on one line", "Short point goes here, on one line", "Short point goes here, on one line"]
    body = "Short support goes here, over two or three lines" if n == 4 else "Short support, in one line"
    return base(
        left="Left half heading",
        right="Right half heading",
        loop=dict(icon="users", questions=[dict(q=Q[i], head="List heading", points=pts) for i in range(2)]),
        ring=dict(hero="XX%", label="short label"),
        items=[dict(icon=ICONS[i], name=f"Heading {ORD[i]}", body=body) for i in range(n)],
        stake=dict(head="At stake heading", body=FOOT),
    )


CONTENT = placeholder()
CONTENT["notes"] = (LIMITS + "Half heading: 50. Question: 26. List heading: 28. List point: 36. Ring label: 12. Ring item heading: 18. Ring item support: 50 at 4 items, 26 at 6 items. Stake line: 170. "
                    "To change the ring: do not redraw. Start from the alt file: slide 2 has 4 ring items, slide 3 has 6. Each ring item is one group.")


def stress():
    c = long_page(placeholder(6))
    c["ring"] = dict(hero="Rs 1,250 to 1,500 Cr", label="longest")
    for q in c["loop"]["questions"]:
        q.update(q="Longest question here on two lines goes here?", head="Longest list heading here", points=["Longest point goes here on a line"] * 3)
    for it in c["items"]:
        it.update(name="Longest heading", body="Longest support here")
    return c


SPLIT = L + 5.6
RX0 = SPLIT + G
TOP = STAGE_Y + 0.48
CAP_W, CAP_H = 2.5, 0.66
LCX = L + PAD + CAP_W / 2
LIST_X = LCX + CAP_W / 2 + 0.3
RING_HALF = 1.05
DISC = 0.4


def arc_arrow(s, name, cx, cy, rx, ry, a0, a1, fill, w=0.11):
    def p(a, off):
        t = math.radians(a)
        return (cx + (rx + off) * math.cos(t), cy + (ry + off) * math.sin(t))
    n = 30
    steps = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    tip = a1 + 9 * (1 if a1 > a0 else -1)
    pts = [p(a, w / 2) for a in steps] + [p(a1, 0.16), p(tip, 0), p(a1, -0.16)] + [p(a, -w / 2) for a in reversed(steps)]
    return freeform(s, name, pts, fill)


def draw(s, c):
    H = STAGE_B - STAGE_Y
    panel(s, "Left panel", L, STAGE_Y, SPLIT - L, H, NAVY)
    panel(s, "Right panel", RX0, STAGE_Y, R_ - RX0, H, BLUE)
    label(s, "Left heading", L + PAD, STAGE_Y + 0.08, SPLIT - L - 2 * PAD, 0.36, [(c["left"], 1, True)], HEAD, WHITE)
    label(s, "Right heading", RX0 + PAD, STAGE_Y + 0.08, R_ - RX0 - 2 * PAD, 0.36, [(c["right"], 1, True)], HEAD, WHITE)

    # the loop
    y1, y2 = TOP + 0.34, STAGE_B - 0.46
    cy = (y1 + y2) / 2
    ry = (y2 - y1) / 2
    arc_arrow(s, "Loop arrow right", LCX, cy, 1.15, ry, -52, 42, PALE)
    arc_arrow(s, "Loop arrow left", LCX, cy, 1.15, ry, 128, 222, PALE)
    lp = c["loop"]
    oval(s, "Loop centre", LCX, cy, 0.44, fill=WHITE)
    icon_named(s, "Loop centre icon", lp["icon"], LCX - 0.25, cy - 0.25, 0.5, NAVY)
    for i, (q, y) in enumerate(zip(lp["questions"], (y1, y2))):
        n = f"Question {i + 1}"
        g = named(s.shapes.add_group_shape(), n)
        rule(g, f"{n} line", LCX + CAP_W / 2, y, LIST_X - 0.1, y, PALE)
        cap = named(round_ends(box(g, LCX - CAP_W / 2, y - CAP_H / 2, CAP_W, CAP_H, fill=WHITE, kind=MSO_SHAPE.ROUNDED_RECTANGLE)), f"{n} text")
        cap.text_frame.margin_left = cap.text_frame.margin_right = Inches(0.12)
        words(cap, [(q["q"], 1, True)], BODY, NAVY)
        cap.text_frame.margin_left = cap.text_frame.margin_right = Inches(0.14)
        ly = TOP + i * (STAGE_B - TOP) / 2
        lh = (STAGE_B - TOP) / 2 - 0.06
        rule(g, f"{n} edge", LIST_X - 0.1, ly + 0.04, LIST_X - 0.1, ly + lh, PALE)
        label(g, f"{n} list", LIST_X, ly, SPLIT - PAD - LIST_X, lh, [(q["head"], 1, True, WHITE)] + [(t, 1, False, WHITE) for t in q["points"]], BODY, WHITE)

    # the ring: items in two columns, joined by one rounded ring
    items = c["items"]
    k = (len(items) + 1) // 2
    cx = (RX0 + R_) / 2
    top, bot = TOP + 0.46, STAGE_B - 0.5
    step = (bot - top) / (k - 1)
    ring = named(box(s, cx - RING_HALF, top, 2 * RING_HALF, bot - top, line=WHITE, lw=3, kind=MSO_SHAPE.ROUNDED_RECTANGLE), "Ring")
    ring.adjustments[0] = 0.25
    r = c["ring"]
    pt = size_for([r["hero"]], 1.1)
    label(s, "Ring number", cx - 0.6, (top + bot) / 2 - 0.55, 1.2, 1.1, [(r["hero"], pt / BODY, True, WHITE), (r["label"], 1, False, WHITE)], BODY, WHITE, PP_ALIGN.CENTER)
    tw = cx - RING_HALF - DISC - 0.1 - RX0 - PAD
    rows = (step if k > 1 else 2) - 0.02
    for i, it in enumerate(items):
        q = f"Ring item {i + 1}"
        g = named(s.shapes.add_group_shape(), q)
        left = i % 2 == 0
        y = top + (i // 2) * step
        x = cx - RING_HALF if left else cx + RING_HALF
        oval(g, f"{q} disc", x, y, DISC, fill=WHITE)
        icon_named(g, f"{q} icon", it["icon"], x - 0.24, y - 0.24, 0.48, NAVY)
        tx = RX0 + PAD if left else x + DISC + 0.1
        h = min(rows, 1.3)
        label(g, f"{q} text", tx, y - h / 2, tw, h, [(it["name"], HEAD / BODY, True, WHITE), (it["body"], 1, False, WHITE)], BODY, WHITE, PP_ALIGN.RIGHT if left else PP_ALIGN.LEFT)

    foot(s, "At stake", L, R_ - L, c["stake"], PALEST, NAVY)
    pass
    finish(s, c)


if __name__ == "__main__":
    build_all("twin_stake", draw, "Twin stake", CONTENT, [placeholder(4), placeholder(6)], stress())
