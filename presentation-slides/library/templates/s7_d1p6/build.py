"""Blank design template: maturity profile. Stage arrows run across the top. Each numbered item has its own track across
the stages, filled up to a diamond at where it stands today, so the rows build one silhouette. One unbroken stepped profile
line joins the diamonds down the page, and a finding sits beside each diamond. Items are grouped by thin colour tabs.
Form taken from a professional deck and made richer. All words live in CONTENT; draw() holds layout only.
Needs qkit.py in this folder. All editable PowerPoint, no pictures. Each row is one named group with its marker and callout."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, Inches, L, MID, MIDDLE, MIN_PT, MSO_LINE, MSO_SHAPE, NAVY, PALE, PALEST,
                  PP_ALIGN, R_, TOP, WHITE, bold_leads, box, curve, group, make, named, plain, poly, qn, rule, tidy_footer, write)
from b7a_kit import clean_page, rich
TAKE_H = 0.42

CALL = "Lead finding | then a short line on the evidence"
NOTE = "Short note on the number behind it, XX%"
POS = [0.50, 0.28, 0.10, 0.62, 0.40, 0.84, 0.30, 0.60, 0.20]


LEADS = ["Base in place", "Early signs", "Not started", "Moving well", "Patchy so far", "Ahead of plan", "Gaps remain", "Uptake slow", "Just begun"]
CALLS = ["most of the basics now work", "a few pilots show promise", "no work has begun yet", "use is spreading quickly", "results differ by region", "running ahead of the plan", "key pieces are still missing", "take up is slower than hoped", "first steps are under way"]
NOTES_ = ["XX% of sites already live", "XX pilots running today", "Rs XX Cr set aside, unspent", "XX% growth on last year", "XX of XX regions on track", "XXx the planned rate", "XX gaps named in review", "XX% of target reached", "XX teams set up so far"]
_K = [0]


def rows(names):
    out = []
    for n in names:
        out.append({"name": n, "pos": POS[_K[0] % len(POS)], "call": LEADS[_K[0] % len(LEADS)] + " | " + CALLS[_K[0] % len(CALLS)], "note": NOTES_[_K[0] % len(NOTES_)]})
        _K[0] += 1
    return out


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "stages": ["Stage heading one", "Stage heading two", "Stage heading three"],
    "scale": "Scale heading",
    "takeaway": "Takeaway line states what the profile *means for the page*, in one full sentence of words",
    "groups": [{"name": "Group one", "rows": rows(["Item name one", "Item name two", "Item name three"])},
               {"name": "Group two", "rows": rows(["Item name four", "Item name five", "Item name six"])},
               {"name": "Group three", "rows": rows(["Item name seven", "Item name eight"])}],
}

_K[0] = 0
ALT = dict(CONTENT, groups=[{"name": "Group one", "rows": rows(["Item name one", "Item name two", "Item name three"])},
                            {"name": "Group two", "rows": rows(["Item name four", "Item name five"])}])
_K[0] = 0
ALT2 = dict(CONTENT, stages=["Stage one", "Stage two", "Stage three", "Stage four"],
            groups=[{"name": "Group one", "rows": rows(["Item name one", "Item name two", "Item name three", "Item name four"])},
                    {"name": "Group two", "rows": rows(["Item name five", "Item name six", "Item name seven"])},
                    {"name": "Group three", "rows": rows(["Item name eight", "Item name nine"])}])

STRESS = {
    "takeaway": "A longer takeaway line states what the profile *means for the page*, and runs on to the end of the band",
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "stages": ["A longer stage heading", "A longer stage heading", "A longer stage heading"],
    "scale": "A longer scale heading",
    "groups": [{"name": "Longer group", "rows": [dict(r, name="A longer item name here", call="Longer lead finding | then a line on the evidence here",
                                                      note="A longer note on the number, Rs 1,250 to 1,500 Cr") for r in g["rows"]]} for g in CONTENT["groups"]],
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Stage heading 24. Scale heading 24. Group name 12, turned along its tab. Item name 26, two lines, 16 pt. Callout 52 in one line, with bold lead words before the bar. Note 50, for example Rs 1,250 to 1,500 Cr.
pos places each diamond along its track, from 0 at the left of the first stage to 1 at the right of the last. Set pos in CONTENT and rebuild: the reach, the profile and the finding all follow. By hand, drag the diamond, the row reach ends and the points of the profile line. A finding sits right of its diamond unless the right edge is near, then left.
Group tabs take tonal steps of navy, blue and mid blue down the page; items number by themselves in reading order.
To change counts, start from the alt file: slide 2 has 2 groups and 5 items; slide 3 has 4 stages and 9 items. The main file has 3 stages and 8 items. Each row is one group."""

TAB_W = 0.34
NUM = 0.32
NUM_X = L + TAB_W + 0.18
NAME_X = NUM_X + NUM + 0.12
TRACK_X = 3.55
HEAD_H = 0.52
DIA = 0.27
CALL_W = 4.15


def spin(tb, x, y, w, h):
    """Turn a text box on its side, reading bottom to top, and set it back on its real rectangle.
    The box was sized on the turned width and height, so the words still fit."""
    tb.left, tb.top, tb.width, tb.height = Inches(x), Inches(y), Inches(w), Inches(h)
    tb.text_frame._txBody.find(qn("a:bodyPr")).set("vert", "vert270")
    return tb
TONES = [NAVY, BLUE, MID]
STAGE_ARROW = {3: [PALE, "8DBBD6", NAVY], 4: [PALEST, PALE, "8DBBD6", NAVY]}
BANDS = ["F5FAFC", "EAF3F8", "DEECF4", "D3E5F0"]      # one quiet step per stage, left to right


def draw(s, c):
    clean_page(s)
    stages = c["stages"]
    k = len(stages)
    tw = R_ - TRACK_X
    sw = tw / k
    # stage arrows: quiet tints that end in one deep stage, so the header does not outweigh the profile
    g = group(s, "Stages")
    write(g, L, TOP + 0.06, TRACK_X - L - 0.2, HEAD_H - 0.12, [(c["scale"], 1, True)], "Scale heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    nb = 0.22
    for i, st in enumerate(stages):
        x = TRACK_X + i * sw
        pts = [(x, TOP), (x + sw - nb, TOP), (x + sw, TOP + HEAD_H / 2), (x + sw - nb, TOP + HEAD_H), (x, TOP + HEAD_H)]
        if i:
            pts.append((x + nb, TOP + HEAD_H / 2))
        fill = STAGE_ARROW[k][i]
        poly(g, pts, fill, f"Stage {i + 1} arrow")
        write(g, x + (nb + 0.06 if i else 0.12), TOP + 0.04, sw - nb - 0.24, HEAD_H - 0.08, [(st, 1, True)], f"Stage {i + 1} heading",
              pt=H_PT, color=WHITE if fill == NAVY else INK, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)

    items = [(gi, r) for gi, gr in enumerate(c["groups"]) for r in gr["rows"]]
    n = len(items)
    top = TOP + HEAD_H + 0.12
    take_y = BOTTOM - TAKE_H
    rh = (take_y - 0.14 - top) / n
    hero = c.get("hero", min(range(n), key=lambda j: items[j][1]["pos"]))
    xs = [TRACK_X + 0.15 + r["pos"] * (tw - 0.30) for _, r in items]

    # the field: one quiet band under each stage, a step deeper to the right, so the three stages read down the page
    g = group(s, "Stage fields")
    for i in range(k):
        named(box(g, TRACK_X + i * sw, top, sw, n * rh, fill=BANDS[min(i, len(BANDS) - 1)]), f"Stage {i + 1} field")

    # a hairline through the middle of every row, so each marker sits on its own track
    g = group(s, "Row tracks")
    for j in range(n):
        y = top + (j + 0.5) * rh
        rule(g, TRACK_X, y, R_, y, f"Row {j + 1} track", color=PALE, w=1.0)
    for j in range(1, n):
        rule(g, NUM_X, top + j * rh, TRACK_X - 0.12, top + j * rh, f"Row rule {j}", color=PALE, w=0.75)

    # the trail: one dashed line straight from marker to marker down the page, so the eye reads the zig zag
    g = group(s, "Profile trail")
    sh = curve(g, [(x, top + (j + 0.5) * rh) for j, x in enumerate(xs)], "Profile trail line", color=MID, w=2.25, head=False)
    sh.line.dash_style = MSO_LINE.DASH

    # group tabs: a thin colour tab and a level group name
    y = top
    for gi, gr in enumerate(c["groups"]):
        h = len(gr["rows"]) * rh
        g = group(s, f"Item group {gi + 1}")
        y0, hh = y + (0.04 if gi else 0), h - (0.04 if gi else 0)
        named(box(g, L, y0, TAB_W, hh, fill=TONES[gi % 3]), f"Item group {gi + 1} tab")
        tb = write(g, L, y0, hh, TAB_W, [(gr["name"], H_PT / BODY_PT, True)], f"Item group {gi + 1} name", color=WHITE, floor=MIN_PT,
                   anchor=MIDDLE, align=PP_ALIGN.CENTER)
        spin(tb, L, y0, TAB_W, hh)
        y += h

    for j, (gi, r) in enumerate(items):
        y = top + j * rh
        mid = y + rh / 2
        x = xs[j]
        g = group(s, f"Row {j + 1}")
        named(box(g, NUM_X, mid - NUM / 2, NUM, NUM, fill=TONES[gi % 3], kind=MSO_SHAPE.OVAL, paras=[(str(j + 1), 1, False)],
                  pt=BODY_PT, color=WHITE, inset=0.0), f"Row {j + 1} number")
        write(g, NAME_X, y + 0.02, TRACK_X - NAME_X - 0.14, rh - 0.04, [(r["name"], H_PT / BODY_PT, False)], f"Row {j + 1} name", color=NAVY,
              floor=MIN_PT, anchor=MIDDLE)
        d = DIA * (1.6 if j == hero else 1.0)       # the item furthest behind is the hero
        named(box(g, x - d / 2, mid - d / 2, d, d, fill=NAVY, line=WHITE, lw=1.25, kind=MSO_SHAPE.DIAMOND), f"Row {j + 1} marker")
        right = x + d / 2 + 0.14 + CALL_W <= R_      # the finding sits right of its diamond unless the edge is near
        bx = x + d / 2 + 0.14 if right else max(TRACK_X + 0.06, x - d / 2 - 0.14 - CALL_W)
        bw = CALL_W if right else min(CALL_W, x - d / 2 - 0.14 - bx)
        named(box(g, bx, y + 0.02, bw, rh - 0.04, fill=WHITE, line=TONES[gi % 3], lw=0.75), f"Row {j + 1} finding box")
        tb = write(g, bx + 0.09, y + 0.02, bw - 0.18, rh - 0.04, [(plain(r["call"]), 1, False), (r["note"], 1, False, BLUE)],
                   f"Row {j + 1} finding", color=INK, floor=MIN_PT, anchor=MIDDLE)
        bold_leads(tb, [r["call"]])
    g = group(s, "Takeaway")
    named(box(g, L, take_y, R_ - L, TAKE_H, fill=NAVY), "Takeaway fill")
    tb = write(g, L + 0.30, take_y + 0.04, R_ - L - 0.60, TAKE_H - 0.08, [(c["takeaway"].replace("*", ""), 1, False)], "Takeaway text", pt=H_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    rich(tb, 0, c["takeaway"], italic=False)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d1p6", draw, CONTENT, "s7_d1p6.pptx", NOTES)
    make("s7_d1p6", draw, [ALT, ALT2], "s7_d1p6_alt.pptx", NOTES)
    make("s7_d1p6", draw, STRESS, "s7_d1p6_stress.pptx", NOTES)
