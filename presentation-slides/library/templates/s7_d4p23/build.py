"""Blank design template: ranked columns under a tapered wedge. Items run left to right from the longest to the shortest effect. One navy
shape is the hero: the first item's full-height column and the wedge that runs out of its top and tapers to nothing at the right edge, so
the wedge's depth over a column says how hard that item is hit. Under the wedge each column has an icon, a name, an arrow tag in a stepped
tone, a key number and its points. Light row labels and thin rules hold the rows. Form taken from a professional deck,
and made richer. All words live in CONTENT; draw() holds layout only. Takes 4 to 6 columns. Needs qkit.py in this folder.
All editable PowerPoint, no pictures. Each column is one named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, group, make, mark, named, plain, poly, rule, tidy_footer, write)
from kit import Pt, rgb  # noqa: E402

H1, H2 = 20, 14
ICONS = ["plane", "ship", "shield-check", "fuel", "car", "shopping-bag"]
WORDS = ["one", "two", "three", "four", "five", "six"]
TONES = ["2E7AA6", "62A5CC", "85B9D8", "A3CCE3", "CFE3EF"]
PT = ["Demand falls | short line on what moved and why it matters",
      "Recovery lags | second line on how long it lasts"]
HERO_PT = ["Demand falls | short line on what moved and why it leads",
           "Recovery lags | short line on how long it lasts",
           "Watch | the next signal and its date, and who moves first"]


WATCH = ["", "Watch | bookings each week", "Watch | port queues daily", "Watch | claims each month", "Watch | crack spreads", "Watch | footfall weekly"]
PAIRS = [("Flights cut", "Fleet idle"), ("Port delays", "Freight backlog"), ("Claims rise", "Cover tightens"), ("Fuel slump", "Refiners cut"),
         ("Sales drop", "Dealers shut"), ("Stores shut", "Web gains")]


def col(k, pts=None):
    if pts is None and k:
        a, b = PAIRS[k]
        pts = [f"{a} | line on what moved and why", f"{b} | line on how long it lasts", WATCH[k]]
    return {"name": f"Item name {WORDS[k]}", "icon": ICONS[k], "tag": f"Period {k + 1}", "value": "-XX%", "points": pts or (HERO_PT if k == 0 else PT)}


def page(n, **kw):
    d = {"title": "Action title states the finding in one full sentence", "source": "Source: add source",
         "hi": "Longest effect", "lo": "Shortest effect",
         "rows": ["Degree of effect, by length", "Item", "Return date", "Change in the measure", "Points for each item"],
         "close": "Plan for the long tail | the ranking says where to act first, where to wait and what to watch in between",
         "cols": [col(k) for k in range(n)]}
    d.update(kw)
    return d


CONTENT = page(6)
ALT = [page(5), page(4)]
LONG = ["Longer lead words | a longer line goes here on what moved and why", "Longer lead words | a longer line on how long it lasts",
        "Longer lead words | a longer line on what to watch next"]
STRESS = page(6, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot")
for k_, c_ in enumerate(STRESS["cols"]):
    c_.update(name="A longer item name here", tag="Late Period X", value="Rs 1,250 Cr")
    if k_:
        c_["points"] = LONG

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. End labels 20. Row labels 30. Item name 24. Tag 13. Number 8 in a narrow column. Closing line 85. Points: 3 of up to 60 each in a narrow column, 3 of 100 in the hero. Bold lead words: write 'Lead words | the rest'.
Put the item with the longest effect first: it takes the navy column, and the wedge runs from it. Tag tones step down from left to right; change a fill to retone.
Start from the alt file for other counts: slide 2 has 5 columns, slide 3 has 4. The main file has 6. Each column is one group with its icon, name, tag, number and points."""

X0 = L + 1.40            # columns start
GUT = 0.16
HERO = 1.40
W_Y, W_H = TOP + 0.04, 0.60
NAME_Y = W_Y + W_H + 0.08
TAG_Y = NAME_Y + 1.02
VAL_Y = TAG_Y + 0.50
PTS_Y = VAL_Y + 0.66
CLOSE_Y = PTS_Y + 2.10  # closing line under the plain columns


def ground(s):
    """A white page ground under the content, so the template's corner art stays out of the text."""
    named(box(s, 0, TOP - 0.02, 13.333, 7.2 - TOP, fill=WHITE), "Page ground")


def points(g, role, pts, x, y, w, h, pt, color):
    tb = write(g, x, y, w, h, [(plain(t), 1, False) for t in pts], f"{role} points", pt=pt, color=color, floor=MIN_PT)
    bold_leads(tb, pts)
    for p in tb.text_frame.paragraphs:
        p.space_after = Pt(6)


def column(s, k, q, x, w, n, unit_w):
    role = f"Column {k + 1}"
    g = group(s, role)
    hero = k == 0
    tc = WHITE if hero else NAVY
    isz = 0.46
    if hero:
        mark(g, q["icon"], x + 0.16, NAME_Y + 0.02, isz, WHITE, f"{role} icon", 1.6)
        write(g, x + 0.16, NAME_Y + 0.5, w - 0.3, 0.33, [(q["name"], 1, False)], f"{role} name", pt=H2, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    else:
        mark(g, q["icon"], x + (w - isz) / 2, NAME_Y + 0.02, isz, NAVY, f"{role} icon", 1.6)
        write(g, x, NAME_Y + 0.5, w, 0.33, [(q["name"], 1, False)], f"{role} name", pt=H2, color=NAVY, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    fill = WHITE if hero else TONES[min(k - 1, 4)]
    ink = NAVY if hero else (WHITE if k == 1 else INK)
    tw = unit_w - 0.16 if hero else w
    sh = named(box(g, x + (0.16 if hero else 0), TAG_Y, tw, 0.34, fill=fill, kind=MSO_SHAPE.PENTAGON), f"{role} tag fill")
    sh.adjustments[0] = 0.32
    write(g, x + (0.26 if hero else 0.1), TAG_Y, w - 0.46, 0.34, [(q["tag"], 1, False)], f"{role} tag", pt=BODY_PT, color=ink, floor=MIN_PT, anchor=MIDDLE)
    px = x + 0.16 if hero else x
    pw = w - 0.32 if hero else w
    write(g, px, VAL_Y - 0.16, pw, 0.80, [(q["value"], 1, True)], f"{role} number", pt=40 if hero else 22, color=tc if hero else BLUE, floor=BODY_PT, anchor=MIDDLE)
    points(g, role, q["points"], px, PTS_Y, pw, CLOSE_Y - PTS_Y - 0.06, H2, WHITE if hero else INK)


def draw(s, c):
    ground(s)
    cs = c["cols"][:6]
    n = len(cs)
    unit = (R_ - X0 - (n - 1) * GUT) / (n - 1 + HERO)
    hw = unit * HERO
    # the hero column and the wedge are one shape
    g = group(s, "Hero shape")
    poly(g, [(X0, W_Y), (X0 + hw, W_Y), (X0 + hw, CLOSE_Y + 0.38), (X0, CLOSE_Y + 0.38)], NAVY, "Hero column")
    x0 = X0 + hw - 0.01
    wr = R_ - 1.5                                 # the wedge runs to the margin; its tail is a shape of its own, under the low label
    yt = W_Y + (W_H - 0.0) * (wr - x0) / (R_ - x0)
    for nm, pts, c0, c1 in (("Wedge", [(x0, W_Y), (wr, yt), (wr, W_Y + W_H), (x0, W_Y + W_H)], "0B5078", "85BBDA"),
                            ("Wedge tail", [(wr, yt), (R_, W_Y + W_H), (wr, W_Y + W_H)], "85BBDA", "A3CCE3")):
        w = poly(g, pts, NAVY, nm)
        w.fill.gradient()
        w.fill.gradient_angle = 0
        st = w.fill.gradient_stops
        st[0].color.rgb, st[0].position = rgb(c0), 0.0
        st[1].color.rgb, st[1].position = rgb(c1), 1.0
    write(g, X0 + 0.16, W_Y + 0.08, hw - 0.3, 0.34, [(c["hi"], 1, True)], "Wedge label high", pt=H2, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    write(g, R_ - 1.45, W_Y - 0.03, 1.45, 0.3, [(c["lo"], 1, False)], "Wedge label low", color=NAVY, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
    # row labels and rules
    ys = [(W_Y, W_Y + W_H), (NAME_Y, TAG_Y - 0.06), (TAG_Y, TAG_Y + 0.34), (VAL_Y, VAL_Y + 0.45), (PTS_Y, PTS_Y + 0.9)]
    g = group(s, "Row labels")
    for j, (lab, (a, b)) in enumerate(zip(c["rows"], ys)):
        if lab:
            write(g, L, (b - 0.36 if j == 1 else (a + b) / 2 - 0.25) if j < 4 else a, X0 - L - 0.14, 0.5, [(lab, 1, False)], f"Row label {j + 1}", color="4F6272", floor=MIN_PT, anchor=MIDDLE if j < 4 else __import__("qkit").TOPA)
    for j, y in enumerate((TAG_Y - 0.05, VAL_Y - 0.04, PTS_Y - 0.03)):
        rule(g, L, y, X0 - 0.1, y, f"Row rule {j + 1} left", color=PALE, w=0.75)
        rule(g, X0 + hw + 0.08, y, R_, y, f"Row rule {j + 1} right", color=PALE, w=0.75)
    x = X0
    for k, q in enumerate(cs):
        ww = hw if k == 0 else unit
        column(s, k, q, x, ww, n, unit)
        x += ww + GUT
    g = group(s, "Closing line")
    xc = X0 + hw + 0.08
    rule(g, xc, CLOSE_Y, R_, CLOSE_Y, "Closing rule", color=NAVY, w=1.5)
    tb = write(g, xc, CLOSE_Y + 0.05, R_ - xc, 0.39, [(plain(c["close"]), 1, False)], "Closing text", pt=H2, floor=MIN_PT, anchor=MIDDLE)
    bold_leads(tb, [c["close"]])
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d4p23", draw, CONTENT, "s7_d4p23.pptx", NOTES)
    make("s7_d4p23", draw, ALT, "s7_d4p23_alt.pptx", NOTES)
    make("s7_d4p23", draw, STRESS, "s7_d4p23_stress.pptx", NOTES)
