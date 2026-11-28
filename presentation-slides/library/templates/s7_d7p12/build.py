"""Blank design template: two ways of working on one line, joined by a plus. Each way is drawn as a picture of how it works: a pale disc
where one speaker sends to a few people, and a larger blue disc where everyone is linked round a ring. A line runs through both
discs, with a plus between them. Under each disc sit its name, its points, and a closing line with what it delivers.
Form taken from a professional deck (one way against many way, joined by a plus on a long rule), made better: the two pictures become filled discs of
different size, so the stronger way is the hero, and one red speaker in each picture marks who starts the talk.
All words live in CONTENT; draw() holds layout only. Takes 2 to 4 points a side. Needs qkit.py and dkit.py in this folder. All editable PowerPoint."""
import math

from dkit import ground
from kit import RED  # noqa: E402
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_CONNECTOR, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  Inches, Pt, bold_leads, box, bullets, group, make, mark, named, plain, poly, qn, rgb, rule, tidy_footer, write)

P1 = "Reach is wide | short line on how this way works and where it stops"
P2 = "Trust builds | short line on how this way works and what it adds"
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "left": {"heading": "Way one", "line": "One to many", "points": ["Reach is wide | short line on how this way works and why it matters", "Cost is low | short line on what it takes to run it and why it matters", "Speed is high | short line on how fast it lands and why it matters", "Voice is lost | short line on where this way stops and why it matters"], "close": "Delivers the first result but | only the start of the second"},
    "right": {"heading": "Way two", "line": "Many to many", "points": ["Trust builds | short line on how this way works and why it matters", "Ideas surface | short line on what people add and why it matters", "Change sticks | short line on why it lasts longer and why it matters", "Effort rises | short line on what it asks of leaders and why it matters"], "close": "Delivers the second and third results | by giving each a voice"},
}
ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           left=dict(CONTENT["left"], points=[P1, P1]), right=dict(CONTENT["right"], points=[P2, P2]))
S1 = "Lead words | short line on how this way works"
ALT2 = dict(CONTENT, left=dict(CONTENT["left"], points=[S1] * 3), right=dict(CONTENT["right"], points=[S1] * 3))
LP = "Lead words | a longer line on how this way works, and for whom"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              left={"heading": "A longer way one", "line": "A longer short line", "points": [LP] * 4, "close": "Delivers the first result and only a longer start of the second result here"},
              right={"heading": "A longer way two", "line": "A longer short line", "points": [LP] * 4, "close": "Delivers the second result and the third result by giving each person a voice"})

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Way name 20, way line 24. Points 70 each, one line, 4 a side. Closing line 60, one line.
Each disc is one group of people icons and arrows. The right disc is larger because it is the stronger way; keep it so. The one highlighted person in each disc is the speaker.
Each side's words are one group: name, points and closing band. Bold lead words: select the first words and bold them.
Start from the alt file: slide 2 has 2 points a side, slide 3 has 3. The main file has 4."""

CXM = (L + R_) / 2
COL = (R_ - L - 0.9) / 2                # column width
LR, RR = 1.24, 1.58                     # disc radii
SPAN = 1.42                             # rule from each disc to the plus; the same on both sides
LX = CXM - 0.32 - SPAN - LR             # disc centres
RX = CXM + 0.32 + SPAN + RR
AY = TOP + 0.10 + RR                    # the line through both discs
CLOSE_H = 0.70


def arrow(s, x1, y1, x2, y2, name, color, w=1.25, both=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(w)
    ln = c.line._get_or_add_ln()
    if both:
        ln.append(ln.makeelement(qn("a:headEnd"), {"type": "triangle", "w": "med", "len": "med"}))
    ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))
    c._element.spPr.append(c._element.spPr.makeelement(qn("a:effectLst"), {}))
    c.name = name
    return c


def one_way(s):
    g = group(s, "Picture one")
    named(box(g, LX - LR, AY - LR, 2 * LR, 2 * LR, fill=PALE, kind=MSO_SHAPE.OVAL), "Picture one disc")
    sx = LX - 0.62
    k = 0.42
    named(box(g, sx - 0.31, AY - 0.31, 0.62, 0.62, fill=RED, kind=MSO_SHAPE.OVAL), "Picture one speaker disc")
    mark(g, "user", sx - 0.2, AY - 0.2, 0.40, WHITE, "Picture one speaker", 1.7)
    spots = [(0.62 + 0.92 * math.cos(math.radians(a)) - 0.0, 0.92 * math.sin(math.radians(a))) for a in (-62, -31, 0, 31, 62)]
    spots = [(dx - 0.62 + 0.0, dy) for dx, dy in spots]
    for i, (dx, dy) in enumerate(spots):
        x, y = sx + 0.62 + dx, AY + dy
        mark(g, "user", x - k * 0.45, y - k * 0.45, k * 0.9, NAVY, f"Picture one person {i + 1}", 1.5)
    for i, (dx, dy) in enumerate(spots):
        px_, py_ = sx + 0.62 + dx + 0.0, AY + dy
        ux, uy = px_ - sx, py_ - AY
        d = math.hypot(ux, uy)
        ux, uy = ux / d, uy / d
        arrow(g, sx + ux * 0.34, AY + uy * 0.34, px_ - ux * (k * 0.45 + 0.08), py_ - uy * (k * 0.45 + 0.08), f"Picture one arrow {i + 1}", NAVY, 1.25)


def many_way(s):
    g = group(s, "Picture two")
    named(box(g, RX - RR, AY - RR, 2 * RR, 2 * RR, fill=BLUE, kind=MSO_SHAPE.OVAL), "Picture two disc")
    r = RR * 0.68
    n = 8
    k = 0.34
    P = [(RX + r * math.cos(math.radians(a)), AY + r * math.sin(math.radians(a))) for a in range(-90, 270, 360 // n)]
    named(box(g, RX - r, AY - r, 2 * r, 2 * r, line=WHITE, lw=1.25, kind=MSO_SHAPE.OVAL), "Picture two ring")
    for i, (x, y) in enumerate(P):
        ux, uy = RX - x, AY - y
        d = math.hypot(ux, uy)
        ux, uy = ux / d, uy / d
        arrow(g, x + ux * 0.22, y + uy * 0.22, RX - ux * 0.27, AY - uy * 0.27, f"Picture two spoke {i + 1}", WHITE, 1.0, True)
    for i, (x, y) in enumerate(P):
        named(box(g, x - 0.2, y - 0.2, 0.4, 0.4, fill=BLUE, kind=MSO_SHAPE.OVAL), f"Picture two person {i + 1} ground")
        mark(g, "user", x - k / 2, y - k / 2, k, WHITE, f"Picture two person {i + 1}", 1.5)
    named(box(g, RX - 0.24, AY - 0.24, 0.48, 0.48, fill=RED, kind=MSO_SHAPE.OVAL), "Picture two speaker disc")
    mark(g, "user", RX - 0.16, AY - 0.16, 0.32, WHITE, "Picture two speaker", 1.6)


def words(s, role, d, x, w, strong):
    g = group(s, role)
    y = AY + RR + 0.10
    write(g, x, y, w, 0.34, [(d["heading"], 1, True)], f"{role} name", pt=H_PT if not strong else 22, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    write(g, x, y + 0.02, w, 0.32, [(d["line"], 1, False)], f"{role} line", pt=MIN_PT, color="5E6E7A", floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
    y += 0.40
    rule(g, x, y, x + w, y, f"{role} rule", color=BLUE if strong else "8FA6B5", w=1.5)
    pts = d["points"]
    ph = len(pts) * 0.27 + 0.08
    tb = write(g, x, y + 0.08, w, ph, [(plain(t), 1, False) for t in pts], f"{role} points", color=INK, floor=MIN_PT)
    cy = y + 0.08 + ph - 0.06
    bold_leads(tb, pts)
    bullets(tb, BLUE)
    rule(g, x, cy + 0.02, x + w, cy + 0.02, f"{role} close rule", color=RED, w=1.25)
    tb = write(g, x, cy + 0.06, w, CLOSE_H - 0.06, [(plain(d["close"]), 1, False)], f"{role} close", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    bold_leads(tb, [d["close"]])


def draw(slide, content):
    ground(slide)
    # the line through both pictures, with the plus at its centre
    g = group(slide, "Axis")
    px = CXM
    rule(g, L, AY, LX - LR, AY, "Axis left", color=NAVY, w=1.75)
    rule(g, LX + LR, AY, px - 0.31, AY, "Axis centre left", color=NAVY, w=1.75)
    rule(g, px + 0.31, AY, RX - RR, AY, "Axis centre right", color=NAVY, w=1.75)
    rule(g, RX + RR, AY, R_, AY, "Axis right", color=NAVY, w=1.75)
    named(box(g, px - 0.26, AY - 0.26, 0.52, 0.52, fill=NAVY, kind=MSO_SHAPE.MATH_PLUS), "Plus")
    one_way(slide)
    many_way(slide)
    words(slide, "Way one", content["left"], L, COL, False)
    words(slide, "Way two", content["right"], R_ - COL, COL, True)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d7p12", draw, CONTENT, "s7_d7p12.pptx", NOTES)
    make("s7_d7p12", draw, [ALT, ALT2], "s7_d7p12_alt.pptx", NOTES)
    make("s7_d7p12", draw, STRESS, "s7_d7p12_stress.pptx", NOTES)
