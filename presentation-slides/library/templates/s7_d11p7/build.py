"""Blank design template: an annotated price path. One large price line runs through time; numbered event discs sit on the line
at their dates, coded by who acted (party A offer, party B offer, board meeting, other event). The key moments get callouts
tied to their discs by a leader, and the numbered event log below spells out every disc in date order, in three columns.
Form taken from a professional deck page, and made calmer. All words live in CONTENT; draw() holds layout only.
Takes 6 to 15 events and up to 5 callouts. Needs qkit.py in this folder. All editable, no pictures.
Each event (disc and log entry) and each callout is one named group."""
import math

from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, curve, poly, group, make, named, plain, rgb, rule, tidy_footer, write)
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from kit import _width

CTR, RIGHT = PP_ALIGN.CENTER, PP_ALIGN.RIGHT
KIND = {"a": (BLUE, WHITE, None), "b": (NAVY, WHITE, None), "m": (PALE, INK, None), "o": (WHITE, NAVY, BLUE)}


def path(n=64, seed=0.0):
    """A placeholder price path: replace with the real series, in the chart's own units (0 to 100 here)."""
    raw = [18 * math.sin(i / 7.0 + seed) + 9 * math.sin(i / 2.3 + 1.1) + 0.35 * i - 6 * (i > 44) + 1.8 * math.sin(i * 1.7) + 1.2 * math.sin(i * 3.1) for i in range(n)]
    lo, hi = min(raw), max(raw)
    return [12 + 80 * (v - lo) / (hi - lo) for v in raw]


def ev(i, kind, text="Short line on what happened here", date="DD Mon YY"):
    return {"at": i, "kind": kind, "date": date, "text": text}


EVENTS = [ev(2, "m"), ev(9, "m"), ev(14, "m"), ev(19, "m"), ev(23, "a"), ev(27, "b"), ev(30, "m"), ev(33, "a"), ev(36, "b"),
          ev(39, "m"), ev(43, "o"), ev(47, "o"), ev(52, "m"), ev(56, "a"), ev(60, "m")]

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "series": path(),
    "y_ticks": [("Rs XX", 20), ("Rs XX", 40), ("Rs XX", 60), ("Rs XX", 80), ("Rs XX", 100)],
    "x_ticks": ["DD Mon"] * 9,
    "legend": {"a": "Party A offer", "b": "Party B offer", "m": "Board meeting", "o": "Other event"},
    "events": EVENTS,
    "callouts": [{"event": 5, "text": "DD Mon YY: | short line on the key offer and its price", "above": True},
                 {"event": 8, "text": "DD Mon YY: | short line on the counter and its price", "above": True},
                 {"event": 10, "text": "DD Mon YY: | short line on the outside event", "above": True},
                 {"event": 13, "text": "DD Mon YY: | short line on the final terms agreed", "above": True, "hero": True}],
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           events=[EVENTS[i] for i in (0, 4, 5, 7, 8, 10, 13, 14)],
           callouts=[{"event": 2, "text": "DD Mon YY: | short line on the key offer and its price", "above": True},
                     {"event": 6, "text": "DD Mon YY: | short line on the final terms agreed", "above": True, "hero": True}])
ALT2 = dict(CONTENT, series=path(64, 1.5), events=[EVENTS[i] for i in (0, 2, 4, 5, 7, 8, 9, 10, 11, 13, 14)],
            callouts=[{"event": 3, "text": "DD Mon YY: | short line on the key offer and its price", "above": True},
                      {"event": 7, "text": "DD Mon YY: | short line on the outside event", "above": False},
                      {"event": 9, "text": "DD Mon YY: | short line on the final terms agreed", "above": True, "hero": True}])

LT = "A longer line on what happened"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "series": path(),
    "y_ticks": [("Rs 1,250", 20), ("Rs 1,250", 40), ("Rs 1,250", 60), ("Rs 1,250", 80), ("Rs 1,250", 100)],
    "x_ticks": ["DD Mon YY"] * 9,
    "legend": {"a": "Party A revised offer", "b": "Party B revised offer", "m": "Board or committee meeting", "o": "Other outside event"},
    "events": [dict(e, text=LT, date="DD Mon YYYY") for e in EVENTS],
    "callouts": [dict(c, text="DD Mon YYYY: | a longer line on the key offer and its price") for c in CONTENT["callouts"]],
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Axis values 10 each. Legend names 26. Event date 12, event line 35 with 15 events, so each entry keeps to one line.
Callout 60 with 4 callouts (80 with 3), with the date as bold lead words. Set hero to true on the one callout that matters most: it turns navy and its disc grows. Set above to false to hang a callout inside the plot, under a disc with clear space below it.
The line: replace series with the real prices, scaled 0 to 100 to the chart (or redraw the line by hand). Each event has 'at',
the point on the line where its disc sits, and a kind: a is Party A offer (blue), b is Party B offer (navy), m is a board
meeting (pale), o is another event (white ring). Discs are numbered in date order and match the log below.
To change the count, start from the alt file: slide 2 has 8 events and 2 callouts, slide 3 has 11 and 3. The main file has 15 and 4.
Each event is one group with its disc on the line and its entry in the log; each callout is one group with its leader."""

CH_X0, CH_X1 = L + 0.85, R_ - 0.2
CH_Y0, CH_Y1 = TOP + 1.12, 4.14            # chart box: top and bottom of the plot
LOG_Y = 4.74
D = 0.27                                     # disc size
HERO_D = 0.38                                # the hero event's disc


def clear_art(slide):
    """A white field behind the content, under every other shape, so the template's pale art stays out of the content area."""
    sh = named(box(slide, 0, 0.98, 13.33, 6.52, fill=WHITE), "Content field")
    tree = slide.shapes._spTree
    tree.remove(sh._element)
    tree.insert(2, sh._element)


def draw(slide, c):
    clear_art(slide)
    ys = c["series"]
    n = len(ys)

    def P(i):
        v = ys[i]
        return CH_X0 + (CH_X1 - CH_X0) * i / (n - 1), CH_Y1 - (v / 100.0) * (CH_Y1 - CH_Y0)

    # axes
    ag = group(slide, "Axes")
    for k, (t, v) in enumerate(c["y_ticks"]):
        y = CH_Y1 - v / 100.0 * (CH_Y1 - CH_Y0)
        rule(ag, CH_X0, y, CH_X1, y, f"Grid line {k + 1}", color=PALEST, w=0.75)
        write(ag, CH_X0 - 0.8, y - 0.13, 0.72, 0.26, [(t, 1, False)], f"Axis value {k + 1}", color=INK, floor=BODY_PT, align=RIGHT)
    rule(ag, CH_X0, CH_Y1, CH_X1, CH_Y1, "Axis line", color=INK, w=0.75)
    nx = len(c["x_ticks"])
    for k, t in enumerate(c["x_ticks"]):
        x = CH_X0 + (CH_X1 - CH_X0) * k / (nx - 1)
        al = RIGHT if k == nx - 1 else (PP_ALIGN.LEFT if k == 0 else CTR)
        bx = x - 1.1 if k == nx - 1 else (x if k == 0 else x - 0.55)
        write(ag, bx, CH_Y1 + 0.04, 1.1, 0.26, [(t, 1, False)], f"Axis date {k + 1}", color=INK, floor=BODY_PT, align=al)
    # the price line over a pale area, so the path reads as one shape
    poly(slide, [P(i) for i in range(n)] + [(CH_X1, CH_Y1), (CH_X0, CH_Y1)], PALEST, "Price area")
    # the price line
    named(curve(slide, [P(i) for i in range(n)], "Price line", color=BLUE, w=2.75, head=False), "Price line")
    # legend, top right
    lg = group(slide, "Legend")
    items = list(c["legend"].items())
    ws = [min(2.9, _width(nm, BODY_PT, False) + 0.1) for _, nm in items]
    x = R_ - sum(0.3 + w + 0.25 for w in ws) + 0.25
    for k, (kind, name) in enumerate(items):
        fill, ink, line = KIND[kind]
        named(box(lg, x, TOP + 0.02, 0.22, 0.22, fill=fill, line=line or (BLUE if fill == WHITE else None), lw=1.75, kind=MSO_SHAPE.OVAL), f"Legend {k + 1} disc")
        w = ws[k]
        write(lg, x + 0.3, TOP - 0.02, w, 0.3, [(name, 1, False)], f"Legend {k + 1} name", color=INK, floor=BODY_PT, anchor=MIDDLE)
        x += 0.3 + w + 0.25
    # callouts: each one sits over its disc, with a straight vertical leader. Below-line callouts hang inside the plot. Drawn before the discs
    evs = c["events"][:15]
    hero_i = next((q["event"] for q in c["callouts"] if q.get("hero")), None)
    cos = sorted(c["callouts"][:5], key=lambda q: evs[q["event"]]["at"])
    ups = [q for q in cos if q.get("above", True)]
    cw, gp = (2.45 if len(ups) < 4 else 2.1), 0.15
    xs = []
    for co in ups:                                      # over its disc, pushed clear of the one before
        px = P(evs[co["event"]]["at"])[0]
        xs.append(min(max(px - cw / 2, L if not xs else xs[-1] + cw + gp), px - 0.08))
    for k in range(len(xs) - 1, -1, -1):                # then pulled back inside the right margin
        lim = R_ - cw if k == len(xs) - 1 else xs[k + 1] - cw - gp
        xs[k] = max(L, min(xs[k], lim))
    cy, ch = TOP + 0.34, 0.60
    for k, co in enumerate(ups):
        e = evs[co["event"]]
        px, py = P(e["at"])
        hero = co.get("hero")
        tone = NAVY if hero or e["kind"] == "b" else BLUE
        g = group(slide, f"Callout {k + 1}")
        cx = xs[k]
        d = HERO_D if hero else D
        if hero:
            named(box(g, cx, cy + 0.02, cw, ch + 0.02, fill=NAVY), f"Callout {k + 1} flag")
            tb = write(g, cx + 0.1, cy, cw - 0.2, ch + 0.02, [(plain(co["text"]), 1, False)], f"Callout {k + 1} text", color=WHITE, floor=BODY_PT, anchor=MIDDLE)
        else:
            rule(g, cx, cy + ch + 0.04, cx + cw, cy + ch + 0.04, f"Callout {k + 1} base", color=tone, w=1.5)
            tb = write(g, cx, cy, cw, ch, [(plain(co["text"]), 1, False)], f"Callout {k + 1} text", color=INK, floor=BODY_PT, anchor=MSO_ANCHOR.BOTTOM)
        bold_leads(tb, [co["text"]])
        rule(g, px, cy + ch + 0.04, px, py - d / 2, f"Callout {k + 1} leader", color=tone, w=1.25, dots=True)
    for k, co in enumerate([q for q in cos if not q.get("above", True)]):
        e = evs[co["event"]]
        px, py = P(e["at"])
        g = group(slide, f"Callout below {k + 1}")
        ry = CH_Y1 - 0.58
        cx = min(px - 0.08, R_ - 0.2 - cw)
        rule(g, px, py + D / 2, px, ry, f"Callout below {k + 1} leader", color=BLUE, w=1.25, dots=True)
        rule(g, cx, ry, cx + cw, ry, f"Callout below {k + 1} base", color=BLUE, w=1.5)
        tb = write(g, cx, ry + 0.03, cw, 0.5, [(plain(co["text"]), 1, False)], f"Callout below {k + 1} text", color=INK, floor=BODY_PT)
        bold_leads(tb, [co["text"]])
    # discs on the line, and the log below
    cols = 3
    per = math.ceil(len(evs) / cols)
    colw = (R_ - L - 0.3 * (cols - 1)) / cols
    rowh = (BOTTOM - LOG_Y) / per
    rule(slide, L, LOG_Y - 0.07, R_, LOG_Y - 0.07, "Log rule", color=BLUE, w=1.25)
    for i, e in enumerate(evs):
        g = group(slide, f"Event {i + 1}")
        fill, ink, line = KIND[e["kind"]]
        hero = i == hero_i
        if hero:
            fill, ink, line = NAVY, WHITE, None
        px, py = P(e["at"])
        d = HERO_D if hero else D
        named(box(g, px - d / 2, py - d / 2, d, d, fill=fill, line=line or WHITE, lw=1.0, dash=e["kind"] == "o", kind=MSO_SHAPE.OVAL,
                  paras=[(str(i + 1), 1, True)], pt=MIN_PT, color=ink, inset=0.0, floor=MIN_PT), f"Event {i + 1} disc")
        col, row = divmod(i, per)
        lx = L + col * (colw + 0.3)
        ly = LOG_Y + row * rowh
        named(box(g, lx, ly + 0.03, D - 0.02, D - 0.02, fill=fill, line=line or (BLUE if fill == WHITE else None), lw=1.5, kind=MSO_SHAPE.OVAL,
                  paras=[(str(i + 1), 1, True)], pt=BODY_PT, color=ink, inset=0.0, floor=BODY_PT), f"Event {i + 1} log disc")
        t = f'{e["date"]}: | {e["text"]}'
        tb = write(g, lx + D + 0.08, ly + 0.03, colw - D - 0.1, D - 0.02, [(plain(t), 1, False)], f"Event {i + 1} log text", color=INK,
                   floor=BODY_PT, anchor=MIDDLE)
        bold_leads(tb, [t])
        run = tb.text_frame.paragraphs[0].runs[0]       # dates in the log are set apart by colour; only the hero's line is bold
        run.font.bold = hero
        run.font.color.rgb = rgb(NAVY if hero else "56646C")
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d11p7", draw, CONTENT, "s7_d11p7.pptx", NOTES)
    make("s7_d11p7", draw, [ALT, ALT2], "s7_d11p7_alt.pptx", NOTES)
    make("s7_d11p7", draw, STRESS, "s7_d11p7_stress.pptx", NOTES)
