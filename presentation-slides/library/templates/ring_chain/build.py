"""Linked rings. A chain of rings runs down a navy panel, each ring tied to a claim and a hero number.
A blue panel on the right holds one large number and a list with icons. Form taken from a professional deck.
All words live in CONTENT; draw() holds layout only. Works for 2 to 5 rings and 3 to 5 list items. All editable PowerPoint."""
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

ORDINALS = ["one", "two", "three", "four", "five"]
ICONS = ["target", "factory", "trending-up", "users", "lightbulb"]
LIST_ICONS = ["clock", "triangle-alert", "settings", "lock", "users"]
HEROES = ["Rs XX Cr", "XX%", "XXx", "Rs XX Cr", "XX%"]


def placeholder(rings=3, items=4):
    two = "List line goes here, with enough words to run on across a full second line here"
    one = "List line for this item goes here"
    return dict(
        tracker="TEMPLATE TEST",
        title="Action title states the finding in one full sentence",
        source="Source: add source",
        left="Heading for the left side of the page",
        right="Heading for the right side",
        rings=[dict(icon=ICONS[i], name=f"Heading {ORDINALS[i]} states the claim", body="Short supporting line goes here, with enough words to run on to a second line",
                    hero=HEROES[i], hero_label="short label goes here, in two lines of text") for i in range(rings)],
        big=dict(number="XX%", line="Heading states what this large number means for the case"),
        list_head="Heading for the list",
        items=[dict(icon=LIST_ICONS[i], text=two if items <= 4 else one) for i in range(items)],
        foot=dict(head="So what heading", body="Short supporting line goes here, long enough to run across two full lines, with XX% and Rs XX Cr as the key numbers, so the page reads as it will when filled, and a closing clause on what this means for the decision"),
    )


CONTENT = placeholder()
CONTENT["notes"] = 'Limits, in characters. Title: up to 95 characters, two lines at most. Source: up to 190 characters, one line. Panel headings: 45. Claim heading: 32. Claim support: 85. Hero number: 22, for example Rs 1,250 to 1,500 Cr; every hero number takes the size the longest one needs. Hero label: 45. Large number: 20. Its meaning: 70. List line: 80. So what: 170. To add or remove a ring: do not redraw. Start from the alt file: slide 2 has 2 rings, slide 3 has 4, slide 4 has 5. Each ring with its row is one group, so copy or delete the group. List items are groups too; slide 3 has 5.'


def stress():
    c = placeholder(5, 4)
    c["title"] = "Action title states the finding in one full sentence and runs on to a second line, as a long finding will do on a real page"
    c["source"] = "Source: add source, with the long form of a real line that names the filing, the model, the management call and the date, and states how the figures were adjusted and rounded for this page"
    heroes = ["Rs 1,250 to 1,500 Cr", "12.5%", "12.5% to 18.5%", "Rs 1,250 Cr", "11.5x to 14.5x"]
    for r, h in zip(c["rings"], heroes):
        r.update(name="Longest claim heading on one line", body="Longest supporting line runs to the full two lines, with XX% and Rs XX Cr", hero=h, hero_label="longest short label goes here")
    c["big"] = dict(number="Rs 1,250 Cr", line="Longest heading states what this large number means for the case")
    for it in c["items"]:
        it["text"] = "Longest list line goes here and runs on to a second full line of detail"
    return c


BIG = 60
# grid, inches
STAGE_Y = 1.06
STAGE_B = FOOT_Y - G
PAD = 0.2
SPLIT = L + 8.56                 # left panel ends here
RX0 = SPLIT + G                  # right panel starts here
HEAD_H = 0.36
HERO_W = 2.2
K = 0.7                          # ring radius over ring pitch
INNER = 0.82                     # disc radius over ring radius


def fit_size(values, room, height):
    """One size for every hero number: the largest kit size that fits the longest value and the row."""
    for pt in (HERO, MIDSIZE):
        if max(_width(v, pt, True) for v in values) <= room and (pt + 2 * BODY) * 1.2 / 72 + 0.06 <= height + 0.06:
            return pt
    return HEAD


def draw(s, c):
    rings = c["rings"]
    n = len(rings)
    panel(s, "Left panel", L, STAGE_Y, SPLIT - L, STAGE_B - STAGE_Y, NAVY)
    panel(s, "Right panel", RX0, STAGE_Y, R_ - RX0, STAGE_B - STAGE_Y, BLUE)
    label(s, "Left heading", L + PAD, STAGE_Y + 0.08, SPLIT - L - 2 * PAD, HEAD_H, [(c["left"], 1, True)], HEAD, WHITE)

    # the chain: pitch and radius come from the height, so any count fills the panel
    top = STAGE_Y + HEAD_H + 0.14
    bot = STAGE_B - 0.14
    p = min((bot - top) / (n - 1 + 2 * K), 1.3)   # few rings stay in scale and centre
    top = (top + bot) / 2 - p * (n - 1 + 2 * K) / 2
    ro = K * p
    ri = ro * INNER
    d = 1.62 * ro                                # centre to centre: the rings overlap
    dx = math.sqrt(max(d * d - p * p, 0))
    ax = L + PAD + ro                            # left ring column
    claim_x = ax + dx + ro + 0.46
    hero_x = SPLIT - PAD - HERO_W
    claim_w = hero_x - claim_x - G
    hero = fit_size([r["hero"] for r in rings], HERO_W, p + 0.01)

    # even rings first, odd rings on top, so the chain reads as linked
    for i in sorted(range(n), key=lambda k: k % 2):
        r = rings[i]
        q = f"Ring {i + 1}"
        g = named(s.shapes.add_group_shape(), q)
        cy = top + ro + i * p
        cx = ax + (i % 2) * dx
        panel(g, f"{q} fill", claim_x - 0.1, cy - p / 2 + 0.05, SPLIT - claim_x + 0.1 - 0.02, p - 0.1, NAVY)
        rule(g, f"{q} link", cx + ro, cy, claim_x - 0.1, cy, PALE)
        rule(g, f"{q} row edge", claim_x - 0.1, cy - p * 0.36, claim_x - 0.1, cy + p * 0.36, PALE)
        oval(g, f"{q} gap", cx, cy, ro + 0.06, fill=NAVY)
        oval(g, f"{q} ring", cx, cy, ro, line=WHITE)
        oval(g, f"{q} disc", cx, cy, ri, fill=PALE)
        isz = ri * 1.05
        ic = named(icon(g, r["icon"], cx - isz / 2, cy - isz / 2, isz, color=NAVY, weight=2), f"{q} icon")
        for k, sub in enumerate(ic.shapes):
            sub.name = f"{q} icon line {k + 1}"
        h = min(p, 1.1)
        label(g, f"{q} claim", claim_x, cy - h / 2, claim_w, h, [(r["name"], HEAD / BODY, True, WHITE), (r["body"], 1, False, WHITE)], BODY, WHITE)
        label(g, f"{q} number", hero_x, cy - h / 2, HERO_W, h, [(r["hero"], hero / BODY, True, WHITE), (r["hero_label"], 1, False, WHITE)], BODY, WHITE)
        if i < n - 1:
            rule(g, f"{q} row rule", claim_x, cy + p / 2, SPLIT - PAD, cy + p / 2, "4A7087", 0.75)

    # right panel: one large number, what it means, then the list
    x, w = RX0 + PAD, R_ - RX0 - 2 * PAD
    y = STAGE_Y + 0.08
    label(s, "Right heading", x, y, w, HEAD_H, [(c["right"], 1, True)], HEAD, WHITE)
    y += HEAD_H + 0.02
    big = c["big"]
    size = next((p_ for p_ in (BIG, 48, HERO) if _width(big["number"], p_, True) <= w), MIDSIZE)
    label(s, "Large number", x, y, w, 1.1, [(big["number"], 1, True)], size, WHITE)
    y += 1.06
    label(s, "Large number meaning", x, y, w, 0.62, [(big["line"], 1, True)], HEAD, WHITE, anchor=MSO_ANCHOR.TOP)
    y += 0.62 + 0.04
    rule(s, "List rule", x, y, x + w, y, PALE, 0.75)
    y += 0.04
    label(s, "List heading", x, y, w, 0.29, [(c["list_head"], 1, False)], BODY, WHITE)
    y += 0.29
    items = c["items"]
    pitch = (STAGE_B - 0.1 - y) / len(items)
    isz = min(0.34, pitch - 0.06)
    for i, it in enumerate(items):
        q = f"List item {i + 1}"
        g = named(s.shapes.add_group_shape(), q)
        ic = named(icon(g, it["icon"], x, y + (pitch - isz) / 2, isz, color=WHITE, weight=1.5), f"{q} icon")
        for k, sub in enumerate(ic.shapes):
            sub.name = f"{q} icon line {k + 1}"
        label(g, f"{q} text", x + isz + G, y, w - isz - G, pitch, [(it["text"], 1, False)], BODY, WHITE)
        y += pitch

    if c.get("foot"):
        foot(s, "So what", L, R_ - L, c["foot"], PALEST, NAVY)
    pass
    finish(s, c)


def ring_chain(s, d):
    draw(s, d["content"])


bs.STRUCTURES["ring_chain"] = ring_chain


def spec(c):
    return dict(structure="ring_chain", tracker=c["tracker"], title=c["title"], no_source=True, content=c)


if __name__ == "__main__":
    bs.build(bs.clean([spec(CONTENT)]), "Template test", "Linked rings", os.path.join(HERE, "ring_chain.pptx"))
    bs.build(bs.clean([spec(placeholder(2, 3)), spec(placeholder(4, 5)), spec(placeholder(5, 4))]), "Template test", "Linked rings, 2, 4 and 5 rings", os.path.join(HERE, "ring_chain_alt.pptx"))
    bs.build(bs.clean([spec(stress())]), "Template test", "Linked rings, stress test", os.path.join(HERE, "ring_chain_stress.pptx"))
    for w in bs.STATE["warn"]:
        print(w)
    print("built")
