"""Blank design template: a swimlane flowchart drawn to time. Each owner has a lane. Each step is a bar in its owner's
lane, as long as the days of work it takes, and every hand-off is a line that drops (or climbs) to the next owner's
lane and then waits there as a dashed line, as long as the days the work sits before anyone picks it up. So the page
reads as the real elapsed time of the process: work is solid, waiting is dashed, and the longest wait (worked out from
the days) is lit as the bottleneck. The column on the right adds it up: total days, how many of them are waiting, and
what the bottleneck is.
(The library has time swimlanes with cards, swimlane, and domain lanes with a chain of steps, s7_d1p5; neither shows
hand-offs between owners or waiting time drawn to scale.)
All words live in CONTENT; draw() holds layout only. Lanes and steps are read from the lists.
Imports qkit, kit and b7a_kit from the presentation-slides tool/kits folder (fill.py puts them on the path). All editable PowerPoint, no pictures. Each lane, step and hand-off is a named group."""
import re

from qkit import (BODY_PT, BOTTOM, INK, L, MID, MIDDLE, MSO_LINE, MSO_SHAPE, NAVY, PALE, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, group, make, named, plain, rule, tidy_footer, write)
from b7a_kit import clean_page
from kit import MSO_ANCHOR, _width, lines_needed

NAME = "swimlane_flowchart"
ACCENT = "A5281B"           # the one accent: the bottleneck
GREY = "5B6770"
HEAD_PT, HERO_PT = 14, 28


def lane(name, line="Short line on what this owner does"):
    return {"name": name, "line": line}


def st(lane_, name, days, wait=0):
    return {"lane": lane_, "name": name, "days": days, "wait": wait}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "lanes": [lane("Owner one"), lane("Owner two"), lane("Owner three"), lane("Owner four")],
    "steps": [st(0, "Step one", 2), st(1, "Step two", 3, 2), st(2, "Step three", 4, 9), st(1, "Step four", 2, 1),
              st(3, "Step five", 3, 4), st(0, "Step six", 1, 2)],
    "bottleneck_line": "Short line on why the work waits here, and what would shorten it.",
    "close": "What it means | short line on how much of the time is waiting, where it sits, and who could remove it.",
}

ALT = dict(CONTENT,
           lanes=[lane("Owner one", "Short line on what this owner does, and when"), lane("Owner two", "Short line on what this owner does, and when"),
                  lane("Owner three", "Short line on what this owner does, and when")],
           steps=[st(0, "Step one", 3), st(1, "Step two", 4, 6), st(2, "Step three", 2, 2), st(0, "Step four", 2, 3)],
           bottleneck_line="Short line on why the work waits here, what it costs each month, and what would shorten it.",
           close="What it means | short line on how much of the time is waiting, where it sits, who could remove it, and how "
                 "many days that would save.")
ALT2 = dict(CONTENT,
            lanes=[lane("Owner one"), lane("Owner two"), lane("Owner three"), lane("Owner four"), lane("Owner five")],
            steps=[st(0, "Step one", 2), st(1, "Step two", 2, 1), st(2, "Step three", 3, 3), st(3, "Step four", 2, 8),
                   st(4, "Step five", 2, 2), st(1, "Step six", 1, 2), st(0, "Step seven", 1, 1)])
STRESS = dict(CONTENT,
              title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              lanes=[lane("Longer owner name", "A longer line on what this owner does"), lane("Longer owner name", "A longer line on what this owner does"),
                     lane("Longer owner name", "A longer line on what this owner does"), lane("Longer owner name", "A longer line on what this owner does")],
              steps=[st(0, "Longer step name", 2), st(1, "Longer step name", 3, 2), st(2, "Longer step name", 4, 9),
                     st(1, "Longer step name", 2, 1), st(3, "Longer step name", 3, 4), st(0, "Longer step name", 1, 2)],
              bottleneck_line="A longer line on why the work waits here, what it costs each month, and what would shorten it.",
              close="What it means | a longer line on how much of the time is waiting, where it sits, who could remove it, and how many days that saves.")
CRIT = dict(CONTENT,
            title="A new dealer takes 34 days to set up, and 23 of them are spent waiting, most of it for credit",
            source="Source: dealer onboarding log, 60 dealers, July to September 2026",
            lanes=[lane("Sales", "Signs the dealer"), lane("Credit", "Sets the credit limit"), lane("Finance", "Opens the account"),
                   lane("Warehouse", "Ships the first order")],
            steps=[st(0, "Dealer signed", 2), st(1, "Credit check", 3, 11), st(0, "Papers chased", 2, 1), st(1, "Limit set", 1, 8),
                   st(2, "Account opened", 1, 1), st(3, "First order shipped", 2, 2)],
            bottleneck_line="Files wait for the weekly credit meeting; a limit for dealers under Rs 10 lakh could be set by sales.",
            close="What it means | most of the month is waiting for credit; a delegated limit for small dealers would cut the set "
                  "up from 34 days to about 15.")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Owner name 20, its line 40. Step name 20. Bottleneck line 120. Closing line 220.
Lanes: 3 to 5 owners, top to bottom. Steps: 4 to 7, in order; each names its lane (counted from 0), its days of work and its wait, the days it sits before its owner picks it up (0 for the first step). The page is drawn to time: a step's bar is as long as its days and a wait's dashed line as long as its days. Total days, days waiting and the longest wait (the bottleneck, lit) are all worked out; none is typed.
Each step's name sits above its bar, each wait's days under (or over) its dashed line; they take the first place clear of every bar and hand-off line, and the build prints FIT when none is clear, so no line runs through words.
To change counts, start from the alt file: slide 2 has 3 lanes and 4 steps; slide 3 has 5 lanes and 7 steps."""

LAB_W = 1.90                         # the owner names
XA = L + LAB_W + 0.25                # time runs from here
XB = R_ - 3.25                       # to here; words may run on to the summary rule
XW = R_ - 2.92                       # the right edge for words
SX = R_ - 2.55                       # the summary column
AX_Y = TOP + 0.36                    # the day scale, at one place for one and two line titles
LANE0 = TOP + 0.58                   # the first lane starts here
CLOSE_Y = BOTTOM - 0.42
BAR_PT = 9.0


def fit_warn(msg):
    from kit import STATE
    STATE["warn"].append(f"FIT slide {STATE['slide']}: {msg}")


def runs(tb, parts):
    """Rewrite the first paragraph of a text box as runs: [(text, bold, colour)]."""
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


def tw(t, bold=False):
    return _width(t, BODY_PT, bold) + 0.10


def days(v):
    return f"{v:g} day" + ("" if v == 1 else "s")


def draw(s, c):
    clean_page(s)
    lanes, steps = c["lanes"], c["steps"]
    nl = len(lanes)
    lh = (CLOSE_Y - 0.12 - LANE0) / nl
    by = [LANE0 + k * lh + lh * 0.62 for k in range(nl)]          # the bar line in each lane

    # the time: each wait, then each step's work, one after the other
    t = 0.0
    spans = []
    for k, x in enumerate(steps):
        w0 = t
        t += x["wait"] if k else 0.0
        spans.append((w0, t, t + x["days"]))
        t += x["days"]
    total = t
    waiting = sum(x["wait"] for x in steps[1:])
    scale = (XB - XA) / total

    def px(d):
        return XA + d * scale

    waits = [(k, steps[k]["wait"]) for k in range(1, len(steps)) if steps[k]["wait"] > 0]
    neck = max(waits, key=lambda kw: kw[1])[0] if waits else -1

    # the day scale: a fine rule with a tick every few days
    ax = group(s, "Day scale")
    rule(ax, XA, AX_Y, XW, AX_Y, "Day scale line", color=PALE, w=0.75)
    stepd = next(v for v in (1, 2, 5, 10, 20, 50) if total / v <= 9)
    ticks = list(range(0, int(total) + 1, stepd))
    if total - ticks[-1] < 0.45 / scale:                  # the last day always gets its own tick; drop a regular one too close
        ticks = ticks[:-1]
    ticks.append(total)
    for d in ticks:
        end = d == total
        rule(ax, px(d), AX_Y, px(d), AX_Y + (0.10 if end else 0.06), f"Day tick {d:g}", color=NAVY if end else GREY, w=1.0 if end else 0.75)
        lab = f"Day {d:g}"
        write(ax, px(d) - 0.40, AX_Y - 0.32, 0.80, 0.28, [(lab, 1, end)], f"Day label {d:g}", pt=BODY_PT, color=NAVY if end else GREY,
              align=PP_ALIGN.CENTER, anchor=MIDDLE)

    # the lanes: the owner's name and line on the left, a fine rule between lanes
    for k, ln in enumerate(lanes):
        g = group(s, f"Lane {k + 1}")
        y0 = LANE0 + k * lh
        rule(g, L, y0, XW, y0, f"Lane {k + 1} rule", color=PALE, w=0.75)
        write(g, L, by[k] - 0.62, LAB_W, 0.30, [(ln["name"], 1, True)], f"Lane {k + 1} name", pt=BODY_PT, color=NAVY, anchor=MSO_ANCHOR.BOTTOM)
        write(g, L, by[k] - 0.30, LAB_W, 0.50, [(ln["line"], 1, False)], f"Lane {k + 1} line", pt=BODY_PT, color=INK)

    # what is drawn under the words: bars, hand-off lines and wait lines, each a rectangle the words must keep clear of
    solid = []
    for k, x in enumerate(steps):
        w0, s0, s1 = spans[k]
        y = by[x["lane"]]
        solid.append((px(s0), y - 0.07, px(s1), y + 0.07, ("bar", k)))
        if k:
            a = steps[k - 1]["lane"]
            ya, yb = sorted((by[a], y))
            if a != x["lane"]:
                solid.append((px(w0) - 0.02, ya, px(w0) + 0.02, yb, ("drop", k)))
            solid.append((px(w0), y - 0.05, px(s0), y + 0.05, ("wait", k)))
    for k in range(1, nl):
        y0 = LANE0 + k * lh
        solid.append((XA - 0.15, y0 - 0.02, XW, y0 + 0.02, ("rule", k)))
    placed = []

    def clear(r):
        x0, y0, x1, y1 = r
        if x0 < XA - 0.15 or x1 > XW:
            return False
        for q in solid + placed:
            if min(x1, q[2] + 0.05) - max(x0, q[0] - 0.05) > 0.005 and min(y1, q[3] + 0.03) - max(y0, q[1] - 0.03) > 0.005:
                return False
        return True

    def find(cands, what):
        for r in cands:
            if clear(r):
                placed.append((r[0], r[1], r[2], r[3], what))
                return r
        fit_warn(f"{what[0]} {what[1] + 1}'s words have no place clear of the lines; space the steps or shorten the words")
        r = cands[0]
        placed.append((r[0], r[1], r[2], r[3], what))
        return r

    # the hand-offs: a line to the next owner's lane, then the wait as a dashed line with its days under it
    for k in range(1, len(steps)):
        x = steps[k]
        w0, s0, s1 = spans[k]
        a, b = steps[k - 1]["lane"], x["lane"]
        on = k == neck
        col = ACCENT if on else MID
        g = group(s, f"Hand off {k}")
        if a != b:
            dy = 0.07 if by[b] > by[a] else -0.07
            rule(g, px(w0), by[a] + dy, px(w0), by[b], f"Hand off {k} line", color=col, w=1.5 if on else 1.0)
            named(box(g, px(w0) - 0.05, by[b] - 0.05, 0.10, 0.10, fill=col, line=WHITE, lw=0.5, kind=MSO_SHAPE.OVAL), f"Hand off {k} point")
        if x["wait"] > 0:
            wl = rule(g, px(w0), by[b], px(s0), by[b], f"Hand off {k} wait", color=col, w=2.5 if on else 1.5)
            wl.line.dash_style = MSO_LINE.DASH
            lab = ("Waits " if on else "waits ") + days(x["wait"])       # never read as a step's own days
            w = tw(lab, on)
            cx = (px(w0) + px(s0)) / 2
            cands = [(cx - w / 2 + dx, by[b] + 0.08, cx + w / 2 + dx, by[b] + 0.36) for dx in (0, 0.2, -0.2, 0.4, -0.4, 0.7, -0.7)]
            cands += [(cx - w / 2 + dx, by[b] - 0.40, cx + w / 2 + dx, by[b] - 0.12) for dx in (0, 0.2, -0.2, 0.4, -0.4)]   # or above
            r = find(cands, ("wait", k))
            write(g, r[0], r[1], w, 0.28, [(lab, 1, on)], f"Hand off {k} days", pt=BODY_PT, color=ACCENT if on else GREY,
                  align=PP_ALIGN.CENTER, anchor=MIDDLE)

    # the steps: a solid bar as long as the work, the name and days above it
    for k, x in enumerate(steps):
        w0, s0, s1 = spans[k]
        y = by[x["lane"]]
        g = group(s, f"Step {k + 1}")
        rule(g, px(s0), y, px(s1), y, f"Step {k + 1} bar", color=NAVY, w=BAR_PT)
        lab = x["name"] + ", " + days(x["days"])
        w = tw(lab, False) + 0.05
        h = 0.28
        cands = [(px(w0) + 0.10, y - 0.10 - h, px(w0) + 0.10 + w, y - 0.10)] if k else []
        for dx in [0.0, 0.15, 0.30, 0.45, 0.60, 0.80, 1.0]:
            cands.append((px(s0) + dx, y - 0.10 - h, px(s0) + dx + w, y - 0.10))
            cands.append((px(s1) - dx - w, y - 0.10 - h, px(s1) - dx, y - 0.10))
        n1 = len(cands)
        w2 = max(tw(x["name"], True), tw(days(x["days"]))) + 0.05            # or as two lines, name over days
        if k:
            cands.append((px(w0) + 0.07, y - 0.10 - 0.50, px(w0) + 0.07 + w2, y - 0.10))
            cands.append((px(w0) + 0.07, y - 0.10 - 0.50, px(w0) + 0.07 + w2, y - 0.10))
        for dx in [0.0, 0.15, 0.30]:
            cands.append((px(s0) + dx, y - 0.10 - 0.50, px(s0) + dx + w2, y - 0.10))
            cands.append((px(s1) - dx - w2, y - 0.10 - 0.50, px(s1) - dx, y - 0.10))
        n2 = len(cands)
        for dx in [0.0, 0.15, 0.30, 0.45]:                                    # or under the bar
            cands.append((px(s0) + dx, y + 0.09, px(s0) + dx + w, y + 0.37))
            cands.append((px(s1) - dx - w, y + 0.09, px(s1) - dx, y + 0.37))
        for dx in [1.2, 1.5, 1.8]:                                            # or further along, still over its own lane
            cands.append((px(s1) - dx - w, y - 0.10 - h, px(s1) - dx, y - 0.10))
            cands.append((px(s0) + dx, y - 0.10 - h, px(s0) + dx + w, y - 0.10))
        r = find(cands, ("step", k))
        two = n1 <= cands.index(r) < n2
        if two:
            write(g, r[0], r[1], w2, 0.50, [(x["name"], 1, True), (days(x["days"]), 1, False, GREY)], f"Step {k + 1} name", pt=BODY_PT,
                  color=NAVY, align=PP_ALIGN.RIGHT if (cands.index(r) - n1) % 2 else PP_ALIGN.LEFT)
        else:
            tb = write(g, r[0], r[1], w, h, [(lab, 1, False)], f"Step {k + 1} name", pt=BODY_PT, color=NAVY, anchor=MIDDLE)
            runs(tb, [(x["name"], True, NAVY), (", " + days(x["days"]), False, GREY)])

    # the column on the right: total days, how many are waiting, and the bottleneck, all worked out
    g = group(s, "Summary")
    rule(g, SX - 0.22, TOP + 0.10, SX - 0.22, CLOSE_Y - 0.20, "Summary rule", color=PALE, w=0.75)
    write(g, SX, TOP + 0.02, R_ - SX, 0.56, [(days(total), 1, True)], "Summary total", pt=HERO_PT, color=NAVY, anchor=MIDDLE)
    write(g, SX, TOP + 0.58, R_ - SX, 0.28, [("from first step to last", 1, False)], "Summary total words", pt=BODY_PT, color=GREY,
          anchor=MIDDLE)
    write(g, SX, TOP + 1.02, R_ - SX, 0.56, [(f"{waiting / total * 100:.0f}%", 1, True)], "Summary waiting", pt=HERO_PT, color=MID,
          anchor=MIDDLE)
    write(g, SX, TOP + 1.58, R_ - SX, 0.50, [(f"of it waiting: {days(waiting)} between owners", 1, False)], "Summary waiting words",
          pt=BODY_PT, color=GREY)
    if neck > 0:
        a, b = steps[neck - 1], steps[neck]
        head = f"Longest wait, {days(b['wait'])}"
        sub = f"{lanes[a['lane']]['name']} to {lanes[b['lane']]['name']}, before {b['name'].lower()}"
        y = TOP + 2.30
        rule(g, SX, y - 0.10, R_, y - 0.10, "Bottleneck rule", color=PALE, w=0.75)
        write(g, SX, y, R_ - SX, 0.32, [(head, 1, True)], "Bottleneck head", pt=HEAD_PT, color=ACCENT, anchor=MIDDLE)
        h1 = 0.10 + lines_needed(sub, BODY_PT, False, R_ - SX - 0.08) * BODY_PT * 1.2 / 72
        write(g, SX, y + 0.32, R_ - SX, h1, [(sub, 1, False)], "Bottleneck where", pt=BODY_PT, color=NAVY)
        h2 = 0.10 + lines_needed(c["bottleneck_line"], BODY_PT, False, R_ - SX - 0.08) * BODY_PT * 1.2 / 72
        write(g, SX, y + 0.36 + h1, R_ - SX, h2, [(c["bottleneck_line"], 1, False)], "Bottleneck line", pt=BODY_PT, color=INK)
        if y + 0.36 + h1 + h2 > CLOSE_Y - 0.06:
            fit_warn("the bottleneck line runs past the closing rule; shorten it")

    # the closing line: plain text under a thin rule
    rule(s, L, CLOSE_Y, R_, CLOSE_Y, "Closing rule", color=PALE, w=0.75)
    tb = write(s, L, CLOSE_Y + 0.06, R_ - L, 0.48, [(plain(c["close"]), 1, False)], "Closing line", pt=BODY_PT, color=INK)
    bold_leads(tb, [c["close"]])
    tidy_footer(s)


if __name__ == "__main__":
    make(NAME, draw, CONTENT, NAME + ".pptx", NOTES)
    make(NAME, draw, [ALT, ALT2], NAME + "_alt.pptx", NOTES)
    make(NAME, draw, [STRESS, CRIT], NAME + "_stress.pptx", NOTES)
