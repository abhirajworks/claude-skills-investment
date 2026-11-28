"""Blank design template: a tree of people with one spine. Tiers of figures widen down the page; one line of figures down the middle is
coloured and tied by a thick spine, and the rest stay pale, so the eye runs down the line that matters. Tiers are parted by thin
rules, with each label at the left and its own point level with it at the right. A side figure steps in from outside the tree.
Form taken from a professional deck (a figure tree with a coloured spine, points beside it), made better: each point now sits level with the tier it
speaks to, the spine is one bold shape, the closing line becomes a filled arrow band, and figures are clean editable shapes.
All words live in CONTENT; draw() holds layout only. Takes 3 or 4 tiers. Needs qkit.py and dkit.py in this folder. All editable PowerPoint."""
from dkit import ground
from kit import RED  # noqa: E402
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, curve, group, make, named, plain, poly, rule, tidy_footer, write)

P = "Lead words | short line on what this tier believes and what it must do, so that the message reaches the tier below"
T = [{"label": "Tier one", "role": "Chief and board", "count": 1, "point": "Sets the tone | short line on what the top tier believes and the message it must start, in its own words and by example"},
     {"label": "Tier two", "role": "Unit heads", "count": 3, "point": "Passes it on | short line on what this tier must hear, act on and pass on to the tier below, in its own words"},
     {"label": "Tier three", "role": "Line managers", "count": 5, "point": "Turns it into action | short line on how this tier turns the message into action, who it reaches and how it is checked"},
     {"label": "Tier four", "role": "Front line teams", "count": 7, "point": "Hears it from a boss | short line on what the front line needs to hear, from whom, how often and why"}]
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "tiers": T,
    "side": {"tier": 2, "label": "Side role"},
    "close": "Closing line: | short line on what the effort pays back, for whom and by when, set out in one full line here and now, in brief",
}
ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           tiers=[dict(T[0]), dict(T[1]), dict(T[2], count=7)], side={"tier": 1, "label": "Side role"})
LP = "Lead words | a longer line on what this tier believes, what it must do and how the message reaches the tier below"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              tiers=[dict(t, label="A longer tier", point=LP) for t in T], side={"tier": 2, "label": "Long role"},
              close="Closing line: | a longer line on what the effort pays back, when it pays back and to whom, to the end of the line")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Tier label 14. Point 120, level with its tier. Side role 10, under the arrow. Closing line 100.
Each tier is one group: rule, label and point; figures are their own groups. Each figure is one group of a head and a body. Colour stays on the spine only: the top is navy, the spine is blue and the last spine figure is red, because that is where the message must land.
The side figure steps in from outside the tree. Delete it if there is no such role.
Start from the alt file for 3 tiers. The main file has 4."""

LABW = 1.62                  # label column
XT = 6.85                    # points start here
TCX = (L + LABW + XT) / 2 + 0.06   # centre line of the tree
CLOSE_H = 0.56
GAP = 0.08
PITCH = 0.72                 # figure pitch


def person(s, x, y, h, col, role):
    """A figure from two shapes: a head and a shouldered body. x is the centre, y the top."""
    g = group(s, role)
    r = h * 0.17
    named(box(g, x - r, y, 2 * r, 2 * r, fill=col, kind=MSO_SHAPE.OVAL), f"{role} head")
    w = h * 0.56
    b = box(g, x - w / 2, y + 2 * r + h * 0.03, w, h - 2 * r - h * 0.03, fill=col, kind=MSO_SHAPE.ROUND_2_SAME_RECTANGLE)
    b.adjustments[0] = 0.42
    named(b, f"{role} body")
    return g


def draw(slide, content):
    ground(slide)
    tiers = content["tiers"][:4]
    n = len(tiers)
    y0 = TOP + 0.04
    rh = (BOTTOM - CLOSE_H - 0.12 - y0 - GAP * (n - 1)) / n
    fh = rh - 0.40
    mid = []
    for i, t in enumerate(tiers):
        y = y0 + i * (rh + GAP)
        role = f"Tier {i + 1}"
        g = group(slide, role)
        if i:
            rule(g, L, y - GAP / 2, R_, y - GAP / 2, f"{role} rule", color=PALE, w=1.0)
        write(g, L, y, LABW + 0.02, rh, [(t["label"], 1, True), (t.get("role", "Short role line"), 1, False)], f"{role} label", color=NAVY, floor=MIN_PT, anchor=MIDDLE)
        tb = write(g, XT + 0.1, y, R_ - XT - 0.26, rh, [(plain(t["point"]), 1, False)], f"{role} point", color=INK, floor=MIN_PT, anchor=MIDDLE)
        bold_leads(tb, [t["point"]])
        mid.append((y, g))
    # the spine, behind the figures: one bold shape from the top tier to the last
    fy = lambda i: y0 + i * (rh + GAP) + 0.30
    sp = group(slide, "Spine")
    for i in range(n - 1):
        top = fy(i) + fh - 0.01
        named(box(sp, TCX - 0.05, top, 0.10, fy(i + 1) - 0.42 - top, fill=BLUE), f"Spine link {i + 1}")    # from the feet to the tree bar only
    # tree lines
    for i, t in enumerate(tiers[1:], 1):
        c = t["count"]
        ty = fy(i) - 0.22
        tl = group(slide, f"Tier {i + 1} tree")
        half = (c - 1) / 2 * PITCH
        rule(tl, TCX - half, ty, TCX + half, ty, f"Tier {i + 1} tree bar", color=NAVY, w=1.25)
        for j in range(c):
            x = TCX + (j - (c - 1) / 2) * PITCH
            if True:
                curve(tl, [(x, ty), (x, fy(i) - 0.08)], f"Tier {i + 1} tree drop {j + 1}", color=NAVY, w=1.25)
    for i, t in enumerate(tiers):
        c = t["count"]
        for j in range(c):
            x = TCX + (j - (c - 1) / 2) * PITCH
            spine = j == (c - 1) // 2
            last = i == n - 1
            col = PALE
            if spine:
                col = RED if last else NAVY if i == 0 else BLUE
            person(slide, x, fy(i), fh, col, f"Tier {i + 1} figure {j + 1}")
    sd = content.get("side")
    if sd:
        i = sd["tier"]
        c = tiers[i]["count"]
        left = TCX - (c - 1) / 2 * PITCH
        x = left - PITCH - 0.50
        g = group(slide, "Side role")
        person(g, x, fy(i), fh, NAVY, "Side figure")
        named(box(g, x + 0.27, fy(i) + fh / 2 - 0.09, left - x - 0.54, 0.2, fill=NAVY, kind=MSO_SHAPE.RIGHT_ARROW), "Side arrow")
        write(g, x + 0.22, fy(i) + fh / 2 + 0.26, left - x - 0.44, 0.3, [(sd["label"], 1, False)], "Side label", color=NAVY, floor=MIN_PT, align=PP_ALIGN.CENTER, anchor=MIDDLE)
    g = group(slide, "Closing band")
    cy = BOTTOM - CLOSE_H
    poly(g, [(L, cy), (R_ - 0.24, cy), (R_ - 0.08, cy + CLOSE_H / 2), (R_ - 0.24, cy + CLOSE_H), (L, cy + CLOSE_H)], NAVY, "Closing shape")
    tb = write(g, L + 0.22, cy, R_ - L - 0.7, CLOSE_H, [(plain(content["close"]), 1, False)], "Closing text", pt=H_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    bold_leads(tb, [content["close"]])
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d7p13", draw, CONTENT, "s7_d7p13.pptx", NOTES)
    make("s7_d7p13", draw, [ALT], "s7_d7p13_alt.pptx", NOTES)
    make("s7_d7p13", draw, STRESS, "s7_d7p13_stress.pptx", NOTES)
