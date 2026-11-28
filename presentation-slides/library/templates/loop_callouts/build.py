"""Two nodes joined by curved arrows round a centre word, each node led to a block of numbered findings.
Form taken from a professional deck. All words live in CONTENT; draw() holds layout only.
Works for 2 or 3 findings per block. All editable PowerPoint: each block is one named group with its leader."""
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



def placeholder(a=2, b=2):
    pts = ["Short point goes here", "Short point goes here", "Short point goes here"]
    k = iter(range(1, 9))

    def finding(i):
        return dict(lead="Lead words go here", body="Short supporting line goes here, with enough words to run on across a full second line of detail" if max(a, b) < 3 else "Short supporting line goes here, on one line")
    return base(
        top="Node heading one", bottom="Node heading two",
        centre=dict(word="Centre word", hero="XX%", label="short label"),
        left=pts, right=pts,
        blocks=[dict(name="Block heading one", hero="XX%", findings=[finding(next(k)) for _ in range(a)]),
                dict(name="Block heading two", hero="Rs XX Cr", findings=[finding(next(k)) for _ in range(b)])],
    )


CONTENT = placeholder()
CONTENT["notes"] = (LIMITS + "Node heading: 26. Centre word: 14. Side point: 24, three each side. Block heading: 30. Finding lead: 50. Finding support: 85 with two findings in a block, 50 with three. "
                    "To add or remove a finding: do not redraw. Start from the alt file: slide 2 has 2 and 3 findings, slide 3 has 3 and 3. Each block is one group with its leader. Finding numbers run on across the blocks.")


def stress():
    c = long_page(placeholder())
    c.update(top="Longest node heading here", bottom="Longest node heading here", left=["Longest point goes here"] * 3, right=["Longest point goes here"] * 3)
    c["centre"] = dict(word="Longest word", hero="Rs 1,250 to 1,500 Cr", label="longest label")
    for b, h in zip(c["blocks"], ("Rs 1,250 to 1,500 Cr", "12.5% to 18.5%")):
        b.update(name="Longest heading for this block", hero=h)
        for f in b["findings"]:
            f.update(lead="Longest lead words go here", body="Longest supporting line runs to the full two lines of this block, with XX% and Rs XX Cr")
    return c


RX, RY = 2.9, 1.9
CX = L + PAD + RX
CY = (STAGE_Y + STAGE_B) / 2
NODE_W, NODE_H = 2.5, 0.6
BX = CX + RX + 0.35
NUM = 0.34


def arc_arrow(s, name, a0, a1, fill, w=0.13):
    """A thick curved arrow along the loop, from angle a0 to a1 in degrees."""
    def p(a, off):
        t = math.radians(a)
        return (CX + (RX + off) * math.cos(t), CY + (RY + off) * math.sin(t))
    n = 30
    steps = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    tip = a1 + 7 * (1 if a1 > a0 else -1)
    pts = [p(a, w / 2) for a in steps] + [p(a1, 0.19), p(tip, 0), p(a1, -0.19)] + [p(a, -w / 2) for a in reversed(steps)]
    return freeform(s, name, pts, fill)


def block(s, name, y, h, d, first, ly, pt):
    g = named(s.shapes.add_group_shape(), name)
    rule(g, f"{name} line", CX + NODE_W / 2, ly, BX, ly, PALE)
    panel(g, f"{name} fill", BX, y, R_ - G - BX, h, BLUE)
    w = R_ - G - BX - 2 * G
    x = BX + G
    label(g, f"{name} heading", x, y + 0.06, w - 2.9, 0.36, [(d["name"], 1, True)], HEAD, WHITE)
    label(g, f"{name} number", x + w - 2.8, y + 0.02, 2.8, 0.44, [(d["hero"], 1, True)], pt, WHITE, PP_ALIGN.RIGHT)
    fs = d["findings"]
    top = y + 0.46
    fh = (y + h - 0.06 - top) / len(fs)
    for i, f in enumerate(fs):
        q = f"{name} finding {i + 1}"
        fy = top + i * fh
        num = named(box(g, x, fy + (fh - NUM) / 2, NUM, NUM, fill=WHITE, kind=MSO_SHAPE.OVAL), f"{q} number")
        words(num, [(str(first + i), 1, True)], BODY, NAVY)
        label(g, f"{q} text", x + NUM + G, fy, w - NUM - G, fh, [(f["lead"], 1, True, WHITE), (f["body"], 1, False, WHITE)], BODY, WHITE)


def draw(s, c):
    panel(s, "Stage", L, STAGE_Y, R_ - L, STAGE_B - STAGE_Y, NAVY)
    for name, y, t in (("Node one", CY - RY, c["top"]), ("Node two", CY + RY, c["bottom"])):
        n = named(round_ends(box(s, CX - NODE_W / 2, y - NODE_H / 2, NODE_W, NODE_H, fill=WHITE, kind=MSO_SHAPE.ROUNDED_RECTANGLE)), name)
        words(n, [(t, 1, True)], HEAD, NAVY)
    ce = c["centre"]
    pt = size_for([ce["hero"]], 1.4)
    label(s, "Centre word", CX - 0.85, CY - 0.72, 1.7, 0.42, [(ce["word"], 1, True)], HEAD, WHITE, PP_ALIGN.CENTER)
    label(s, "Centre number", CX - 0.75, CY - 0.32, 1.5, 1.02, [(ce["hero"], pt / BODY, True, WHITE), (ce["label"], 1, False, WHITE)], BODY, WHITE, PP_ALIGN.CENTER)
    label(s, "Left points", CX - 2.6, CY - 0.72, 1.7, 1.44, [(t, 1, False) for t in c["left"]], BODY, WHITE, PP_ALIGN.RIGHT)
    label(s, "Right points", CX + 0.9, CY - 0.72, 1.7, 1.44, [(t, 1, False) for t in c["right"]], BODY, WHITE)
    arc_arrow(s, "Arrow right", -62, 56, PALE)
    arc_arrow(s, "Arrow left", 118, 236, PALE)
    H = (STAGE_B - STAGE_Y - 3 * G) / 2
    a, b = c["blocks"]
    pt = size_for([a["hero"], b["hero"]], 2.8, (MIDSIZE, HEAD))
    block(s, "Block 1", STAGE_Y + G, H, a, 1, CY - RY, pt)
    block(s, "Block 2", STAGE_Y + 2 * G + H, H, b, 1 + len(a["findings"]), CY + RY, pt)
    feet(s, c)
    pass
    finish(s, c)


if __name__ == "__main__":
    build_all("loop_callouts", draw, "Loop with callouts", CONTENT, [placeholder(2, 3), placeholder(3, 3)], stress())
