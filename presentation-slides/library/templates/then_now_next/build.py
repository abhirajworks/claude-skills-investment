"""Blank design template: then, now, next as one line of pace. The measure runs as one continuous line across all the
eras on a log scale, so the slope of each stretch IS that era's growth rate: a reader compares the pace of the eras by how
steep their stretches are, and a shrinking era falls. Each era is a column (a plan era has a light tint behind it); over
the column sit its name, years and its pace set large, and what turned the pace; the value sits on the line at every turn; under the axis sit its traits. Past eras are grey, today's era is
navy, a future era is dashed. The era the page is about carries the one accent.
(The library has eras as chevrons with hero numbers, era_timeline, and items rising along one slope, s7_d9p3; here the
line is drawn from the data on a log scale and the steepness of each stretch is the message.)
All words live in CONTENT; draw() holds layout only. Eras, marks and traits are read from the lists.
Imports qkit, kit and b7a_kit from the presentation-slides tool/kits folder (fill.py puts them on the path). All editable PowerPoint, no pictures. Each era is one named group."""
import math
import re

from qkit import (BODY_PT, BOTTOM, INK, L, MID, MIDDLE, MSO_LINE, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, group, make, named, plain, poly, rule, tidy_footer, write)
from b7a_kit import clean_page
from kit import _width, lines_needed

NAME = "then_now_next"
ACCENT = "A5281B"           # the one warm accent: the era the page is about
GREY = "5B6770"
HEAD_PT, HERO_PT = 14, 28


def era(name, k, turn=""):
    leads = (("Sold", "Ran", "Grew"), ("Sells", "Runs", "Grows"), ("Will sell", "Will run", "Will grow"), ("Could sell", "Could run", "Could grow"))[k]
    return {"name": name, "value": "XX% a year", "measure": "Short label for the one number",
            "traits": [f"{w} | short line on one trait of this era" for w in leads], "turn": turn}


def mark(at, v):
    return {"at": at, "year": "20XX", "value": v, "text": "Rs XX Cr"}


TURN = "What turned it | short line on the change"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "unit": "Revenue on a log scale, so a steeper line means faster growth",
    "marks": [mark(0, 20), mark(6, 30), mark(11, 75), mark(15, 200)],
    "eras": [era("Then", 0), era("Now", 1, TURN), era("Next", 2, TURN)],
    "now": 1,
    "lit": 2,
    "close": "What it means | short line on what the next era asks of the business, and the one number that will show it has arrived.",
}

ALT = dict(CONTENT,
           marks=[mark(0, 30), mark(7, 52), mark(12, 140)],
           eras=[era("Now", 1), era("Next", 2, TURN)],
           now=0,
           lit=1,
           close="What it means | short line on what the next era asks of the business, the one number that will show it has arrived, "
                 "and who on the team owns it.")
ALT2 = dict(CONTENT,
            marks=[mark(0, 8), mark(5, 20), mark(11, 34), mark(16, 80), mark(20, 190)],
            eras=[dict(era("Start", 0), traits=["Sold | one trait of this era", "Ran | one trait of this era"]),
                  dict(era("Then", 0, TURN), traits=["Sold | one trait of this era", "Ran | one trait of this era"]),
                  dict(era("Now", 1, TURN), traits=["Sells | one trait of this era", "Runs | one trait of this era"]),
                  dict(era("Next", 2, TURN), traits=["Will sell | one trait of this era", "Will run | one trait of this era"])],
            now=2,
            lit=3)
STRESS = dict(CONTENT,
              title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              unit="Revenue on a log scale, so a steeper line means faster growth",
              marks=[dict(mark(0, 140), text="Rs 140 Cr"), dict(mark(6, 260), text="Rs 260 Cr"), dict(mark(11, 1250), text="Rs 1,250 Cr"),
                     dict(mark(15, 3100), text="Rs 3,100 Cr")],
              eras=[dict(era("Then, longer", 0), value="11% a year", measure="A longer label for the one number",
                         traits=[f"{w} | a longer line on one trait then" for w in ("Longer lead", "Longer lead", "Longer lead")]),
                    dict(era("Now, longer", 1, "A longer turn | a longer line on what changed"), value="37% a year",
                         measure="A longer label for the one number",
                         traits=[f"{w} | a longer line on one trait now" for w in ("Longer lead", "Longer lead", "Longer lead")]),
                    dict(era("Next, longer", 2, "A longer turn | a longer line on what changes"), value="25% a year",
                         measure="A longer label for the one number",
                         traits=[f"{w} | a longer line on one trait next" for w in ("Longer lead", "Longer lead", "Longer lead")])],
              close="What it means | a longer line on what the next era asks of the business, the one number that will show it has "
                    "arrived, who owns it, and what would hold it back.")

# the critic's round 1 case: 4 eras with real dates and real revenue, 2 traits each
CRIT = dict(CONTENT,
            title="Each era grew on a new engine, and the platform era has to beat the brand era's pace",
            source="Source: audited accounts FY2004 to FY2024; company plan to FY2030",
            unit="Revenue on a log scale, so a steeper line means faster growth",
            marks=[{"at": 0, "year": "FY2004", "value": 40, "text": "Rs 40 Cr"}, {"at": 6, "year": "FY2010", "value": 140, "text": "Rs 140 Cr"},
                   {"at": 14, "year": "FY2018", "value": 610, "text": "Rs 610 Cr"}, {"at": 20, "year": "FY2024", "value": 1250, "text": "Rs 1,250 Cr"},
                   {"at": 26, "year": "FY2030", "value": 3100, "text": "Rs 3,100 Cr"}],
            eras=[{"name": "Trader", "value": "23% a year", "measure": "revenue growth, from a small base", "turn": "",
                   "traits": ["Sold | other makers' pumps", "Ran | three depots in Gujarat"]},
                  {"name": "Maker", "value": "20% a year", "measure": "revenue growth, own plant",
                   "turn": "Plant one | opened in FY2010",
                   "traits": ["Made | its own pump range", "Won | two state water boards"]},
                  {"name": "Brand", "value": "13% a year", "measure": "revenue growth, larger base",
                   "turn": "Brand | launched for farmers",
                   "traits": ["Sells | through 1,400 dealers", "Holds | 18% of farm pumps"]},
                  {"name": "Platform", "value": "16% a year", "measure": "planned growth to FY2030",
                   "turn": "Platform | service and spares",
                   "traits": ["Adds | service on every pump", "Needs | a dealer app by FY2026"]}],
            now=2,
            lit=3,
            close="What it means | the plan asks the platform era to grow faster than the brand era did, on a base five times "
                  "larger; service revenue has to carry the gap.")

# the critic's round 2 case: three eras, the middle one shrank, no era numbers given (worked out from the marks)
CRIT2 = dict(CONTENT,
             title="Revenue fell for three years after the export ban, and the plan needs the old pace back to reach Rs 2,430 Cr",
             source="Source: audited accounts FY2012 to FY2021; company plan to FY2027",
             unit="Revenue on a log scale, so a steeper line means faster growth",
             marks=[{"at": 0, "year": "FY2012", "value": 300, "text": "Rs 300 Cr"}, {"at": 6, "year": "FY2018", "value": 1150, "text": "Rs 1,150 Cr"},
                    {"at": 9, "year": "FY2021", "value": 900, "text": "Rs 900 Cr"}, {"at": 15, "year": "FY2027", "value": 2430, "text": "Rs 2,430 Cr"}],
             eras=[{"name": "Export", "measure": "revenue growth, a year", "turn": "",
                    "traits": ["Sold | bulk rice to the Gulf", "Ran | one mill in Karnal"]},
                   {"name": "Rebuild", "measure": "revenue fall, a year", "turn": "Ban | on bulk exports in FY2018",
                    "traits": ["Lost | 40% of export sales", "Cut | two of five lines"]},
                   {"name": "Brand", "measure": "planned growth, a year", "turn": "Brand | packs for home buyers",
                    "traits": ["Sells | in 9,000 shops by FY2024", "Needs | a second packing line"]}],
             now=1,
             lit=2,
             close="What it means | the plan asks the brand era to grow nearly as fast as the export era did, from a base three "
                   "times larger.")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Unit line 90 (it sits in the first column). Era name 12, its number 12 (for example 14% a year), its label 34. Trait 44 (34 with 4 eras), with bold lead words before the bar. Turn 34, with bold lead words. Mark year 8, mark text 11. Closing line 220.
Marks: one more than the eras. Each mark is a turn: 'at' is its place in years from the first mark, 'value' the measure there, 'text' the printed value, 'year' its label on the axis. The line runs through every mark on one log scale, from the lowest value at the foot of the chart to the highest at the top, so each era's slope is its growth rate; an era that shrank falls.
Eras: 2 to 4, from the oldest. Each era runs from its mark to the next one, and gets a column as wide as its years: keep every era at least 2.4 inches wide (about a fifth of the span with 4 eras), or the build prints FIT. Its number (optional) is printed large over its column; left out, it is worked out from the marks as a rate a year; when it reads as a rate (14% a year) the build checks it against the marks and prints FIT if it is off by more than one point.
Turn: from the second era on, a short line on what changed the pace; it sits under the era's number. The first column carries the unit line there instead.
Traits: 2 or 3 per era (2 with 4 eras). Now: the index of today's era, counted from 0; eras after it are dashed and the year at its end reads as today. Lit: the era the page is about.
To change counts, start from the alt file: slide 2 has 2 eras; slide 3 has 4 eras with 2 traits each."""

CX0, CX1 = L + 0.10, R_ - 0.25      # the time axis runs from here to here
HEAD_Y = TOP + 0.00                 # era name and years
NUM_Y = TOP + 0.30                  # the era's one number
MEAS_Y = TOP + 0.86                 # its label
TURN_Y = TOP + 1.16                 # what turned the pace (the unit line in the first column)
AX_Y = TOP + 3.92                   # the time axis
LINE_TOP = TOP + 2.06               # the highest value on the line
LINE_BOT = AX_Y - 0.46              # the lowest value on the line, with room for its value under it
TR_Y = AX_Y + 0.40                  # traits start
CLOSE_Y = BOTTOM - 0.42


def tw(t, pt, bold=False):
    return _width(t, pt, bold) + 0.06


def runs(tb, parts):
    """Rewrite the first paragraph of a text box as runs: [(text, bold, colour)]. Keeps the size it was fitted at."""
    from kit import FONT, rgb
    p = tb.text_frame.paragraphs[0]
    size = p.runs[0].font.size
    for r in list(p.runs):
        p._p.remove(r._r)
    for t, b, col in parts:
        r = p.add_run()
        r.text = t
        r.font.name, r.font.size, r.font.bold = FONT, size, b
        r.font.color.rgb = rgb(col)


def para_h(texts, width, pt=BODY_PT):
    return sum(lines_needed(plain(t), pt, True, width - 0.10) * pt * 1.2 / 72 + 0.03 for t in texts) + 0.06


def fit_warn(msg):
    """A layout or number fault: the kit lists it as FIT, so the build and fill.py do not print CLEAN."""
    from kit import STATE
    STATE["warn"].append(f"FIT slide {STATE['slide']}: {msg}")


def draw(s, c):
    clean_page(s)
    marks, eras = c["marks"], c["eras"]
    ne = len(eras)
    now, lit = c.get("now", ne - 1), c.get("lit", -1)
    span = marks[-1]["at"] - marks[0]["at"]

    def px(at):
        return CX0 + (CX1 - CX0) * (at - marks[0]["at"]) / span

    lv = [math.log(m["value"]) for m in marks]
    lo_v, hi_v = min(lv), max(lv)

    def py(v):                                        # one log scale for the whole line, so equal slopes are equal paces
        return LINE_BOT - (LINE_BOT - LINE_TOP) * (math.log(v) - lo_v) / max(hi_v - lo_v, 1e-6)

    xs = [px(m["at"]) for m in marks]
    ys = [py(m["value"]) for m in marks]
    for k in range(ne):
        if xs[k + 1] - xs[k] < 2.4:
            fit_warn(f"CROWDED era {k + 1}: its column is {xs[k + 1] - xs[k]:.2f} in wide; give it more years or use fewer eras")

    def colour(k):
        return ACCENT if k == lit else (GREY if k < now else NAVY)

    # era dividers: dotted pale lines at each turn, behind everything
    for k in range(1, ne):
        rule(s, xs[k], HEAD_Y + 0.04, xs[k], CLOSE_Y - 0.12, f"Turn {k} divider", color=PALE, w=0.75, dots=True)

    # each era: the shaded ground under its stretch of the line, its stretch of the line, its pace on the line, its head over
    # the column and its traits under the axis
    for k, e in enumerate(eras):
        g = group(s, f"Era {k + 1}")
        x0, x1, y0, y1 = xs[k], xs[k + 1], ys[k], ys[k + 1]
        col = colour(k)
        cw = x1 - x0 - 0.24
        hx = x0 + 0.12
        if k > now:                                       # a plan era: a light tint behind its column, no area under a log line
            named(box(g, x0 + 0.02, min(ys) - 0.45, x1 - x0 - 0.04, AX_Y - (min(ys) - 0.45), fill=PALEST, line=None), f"Era {k + 1} plan tint")
        ln = rule(g, x0, y0, x1, y1, f"Era {k + 1} line", color=col, w=3.5 if k in (now, lit) else 2.75)
        if k > now:
            ln.line.dash_style = MSO_LINE.DASH
        yrs = marks[k + 1]["at"] - marks[k]["at"]
        rate = (marks[k + 1]["value"] / marks[k]["value"]) ** (1 / yrs) - 1
        value = e.get("value") or f"{rate * 100:.0f}% a year"          # left out: worked out from the marks
        m = re.match(r"\s*([-+]?\d+(?:\.\d+)?)\s*%", value)
        if m and abs(float(m.group(1)) - rate * 100) > 1.0:
            fit_warn(f"CHECK era {k + 1}: prints {value} but its marks give {rate * 100:.1f}% a year")
        when = f"  {marks[k]['year']} to {marks[k + 1]['year']}"
        tb = write(g, hx, HEAD_Y, cw, 0.32, [(e["name"] + when, 1, False)], f"Era {k + 1} name", pt=HEAD_PT, color=col, anchor=MIDDLE)
        runs(tb, [(e["name"], True, col), (when, False, GREY)])
        write(g, hx, NUM_Y, cw, 0.56, [(value, 1, True)], f"Era {k + 1} number", pt=HERO_PT, color=col, anchor=MIDDLE)
        write(g, hx, MEAS_Y, cw, 0.28, [(e["measure"], 1, False)], f"Era {k + 1} label", pt=BODY_PT, color=INK, anchor=MIDDLE)
        turn = c["unit"] if k == 0 else e.get("turn", "")
        if turn:                                          # what turned the pace (the first column carries the unit line)
            tw_ = min(cw, max(2.2, cw * 0.62))
            th = para_h([turn], tw_)
            if TURN_Y + th > min(ys[k], ys[k + 1]) - 0.40:
                fit_warn(f"CROWDED era {k + 1}: its turn line runs into the chart; shorten it")
            tt = write(g, hx, TURN_Y, tw_, th, [(plain(turn), 1, False)], "Unit line" if k == 0 else f"Era {k + 1} turn",
                       pt=BODY_PT, color=GREY if k == 0 else NAVY)
            if k:
                bold_leads(tt, [turn])
        ts = e["traits"]
        th = para_h(ts, cw)
        if TR_Y + th > CLOSE_Y - 0.06:
            fit_warn(f"CROWDED era {k + 1}: its traits run past the closing rule; shorten them or use 2")
        tb = write(g, hx, TR_Y, cw, th, [(plain(t), 1, False) for t in ts], f"Era {k + 1} traits", pt=BODY_PT, color=INK)
        bold_leads(tb, ts)

    # the value at every turn, on the line: over the point, or under it where the line dips there
    for i, m in enumerate(marks):
        g = group(s, f"Turn value {i + 1}")
        on_now = i == now + 1
        d = 0.20 if on_now else 0.13
        named(box(g, xs[i] - d / 2, ys[i] - d / 2, d, d, fill=NAVY, line=WHITE, lw=1.25, kind=MSO_SHAPE.OVAL), f"Turn point {i + 1}")
        t = m["text"]
        w = tw(t, BODY_PT, False)
        rin = None if i == 0 else ys[i] < ys[i - 1] - 0.02            # the line rises into this point
        fin = None if i == 0 else ys[i] > ys[i - 1] + 0.02
        rout = None if i == len(marks) - 1 else ys[i + 1] < ys[i] - 0.02
        fout = None if i == len(marks) - 1 else ys[i + 1] > ys[i] + 0.02
        if i == 0:
            side = "below right" if rout else "above right"
        elif i == len(marks) - 1:
            side = "below left" if fin else "above left"
        elif rin and fout:
            side = "above"
        elif fin and rout:
            side = "below"
        elif fin or fout:
            side = "above right"
        else:
            side = "above left"
        y = ys[i] + 0.10 if side.startswith("below") else ys[i] - 0.38
        x = xs[i] - w - 0.05 if side.endswith("left") else xs[i] + 0.07 if side.endswith("right") else xs[i] - w / 2
        write(g, x, y, w, 0.28, [(t, 1, False)], f"Turn value {i + 1} text", pt=BODY_PT, color=NAVY, align=PP_ALIGN.CENTER,
              anchor=MIDDLE)

    # the time axis: a navy line, a small tick a year, the year at every turn (today's in bold, with a disc)
    ax = group(s, "Time axis")
    rule(ax, CX0, AX_Y, CX1, AX_Y, "Time axis line", color=NAVY, w=1.25)
    for yr in range(int(span) + 1):
        x = px(marks[0]["at"] + yr)
        rule(ax, x, AX_Y, x, AX_Y + 0.05, f"Year tick {yr + 1}", color=NAVY, w=0.75)
    for i, m in enumerate(marks):
        today = i == now + 1
        lab = m["year"] + (", today" if today else "")
        w = tw(lab, BODY_PT, today)
        x = min(max(xs[i] - w / 2, CX0 - 0.10), R_ - w)
        write(ax, x, AX_Y + 0.07, w, 0.28, [(lab, 1, today)], f"Year {i + 1}", pt=BODY_PT, color=NAVY if today else GREY,
              align=PP_ALIGN.CENTER, anchor=MIDDLE)

    # the closing line: plain text under a thin rule
    rule(s, L, CLOSE_Y, R_, CLOSE_Y, "Closing rule", color=PALE, w=0.75)
    tb = write(s, L, CLOSE_Y + 0.06, R_ - L, 0.48, [(plain(c["close"]), 1, False)], "Closing line", pt=BODY_PT, color=INK)
    bold_leads(tb, [c["close"]])
    tidy_footer(s)


if __name__ == "__main__":
    make(NAME, draw, CONTENT, NAME + ".pptx", NOTES)
    make(NAME, draw, [ALT, ALT2], NAME + "_alt.pptx", NOTES)
    make(NAME, draw, [STRESS, CRIT, CRIT2], NAME + "_stress.pptx", NOTES)
