"""Map with hub callouts and a stat list. Highlighted countries each join by a leader to a callout with a count; icon stats sit beside.
Form taken from a professional deck. All words live in CONTENT; draw() holds layout only.
Works for 2, 4 or 6 hubs, and 3 to 5 stats. All editable PowerPoint: one named shape per country; each hub is one group with its leader."""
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

from maps import world_map  # noqa: E402

BOUNDS = (62, -12, 146, 54)
HUBS = [("India", 79, 22), ("China", 104, 35), ("Indonesia", 114, -1), ("Japan", 138, 36), ("Thailand", 101, 15), ("Kazakhstan", 68, 48)]
ORDER = {2: [0, 1], 4: [0, 1, 2, 3], 6: [5, 1, 0, 3, 4, 2]}
ICONS = ["hand-coins", "landmark", "users", "wallet", "globe"]
HEROES = ["Rs XX Cr", "XX%", "XXx", "Rs XX Cr", "XX%"]


def placeholder(n=4, stats=4):
    return base(
        head="Heading for the map states what the hubs show",
        hubs=[dict(country=HUBS[k][0], spot=HUBS[k][1:], count="XX", name=f"Hub heading {i + 1}", points=["Short point goes here", "Short point goes here"]) for i, k in enumerate(ORDER[n])],
        stats_head="Heading for the stats",
        stats=[dict(icon=ICONS[i], hero=HEROES[i], body="Short supporting line goes here, with enough words to run on to a second line") for i in range(stats)],
    )


CONTENT = placeholder()
CONTENT["notes"] = (LIMITS + "Map heading: 60. Hub count: 5. Hub heading: 20. Hub point: 26, two each. Stats heading: 30. Stat text: 85. "
                    "To add or remove a hub: do not redraw. Start from the alt file: slide 2 has 2 hubs, slide 3 has 6. Each hub is one group with its leader. To highlight another country, click it on the map and change its fill; every country is a named shape.")


def stress():
    c = long_page(placeholder(6, 4))
    for h in c["hubs"]:
        h.update(count="1,250", name="Longest hub heading", points=["Longest point goes here"] * 2)
    for t, v in zip(c["stats"], ("Rs 1,250 to 1,500 Cr", "12.5% to 18.5%", "11.5x to 14.5x", "Rs 1,250 Cr")):
        t.update(hero=v, body="Longest supporting line runs to two full lines here, with XX%")
    return c


SPLIT = L + 9.0
RX0 = SPLIT + G
CARD_W = 2.2
MAP_X = L + PAD + CARD_W + 0.1
MAP_W = SPLIT - PAD - CARD_W - 0.1 - MAP_X
MAP_Y = STAGE_Y + 0.6
K = MAP_W / (BOUNDS[2] - BOUNDS[0])
BADGE = 0.62


def draw(s, c):
    H = STAGE_B - STAGE_Y
    panel(s, "Map panel", L, STAGE_Y, SPLIT - L, H, NAVY)
    panel(s, "Right panel", RX0, STAGE_Y, R_ - RX0, H, BLUE)
    hubs = c["hubs"]
    m = world_map(s, MAP_X, MAP_Y, MAP_W, fill=BLUE, highlight={h["country"]: PALE for h in hubs}, bounds=BOUNDS, line=NAVY)
    for sh in list(m.shapes):
        if sh.name == "Map Russia":             # cut by the top edge of this view, so it would draw as a band
            sh._element.getparent().remove(sh._element)
    label(s, "Map heading", L + PAD, STAGE_Y + 0.08, SPLIT - L - 2 * PAD, 0.36, [(c["head"], 1, True)], HEAD, WHITE)
    rows = (len(hubs) + 1) // 2
    top = STAGE_Y + 0.5
    ch = (STAGE_B - 0.1 - top - (rows - 1) * G) / rows
    ch2 = min(ch, 1.3)
    # west hubs take the left column, east hubs the right, each column in order of latitude
    srt = sorted(range(len(hubs)), key=lambda i: hubs[i]["spot"][0])
    half = len(hubs) // 2
    cols = (sorted(srt[:half], key=lambda i: -hubs[i]["spot"][1]), sorted(srt[half:], key=lambda i: -hubs[i]["spot"][1]))
    for side, col in enumerate(cols):
        for r, i in enumerate(col):
            h = hubs[i]
            q = f"Hub {i + 1}"
            g = named(s.shapes.add_group_shape(), q)
            x = L + PAD if side == 0 else SPLIT - PAD - CARD_W
            y = top + r * (ch + G) + (ch - ch2) / 2
            sx = MAP_X + (h["spot"][0] - BOUNDS[0]) * K
            sy = MAP_Y + (BOUNDS[3] - h["spot"][1]) * K
            my = y + ch2 / 2
            ex = x + CARD_W if side == 0 else x
            rule(g, f"{q} leader out", ex, my, sx, my, WHITE)
            rule(g, f"{q} leader in", sx, my, sx, sy, WHITE)
            oval(g, f"{q} dot", sx, sy, 0.07, fill=WHITE)
            panel(g, f"{q} card", x, y, CARD_W, ch2, BLUE)
            b = named(box(g, x + 0.08, y + 0.08, BADGE, 0.42, fill=WHITE, kind=MSO_SHAPE.ROUNDED_RECTANGLE), f"{q} count")
            words(round_ends(b), [(h["count"], 1, True)], BODY, NAVY)
            label(g, f"{q} heading", x + BADGE + 0.14, y + 0.08, CARD_W - BADGE - 0.2, 0.42, [(h["name"], 1, True)], BODY, WHITE)
            label(g, f"{q} points", x + 0.1, y + 0.52, CARD_W - 0.16, ch2 - 0.54, [(t, 1, False) for t in h["points"]], BODY, WHITE, anchor=MSO_ANCHOR.TOP)

    x, w = RX0 + PAD, R_ - RX0 - 2 * PAD
    label(s, "Stats heading", x, STAGE_Y + 0.08, w, 0.36, [(c["stats_head"], 1, True)], HEAD, WHITE)
    st = c["stats"]
    t0 = STAGE_Y + 0.48
    sh = (STAGE_B - 0.06 - t0) / len(st)
    isz = 0.46
    pt = size_for([d["hero"] for d in st], w - isz - G, (MIDSIZE, HEAD))
    for i, d in enumerate(st):
        q = f"Stat {i + 1}"
        g = named(s.shapes.add_group_shape(), q)
        y = t0 + i * sh
        rule(g, f"{q} rule", x, y, x + w, y, PALE, 0.75)
        icon_named(g, f"{q} icon", d["icon"], x, y + (sh - isz) / 2, isz, WHITE)
        label(g, f"{q} text", x + isz + G, y + 0.02, w - isz - G, sh - 0.04, [(d["hero"], pt / BODY, True, WHITE), (d["body"], 1, False, WHITE)], BODY, WHITE)
    feet(s, c)
    pass
    finish(s, c)


if __name__ == "__main__":
    build_all("map_hubs", draw, "Map hubs", CONTENT, [placeholder(2, 3), placeholder(6, 5)], stress())
