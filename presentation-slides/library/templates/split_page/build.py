"""A split page. Two fields meet at a seam, a white bridge shape sits across it, and text columns mirror each other from the seam outward.
Form taken from a professional deck. The reference's white half is blue here, because pale pages were rejected.
All words live in CONTENT; draw() holds layout only. Works for 3 to 5 rows. All editable PowerPoint: each row pair is one named group."""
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



def placeholder(n=4):
    return base(
        left="Heading for the from side",
        right="Heading for the to side",
        bridge=dict(from_icon="users", to_icon="rocket", hero="XX%", label="short label goes here"),
        rows=[dict(left_lead="Lead words go here", left=LINE, right_lead="Lead words go here", right=LINE) for i in range(n)],
    )


CONTENT = placeholder()
CONTENT["notes"] = (LIMITS + "Side heading: 40. Lead words: 45. Support: 95 at 4 rows or fewer, 70 at 5 rows. Bridge label: 26. "
                    "To add or remove a row: do not redraw. Start from the alt file: slide 2 has 3 rows, slide 3 has 5. Each row is one group holding its left and right text, so the two sides stay level.")


def stress():
    c = long_page(placeholder(5))
    c["bridge"].update(hero="Rs 1,250 to 1,500 Cr", label="longest short label here")
    for r in c["rows"]:
        r.update(left_lead="Longest lead words go here", right_lead="Longest lead words go here",
                 left="Longest supporting line runs to two full lines, with XX% and Rs XX Cr", right="Longest supporting line runs to two full lines, with XX% and Rs XX Cr")
    return c


SEAM = (L + R_) / 2
BW, BH = 3.7, 2.7            # bridge
COL = SEAM - BW / 2 - 0.16 - L - PAD
RAD = 0.12


def right_field(s):
    """The right half of the stage, square at the seam and round at the outer corners."""
    t, b = STAGE_Y, STAGE_B
    pts = [(SEAM, t), (R_ - RAD, t)]
    pts += [(R_ - RAD + RAD * math.sin(a * math.pi / 16), t + RAD - RAD * math.cos(a * math.pi / 16)) for a in range(1, 9)]
    pts += [(R_ - RAD + RAD * math.cos(a * math.pi / 16), b - RAD + RAD * math.sin(a * math.pi / 16)) for a in range(0, 9)]
    pts += [(SEAM, b)]
    return freeform(s, "Right field", pts, NAVY)


def draw(s, c):
    panel(s, "Left field", L, STAGE_Y, SEAM - L + 0.3, STAGE_B - STAGE_Y, BLUE)
    right_field(s)
    lx, rx = L + PAD, R_ - PAD - COL
    label(s, "Left heading", lx, STAGE_Y + 0.08, COL, 0.36, [(c["left"], 1, True)], HEAD, WHITE, PP_ALIGN.RIGHT)
    label(s, "Right heading", rx, STAGE_Y + 0.08, COL, 0.36, [(c["right"], 1, True)], HEAD, WHITE)
    rows = c["rows"]
    top = STAGE_Y + 0.48
    rh = (STAGE_B - 0.08 - top) / len(rows)
    for i, r in enumerate(rows):
        q = f"Row {i + 1}"
        g = named(s.shapes.add_group_shape(), q)
        y = top + i * rh
        rule(g, f"{q} left rule", lx, y, lx + COL, y, PALE, 0.75)
        rule(g, f"{q} right rule", rx, y, rx + COL, y, PALE, 0.75)
        label(g, f"{q} left", lx, y + 0.02, COL, rh - 0.04, [(r["left_lead"], 1, True, WHITE), (r["left"], 1, False, WHITE)], BODY, WHITE, PP_ALIGN.RIGHT)
        label(g, f"{q} right", rx, y + 0.02, COL, rh - 0.04, [(r["right_lead"], 1, True, WHITE), (r["right"], 1, False, WHITE)], BODY, WHITE)

    # the bridge: from, a run of chevrons, to, and the number that measures the move
    b = c["bridge"]
    g = named(s.shapes.add_group_shape(), "Bridge")
    cy = (STAGE_Y + STAGE_B) / 2
    named(box(g, SEAM - BW / 2, cy - BH / 2, BW, BH, fill=WHITE, kind=MSO_SHAPE.OVAL), "Bridge shape")
    isz = 0.76
    icon_named(g, "Bridge from icon", b["from_icon"], SEAM - 1.18, cy - 0.74, isz, NAVY, 2)
    icon_named(g, "Bridge to icon", b["to_icon"], SEAM + 0.42, cy - 0.74, isz, NAVY, 2)
    for k in range(3):
        named(box(g, SEAM - 0.3 + k * 0.2, cy - 0.5, 0.2, 0.28, fill=BLUE, kind=MSO_SHAPE.CHEVRON), f"Bridge chevron {k + 1}")
    pt = size_for([b["hero"]], 2.9)
    label(g, "Bridge number", SEAM - 1.5, cy + 0.08, 3.0, 0.9, [(b["hero"], pt / BODY, True, NAVY), (b["label"], 1, False, INK)], BODY, NAVY, PP_ALIGN.CENTER)
    feet(s, c)
    pass
    finish(s, c)


if __name__ == "__main__":
    build_all("split_page", draw, "Split page", CONTENT, [placeholder(3), placeholder(5)], stress())
