"""Blank design template: momentum grid. Years and quarters run across the top and activity lanes run down the page. Each event
sits on its own quarter as an icon disc with a caption, and a stack of discs marks a cluster, so position shows when things
happened. One span is lit as the period that matters, and a count strip at the foot adds up the events of each quarter, so the
build up can be read at a glance. The strip is worked out from the events.
Form taken from a professional deck and made richer. All words live in CONTENT; draw() holds layout only.
Needs qkit.py and b7a_kit.py in this folder. All editable PowerPoint, no pictures. Each event is one named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP,
                  WHITE, box, group, make, mark, named, poly, rule, tidy_footer, write)
from b7a_kit import clean_page


LINES = iter(["Seed round", "Series A, Rs XX", "First city site", "Own space", "Wins first award", "Opens a new hub", "Rs XX deal", "Rs XX deal", "Rs XX deal", "Rs XX deal", "Rs XX deal", "Spins off a unit", "Local lab", "Hub opens", "First event", "XX staff now", "Second office", "Funds start-ups", "New rule", "New office", "City plan out", "Campus partner", "Grant of Rs XX"] + ["Short note here"] * 40)


def ev(q, icon, value="", n=1, line=None):
    return {"q": q, "icon": icon, "value": value, "n": n, "line": line or next(LINES)}


LANES = [
    {"heading": "New firms", "body": "Short line on this lane", "events": [ev(1, "rocket", "Firm founded", 3), ev(5, "users", "Team grows"), ev(10, "globe", "First office"), ev(15, "layers", "New platform", 5), ev(20, "target", "Wins award", 2)]},
    {"heading": "Deals", "body": "What this lane tracks", "events": [ev(2, "handshake", "Rs XX"), ev(6, "handshake", "Rs XX"), ev(11, "handshake", "Rs XX", 2), ev(17, "handshake", "Rs XX", 2), ev(21, "handshake", "Rs XX", 3)]},
    {"heading": "Big moves", "body": "Where this lane sits", "events": [ev(3, "building", "Opens hub", 2), ev(8, "building", "Lab opens"), ev(15, "flag", "Hub launch"), ev(18, "megaphone", "New venue", 3), ev(22, "building", "Expands")]},
    {"heading": "Public aid", "body": "Who drives this lane", "events": [ev(9, "landmark", "Second site"), ev(12, "landmark", "Local fund"), ev(16, "scale", "Rule change"), ev(19, "landmark", "New body", 2), ev(22, "file-check", "Plan issued", 2)]},
]

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "corner": "Activity",
    "years": ["Year one", "Year two", "Year three", "Year four", "Year five", "Year six"],
    "lanes": LANES,
    "span": {"from": 14, "to": 24, "label": "Period that matters, in a short line"},
    "count": {"heading": "Events a quarter", "body": "Added up from lanes"},
}
ALT = dict(CONTENT, years=CONTENT["years"][:5], lanes=[dict(l, events=[e for e in l["events"] if e["q"] < 19]) for l in LANES[:3]], span={"from": 11, "to": 20, "label": "Period that matters, in a short line"})
ALT2 = dict(CONTENT, lanes=LANES[:2] + [dict(LANES[2], heading="Lane three")] + [dict(LANES[3], heading="Lane four")] + [dict(LANES[0], heading="Lane five", events=[ev(4, "target", "Campus win"), ev(12, "target", "Grant set"), ev(20, "target", "Firm founded", 3)])])
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              lanes=[dict(l, heading="Longer lane", body="A longer line on what this lane covers", events=[dict(e, value="Rs 1,250 to 1,500", line="A longer event line goes here") for e in l["events"]]) for l in LANES],
              span={"from": 14, "to": 24, "label": "A longer label for the period that matters, set out in one line"})

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Year 12. Lane heading 14, lane line 36. Event name or value 16, event line 22, two lines. Span label 60. Count heading 18.
Each event has q, its quarter from 0 at the first quarter of the first year; icon; value or name; line; and n, how many discs it stacks. Keep events in a lane at least 3 quarters apart so captions do not touch.
Icons stand in for logos: delete the icon and place a logo on the disc.
The span sets the lit period, in quarters. The count strip adds up n by quarter, so it changes when you rebuild. By hand, drag the top of a column.
To change counts, start from the alt file: slide 2 has 5 years and 3 lanes; slide 3 has 5 lanes. The main file has 6 years and 4 lanes. Each event is one group."""

LAB_W = 1.78
YEAR_H = 0.32
Q_H = 0.24
SPAN_H = 0.36
COUNT_H = 0.74
DISC = 0.36
YT = ["CFE2EE", "BCD6E7", "A6C9DF", MID, BLUE, NAVY]


def draw(s, c):
    clean_page(s)
    x0 = L + LAB_W + 0.10
    ys = c["years"]
    nq = 4 * len(ys)
    qw = (R_ - x0) / nq
    tones = YT[-len(ys):]
    lanes = c["lanes"][:5]
    tab_y = TOP + YEAR_H + Q_H + 0.04
    top = tab_y + SPAN_H + 0.04
    foot = BOTTOM
    count_y = foot - COUNT_H
    lh = (count_y - top) / len(lanes)
    sp = c["span"]
    sx0, sx1 = x0 + sp["from"] * qw, x0 + sp["to"] * qw

    # the lit span behind everything: one tint from the heads to the foot
    g = group(s, "Span")
    named(box(g, sx0, tab_y, sx1 - sx0, BOTTOM - tab_y, fill=PALEST), "Span field")


    # year heads step in tone, as arrows, with the quarters under them
    g = group(s, "Time head")
    write(g, L, TOP, LAB_W, YEAR_H + Q_H, [(c["corner"], 1, True)], "Corner heading", pt=13, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    for i, y in enumerate(ys):
        x = x0 + i * 4 * qw
        w = 4 * qw
        nb = 0.12
        pts = [(x, TOP), (x + w - nb, TOP), (x + w, TOP + YEAR_H / 2), (x + w - nb, TOP + YEAR_H), (x, TOP + YEAR_H)]
        if i:
            pts.append((x + nb, TOP + YEAR_H / 2))
        poly(g, pts, tones[i], f"Year {i + 1} arrow")
        dark = tones[i] in (MID, BLUE, NAVY)
        write(g, x + 0.14, TOP + 0.02, w - 0.28, YEAR_H - 0.04, [(y, 1, False)], f"Year {i + 1} name", color=WHITE if dark else INK, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)
        for q in range(4):
            write(g, x + q * qw, TOP + YEAR_H, qw, Q_H, [(f"Q{q + 1}", 1, False)], f"Year {i + 1} quarter {q + 1}", color=INK, floor=BODY_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)

    counts = [0] * nq
    busy = []                                          # spans taken by events, so year guides never cross them
    for li, ln in enumerate(lanes):
        y = top + li * lh
        g = group(s, f"Lane {li + 1} label")
        named(box(g, L, y + 0.03, 0.08, lh - 0.06, fill=BLUE), f"Lane {li + 1} tab")
        write(g, L + 0.18, y + 0.03, LAB_W - 0.20, lh - 0.06, [(ln["heading"], 13 / BODY_PT, True, NAVY), (ln["body"], 1, False, "4A5A64")], f"Lane {li + 1} name", color=INK, floor=MIN_PT, anchor=MIDDLE)
        rule(g, L, y + lh, R_, y + lh, f"Lane {li + 1} rule", color=PALE, w=1.0)
        for ei, e in enumerate(ln["events"]):
            q = min(e["q"], nq - 1)
            counts[q] += e.get("n", 1)
            cx = x0 + (q + 0.5) * qw
            lit = sp["from"] <= q < sp["to"]
            fill = NAVY if lit else BLUE
            n = e.get("n", 1)
            gg = group(s, f"Lane {li + 1} event {ei + 1}")
            d = DISC * 1.22 if lit else DISC      # events in the lit period step up in size
            step = d * 0.36
            shown = min(n, 3)
            dx = cx - d / 2                    # the front disc sits on its quarter, over its caption; the stack runs right
            dy = y + 0.06 + (DISC * 1.22 - d) / 2
            for k in range(shown - 1, -1, -1):
                named(box(gg, dx + k * step, dy, d, d, fill=fill if k == 0 else (MID if not lit else BLUE), line=WHITE, lw=1.25, kind=MSO_SHAPE.OVAL), f"Lane {li + 1} event {ei + 1} disc {k + 1}")
            ic = d * 0.56
            mark(gg, e["icon"], dx + (d - ic) / 2, dy + (d - ic) / 2, ic, WHITE, f"Lane {li + 1} event {ei + 1} icon", 1.5)
            if n > 1:
                write(gg, dx + (shown - 1) * step + d + 0.03, dy, 0.36, d, [(f"x{n}", 1, False)], f"Lane {li + 1} event {ei + 1} count",
                      pt=11, color="5B6B75", floor=11, anchor=MIDDLE)
            dy = y + 0.06 + DISC * 1.22 - DISC
            tw = 3 * qw + 0.10
            tx = min(max(cx - tw / 2, x0), R_ - tw)
            busy.append((li, dx - 0.04, dx + (shown - 1) * step + d + (0.40 if n > 1 else 0) + 0.04))
            write(gg, tx, dy + DISC + 0.02, tw, y + lh - dy - DISC - 0.05, [(e["value"], 1, e["value"][:1].isdigit() or e["value"].startswith("Rs"), NAVY if lit else MID), (e["line"], 1, False, INK if lit else "5B6B75")], f"Lane {li + 1} event {ei + 1} caption",
                  pt=11, color=INK, floor=11, align=PP_ALIGN.CENTER)

    # a faint dot marks every empty quarter, so a blank stretch reads as no activity rather than a gap in the grid
    g = group(s, "Empty quarters")
    for li in range(len(lanes)):
        yy = top + li * lh + 0.06 + DISC * 0.61
        for q in range(nq):
            gx = x0 + (q + 0.5) * qw
            if any(b[0] == li and b[1] < gx < b[2] for b in busy):
                continue
            named(box(g, gx - 0.03, yy - 0.03, 0.06, 0.06, fill=PALE, kind=MSO_SHAPE.OVAL), f"Lane {li + 1} quarter {q + 1} empty")

    # the count strip: columns on one base, deep in the lit span
    g = group(s, "Count strip")
    ct = c["count"]
    write(g, L + 0.18, count_y + 0.06, LAB_W - 0.20, COUNT_H - 0.08, [(ct["heading"], 1, False, NAVY), (ct["body"], 1, False)], "Count heading", color=INK, floor=BODY_PT, anchor=MIDDLE)
    mx = max(counts) or 1
    base = foot - 0.02
    hmax = COUNT_H - 0.30
    for q, v in enumerate(counts):
        if not v:
            continue
        h = hmax * v / mx
        x = x0 + (q + 0.5) * qw
        lit = sp["from"] <= q < sp["to"]
        named(box(g, x - qw * 0.36, base - h, qw * 0.72, h, fill=NAVY if lit else MID), f"Count quarter {q + 1}")
        write(g, x - qw / 2, base - hmax - 0.26, qw, 0.24, [(str(v), 1, v == mx)], f"Count quarter {q + 1} value", pt=BODY_PT if v == mx else 11, color=NAVY if v == mx else "5B6B75", floor=BODY_PT if v == mx else 11, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    rule(g, x0, base, R_, base, "Count base", color=NAVY, w=1.25)

    # the label of the span closes the lit column at the foot
    g = group(s, "Span label")
    named(box(g, sx0, tab_y, sx1 - sx0, 0.05, fill=NAVY), "Span top rule")
    write(g, sx0 + 0.10, tab_y + 0.12, sx1 - sx0 - 0.20, SPAN_H - 0.06, [(sp["label"], 1, True)], "Span label text", color=NAVY, floor=BODY_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d2p25", draw, CONTENT, "s7_d2p25.pptx", NOTES)
    make("s7_d2p25", draw, [ALT, ALT2], "s7_d2p25_alt.pptx", NOTES)
    make("s7_d2p25", draw, STRESS, "s7_d2p25_stress.pptx", NOTES)
