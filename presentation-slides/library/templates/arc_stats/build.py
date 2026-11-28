"""Sweeping arcs from a big statement. Stepped arc bands sweep out of a statement on the left; each band lands by a level line on a row
with a heading, a ringed number and comparisons. Form taken from a professional deck.
All words live in CONTENT; draw() holds layout only. Works for 3 to 6 rows. All editable PowerPoint: each row is one named group."""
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


ORD = ["one", "two", "three", "four", "five", "six"]
RINGS = ["XX%", "XXx", "XX%", "XX%", "XXx", "XX%"]
FOOT = "Short supporting line goes here, long enough to run across two full lines, with XX% and Rs XX Cr as the key numbers, so the page reads as filled"


def placeholder(n=5):
    return dict(
        tracker="TEMPLATE TEST",
        title="Action title states the finding in one full sentence",
        source="Source: add source",
        statement=dict(big="Big statement heading", body="Short supporting statement goes here, with enough words to run on over four or five lines of this column and set up every row"),
        rows=[dict(name=f"Heading {ORD[i]}", ring=RINGS[i], lead=f"Lead line for heading {ORD[i]} goes here", points=["vs XX% first comparison group", "vs XX% second comparison group"]) for i in range(n)],
        then=dict(head="Next step heading", body="Short supporting line goes here with XX%"),
        stop=dict(head="Main risk heading", body=FOOT),
    )


CONTENT = placeholder()
CONTENT["notes"] = 'Limits, in characters. Title: up to 95 characters, two lines at most. Source: up to 190 characters, one line. Statement heading: 34. Statement text: 130. Row heading: 28, two lines. Ring number: 22, for example Rs 1,250 to 1,500 Cr, which wraps to two lines at 16 pt. Lead line: 70. Each comparison: 55. Next step: 45. Main risk: 150. To add or remove a row: do not redraw, because each row lands on its own arc. Start from the alt file: slide 2 has 3 rows, slide 3 has 4, slide 4 has 6. Each row is one group with its line.'


def stress():
    c = placeholder(6)
    c["title"] = "Action title states the finding in one full sentence and runs on to a second line, as a long finding will do on a real page"
    c["source"] = "Source: add source, with the long form of a real line that names the filing, the model, the management call and the date, and states how the figures were adjusted and rounded for this page"
    c["statement"] = dict(big="Longest big statement heading here", body="Longest supporting statement goes here, with enough words to run on over five full lines of this column and set up every row")
    rings = ["Rs 1,250 to 1,500 Cr", "12.5%", "12.5% to 18.5%", "Rs 1,250 Cr", "11.5x to 14.5x", "12.5%"]
    for r, v in zip(c["rows"], rings):
        r.update(name="Longest heading in two lines", ring=v, lead="Longest lead line runs across the full width of this column here",
                 points=["vs 12.5% longest first comparison group goes here", "vs 18.5% longest second comparison group goes here"])
    return c


# grid, inches
STAGE_Y = 1.06
STAGE_B = FOOT_Y - G
PAD = 0.2
X0 = L - 1.4                  # centre of the arcs, off to the left of the page
R0 = 4.45                      # statement edge
BAND = 0.12
RAD = 0.12                    # corner of the stage
NAME_X = 4.95
NAME_W = 1.72
RING_W = 1.5
TEXT_X = NAME_X + NAME_W + G + RING_W + G
ROW_PAD = 0.1


def segment(s, name, r, cy, fill):
    """The part of the stage left of an arc, with the stage's own rounded corners."""
    top, bot = STAGE_Y, STAGE_B
    dx = math.sqrt(r * r - (cy - top) ** 2)
    a = math.asin((top - cy) / r)
    pts = [(L + RAD - RAD * math.cos(t * math.pi / 16), top + RAD - RAD * math.sin(t * math.pi / 16)) for t in range(0, 9)]
    pts += [(X0 + r * math.cos(a - 2 * a * i / 48), cy + r * math.sin(a - 2 * a * i / 48)) for i in range(49)]
    pts += [(L + RAD - RAD * math.sin(t * math.pi / 16), bot - RAD + RAD * math.cos(t * math.pi / 16)) for t in range(0, 9)]
    return freeform(s, name, pts, fill)


def ring_pt(values):
    return MIDSIZE if max(_width(v, MIDSIZE, True) for v in values) <= RING_W - 0.3 else HEAD


def draw(s, c):
    rows = c["rows"]
    n = len(rows)
    panel(s, "Stage", L, STAGE_Y, R_ - L, STAGE_B - STAGE_Y, NAVY)
    cy = (STAGE_Y + STAGE_B) / 2
    # arc bands: outermost first, pale at the rim, deepening to the statement
    tones = [mix(MID, PALE, i / max(n - 1, 1)) for i in range(n)]
    for i in reversed(range(n)):
        segment(s, f"Arc {i + 1}", R0 + (i + 1) * BAND, cy, tones[i])
    segment(s, "Statement field", R0, cy, BLUE)

    st = c["statement"]
    sw = X0 + math.sqrt(R0 ** 2 - (cy - STAGE_Y) ** 2) - L - PAD - 0.1
    label(s, "Statement heading", L + PAD, cy - 1.75, sw, 1.62, [(st["big"], 1, True)], HERO, WHITE, anchor=MSO_ANCHOR.BOTTOM)
    label(s, "Statement text", L + PAD, cy - 0.06, sw, 1.5, [(st["body"], 1, False)], HEAD, WHITE, anchor=MSO_ANCHOR.TOP)

    # rows: one level line from each band to its row
    top = STAGE_Y + ROW_PAD
    rh = (STAGE_B - STAGE_Y - 2 * ROW_PAD) / n
    pt = ring_pt([r["ring"] for r in rows])
    d = min(0.86, rh - 0.1)
    for i, r in enumerate(rows):
        q = f"Row {i + 1}"
        g = named(s.shapes.add_group_shape(), q)
        y = top + i * rh
        mid = y + rh / 2
        ax = X0 + math.sqrt((R0 + (i + 1) * BAND) ** 2 - (mid - cy) ** 2)
        rule(g, f"{q} line", ax, mid, NAME_X - 0.1, mid, PALE)
        oval(g, f"{q} landing", ax, mid, 0.06, fill=WHITE)
        if i:
            rule(g, f"{q} rule", NAME_X, y, R_ - PAD, y, "4A7087", 0.75)
        label(g, f"{q} heading", NAME_X, y + 0.02, NAME_W, rh - 0.04, [(r["name"], 1, True)], HEAD, WHITE)
        rx = NAME_X + NAME_W + G
        ring = round_ends(named(box(g, rx, mid - d / 2, RING_W, d, fill=WHITE, kind=MSO_SHAPE.ROUNDED_RECTANGLE), f"{q} number"))
        words(ring, [(r["ring"], 1, True)], pt, NAVY)
        label(g, f"{q} text", TEXT_X, y + 0.02, R_ - PAD - TEXT_X, rh - 0.04, [(r["lead"], 1, False)] + [(t, 1, False) for t in r["points"]], BODY, WHITE)

    if c.get("then"):
        foot(s, "Next step", L, 5.0, c["then"], PALEST, NAVY)
    if c.get("stop"):
        foot(s, "Main risk", L + 5.0 + G, R_ - L - 5.0 - G, c["stop"], RTINT, RED)
    pass
    finish(s, c)


def arc_stats(s, d):
    draw(s, d["content"])


bs.STRUCTURES["arc_stats"] = arc_stats


def spec(c):
    return dict(structure="arc_stats", tracker=c["tracker"], title=c["title"], no_source=True, content=c)


if __name__ == "__main__":
    bs.build(bs.clean([spec(CONTENT)]), "Template test", "Arc stats", os.path.join(HERE, "arc_stats.pptx"))
    bs.build(bs.clean([spec(placeholder(n)) for n in (3, 4, 6)]), "Template test", "Arc stats, 3, 4 and 6 rows", os.path.join(HERE, "arc_stats_alt.pptx"))
    bs.build(bs.clean([spec(stress())]), "Template test", "Arc stats, stress test", os.path.join(HERE, "arc_stats_stress.pptx"))
    for w in bs.STATE["warn"]:
        print(w)
    print("built")
