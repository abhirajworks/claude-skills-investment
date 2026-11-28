"""Overlapping circles with callouts. Two or three circles on a navy panel, overlaps in a deeper colour, each circle joined by a line
to a text block. The shared centre holds the hero number and its own block. Form taken from a professional deck.
All words live in CONTENT; draw() holds layout only. All editable PowerPoint: every overlap is a native freeform."""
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

ORDINALS = ["one", "two", "three"]
ICONS = ["compass", "handshake", "graduation-cap"]
HEROES = ["Rs XX Cr", "XXx", "XX%"]
BODY_LINE = "Short supporting line goes here, with enough words to run on to a second line and into a third line of detail"
FOOT = "Short supporting line goes here, long enough to run across two full lines, with XX% and Rs XX Cr as the key numbers, so the page reads as filled"


def placeholder(n=3):
    return dict(
        tracker="TEMPLATE TEST",
        title="Action title states the finding in one full sentence",
        source="Source: add source",
        circles=[dict(icon=ICONS[i], short=f"Circle {ORDINALS[i]}", name=f"Heading {ORDINALS[i]}", hero=HEROES[i], hero_label="short label goes here", body=BODY_LINE) for i in range(n)],
        centre=dict(hero="XX%", hero_label="short label", name="Heading for the centre", body=BODY_LINE, big="XX%", big_label="short label goes here"),
        then=dict(head="Next step heading", body="Short supporting line goes here with XX%"),
        stop=dict(head="Main risk heading", body=FOOT),
    )


CONTENT = placeholder()
CONTENT["notes"] = 'Limits, in characters. Title: up to 95 characters, two lines at most. Source: up to 190 characters, one line. Name in a circle: 22. Block heading: 30. Block number: 22, for example Rs 1,250 to 1,500 Cr. Block label: 35. Block text: 130. Centre number: 22, it wraps to two lines at 16 pt when long. Centre label: 12. Next step: 45. Main risk: 150. To change the number of circles: do not redraw. Start from the alt file: slide 2 has 2 circles, slide 3 has 3. Each block is one group with its leader and tagged dot. The tag on a block must match the dot on its circle.'


def stress():
    c = placeholder(3)
    c["title"] = "Action title states the finding in one full sentence and runs on to a second line, as a long finding will do on a real page"
    c["source"] = "Source: add source, with the long form of a real line that names the filing, the model, the management call and the date, and states how the figures were adjusted and rounded for this page"
    heroes = ["Rs 1,250 to 1,500 Cr", "12.5% to 18.5%", "11.5x to 14.5x"]
    for d, h in zip(c["circles"], heroes):
        d.update(short="Longest name in circle", name="Longest heading runs across", hero=h, hero_label="longest label here",
                 body="Longest supporting line runs to the full three lines of this block, with XX% and Rs 1,250 to 1,500 Cr as its numbers, and a last clause")
    c["centre"].update(hero="Rs 1,250 to 1,500 Cr", hero_label="longest", name="Longest heading runs across", big="Rs 1,250 to 1,500 Cr", big_label="longest label here",
                       body="Longest supporting line runs to the full three lines of this block, with XX% and Rs 1,250 to 1,500 Cr as its numbers, and a last clause")
    return c


# grid, inches
STAGE_Y = 1.06
STAGE_B = FOOT_Y - G
PAD = 0.2
R3, S3 = 1.5, 1.7            # three circles: radius, centre to centre
R2, S2 = 1.6, 1.7            # two circles
COL_W = 3.5
TAG = 0.28
LEFT_X = L + PAD
RIGHT_X = R_ - PAD - COL_W


def hit(a, b, r):
    """The two points where equal circles a and b cross."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    h = math.sqrt(r * r - d * d / 4)
    return (mx - dy / d * h, my + dx / d * h), (mx + dy / d * h, my - dx / d * h)


def inside(p, c, r):
    return math.hypot(p[0] - c[0], p[1] - c[1]) < r


def arc(c, p, q, r):
    """Points along the short arc of the circle at c from p to q."""
    a, b = math.atan2(p[1] - c[1], p[0] - c[0]), math.atan2(q[1] - c[1], q[0] - c[0])
    d = (b - a + math.pi) % (2 * math.pi) - math.pi
    return [(c[0] + r * math.cos(a + d * i / 24), c[1] + r * math.sin(a + d * i / 24)) for i in range(25)]


def region(s, name, pts, fill):
    return freeform(s, name, pts, fill, line=NAVY)


def lobe(s, name, d, x, y, w):
    """Icon over the short name, in the part of a circle that overlaps nothing."""
    g = named(s.shapes.add_group_shape(), name)
    isz = 0.5
    ic = named(icon(g, d["icon"], x - isz / 2, y - 0.5, isz, color=WHITE, weight=1.75), f"{name} icon")
    for k, sub in enumerate(ic.shapes):
        sub.name = f"{name} icon line {k + 1}"
    label(g, f"{name} heading", x - w / 2, y + 0.03, w, 0.62, [(d["short"], 1, True)], HEAD, WHITE, PP_ALIGN.CENTER, MSO_ANCHOR.TOP)


def hero_pt(values, room):
    for pt in (HERO, MIDSIZE):
        if max(_width(v, pt, True) for v in values) <= room:
            return pt
    return HEAD


def rails(s):
    """One full height rule on each side of the circles."""
    g = named(s.shapes.add_group_shape(), "Side rules")
    rule(g, "Left rule", LEFT_X + COL_W, STAGE_Y + 0.14, LEFT_X + COL_W, STAGE_B - 0.14, PALE)
    rule(g, "Right rule", RIGHT_X, STAGE_Y + 0.14, RIGHT_X, STAGE_B - 0.14, PALE)


def tag(g, name, x, y, t, fill=WHITE, color=NAVY):
    words(named(box(g, x - TAG / 2, y - TAG / 2, TAG, TAG, fill=fill, kind=MSO_SHAPE.OVAL), name), [(t, 1, True)], BODY, color)


def block(s, name, x, y, h, d, pt, side, t, join):
    """One text block, centred in its height: tag and heading, hero with its label, support. join is the leader, from the rule to its dot.
    The leader and its tagged dot belong to the block."""
    g = named(s.shapes.add_group_shape(), name)
    x1, ly, x2 = join
    panel(g, f"{name} fill", x - (0 if side == "left" else 0), y, COL_W, h, NAVY)
    rule(g, f"{name} line", x1, ly, x2, ly, PALE)
    tag(g, f"{name} dot", x2, ly, t, *((NAVY, WHITE) if t == "C" else (WHITE, NAVY)))   # the centre is white, so its dot is navy
    x0 = x + (G if side == "right" else 0)
    w = COL_W - G
    hero_h = pt * 1.2 / 72 + 0.08
    v, lab = (d["big"], d["big_label"]) if "big" in d else (d["hero"], d["hero_label"])
    y0 = y + (h - (0.36 + hero_h + 0.26 + 0.66)) / 2
    tag(g, f"{name} tag", x0 + TAG / 2, y0 + 0.17, t)
    label(g, f"{name} heading", x0 + TAG + 0.08, y0, w - TAG - 0.08, 0.34, [(d["name"], 1, True)], HEAD, WHITE)
    label(g, f"{name} number", x0, y0 + 0.36, w, hero_h + 0.26, [(v, pt / BODY, True, WHITE), (lab, 1, False, WHITE)], BODY, WHITE)
    label(g, f"{name} text", x0, y0 + 0.36 + hero_h + 0.26, w, 0.66, [(d["body"], 1, False)], BODY, WHITE, anchor=MSO_ANCHOR.TOP)


def draw(s, c):
    circles = c["circles"]
    n = len(circles)
    panel(s, "Stage", L, STAGE_Y, R_ - L, STAGE_B - STAGE_Y, NAVY)
    cx = (L + R_) / 2
    half = (STAGE_B - STAGE_Y - 2 * PAD - 0.08) / 2
    pt = min(hero_pt([d["hero"] for d in circles] + [c["centre"]["big"]], COL_W - G), MIDSIZE)   # the centre number leads the page
    rails(s)

    if n == 3:
        r, sd = R3, S3
        yc = STAGE_Y + 0.14 + r + sd / math.sqrt(3)
        cs = [(cx, yc - sd / math.sqrt(3)), (cx - sd / 2, yc + sd / (2 * math.sqrt(3))), (cx + sd / 2, yc + sd / (2 * math.sqrt(3)))]
        for i, p in enumerate(cs):
            oval(s, f"Circle {i + 1}", p[0], p[1], r, fill=MID, line=NAVY, lw=1)
        pair = {}
        for i, j, k in ((0, 1, 2), (1, 2, 0), (0, 2, 1)):
            a, b = hit(cs[i], cs[j], r)
            pair[(i, j)] = (a, b) if inside(a, cs[k], r) else (b, a)     # inner point, outer point
        t, l_, r_ = cs
        i01, o01 = pair[(0, 1)]
        i12, o12 = pair[(1, 2)]
        i02, o02 = pair[(0, 2)]
        # pair[(i, j)] holds the crossing of circles i and j that lies inside the third circle, then the outer crossing
        region(s, "Overlap one and two", arc(t, o01, i02, r) + arc(r_, i02, i12, r) + arc(l_, i12, o01, r), BLUE)
        region(s, "Overlap two and three", arc(l_, o12, i01, r) + arc(t, i01, i02, r) + arc(r_, i02, o12, r), BLUE)
        region(s, "Overlap one and three", arc(t, o02, i01, r) + arc(l_, i01, i12, r) + arc(r_, i12, o02, r), BLUE)
        region(s, "Overlap all", arc(t, i01, i02, r) + arc(r_, i02, i12, r) + arc(l_, i12, i01, r), WHITE)
        lobe(s, "Circle 1 label", circles[0], cs[0][0], cs[0][1] - 0.62, 1.7)
        off = 0.72
        lobe(s, "Circle 2 label", circles[1], cs[1][0] - off * math.cos(math.radians(30)), cs[1][1] + off * 0.5 - 0.12, 1.2)
        lobe(s, "Circle 3 label", circles[2], cs[2][0] + off * math.cos(math.radians(30)), cs[2][1] + off * 0.5 - 0.12, 1.2)
        mid = (cx, yc)
        centre_box = 1.1
        # blocks: every leader is level and clear of the circle labels. The centre leader runs above the centre number
        top_y = STAGE_Y + 0.14
        h = (STAGE_B - STAGE_Y - 0.28 - G) / 2
        bot_y = top_y + h + G
        ly = yc - 0.45
        ex = cs[1][0] + math.sqrt(r * r - (ly - cs[1][1]) ** 2) - TAG / 2 - 0.02   # the dot sits just inside the white centre
        block(s, "Block 1", LEFT_X, top_y, h, circles[0], pt, "left", "1", (LEFT_X + COL_W, cs[0][1], cs[0][0] - r))
        block(s, "Block 2", LEFT_X, bot_y, h, circles[1], pt, "left", "2", (LEFT_X + COL_W, cs[1][1], cs[1][0] - r))
        block(s, "Block 3", RIGHT_X, bot_y, h, circles[2], pt, "right", "3", (RIGHT_X, cs[2][1], cs[2][0] + r))
        block(s, "Block centre", RIGHT_X, top_y, h, c["centre"], pt, "right", "C", (RIGHT_X, ly, ex))
    else:
        r, sd = R2, S2
        yc = (STAGE_Y + STAGE_B) / 2
        cs = [(cx - sd / 2, yc), (cx + sd / 2, yc)]
        for i, p in enumerate(cs):
            oval(s, f"Circle {i + 1}", p[0], p[1], r, fill=MID, line=NAVY, lw=1)
        a, b = hit(cs[0], cs[1], r)
        region(s, "Overlap all", arc(cs[0], a, b, r) + arc(cs[1], b, a, r), BLUE)
        lobe(s, "Circle 1 label", circles[0], cs[0][0] - 0.72, yc - 0.1, 1.5)
        lobe(s, "Circle 2 label", circles[1], cs[1][0] + 0.72, yc - 0.1, 1.5)
        mid = (cx, yc)
        centre_box = 1.2
        y = STAGE_Y + (STAGE_B - STAGE_Y - half) / 2
        block(s, "Block 1", LEFT_X, y, half, circles[0], pt, "left", "1", (LEFT_X + COL_W, yc, cs[0][0] - r))
        block(s, "Block 2", RIGHT_X, y, half, circles[1], pt, "right", "2", (RIGHT_X, yc, cs[1][0] + r))

    # the shared centre
    ce = c["centre"]
    fg, sub = (NAVY, INK) if n == 3 else (WHITE, WHITE)
    label(s, "Centre number", mid[0] - centre_box / 2, mid[1] - 0.36, centre_box, 0.86, [(ce["hero"], hero_pt([ce["hero"]], centre_box - 0.2) / BODY, True, fg), (ce["hero_label"], 1, False, sub)], BODY, fg, PP_ALIGN.CENTER)

    if c.get("then"):
        foot(s, "Next step", L, 5.0, c["then"], PALEST, NAVY)
    if c.get("stop"):
        foot(s, "Main risk", L + 5.0 + G, R_ - L - 5.0 - G, c["stop"], RTINT, RED)
    pass
    finish(s, c)


def venn_callouts(s, d):
    draw(s, d["content"])


bs.STRUCTURES["venn_callouts"] = venn_callouts


def spec(c):
    return dict(structure="venn_callouts", tracker=c["tracker"], title=c["title"], no_source=True, content=c)


if __name__ == "__main__":
    bs.build(bs.clean([spec(CONTENT)]), "Template test", "Overlapping circles", os.path.join(HERE, "venn_callouts.pptx"))
    bs.build(bs.clean([spec(placeholder(2)), spec(placeholder(3))]), "Template test", "Overlapping circles, 2 and 3 circles", os.path.join(HERE, "venn_callouts_alt.pptx"))
    bs.build(bs.clean([spec(stress())]), "Template test", "Overlapping circles, stress test", os.path.join(HERE, "venn_callouts_stress.pptx"))
    for w in bs.STATE["warn"]:
        print(w)
    print("built")
