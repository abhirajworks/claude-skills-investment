"""A top node splits by arrows into ringed parts, each with its points below. Form taken from a professional deck.
All words live in CONTENT; draw() holds layout only. Works for 2 to 4 parts. All editable PowerPoint: each part is one named group with its arrow."""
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


ORD = ["one", "two", "three", "four"]
ICONS = ["target", "sprout", "users", "shield-check"]
HEROES = ["XX%", "Rs XX Cr", "XXx", "XX%"]
FOOT = "Short supporting line goes here, long enough to run across two full lines, with XX% and Rs XX Cr as the key numbers, so the page reads as filled"
POINT = "Short point goes here, with enough words to run on to a second line"


def placeholder(n=3):
    return dict(
        tracker="TEMPLATE TEST",
        title="Action title states the finding in one full sentence",
        source="Source: add source",
        node=dict(icon="building-2", name="Heading for the top node", body="Short supporting line goes here, with enough words to run on to a full second line of detail, as a real one will do on this band",
                  hero="Rs XX Cr", hero_label="short label goes here"),
        parts=[dict(icon=ICONS[i], tag="Short tag", name=f"Heading {ORD[i]}", hero=HEROES[i], hero_label="short label goes here", points=[POINT] * (3 if n <= 3 else 2)) for i in range(n)],
        then=dict(head="Next step heading", body="Short supporting line goes here with XX%"),
        stop=dict(head="Main risk heading", body=FOOT),
    )


CONTENT = placeholder()
CONTENT["notes"] = 'Limits, in characters. Title: up to 95 characters, two lines at most. Source: up to 190 characters, one line. Top node heading: 50. Top node text: 130. Top node number: 22, for example Rs 1,250 to 1,500 Cr. Part tag: 14. Part heading: 26. Part number: 22; all part numbers share one size. Part label: 40. Each point: 70, two points at 4 parts, three at 3 or fewer. Next step: 45. Main risk: 150. To add or remove a part: do not redraw. Start from the alt file: slide 2 has 2 parts, slide 3 has 4. Each part is one group with its arrow.'


def stress():
    c = placeholder(4)
    c["title"] = "Action title states the finding in one full sentence and runs on to a second line, as a long finding will do on a real page"
    c["source"] = "Source: add source, with the long form of a real line that names the filing, the model, the management call and the date, and states how the figures were adjusted and rounded for this page"
    c["node"].update(name="Longest heading for the top node runs across here", hero="Rs 1,250 to 1,500 Cr", hero_label="longest short label goes here")
    heroes = ["Rs 1,250 to 1,500 Cr", "12.5%", "12.5% to 18.5%", "11.5x to 14.5x"]
    for p, h in zip(c["parts"], heroes):
        p.update(tag="Longest tag", name="Longest heading here", hero=h, hero_label="longest label", points=["Longest point goes here, with enough words to fill two lines", "Longest point goes here, with enough words to fill two lines"])
    return c


# grid, inches
STAGE_Y = 1.06
BAND_H = 0.88
BAR_Y = STAGE_Y + BAND_H + 0.08
BAR_H = 0.14
RING_R = 0.38
RING_Y = BAR_Y + BAR_H + 0.22 + RING_R     # centre of the rings
COL_Y = RING_Y - 0.1                       # columns start behind the rings
COL_B = FOOT_Y - G
P = 0.2


def hero_pt(values, room):
    for pt in (HERO, MIDSIZE):
        if max(_width(v, pt, True) for v in values) <= room:
            return pt
    return HEAD


def draw(s, c):
    parts = c["parts"]
    n = len(parts)
    steps = ramp(n + 1)[1:]
    W = R_ - L
    cw = (W - (n - 1) * G) / n
    cx0 = L + cw / 2

    # top band: heading to the left of the node, hero to the right
    g = named(s.shapes.add_group_shape(), "Top node")
    panel(g, "Top node band", L, STAGE_Y, W, BAND_H, NAVY)
    mid = (L + R_) / 2
    cy = STAGE_Y + BAND_H / 2
    nd = c["node"]
    oval(g, "Top node ring", mid, cy, 0.38, fill=WHITE)
    icon_named(g, "Top node icon", nd["icon"], mid - 0.22, cy - 0.22, 0.44, NAVY)
    side = mid - 0.42 - G - L - P
    label(g, "Top node text", L + P, STAGE_Y + 0.04, side, BAND_H - 0.08, [(nd["name"], HEAD / BODY, True, WHITE), (nd["body"], 1, False, WHITE)], BODY, WHITE)
    hx = mid + 0.42 + G + 0.1
    pt = hero_pt([nd["hero"]], 2.9)
    hw = _width(nd["hero"], pt, True) + 0.1
    label(g, "Top node number", hx, STAGE_Y + 0.04, hw, BAND_H - 0.08, [(nd["hero"], 1, True)], pt, WHITE)
    label(g, "Top node number label", hx + hw + G, STAGE_Y + 0.04, R_ - P - hx - hw - G, BAND_H - 0.08, [(nd["hero_label"], 1, False)], BODY, WHITE)

    # branch: trunk into a bar; each arrow belongs to its part
    g = named(s.shapes.add_group_shape(), "Branch")
    named(box(g, mid - 0.09, STAGE_Y + BAND_H - 0.02, 0.18, BAR_Y - STAGE_Y - BAND_H + 0.04, fill=BLUE), "Branch trunk")
    named(box(g, cx0 - 0.09, BAR_Y, (n - 1) * (cw + G) + 0.18, BAR_H, fill=BLUE), "Branch bar")

    pt = hero_pt([p["hero"] for p in parts], cw - 2 * P)
    for i, p in enumerate(parts):
        q = f"Part {i + 1}"
        g = named(s.shapes.add_group_shape(), q)
        x = L + i * (cw + G)
        cx = x + cw / 2
        panel(g, f"{q} fill", x, COL_Y, cw, COL_B - COL_Y, steps[i])
        arrow = named(box(g, cx - 0.2, BAR_Y + 0.02, 0.4, RING_Y - RING_R - BAR_Y - 0.03, fill=BLUE, kind=MSO_SHAPE.DOWN_ARROW), f"{q} arrow")
        arrow.adjustments[0] = 0.45
        oval(g, f"{q} ring", cx, RING_Y, RING_R, fill=WHITE)
        icon_named(g, f"{q} icon", p["icon"], cx - 0.22, RING_Y - 0.22, 0.44, NAVY)
        tw = cw / 2 - RING_R - P - 0.08
        label(g, f"{q} tag", x + P, COL_Y + 0.08, tw, 0.5, [(p["tag"], 1, False)], BODY, WHITE)
        y = RING_Y + RING_R + 0.04
        label(g, f"{q} heading", x + P, y, cw - 2 * P, 0.32, [(p["name"], 1, True)], HEAD, WHITE)
        y += 0.31
        hh = pt * 1.2 / 72 + 0.03
        label(g, f"{q} hero", x + P, y, cw - 2 * P, hh, [(p["hero"], 1, True)], pt, WHITE)
        label(g, f"{q} hero label", x + P, y + hh - 0.03, cw - 2 * P, 0.25, [(p["hero_label"], 1, False)], BODY, WHITE)
        y += hh + 0.22
        pts = label(g, f"{q} points", x + P, y, cw - 2 * P, COL_B - 0.04 - y, [(t, 1, False) for t in p["points"]], BODY, WHITE, anchor=MSO_ANCHOR.TOP)
        for para in pts.text_frame.paragraphs:
            para.space_after = Pt(2)

    if c.get("then"):
        foot(s, "Next step", L, 5.0, c["then"], PALEST, NAVY)
    if c.get("stop"):
        foot(s, "Main risk", L + 5.0 + G, R_ - L - 5.0 - G, c["stop"], RTINT, RED)
    pass
    finish(s, c)


def role_split(s, d):
    draw(s, d["content"])


bs.STRUCTURES["role_split"] = role_split


def spec(c):
    return dict(structure="role_split", tracker=c["tracker"], title=c["title"], no_source=True, content=c)


if __name__ == "__main__":
    bs.build(bs.clean([spec(CONTENT)]), "Template test", "Role split", os.path.join(HERE, "role_split.pptx"))
    bs.build(bs.clean([spec(placeholder(n)) for n in (2, 4)]), "Template test", "Role split, 2 and 4 parts", os.path.join(HERE, "role_split_alt.pptx"))
    bs.build(bs.clean([spec(stress())]), "Template test", "Role split, stress test", os.path.join(HERE, "role_split_stress.pptx"))
    for w in bs.STATE["warn"]:
        print(w)
    print("built")
