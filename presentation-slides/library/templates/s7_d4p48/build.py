"""Blank design template: chain impact grid. Stage names ride a dark rule across the top, broken by small chevron discs; under them each column
has an icon and a label, with "or" discs between alternative routes. Two rows (for example today, and what to expect) hold
one or two entries per cell: a bold key line and a short text, each rated by a hairline rule on its left, and one cell may take a pale accent field. A key reads the rules.
Form taken from a professional deck (supply chain disruption), made calmer: bigger type, one rating code, the stages as one band.
All words live in CONTENT; draw() holds layout only. Takes 3 to 6 columns and 2 or 3 rows.
Needs qkit.py in this folder. All editable PowerPoint, no pictures."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, group, make, mark, named, plain, rule, tidy_footer, write)
from b7a_kit import clean_page
from kit import _width, lines_needed  # noqa: E402

RATE = {"high": NAVY, "medium": "5E9FC6", "low": "9FCBE3"}
BAR_W = 0.035          # the rating mark is a hairline rule, never a thick bar
ACCENT = "E9F3F8"      # the one cell that must stand out takes this pale field and a bold first line
TXT = "Short supporting line on what it means"


MET = ["XX% | share at risk", "XX% | fall in volume", "XXx | longer lead time", "XX% | of sites shut", "XX days | of stock left",
       "XX% | rise in cost", "XX% | of staff out", "XXx | price swing", "XX% | orders late"]
TXTS = ["Short line on what it means", "Short line on the cause", "Short line on who it hits", "Short line on how long it lasts",
        "Short line on what to watch"]
_N = [0]


def e(rating, metric=None, text=None, hero=False):
    k = _N[0]
    _N[0] += 1
    return {"rating": rating, "metric": metric or MET[k % len(MET)], "text": text or TXTS[k % len(TXTS)], "hero": hero}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "stages": [{"name": "Stage heading one", "cols": [0, 0]}, {"name": "Stage heading two", "cols": [1, 3]},
               {"name": "Stage heading three", "cols": [4, 4]}],
    "columns": [{"label": "Column label one", "icon": "factory"}, {"label": "Column label two", "icon": "ship"},
                {"label": "Column label three", "icon": "plane"}, {"label": "Column label four", "icon": "truck"},
                {"label": "Column label five", "icon": "shopping-cart"}],
    "or_between": [1, 2],
    "rows": [
        {"heading": "Row heading one", "text": "Short line on what this row shows",
         "cells": [[e("high"), e("low", text="Short supporting line goes here")], [e("medium"), e("low", text="Short supporting line goes here")],
                   [e("high", "XX% | share at risk", "Short supporting line goes here, on the one finding the reader must take away from the page", True)],
                   [e("medium"), e("low", text="Short supporting line goes here")], [e("high"), e("medium", text="Short supporting line goes here")]]},
        {"heading": "Row heading two", "text": "Short line on what this row shows",
         "wide": {"cols": [1, 2], "entry": e("medium", text="Short supporting line that holds for both columns goes here, and runs on across the two")},
         "cells": [[e("medium", text="Short supporting line goes here, to say what this means for the stage and why")], [e("low")],
                   [e("medium")], [e("medium", text="Short supporting line goes here, to say what this means for the stage and why")], [e("high", text="Short supporting line goes here, to say what this means for the stage and why")]]},
    ],
    "key": {"title": "Impact", "high": "High", "medium": "Medium", "low": "Low"},
    "note": "Note: short note on the basis of the ratings",
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           stages=[{"name": "Stage heading one", "cols": [0, 0]}, {"name": "Stage heading two", "cols": [1, 2]}, {"name": "Stage heading three", "cols": [3, 3]}],
           columns=CONTENT["columns"][:2] + CONTENT["columns"][3:], or_between=[1],
           rows=[dict({k: v for k, v in r.items() if k != "wide"}, cells=[[dict(x, hero=False) for x in c] for c in r["cells"][:2] + r["cells"][3:]]) for r in CONTENT["rows"]])
ALT2 = dict(CONTENT, rows=[dict({k: v for k, v in r.items() if k != "wide"}, cells=[[dict(x, hero=False) for x in c[:1]] for c in r["cells"]]) for r in CONTENT["rows"]] +
            [{"heading": "Row heading three", "text": "Short line on what this row shows", "cells": [[e("low")], [e("medium")], [e("high")], [e("low")], [e("medium")]]}])

LT = "A longer supporting line goes here on this"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              stages=[dict(s, name="A longer stage heading") for s in CONTENT["stages"]],
              columns=[dict(c, label="A longer column label") for c in CONTENT["columns"]],
              rows=[dict({k: v for k, v in r.items() if k != "wide"}, heading="A longer row heading", text="A longer line on this row",
                         cells=[[e("high", "Rs 1,250 to 1,500 Cr", LT), e("medium", "12.5% | key line", LT)] for _ in r["cells"]]) for r in CONTENT["rows"]],
              note="Note: a longer note on the basis of the ratings and who checked")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Stage heading 24. Column label 22. Row heading 22, row line 30.
Each cell holds 1 or 2 entries. Key line 22, for example Rs 1,250 to 1,500 Cr. Entry text 50 with 2 entries, 110 with 1. Note 120.
Rating: high, medium or low; it sets the colour of the hairline rule on the left of the entry. Keep one rating code; do not add words for it.
hero: set it on the one finding that matters most. That entry takes a pale accent field and a bold first line; use it once a page.
stages: cols gives the first and last column under each stage, counted from 0. or_between lists the columns that get an "or" disc on their left.
To change the counts, start from the alt file: slide 2 has 4 columns, slide 3 has 3 rows. The main file has 5 columns and 2 rows.
wide: an entry shared by two columns, set under their single entries; cols gives the first and last column. Leave it out if not needed.
Each cell is one group with its bars and text."""

LAB_W = 1.86
GUT = 0.18
CH_Y, CH_H = TOP + 0.02, 0.38
IC_Y = CH_Y + CH_H + 0.1
GRID_Y = IC_Y + 0.5
FOOT_H = 0.34
FOOT_GAP = 0.0


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.04) * pt * 1.2 / 72 + 0.08


def entries(s, role, ents, x, y, w, h):
    g = group(s, role)
    n = len(ents)
    gap = 0.14
    eh = (h - (n - 1) * gap) / n
    tw = w - 0.22
    for k, en in enumerate(ents):
        ey = y + k * (eh + gap)
        hero = en.get("hero")
        if hero:
            # the one finding: a pale accent field, a bold first line, nothing heavier
            named(box(g, x - 0.1, ey - 0.08, w + 0.14, eh + 0.16, fill=ACCENT), f"{role} entry {k + 1} accent field")
        pt = BODY_PT
        mh = tall(en["metric"], H_PT if hero else pt, tw, True)
        bh = min(eh, mh + tall(en["text"], BODY_PT, tw) - 0.16)
        named(box(g, x, ey, BAR_W, bh, fill=RATE[en["rating"]]), f"{role} entry {k + 1} rating rule")
        tb = write(g, x + 0.16, ey - 0.02, tw, mh, [(plain(en["metric"]), 1, " | " not in en["metric"] or hero)], f"{role} entry {k + 1} key line",
                   pt=H_PT if hero else pt, color=NAVY, floor=MIN_PT)
        if not hero:
            bold_leads(tb, [en["metric"]])
        write(g, x + 0.16, ey + mh - 0.02, tw, eh - mh + 0.02, [(en["text"], 1, False)], f"{role} entry {k + 1} text", color=INK, floor=MIN_PT)


def draw(slide, content):
    clean_page(slide)
    named(box(slide, 0, TOP - 0.02, 13.333, BOTTOM - TOP + 0.06, fill=WHITE), "Content backdrop")
    cols = content["columns"][:6]
    n = len(cols)
    gx = L + LAB_W + GUT
    w = (R_ - gx - (n - 1) * GUT) / n
    xs = [gx + i * (w + GUT) for i in range(n)]
    # stage names on a dark rule, broken by a small chevron disc between stages
    d = 0.3
    for k, st in enumerate(content["stages"]):
        g = group(slide, f"Stage {k + 1}")
        a, b = st["cols"]
        x0 = xs[a] + (d / 2 + 0.02 - GUT / 2 if k else 0)
        x1 = xs[b] + w + (GUT / 2 - d / 2 - 0.02 if b < n - 1 else 0)
        write(g, x0, CH_Y - 0.03, x1 - x0, CH_H - 0.04, [(st["name"], 1, True)], f"Stage {k + 1} heading", pt=H_PT, color=NAVY, floor=MIN_PT,
              anchor=MIDDLE)
        rule(g, x0, CH_Y + CH_H, x1, CH_Y + CH_H, f"Stage {k + 1} rule", color=NAVY, w=2.25)
        if k:
            cx, cy = xs[a] - GUT / 2, CH_Y + CH_H
            named(box(g, cx - d / 2, cy - d / 2, d, d, fill=NAVY, kind=MSO_SHAPE.OVAL), f"Stage {k + 1} disc")
            sh = named(box(g, cx - 0.06, cy - 0.08, 0.13, 0.16, fill=WHITE, kind=MSO_SHAPE.CHEVRON), f"Stage {k + 1} chevron")
            sh.adjustments[0] = 0.6
    # column icons and labels, on the same left edge as the column's bars
    for i, c in enumerate(cols):
        g = group(slide, f"Column {i + 1} head")
        mark(g, c["icon"], xs[i], IC_Y + 0.03, 0.34, BLUE, f"Column {i + 1} icon", 1.6)
        write(g, xs[i] + 0.44, IC_Y - 0.02, w - 0.62, 0.44, [(c["label"], 1, True)], f"Column {i + 1} label", color=BLUE, floor=MIN_PT, anchor=MIDDLE)
    for i in content.get("or_between", []):
        gx0 = xs[i - 1] + 0.44 + _width(cols[i - 1]["label"], BODY_PT, True)
        write(slide, (gx0 + xs[i]) / 2 - 0.22, IC_Y, 0.34, 0.4, [("or", 1, False)], f"Or {i}", pt=14, color=BLUE, floor=14, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    # rows
    rows = content["rows"][:3]
    nr = len(rows)
    y1 = BOTTOM - FOOT_H - 0.06
    rh = (y1 - GRID_Y) / nr
    for r, row in enumerate(rows):
        y = GRID_Y + r * rh
        rule(slide, L, y, R_, y, f"Row {r + 1} rule", color=NAVY if r == 0 else PALE, w=1.5 if r == 0 else 1.0)
        g = group(slide, f"Row {r + 1} label")
        hh = tall(row["heading"], H_PT, LAB_W - 0.1, True)
        write(g, L, y + 0.14, LAB_W - 0.1, hh, [(row["heading"], 1, True)], f"Row {r + 1} heading", pt=H_PT, color=NAVY, floor=MIN_PT)
        write(g, L, y + 0.16 + hh, LAB_W - 0.1, 0.7, [(row["text"], 1, False)], f"Row {r + 1} line", color=INK, floor=MIN_PT)
        wide = row.get("wide")
        ch = rh - 0.24
        half = (ch - 0.14) / 2
        for i, cell in enumerate(row["cells"][:n]):
            under = wide and wide["cols"][0] <= i <= wide["cols"][1]
            entries(slide, f"Row {r + 1} cell {i + 1}", cell, xs[i], y + 0.14, w, half if under else ch)
        if wide:
            a, b = wide["cols"]
            entries(slide, f"Row {r + 1} shared cell", [wide["entry"]], xs[a], y + 0.28 + half, xs[b] + w - xs[a], half)
    # key and note
    g = group(slide, "Key")
    ky = BOTTOM - FOOT_H
    k = content["key"]
    x = L
    tw = _width(k["title"], BODY_PT, True) + 0.14
    write(g, x, ky, tw, FOOT_H, [(k["title"], 1, False)], "Key title", color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    x += tw + 0.06
    for lvl in ("high", "medium", "low"):
        named(box(g, x, ky + 0.07, BAR_W, FOOT_H - 0.14, fill=RATE[lvl]), f"Key rule {lvl}")
        lw = _width(k[lvl], BODY_PT, False) + 0.14
        write(g, x + 0.12, ky, lw, FOOT_H, [(k[lvl], 1, False)], f"Key name {lvl}", color=INK, floor=MIN_PT, anchor=MIDDLE)
        x += 0.12 + lw + 0.18
    write(slide, xs[2], ky, R_ - xs[2], FOOT_H, [(content["note"], 1, False)], "Note", color=INK, floor=MIN_PT, anchor=MIDDLE)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d4p48", draw, CONTENT, "s7_d4p48.pptx", NOTES)
    make("s7_d4p48", draw, [ALT, ALT2], "s7_d4p48_alt.pptx", NOTES)
    make("s7_d4p48", draw, STRESS, "s7_d4p48_stress.pptx", NOTES)
