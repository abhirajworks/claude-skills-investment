"""Circles inside circles. Numbered items sit in two nested circles on a navy panel; a numbered table on a blue panel explains each one.
Form taken from a professional deck. All words live in CONTENT; draw() holds layout only.
Works for 2 to 6 items. All editable PowerPoint: each item and each table row is one named group."""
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

ORDINALS = ["one", "two", "three", "four", "five", "six"]
ICONS = ["target", "users", "trending-up", "shield-check", "lightbulb", "globe"]
FOOT = "Short supporting line goes here, long enough to run across two full lines, with XX% and Rs XX Cr as the key numbers, so the page reads as filled"


def placeholder(n=5):
    return dict(
        tracker="TEMPLATE TEST",
        title="Action title states the finding in one full sentence",
        source="Source: add source",
        outer=dict(icon="layers", name="Outer circle heading"),
        inner=dict(icon="settings", name="Inner circle heading"),
        heads=dict(left="Column heading one", right="Column two"),
        items=[dict(icon=ICONS[i], short=f"Heading {ORDINALS[i]}", name=f"Heading {ORDINALS[i]}", body="Short supporting line goes here, with enough words to run on to a second full line of detail in this column",
                    side="Short example line goes here, over two lines") for i in range(n)],
        then=dict(head="Next step heading", body="Short supporting line goes here with XX%"),
        stop=dict(head="Main risk heading", body=FOOT),
    )


CONTENT = placeholder()
CONTENT["notes"] = 'Limits, in characters. Title: up to 95 characters, two lines at most. Source: up to 190 characters, one line. Circle headings: 24. Name in a small circle: 18. Column heads: 30. Row heading: 45. Row text: 115. Example column: 70. Next step: 45. Main risk: 150. To add or remove an item: do not redraw. Start from the alt file: slide 2 has 3 items, slide 3 has 4 items scaled by value, slide 4 has 6. Each circle is one group and each table row is one group. The number on a circle must match its row.'


def stress():
    c = placeholder(6)
    c["title"] = "Action title states the finding in one full sentence and runs on to a second line, as a long finding will do on a real page"
    c["source"] = "Source: add source, with the long form of a real line that names the filing, the model, the management call and the date, and states how the figures were adjusted and rounded for this page"
    c["outer"]["name"] = "Longest outer heading"
    c["inner"]["name"] = "Longest inner heading"
    for it in c["items"]:
        it.update(short="Longest short name", name="Longest heading runs across this column",
                  body="Longest supporting line runs to the full two lines of this column, with XX% and Rs 1,250 to 1,500 Cr as its numbers",
                  side="Longest example line runs on over three lines of this narrow column")
    return c


# grid, inches
STAGE_Y = 1.06
STAGE_B = FOOT_Y - G
SPLIT = L + 4.76
RX0 = SPLIT + G
PAD = 0.2
HEAD_H = 0.36
RO = 2.38                    # outer circle radius
RM = 2.03                    # inner circle radius, touching the outer at the foot
RI = 1.72                    # circle the items sit in
NUM = 0.42                   # number disc in the table
SIDE_W = 2.0


def spot(n, cx, cy):
    """Item centres and radius: n discs round a circle, clear of each other."""
    t = math.sin(math.pi / n)
    r = min(RI * t / (1 + t), 0.8)
    ring = RI - r
    start = -90 if n % 2 else -90 + 180 / n
    return [(cx + ring * math.cos(math.radians(start + 360 * i / n)), cy + ring * math.sin(math.radians(start + 360 * i / n))) for i in range(n)], r


def band_label(s, name, d, cx, y, color):
    """Icon beside a heading, centred in the band a circle leaves above the next one."""
    g = named(s.shapes.add_group_shape(), name)
    tw = _width(d["name"], HEAD, True) + 0.06
    x = cx - (0.3 + 0.08 + tw) / 2
    ic = named(icon(g, d["icon"], x, y + 0.03, 0.3, color=color, weight=1.5), f"{name} icon")
    for k, sub in enumerate(ic.shapes):
        sub.name = f"{name} icon line {k + 1}"
    label(g, f"{name} heading", x + 0.38, y, tw, 0.36, [(d["name"], 1, True)], HEAD, color)


def draw(s, c):
    items = c["items"]
    n = len(items)
    H = STAGE_B - STAGE_Y
    panel(s, "Right panel", RX0, STAGE_Y, R_ - RX0, H, NAVY)

    # nested circles, all touching at the foot, so each leaves a band on top for its heading
    cx = (L + SPLIT) / 2
    cy = (STAGE_Y + STAGE_B) / 2
    foot_y = cy + RO
    oval(s, "Outer circle", cx, cy, RO, fill=NAVY)
    oval(s, "Inner circle", cx, foot_y - RM, RM, fill=BLUE)
    band_label(s, "Outer label", c["outer"], cx, cy - RO + 0.2, WHITE)
    band_label(s, "Inner label", c["inner"], cx, foot_y - 2 * RM + 0.17, WHITE)

    icy = foot_y - RI - 0.08
    pts, r = spot(n, cx, icy)
    top_value = max(it.get("value") or 0 for it in items)
    for i, (it, (x, y)) in enumerate(zip(items, pts)):
        q = f"Item {i + 1}"
        g = named(s.shapes.add_group_shape(), q)
        # an optional value scales the circle by area, down to 70% of the radius
        ri = r * max(math.sqrt(it["value"] / top_value), 0.7) if it.get("value") else r
        oval(g, f"{q} disc", x, y, ri - 0.02, fill=PALE)
        isz = min(0.42, ri * 0.62)
        tw = ri * 1.55
        th = lines_needed(it["short"], BODY, False, tw) * 0.2
        y0 = y - (isz + 0.03 + th) / 2
        icon_named(g, f"{q} icon", it["icon"], x - isz / 2, y0, isz, NAVY, 1.5)
        label(g, f"{q} name", x - tw / 2, y0 + isz + 0.03, tw, th + 0.08, [(it["short"], 1, False)], BODY, INK, PP_ALIGN.CENTER, MSO_ANCHOR.TOP)
        side = -1 if x < cx - 0.01 else 1         # badge on the outer upper edge, level with the icon, clear of the name and of neighbours
        bx, by = x + side * ri * 0.866, y - ri * 0.5
        badge = named(box(g, bx - 0.15, by - 0.15, 0.3, 0.3, fill=WHITE, line=NAVY, lw=1.25, kind=MSO_SHAPE.OVAL), f"{q} number")
        words(badge, [(str(i + 1), 1, True)], BODY, NAVY)

    # the table: numbers tie each row to its circle
    x = RX0 + PAD
    side_x = R_ - PAD - SIDE_W
    desc_x = x + NUM + G
    desc_w = side_x - desc_x - G
    heads = c["heads"]
    label(s, "Column head one", x, STAGE_Y + 0.08, side_x - x - G, HEAD_H, [(heads["left"], 1, True)], HEAD, WHITE)
    label(s, "Column head two", side_x, STAGE_Y + 0.08, SIDE_W, HEAD_H, [(heads["right"], 1, True)], HEAD, WHITE)
    top = STAGE_Y + 0.08 + HEAD_H + 0.04
    rh = (STAGE_B - 0.06 - top) / n
    for i, it in enumerate(items):
        q = f"Row {i + 1}"
        g = named(s.shapes.add_group_shape(), q)
        y = top + i * rh
        rule(g, f"{q} rule", x, y, R_ - PAD, y, PALE, 0.75)
        num = named(box(g, x, y + (rh - NUM) / 2, NUM, NUM, fill=WHITE, kind=MSO_SHAPE.OVAL), f"{q} number")
        words(num, [(str(i + 1), 1, True)], HEAD, NAVY)
        label(g, f"{q} description", desc_x, y + 0.02, desc_w, rh - 0.02, [(it["name"], (HEAD if rh >= 0.8 else BODY) / BODY, True, WHITE), (it["body"], 1, False, WHITE)], BODY, WHITE)
        label(g, f"{q} example", side_x, y + 0.02, SIDE_W, rh - 0.02, [(it["side"], 1, False)], BODY, WHITE)

    if c.get("then"):
        foot(s, "Next step", L, SPLIT - L, c["then"], PALEST, NAVY)
    if c.get("stop"):
        foot(s, "Main risk", RX0, R_ - RX0, c["stop"], RTINT, RED)
    pass
    finish(s, c)


def nested_circles(s, d):
    draw(s, d["content"])


bs.STRUCTURES["nested_circles"] = nested_circles


def spec(c):
    return dict(structure="nested_circles", tracker=c["tracker"], title=c["title"], no_source=True, content=c)


if __name__ == "__main__":
    bs.build(bs.clean([spec(CONTENT)]), "Template test", "Circles inside circles", os.path.join(HERE, "nested_circles.pptx"))
    scaled = placeholder(4)
    for it, v in zip(scaled["items"], (100, 80, 65, 50)):
        it["value"] = v
    bs.build(bs.clean([spec(placeholder(3)), spec(scaled), spec(placeholder(6))]), "Template test", "Circles inside circles, 3, 4 scaled and 6 items", os.path.join(HERE, "nested_circles_alt.pptx"))
    bs.build(bs.clean([spec(stress())]), "Template test", "Circles inside circles, stress test", os.path.join(HERE, "nested_circles_stress.pptx"))
    for w in bs.STATE["warn"]:
        print(w)
    print("built")
