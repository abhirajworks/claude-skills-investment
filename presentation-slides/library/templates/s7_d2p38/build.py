"""Blank design template: issue to action. Each numbered issue is one band of equal height that runs left to right: its name on a
colour tab, what is happening on a pale field, a wedge arrow, then what should be done on a second pale field. The wedge is the
turn from issue to action, so every row reads as one sentence. The lead issue is marked by its tab and one accent rule only.
Form taken from a professional deck and made richer. All words live in CONTENT; draw() holds layout only.
Needs qkit.py and b7a_kit.py in this folder. All editable PowerPoint, no pictures. Each row is one named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP,
                  WHITE, box, bullets, group, make, mark, named, poly, rule, tidy_footer, write)
from b7a_kit import clean_page
from qkit import bold_leads, plain

FACT = ["Now | short line on what is happening, in one line", "Impact | short line on why it matters", "Example | a short line with one in it"]
ACT = ["Action | short line on what should be done, in one line", "Owner | short line on who should do it",
       "Timing | short line on when it should be done"]


def row(name, icon, facts=FACT, acts=ACT):
    return {"name": name, "icon": icon, "facts": facts, "acts": acts}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "heads": ["Left column heading", "Right column heading", "Row heading"],
    "lead": 0,
    "rows": [row("Costs rising", "trending-down", ["Now | input costs up for a third year running", "Impact | margin falls by XX points on the year", "Example | one site is already loss making today"],
                 ["Action | renegotiate the top ten supply terms", "Owner | finance lead, working with the buying team",
                  "Timing | within the next two quarters of trading"]),
             row("Footprint drift", "map-pin", ["Now | new sites open far from the core region", "Impact | travel cost per job has doubled since", "Example | one region now takes XX% of the spend"],
                 ["Action | set one rule for where new sites can go", "Owner | network lead, signed off by the board",
                  "Timing | in place before the next site is opened"]),
             row("Space at capacity", "building", ["Now | main sites run near full every week", "Impact | new work is turned away at busy times", "Example | XX jobs were lost in the last quarter"],
                 ["Action | lease one overflow site close to the core", "Owner | operations head, with the property lead",
                  "Timing | signed within the next two quarters"]),
             row("Thin talent bench", "users", ["Now | few people are ready to step up today", "Impact | growth stalls when a key person goes", "Example | XX of XX key roles have no second name"],
                 ["Action | name a successor for each key role this year", "Owner | people lead, agreed with the board",
                  "Timing | reviewed at the half year board meeting"])],
}
ALT = dict(CONTENT, lead=1, rows=CONTENT["rows"][:3])
ALT2 = dict(CONTENT, lead=-1, rows=[row(f"Issue name {w}", i, FACT, ACT) for w, i in (("one", "trending-down"), ("two", "map-pin"), ("three", "building"), ("four", "users"), ("five", "target"))])
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              heads=["A longer left column heading", "A longer right column heading", "A longer row heading"],
              rows=[row("A longer issue name here", r["icon"], ["Now | a longer line on it, in one line", "Impact | a longer line on it", "Example | a longer line with one"],
                        ["Action | a longer line on what should be done", "Owner | a longer line on who should do it",
                         "Timing | a longer line on when it lands"]) for r in CONTENT["rows"]])

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Column heading 30. Issue name 24, two lines. Fact line 50, up to 3. Action line 50, up to 3. Bold lead words go before the bar, for example Now | the rest.
Set lead to the row that matters most, from 0: its tab turns accent blue and one accent rule runs under its band. Set it to -1 for no lead row. Numbers run by themselves.
The wedge is the turn from what is happening to what to do. Keep facts on the left field and actions on the right field, and give every row the same number of points.
To change counts, start from the alt file: slide 2 has 3 rows; slide 3 has 5. The main file has 4. Each row is one group."""

HEAD_H = 0.42
TAB_W = 2.30
FACT_X = L + TAB_W + 0.18
WEDGE_X = 7.56
TIP = 0.52
ACT_X = WEDGE_X + TIP + 0.06
G = 0.16
FACT_BG, ACT_BG = "F4FAFC", "E9F3F8"


def draw(s, c):
    clean_page(s)
    rows = c["rows"][:5]
    n = len(rows)
    lead = c.get("lead", -1)
    g = group(s, "Column heads")
    write(g, L, TOP, TAB_W, HEAD_H - 0.04, [(c["heads"][2], 1, True)], "Row column heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    rule(g, L, TOP + HEAD_H, L + TAB_W, TOP + HEAD_H, "Row column rule", color=NAVY, w=2.0)
    write(g, FACT_X, TOP, WEDGE_X - FACT_X, HEAD_H - 0.04, [(c["heads"][0], 1, True)], "Left column heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    rule(g, FACT_X, TOP + HEAD_H, WEDGE_X, TOP + HEAD_H, "Left column rule", color=NAVY, w=2.0)
    write(g, ACT_X, TOP, R_ - ACT_X, HEAD_H - 0.04, [(c["heads"][1], 1, True)], "Right column heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    rule(g, ACT_X, TOP + HEAD_H, R_, TOP + HEAD_H, "Right column rule", color=NAVY, w=2.0)

    top = TOP + HEAD_H + 0.16
    h = (BOTTOM - top - (n - 1) * G) / n          # every row takes the same band
    y = top
    for i, r in enumerate(rows):
        facts, acts = r["facts"][:3], r["acts"][:3]
        hero = i == lead
        g = group(s, f"Row {i + 1}")
        # the tab names the issue: the lead row takes the accent here and nowhere else
        named(box(g, L, y, TAB_W, h, fill=BLUE if hero else PALE), f"Row {i + 1} tab")
        d = 0.42
        named(box(g, L + 0.18, y + (h - d) / 2, d, d, fill=WHITE if hero else NAVY, kind=MSO_SHAPE.OVAL, paras=[(str(i + 1), 1, True)],
                  pt=H_PT, color=BLUE if hero else WHITE, inset=0.0), f"Row {i + 1} number")
        write(g, L + 0.18 + d + 0.16, y + 0.06, TAB_W - 0.40 - d, h - 0.12, [(r["name"], 1, True)], f"Row {i + 1} name", pt=H_PT,
              color=WHITE if hero else NAVY, floor=MIN_PT, anchor=MIDDLE)
        # what is happening, on its own pale field, with the icon on the left
        named(box(g, FACT_X, y, WEDGE_X - FACT_X, h, fill=FACT_BG), f"Row {i + 1} issue field")
        mark(g, r["icon"], FACT_X + 0.16, y + (h - 0.32) / 2, 0.32, MID, f"Row {i + 1} icon", 1.5)
        tb = write(g, FACT_X + 0.62, y + 0.08, WEDGE_X - FACT_X - 0.78, h - 0.16, [(plain(t), 1, False) for t in facts], f"Row {i + 1} facts",
                   color=INK, floor=MIN_PT, anchor=MIDDLE)
        bold_leads(tb, facts)
        bullets(tb, BLUE)
        # the turn: one wedge between the two fields
        poly(g, [(WEDGE_X, y + 0.10), (WEDGE_X + TIP, y + h / 2), (WEDGE_X, y + h - 0.10)], MID if hero else PALE, f"Row {i + 1} turn wedge")
        # what should be done, on the second field
        named(box(g, ACT_X, y, R_ - ACT_X, h, fill=ACT_BG), f"Row {i + 1} action field")
        tb = write(g, ACT_X + 0.22, y + 0.08, R_ - ACT_X - 0.40, h - 0.16, [(plain(t), 1, False) for t in acts], f"Row {i + 1} actions",
                   color=INK, floor=MIN_PT, anchor=MIDDLE)
        bold_leads(tb, acts)
        bullets(tb, BLUE)
        rule(g, L, y + h + 0.01, R_, y + h + 0.01, f"Row {i + 1} rule", color=BLUE if hero else PALE, w=2.25 if hero else 1.0, dots=not hero)
        y += h + G
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d2p38", draw, CONTENT, "s7_d2p38.pptx", NOTES)
    make("s7_d2p38", draw, [ALT, ALT2], "s7_d2p38_alt.pptx", NOTES)
    make("s7_d2p38", draw, STRESS, "s7_d2p38_stress.pptx", NOTES)
