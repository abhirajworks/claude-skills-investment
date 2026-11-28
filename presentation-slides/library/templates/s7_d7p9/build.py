"""Blank design template: an S curve rising through tonal strata. The curve climbs across the page; everything under it, cut by level,
forms a hill of three tonal bands, and each band carries its own name in large type at the right. Stages sit on the curve as flags
with a name and a quote; one stage is the hero, with a larger ring and larger name.
Form taken from a professional deck (a red S curve with flags and three brackets at the right), made better: the brackets become filled strata, so
height on the curve is read as a phase at a glance, and the one stage that matters is marked.
All words live in CONTENT; draw() holds layout only. Takes 4 to 7 stages. Needs qkit.py and dkit.py in this folder. All editable PowerPoint."""
import math

from dkit import ground
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  Inches, box, curve, group, make, named, poly, qn, rgb, rule, tidy_footer, write)
from pptx.enum.text import MSO_ANCHOR  # noqa: E402
from kit import FONT, Pt  # noqa: E402

Q = "Short quote in their voice"
WORDS = ["one", "two", "three", "four", "five", "six", "seven"]


def stages(n, hero, q=Q, name="Stage {}"):
    at = [0.14, 0.30, 0.40, 0.49, 0.58, 0.71, 0.89] if n >= 7 else [0.18, 0.35, 0.46, 0.57, 0.69, 0.88] if n == 6 else [0.19, 0.35, 0.49, 0.63, 0.80] if n == 5 else [0.19, 0.40, 0.58, 0.78]
    QS = ["I know a change is coming their way soon", "I get why it matters to us", "I am on board with it", "I am trying the new way", "I do it every day now", "It is just how we work"]
    return [{"name": name.format(WORDS[i]), "quote": (q if q != Q else QS[i % 6]), "at": at[i], "hero": i == hero} for i in range(n)]


BANDS = [{"heading": "Behaviour change", "text": "People act in new ways without being asked, and the results show up in the numbers each quarter"},
         {"heading": "Engagement", "text": "People take part, test the change and start to argue for it with others around them"},
         {"heading": "Communication", "text": "People hear the message and know a change is coming their way soon"}]
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "axis_y": "Vertical measure, unit", "axis_x": "Horizontal measure, period",
    "note": "How to read: height on the curve shows the level of support people give; the bands at the right at the right name the phase",
    "stages": stages(6, 4),
    "bands": BANDS,
}
ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit", stages=stages(4, 2))
ALT2 = dict(CONTENT, stages=stages(7, 4))
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              stages=stages(6, 4, "A longer quote in a voice", "Longer stage {}"),
              bands=[{"heading": "A longer phase heading", "text": "A longer line on what this phase brings and why, to the end of two lines"}] * 3)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Axis label 26. Stage name 20. Reading note 90, one line. Stage quote 30, one line. Phase heading 24, phase line 110.
The curve and the three bands are freeforms. Each stage is one group: dot, flag line, name and quote; slide a stage along the curve with its group. In the script, 'at' sets where it sits, from 0 to 1.
One stage is the hero: larger ring and larger name. Move that mark if the point of the page changes.
Start from the alt file: slide 2 has 4 stages, slide 3 has 7. The main file has 6."""

X0 = L + 0.42                 # vertical axis
X1 = R_                       # strata end on the margin
Y1 = BOTTOM - 0.34            # horizontal axis
Y0 = TOP + 1.04               # the top of the curve
LEV = [0.0, 0.215, 0.56, 1.0]  # levels of the strata, from the foot
TONES = ["F3F8FC", "E8F2F8", "DCECF5"]  # bottom, middle, top: light steps, so the curve stays the strongest line
TEXT = [INK, INK, INK]
CRV = NAVY


def f(t):
    """Height on the curve, 0 to 1, for a place along it, 0 to 1. A logistic S scaled to run from 0 to 1."""
    g = lambda u: 1 / (1 + math.exp(-9.5 * (u - 0.46)))
    return (g(t) - g(0)) / (g(1) - g(0))


def at(t):
    return X0 + 0.02 + t * (CW), Y1 - f(t) * (Y1 - Y0)


CW = X1 - X0 - 0.02


def inv(v):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m = (lo + hi) / 2
        if f(m) < v:
            lo = m
        else:
            hi = m
    return lo


def strata(s, bands):
    g = group(s, "Strata")
    for i in range(3):
        lo, hi = LEV[i], LEV[i + 1]
        a, b = inv(lo) if lo > 0 else 0.0, inv(hi * 0.9999)
        n = 40
        pts = [at(a + (b - a) * j / n) for j in range(n + 1)]
        yt, yb = Y1 - hi * (Y1 - Y0), Y1 - lo * (Y1 - Y0)
        pts = pts + [(X1, pts[-1][1]), (X1, yb)]
        poly(g, pts, TONES[i], f"Stratum {i + 1}")
        d = bands[2 - i]
        tw = 3.75
        xl = X1 - tw - 0.16
        ty = max(yt + 0.03, at((xl - X0 - 0.02) / CW)[1] + 0.1)     # stay under the curve, so the box never pokes above the hill
        tb = write(g, xl, ty, tw, yb - ty - 0.03, [(d["heading"], H_PT / BODY_PT, True), (d["text"], 1, False)], f"Stratum {i + 1} text", color=TEXT[i], floor=BODY_PT, anchor=MIDDLE)
        tb.fill.solid()
        tb.fill.fore_color.rgb = rgb(TONES[i])


def stem(st):
    return 1.25 if st.get("hero") else 0.86          # the hero's words sit one row higher, clear of its neighbours


def box_h(st):
    return 0.84 if st.get("hero") else 0.66


def flag_text(s, i, st, prev):
    """prev is the stage before (or None). The words never reach back over that stage's stem."""
    role = f"Stage {i + 1}"
    g = group(s, f"{role} text group")
    x, y = at(st["at"])
    hero = st.get("hero")
    pt = 22 if hero else H_PT
    up, hh = stem(st), box_h(st)
    tw = min(2.7, x - 0.1 - X0 - 0.04)
    if prev is not None:
        px, py = at(prev["at"])
        if y - up + hh > py - stem(prev) and y - up < py:
            tw = min(tw, x - px - 0.26)
    tb = write(g, x - tw - 0.08, y - up, tw, hh, [(st["name"], 1, True)], f"{role} text", pt=pt, color=NAVY if hero else INK, floor=pt, align=PP_ALIGN.RIGHT)
    q = tb.text_frame.add_paragraph()
    q.alignment = PP_ALIGN.RIGHT
    r = q.add_run()
    r.text = st["quote"]
    r.font.name, r.font.size, r.font.bold = FONT, Pt(BODY_PT), False
    r.font.color.rgb = rgb(INK)


def flag(s, i, st):
    role = f"Stage {i + 1}"
    g = group(s, role)
    x, y = at(st["at"])
    hero = st.get("hero")
    rule(g, x, y, x, y - stem(st), f"{role} flag line", color=NAVY, w=1.25)
    d = 0.34 if hero else 0.2
    if hero:
        named(box(g, x - d / 2 - 0.09, y - d / 2 - 0.09, d + 0.18, d + 0.18, fill=WHITE, line=NAVY, lw=1.5, kind=MSO_SHAPE.OVAL), f"{role} ring")
    named(box(g, x - d / 2, y - d / 2, d, d, fill=NAVY, line=WHITE, lw=1.5, kind=MSO_SHAPE.OVAL), f"{role} dot")


def draw(slide, content):
    ground(slide)
    prev = None
    for i, st in enumerate(content["stages"][:7]):      # the words go first, so nothing drawn later can cover them
        flag_text(slide, i, st, prev)
        prev = st
    write(slide, 4.2, BOTTOM + 0.06, 8.9, 0.28, [(content["note"], 1, False)], "Reading note", color="5E6E7A", floor=BODY_PT, align=PP_ALIGN.RIGHT)
    strata(slide, content["bands"])
    n = 60
    curve(slide, [at(j / n) for j in range(n + 1)], "S curve", color=CRV, w=4.5, head=False)
    # axes
    g = group(slide, "Axes")
    curve(g, [(X0, Y1 + 0.02), (X0, TOP + 0.04)], "Vertical axis", color=INK, w=1.5)
    curve(g, [(X0 - 0.02, Y1), (X1, Y1)], "Horizontal axis", color=INK, w=1.5)
    t = write(g, L, (Y1 + TOP) / 2 - 1.4, 2.8, 0.32, [(content["axis_y"], 1, False)], "Vertical axis label", color=INK, floor=MIN_PT, align=PP_ALIGN.CENTER, anchor=MIDDLE)
    t.width, t.height = Inches(0.32), Inches(2.8)
    t.text_frame._txBody.find(qn("a:bodyPr")).set("vert", "vert270")
    write(g, X0, Y1 + 0.04, X1 - X0, 0.3, [(content["axis_x"], 1, False)], "Horizontal axis label", color=INK, floor=MIN_PT, align=PP_ALIGN.CENTER, anchor=MIDDLE)
    for i, st in enumerate(content["stages"][:7]):
        flag(slide, i, st)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d7p9", draw, CONTENT, "s7_d7p9.pptx", NOTES)
    make("s7_d7p9", draw, [ALT, ALT2], "s7_d7p9_alt.pptx", NOTES)
    make("s7_d7p9", draw, STRESS, "s7_d7p9_stress.pptx", NOTES)
