"""Hub with a fan of ribbons. A big number in a ring; stepped colour ribbons fan out of the ring, one per item.
Form taken from a professional deck. All words live in CONTENT; draw() holds layout only.
Works for 3 to 6 ribbons. All editable PowerPoint: each ribbon is one named group, so an item moves as one piece."""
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
from kit import (BOT, L, R_, RED, RTINT, WHITE, Inches, MSO_ANCHOR, MSO_SHAPE, PP_ALIGN, Pt, _width, box, fill_tf, norm, rgb, text)  # noqa: E402
from pptx.enum.text import MSO_AUTO_SIZE  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

LINE = "Short supporting line goes here, with enough words to run on to a second line"
FOOT = "Short supporting line goes here, long enough to run across two full lines, with XX% and Rs XX Cr as the key numbers, so the page reads as it will when filled"
ORDINALS = ["one", "two", "three", "four", "five", "six"]
HEROES = ["XX%", "Rs XX Cr", "XXx", "Rs XX Cr", "XX%", "XXx"]
ICONS = ["target", "users", "trending-up", "shield-check", "lightbulb", "globe"]


def placeholder(n):
    """Neutral content at the real length of a filled slide, n ribbons."""
    return dict(
        tracker="TEMPLATE TEST",
        title="Action title states the finding in one full sentence",
        source="Source: add source",
        hub=dict(number=str(n), label="Heading for the hub", stats=[("XX%", "short label"), ("Rs XX Cr", "short label")]),
        heads=dict(left="Ribbon order: state the basis", middle="Column heading one", right="Column heading two"),
        items=[dict(icon=ICONS[i], name=f"Heading {ORDINALS[i]}", tag="Short reference", lead=f"Lead line for heading {ORDINALS[i]} goes here",
                    body=LINE, hero=HEROES[i], hero_label="short label goes here") for i in range(n)],
        then=dict(head="Next step heading", body="Short supporting line goes here with XX%"),
        stop=dict(head="Main risk heading", body=FOOT),
    )


CONTENT = placeholder(5)


def stress():
    """Longest realistic text and the most ribbons, to prove nothing clips or collides."""
    c = placeholder(6)
    c["title"] = "Action title states the finding in one full sentence and runs on to a second line, as a long finding will do on a real page"
    c["source"] = "Source: add source, with the long form of a real line that names the filing, the model, the management call and the date, and states how the figures were adjusted and rounded for this page"
    c["hub"] = dict(number="6", label="Longest heading for the hub", stats=[("Rs 1,250 Cr", "longer short label"), ("12.5%", "longer short label")])
    heroes = ["Rs 1,250 to 1,500 Cr", "12.5%", "12.5% to 18.5%", "Rs 1,250 Cr", "11.5x to 14.5x", "Rs 1,250 to 1,500 Cr"]
    for it, h in zip(c["items"], heroes):
        it.update(name="Longest heading over two lines", tag="Longer reference", lead="Longest lead line runs to the full width here",
                  body="Longest supporting line runs to the full two lines, with XX% and Rs XX Cr as numbers", hero=h, hero_label="longest short label goes here")
    c["then"] = dict(head="Next step heading", body="Longest supporting line goes here in two lines")
    c["stop"] = dict(head="Main risk heading", body=FOOT)
    return c


NAVY, BLUE, MID, PALEST, INK = "002E47", "005A84", "2E7AA6", "E6F1F7", "1F2A30"
# the design kit: 5 sizes, plus one display number
SRC, BODY, HEAD, MIDSIZE, HERO, BIG = 9, 12, 16, 22, 32, 88
# grid, inches. G is the one gutter, for columns and rows
G = 0.14
R, RING = 2.0, 0.2                  # hub radius, ring width
CX = L + R                          # hub centre x
STEM = CX + R + 0.08                # slices run flat to here, then flare
RX = STEM + 0.28                    # ribbons start
ICON = 0.56
ICON_X = RX + G
NAME_X = ICON_X + ICON + G
NAME_W = 1.62
MID_X = NAME_X + NAME_W + G
PILL_W = 2.5
HEAD_Y, HEAD_H = 1.01, 0.28
RIBBON_TOP = HEAD_Y + HEAD_H + 0.02
FOOT_H = 0.66
FOOT_Y = 5.96
RIBBON_BOT = FOOT_Y - G
PILL_PAD = 0.07
TAG_W = 2.1


def mix(a, b, t):
    """Colour t of the way from a to b."""
    return "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02X}" for i in (0, 2, 4))


def ramp(n):
    """n flat steps from navy through blue to mid. All carry white text."""
    out = []
    for i in range(n):
        t = 2 * i / (n - 1)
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


def ribbon(s, name, y0, y1, d0, d1, cy, fill):
    """One flat freeform: slice of the hub, flat stem, flare, ribbon, round end."""
    def edge(y):
        return CX - math.sqrt(max(R * R - (y - cy) ** 2, 0))
    r = (y1 - y0) / 2
    pts = [(edge(d0), d0), (STEM, d0), (RX, y0), (R_ - r, y0)]
    pts += [(R_ - r + r * math.sin(a * math.pi / 24), y0 + r - r * math.cos(a * math.pi / 24)) for a in range(1, 25)]
    pts += [(RX, y1), (STEM, d1), (edge(d1), d1)]
    a0, a1 = (math.asin(max(-1, min(1, (d - cy) / R))) for d in (d1, d0))   # back up the left edge of the hub
    pts += [(CX - R * math.cos(a0 + (a1 - a0) * i / 30), cy + R * math.sin(a0 + (a1 - a0) * i / 30)) for i in range(1, 31)]
    e = [(int(Inches(x)), int(Inches(y))) for x, y in pts]
    fb = s.shapes.build_freeform(e[0][0], e[0][1], scale=1.0)
    fb.add_line_segments(e[1:], close=True)
    sh = fb.convert_to_shape()
    sh.shadow.inherit = False
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    sh.line.color.rgb = rgb(WHITE)
    sh.line.width = Pt(1.5)
    return named(sh, name)


def hub(s, h, cy):
    """White disc on the slices, then number, heading and small stats. No stats: the number and heading centre."""
    g = named(s.shapes.add_group_shape(), "Hub")
    r = R - RING
    named(box(g, CX - r, cy - r, 2 * r, 2 * r, fill=WHITE, kind=MSO_SHAPE.OVAL), "Hub disc")
    stats = h.get("stats", [])
    dy = 0.08 if stats else 0.36
    label(g, "Hub number", CX - r, cy - 1.58 + dy, 2 * r, 1.56, [(h["number"], 1, True)], BIG, NAVY, PP_ALIGN.CENTER)
    label(g, "Hub heading", CX - 1.45, cy - 0.04 + dy, 2.9, 0.34, [(h["label"], 1, True)], HEAD, INK, PP_ALIGN.CENTER)
    w = 2.9 / max(len(stats), 1)
    for i, (v, lab) in enumerate(stats):
        label(g, f"Hub stat {i + 1}", CX - 1.45 + i * w, cy + 0.34 + dy, w, 0.72, [(v, 1, True, NAVY), (lab, BODY / MIDSIZE, False, INK)], MIDSIZE, NAVY, PP_ALIGN.CENTER)


def foot(s, name, x, w, d, tint, solid):
    """Pale capsule holding a solid head pill and a line of text."""
    g = named(s.shapes.add_group_shape(), name)
    named(round_ends(box(g, x, FOOT_Y, w, FOOT_H, fill=tint, kind=MSO_SHAPE.ROUNDED_RECTANGLE)), f"{name} band")
    pill = round_ends(box(g, x + PILL_PAD, FOOT_Y + PILL_PAD, TAG_W, FOOT_H - 2 * PILL_PAD, fill=solid, kind=MSO_SHAPE.ROUNDED_RECTANGLE))
    words(named(pill, f"{name} heading"), [(d["head"], 1, True)], HEAD, WHITE)
    tx = x + PILL_PAD + TAG_W + G
    label(g, f"{name} text", tx, FOOT_Y + 0.03, x + w - FOOT_H / 2 - tx, FOOT_H - 0.06, [(d["body"], 1, False)], BODY, INK)


def hero_size(items, ph):
    """One size for every number on the slide: the largest kit size that fits the longest value and the capsule."""
    room = PILL_W - 0.3
    for pt in (HERO, MIDSIZE):
        if max(_width(it["hero"], pt, True) for it in items) <= room and (pt + BODY) * 1.2 / 72 <= ph:
            return pt
    return HEAD


def finish(s, c):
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


def draw(s, c):
    items = c["items"]
    n = len(items)
    steps = ramp(n)
    rh = (RIBBON_BOT - RIBBON_TOP) / n
    cy = (RIBBON_TOP + RIBBON_BOT) / 2
    sl = 2 * R / n
    ph = min(rh - 0.12, 1.0)                    # number capsule height
    pill_x = R_ - (rh - ph) / 2 - PILL_W        # same gap top and right, so it nests in the round end
    hero = hero_size(items, ph)

    # column heads sit on the grid of the columns below
    heads = c.get("heads", {})
    if heads.get("left"):
        label(s, "Column head left", ICON_X, HEAD_Y, MID_X - ICON_X - G, HEAD_H, [(heads["left"], 1, False)], BODY, INK)
    if heads.get("middle"):
        label(s, "Column head middle", MID_X, HEAD_Y, pill_x - MID_X - G, HEAD_H, [(heads["middle"], 1, False)], BODY, INK)
    if heads.get("right"):
        label(s, "Column head right", pill_x, HEAD_Y, PILL_W, HEAD_H, [(heads["right"], 1, False)], BODY, INK, PP_ALIGN.CENTER)

    # each ribbon is one group, so one item moves as one piece
    for i, it in enumerate(items):
        p = f"Ribbon {i + 1}"
        g = named(s.shapes.add_group_shape(), p)
        y = RIBBON_TOP + i * rh
        mid = y + rh / 2
        ribbon(g, f"{p} band", y, y + rh, cy - R + i * sl, cy - R + (i + 1) * sl, cy, steps[i])
        ic = named(icon(g, it["icon"], ICON_X, mid - ICON / 2, ICON, color=WHITE, weight=1.75), f"{p} icon")
        for k, sub in enumerate(ic.shapes):
            sub.name = f"{p} icon line {k + 1}"
        nm = label(g, f"{p} heading", NAME_X, y + 0.02, NAME_W, rh - 0.04, [(it["name"], HEAD / BODY, False, WHITE), (it["tag"], 1, False, WHITE)], BODY, WHITE)
        nm.text_frame.paragraphs[0].line_spacing = 0.9
        label(g, f"{p} lead", MID_X, y + 0.02, pill_x - MID_X - G, rh - 0.04, [(it["lead"], 1, True, WHITE), (it["body"], 1, False, WHITE)], BODY, WHITE)
        cap = named(round_ends(box(g, pill_x, mid - ph / 2, PILL_W, ph, fill=WHITE, kind=MSO_SHAPE.ROUNDED_RECTANGLE)), f"{p} number")
        words(cap, [(it["hero"], 1, True, NAVY), (it["hero_label"], BODY / hero, False, INK)], hero, NAVY)
        cap.text_frame.paragraphs[0].line_spacing = 0.85

    hub(s, c["hub"], cy)

    # foot: what follows the ribbons, and the one main risk in red
    if c.get("then"):
        foot(s, "Next step", L, RX - L - G, c["then"], PALEST, NAVY)
    if c.get("stop"):
        foot(s, "Main risk", RX, R_ - RX, c["stop"], RTINT, RED)

    finish(s, c)


def hub_fan(s, d):
    draw(s, d["content"])


bs.STRUCTURES["hub_fan"] = hub_fan


def spec(c):
    return dict(structure="hub_fan", tracker=c["tracker"], title=c["title"], no_source=True, content=c)


if __name__ == "__main__":
    bs.build(bs.clean([spec(CONTENT)]), "Template test", "Hub with a fan of ribbons", os.path.join(HERE, "hub_fan.pptx"))
    bs.build(bs.clean([spec(placeholder(n)) for n in (3, 4, 6)]), "Template test", "Hub with a fan, 3, 4 and 6 ribbons", os.path.join(HERE, "hub_fan_alt.pptx"))
    bs.build(bs.clean([spec(stress())]), "Template test", "Hub with a fan, stress test", os.path.join(HERE, "hub_fan_stress.pptx"))
    for w in bs.STATE["warn"]:
        print(w)
    print("built")
