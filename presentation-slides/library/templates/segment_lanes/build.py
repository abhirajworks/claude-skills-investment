"""Round items on two axes. Dashed capsules group them into lanes, and each lane leads to its takeaway.
Form taken from a professional deck. All words live in CONTENT; draw() holds layout only.
Works for 2 to 4 lanes of 1 to 4 items. All editable PowerPoint: each lane is one named group; its takeaway and leader are another."""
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

from pptx.oxml.ns import qn  # noqa: E402

ICONS = ["target", "users", "trending-up", "shield-check", "lightbulb", "globe", "store", "rocket", "gem", "compass", "handshake", "factory"]


def placeholder(counts=(3, 2, 3)):
    k = iter(ICONS * 2)
    n = iter(range(1, 20))
    heroes = iter(["XX%", "Rs XX Cr", "XXx", "XX%"])
    return base(
        y_axis="Vertical axis heading", x_axis="Horizontal axis heading",
        lanes=[dict(items=[dict(icon=next(k), name=f"Short item name {next(n)}", pos=round((j + 0.15 * (j % 2)) / m, 2)) for j in range(m)],
                    hero=next(heroes), body=("Short takeaway line goes here, with enough words to run on over a second line and into a third line of detail" if len(counts) < 4 else "Short takeaway line goes here, with enough words to run on to a second line")) for m in counts],
    )


CONTENT = placeholder()
CONTENT["notes"] = (LIMITS + "Axis heading: 26. Item name: 16, two lines. Each item sits at its own place on the horizontal axis: drag its circle, or set pos from 0 to 1 in CONTENT. Takeaway text: 90. "
                    "To add or remove a lane or an item: do not redraw. Start from the alt file: slide 2 has 2 lanes, slide 3 has 4. Each lane is one group, and each takeaway is one group with its leader. Lanes sit in order of the vertical axis.")


def stress():
    c = long_page(placeholder((4, 4, 3, 4)))
    for ln, h in zip(c["lanes"], ("Rs 1,250 to 1,500 Cr", "12.5% to 18.5%", "11.5x to 14.5x", "Rs 1,250 Cr")):
        ln.update(hero=h, body="Longest takeaway line runs to two full lines of this block, with XX%")
        for it in ln["items"]:
            it["name"] = "Longest item name"
    return c


PLOT_X = L + 0.62
CAP_R = 9.2
TK_X = 9.5
TK_W = R_ - G - TK_X
AXIS_Y = STAGE_B - 0.38
DISC = 0.56


def arrow_end(c):
    ln = c.line._get_or_add_ln()
    ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))
    return c


def draw(s, c):
    panel(s, "Stage", L, STAGE_Y, R_ - L, STAGE_B - STAGE_Y, PALEST)
    g = named(s.shapes.add_group_shape(), "Axes")
    arrow_end(rule(g, "Vertical axis", PLOT_X - 0.14, AXIS_Y, PLOT_X - 0.14, STAGE_Y + 0.12, BLUE, 1.5))
    arrow_end(rule(g, "Horizontal axis", PLOT_X - 0.14, AXIS_Y, CAP_R, AXIS_Y, BLUE, 1.5))
    t = label(g, "Vertical axis heading", L + 0.1, STAGE_Y + 0.14, 0.3, AXIS_Y - STAGE_Y - 0.2, [(c["y_axis"], 1, False)], BODY, INK, PP_ALIGN.RIGHT)
    t.text_frame._txBody.find(qn("a:bodyPr")).set("vert", "vert270")
    label(g, "Horizontal axis heading", CAP_R - 3.2, AXIS_Y + 0.05, 3.2, 0.28, [(c["x_axis"], 1, False)], BODY, INK, PP_ALIGN.RIGHT)

    lanes = c["lanes"]
    n = len(lanes)
    top = STAGE_Y + G
    lh = (AXIS_Y - 0.08 - top) / n
    ch = min(lh - 0.12, 1.0)
    pt = size_for([ln["hero"] for ln in lanes], TK_W - 2 * G, (MIDSIZE, HEAD))
    for i, ln in enumerate(lanes):
        q = f"Lane {i + 1}"
        g = named(s.shapes.add_group_shape(), q)
        y = top + i * lh
        mid = y + lh / 2
        cap = named(round_ends(box(g, PLOT_X, mid - ch / 2, CAP_R - PLOT_X, ch, line=BLUE, lw=1.25, dash=True, kind=MSO_SHAPE.ROUNDED_RECTANGLE)), f"{q} capsule")
        items = ln["items"]
        span = CAP_R - PLOT_X - 0.5 - DISC
        items = sorted(items, key=lambda d: d["pos"])            # pos runs 0 to 1 along the horizontal axis
        xs = [PLOT_X + 0.25 + d["pos"] * span for d in items] + [CAP_R - 0.1 + DISC]
        for k, it in enumerate(items):
            x = xs[k]
            room = min(xs[k + 1] - x, DISC + 1.5)
            oval(g, f"{q} item {k + 1} disc", x + DISC / 2, mid, DISC / 2, fill=BLUE)
            isz = DISC * 0.62
            icon_named(g, f"{q} item {k + 1} icon", it["icon"], x + (DISC - isz) / 2, mid - isz / 2, isz, WHITE, 1.5)
            label(g, f"{q} item {k + 1} name", x + DISC + 0.08, mid - 0.24, room - DISC - 0.14, 0.48, [(it["name"], 1, False)], BODY, INK)
        q = f"Takeaway {i + 1}"
        g = named(s.shapes.add_group_shape(), q)
        rule(g, f"{q} line", CAP_R, mid, TK_X, mid, BLUE)
        panel(g, f"{q} fill", TK_X, y + 0.02, TK_W, lh - 0.04 + (0.34 if False else 0), BLUE)
        oval(g, f"{q} dot", TK_X, mid, 0.06, fill=NAVY)
        label(g, f"{q} text", TK_X + G, y + 0.04, TK_W - 2 * G, lh - 0.08, [(ln["hero"], pt / BODY, True, WHITE), (ln["body"], 1, False, WHITE)], BODY, WHITE)
    feet(s, c)
    pass
    finish(s, c)


if __name__ == "__main__":
    build_all("segment_lanes", draw, "Segment lanes", CONTENT, [placeholder((3, 2)), placeholder((3, 2, 2, 3))], stress())
