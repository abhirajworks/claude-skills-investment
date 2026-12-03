"""Blank design template: market sizing by nested squares drawn to scale. Each market level is a square that shares the bottom left
corner of the one before it, and its area is its size, so a market that is 1% of the whole shows as 1% of the outer square. A fine
leader runs from each square's corner to its sum on the right: the level's name, its value, then an equals sign and the figures
that build it in one running line, with the source in grey under it. The last level is lit and carries an optional plan bar that
shows how much of it the plan needs. A closing line under a thin rule ends the page.
All words live in CONTENT; draw() holds layout only. Works for 3 or 4 levels. Needs qkit.py (tool/kits). All editable PowerPoint."""
import math

import re
from qkit import (BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MIDDLE, NAVY, R_, TOP, WHITE,
                  arc_pts, bold_leads, box, curve, group, lead_run, make, named, plain, poly, rule, tidy_footer, write)
from kit import FONT, Pt, STATE, _width, lines_needed, rgb  # noqa: E402

RAMP = {3: ["E6F1F7", "B9D9EA", NAVY], 4: ["E6F1F7", "C9DEEC", "9CC3DD", NAVY]}
SOFT = "56636D"                     # source notes: quieter than the sums, still 4.5 to 1 on white
LEAD = "8FA5B4"                     # leaders from the squares
TRACK = "E3EAF0"                    # the empty part of the plan bar


def f(value, label):
    return {"value": value, "label": label}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "basis": "Rs Cr a year at today's prices, each square's area drawn to scale",
    "maths_head": "How each level is built",
    "times": "×",
    "levels": [
        {"name": "Level name one", "size": 100, "value": "Rs XX Cr",
         "factors": [f("XX m", "buyers in the whole country"), f("Rs XX", "average spend a year"), f("XX%", "spent on this kind of product")],
         "note": "Short note on where these figures come from and the year they describe"},
        {"name": "Level name two", "size": 30, "value": "Rs XX Cr",
         "factors": [f("XX%", "in the regions served"), f("XX%", "where the product fits")],
         "note": "Short note on why these two filters apply and how they were measured"},
        {"name": "Level name three", "size": 6, "value": "Rs XX Cr",
         "factors": [f("XX%", "share the company can win by year five")],
         "note": "Short note on the share assumed, the peers it is set against and the plan behind it"},
    ],
    "plan": {"size": 4.5, "value": "Rs XX Cr", "line": "The plan needs"},
    "close": "What it means | Closing line says what the obtainable market is worth to the company and how far the plan relies on it",
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           levels=[dict(lv, note=lv["note"] + ", with the basis of each figure and the year it was checked") for lv in CONTENT["levels"]],
           plan=None,
           close="What it means | Closing line says what the obtainable market is worth to the company, how far the plan relies on it and what would move it")
L4 = {"name": "Level name four", "size": 1.2, "value": "Rs XX Cr", "factors": [f("XX%", "won in year one")],
      "note": "Short note on how the first year share was set"}
ALT2 = dict(CONTENT, levels=[dict(lv, note="Short note on where these figures come from") for lv in CONTENT["levels"]] + [L4],
            plan={"size": 1.0, "value": "Rs XX Cr", "line": "The plan needs"})

LN = "A longer note on where these figures come from, the year they describe and how each was checked by the team"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              basis="Market sizes in Rs Cr a year at today's prices before tax, each square's area drawn to scale",
              maths_head="How each level of the market is built",
              levels=[dict(lv, name="A longer level name here", value="Rs X,XXX Cr",
                           factors=[f("Rs X,XXX", "a longer factor label here") for _ in range(3)], note=LN) for lv in CONTENT["levels"]],
              plan={"size": 4.5, "value": "Rs X,XXX Cr", "line": "The plan for year five needs"},
              close="What it means for the deal | A longer closing line says what the obtainable market is worth to the company and how far the plan relies on it")

# the critic's round 1 case: a real dye market where the obtainable market is under 1% of the whole
CRIT = dict(CONTENT, title="The plan needs Rs 380 Cr of the Rs 420 Cr the company can reach, 90% of it",
            basis="Rs Cr a year at FY2025 prices, each square's area drawn to scale",
            levels=[{"name": "All textile dye in India", "size": 48000, "value": "Rs 48,000 Cr",
                     "factors": [f("2.6 m t", "of dye used a year"), f("Rs 185 a kg", "average price")],
                     "note": "Dye makers' association volumes for FY2025 and the average of three price surveys"},
                    {"name": "Reactive dye in the west", "size": 9600, "value": "Rs 9,600 Cr",
                     "factors": [f("38%", "of dye used on cotton in the west"), f("53%", "of that in reactive dye")],
                     "note": "Mill survey of 140 plants in Gujarat and Maharashtra, FY2024"},
                    {"name": "Won by FY2030", "size": 420, "value": "Rs 420 Cr",
                     "factors": [f("4.4%", "share the company can win, set against the two nearest peers")],
                     "note": "Peer shares from annual reports and the plan model, tab 3"}],
            plan={"size": 380, "value": "Rs 380 Cr", "line": "The plan needs"},
            close="What it means | The plan leaves only Rs 40 Cr of room, so any slip in share costs revenue at once")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Basis 90. Maths heading 40. Level name 30. Level value 12. Each factor: value 12,
label 50. Note 110 with 3 levels, 60 with 4 (one line). Plan line 30. Closing line 140, the lead words before the bar in bold.
Levels: 3 or 4, largest first. size is the level's size as a number in any one unit: the squares are drawn to it by area, so they
are always to scale. value is the size as it should read. Each level has 1 to 3 factors. From the second level on, the sum reads as
the level above times the factors, so give only the filters. plan (or None): the part of the last level the plan needs, as a
number in the same unit and as it should read; the bar and its share are worked from it. The last level is lit. Each level is one
group: square, leader and sum."""

S0 = 4.7                            # side of the outer square
RX = L + S0 + 0.55                  # the sums


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.02) * pt * 1.2 / 72 + 0.08


def square(g, side, fill, name):
    """A square on the shared bottom left corner, its top right corner rounded: a data shape, not a box."""
    x0, y0 = L, BOTTOM - side
    r = min(0.36, side * 0.18)
    pts = [(x0, BOTTOM), (x0, y0), (x0 + side - r, y0)] + arc_pts(x0 + side - r, y0 + r, r, -90, 0, 10)[1:] + [(x0 + side, BOTTOM)]
    return poly(g, pts, fill, name)


def runs(tb, parts):
    """Fill the first paragraph of a text box with runs: (text, bold, colour)."""
    p = tb.text_frame.paragraphs[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    for t, b, col in parts:
        r = p.add_run()
        r.text = t
        r.font.name, r.font.size, r.font.bold = FONT, Pt(BODY_PT), b
        r.font.color.rgb = rgb(col)


def rich_lines(parts, width):
    """lines a run of mixed bold and regular words needs, word by word"""
    words = []
    for t, b, _ in parts:
        words += [(wd, b) for wd in t.split(" ") if wd]
    n, cur = 1, 0.0
    for wd, b in words:
        ww = _width(wd + " ", BODY_PT, b)
        if cur + ww > width and cur > 0:
            n, cur = n + 1, ww
        else:
            cur += ww
    return n


def share(v):
    return f"{v:.0f}%" if v >= 9.95 else (f"{v:.1f}%" if v >= 0.95 else f"{v:.2f}%")


def num(t):
    """the shared number parser: the first figure in a string, or None when it is still a placeholder"""
    m = re.search(r"-?\d[\d,]*(\.\d+)?", t or "")
    return float(m.group().replace(",", "")) if m else None


def draw(s, c):
    lv = c["levels"]
    n = len(lv)
    ramp = RAMP[n]
    sides = [S0 * math.sqrt(x["size"] / lv[0]["size"]) for x in lv]
    w = R_ - RX
    # headings
    gh = group(s, "Heading")
    bh = tall(c["basis"], BODY_PT, S0 + 0.3)
    write(gh, L, TOP - 0.02, S0 + 0.3, bh, [(c["basis"], 1, False)], "Basis line", color=INK)
    if BOTTOM - S0 < TOP - 0.02 + bh + 0.1:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the basis line runs into the outer square; shorten it to one line")
    write(gh, RX, TOP - 0.04, w, 0.34, [(c["maths_head"], 1, True)], "Maths heading", pt=H_PT, color=NAVY, anchor=MIDDLE)
    ch = tall(c["close"], BODY_PT, w)
    cy = BOTTOM - ch
    # each sum: name, value with its build-up beside it, the source under, and the plan bar on the last
    # each level after the first must equal the level above times its factors (a FIT line says when the typed value is off)
    for i in range(1, n):
        prev, val = num(lv[i - 1]["value"]), num(lv[i]["value"])
        fs = [num(fa["value"]) for fa in lv[i]["factors"]]
        if prev is None or val is None or any(v is None for v in fs):
            continue
        want = prev
        for fa, v in zip(lv[i]["factors"], fs):
            want *= v / 100 if "%" in fa["value"] else v
        if abs(want - val) > max(0.02 * abs(val), 0.5):
            STATE["warn"].append(f"FIT slide {STATE['slide']}: {lv[i]['name']} is {lv[i]['value']} but the level above times its factors "
                                 f"gives {want:,.0f}; check the figures")
    rows = []
    for i, x in enumerate(lv):
        lit = i == n - 1
        vpt = HERO_PT if lit else 22
        vw = _width(x["value"], vpt, True) + 0.14
        vh = 0.62 if lit else 0.46
        parts = []                                   # the build-up leads with figures and words, never a sign
        if i > 0:
            parts.append((lv[i - 1]["value"], False, NAVY))
        for j, fa in enumerate(x["factors"]):
            if i > 0 or j > 0:
                parts.append((f" {c['times']} ", False, NAVY))
            parts += [(fa["value"], True, NAVY), (" " + fa["label"], False, INK)]
        eq = "".join(t for t, _, _ in parts)
        ew = w - vw - 0.12
        eh = rich_lines(parts, ew - 0.06) * BODY_PT * 1.2 / 72 + 0.08
        nh = tall(x["note"], BODY_PT, w) if x.get("note") else 0
        plan = c.get("plan") if lit else None
        top_h = max(vh, 0.34 + eh)                     # the value, and beside it the name over the build-up
        h = top_h + nh + (0.4 if plan else 0)
        rows.append(dict(vpt=vpt, vw=vw, vh=vh, parts=parts, ew=ew, eh=eh, nh=nh, plan=plan, h=h, top_h=top_h))
    # rows sit level with their square's top where they can, kept in order and clear of the closing line
    lo = TOP + 0.38
    ys = [max(BOTTOM - sides[i] - rows[i]['top_h'] / 2, lo) for i in range(n)]
    for i in range(1, n):
        ys[i] = max(ys[i], ys[i - 1] + rows[i - 1]["h"] + 0.12)
    hi = cy - 0.22
    if ys[-1] + rows[-1]["h"] > hi:
        ys[-1] = hi - rows[-1]["h"]
        for i in range(n - 2, -1, -1):
            ys[i] = min(ys[i], ys[i + 1] - rows[i]["h"] - 0.12)
    if ys[0] < lo - 0.04:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the sums need {sum(r['h'] for r in rows) + 0.12 * (n - 1):.2f} in and have "
                             f"{hi - lo:.2f}; shorten the notes or the factor labels")
    for i, x in enumerate(lv):
        role = f"Level {i + 1}"
        g = group(s, role)
        lit = i == n - 1
        side = sides[i]
        square(g, side, ramp[i], f"{role} square")
        top = BOTTOM - side
        # share of the whole: after the level's name on every level
        tail = ""
        if i > 0:
            t = f"{share(x['size'] / lv[0]['size'] * 100)} of the whole"
            tail = f"   {t}"                      # always beside the level name, the same place on every level
        r = rows[i]
        y = ys[i]
        # leader: along the square's top from its corner, then across to the sum's name
        x1 = L + side
        yl = y + r["top_h"] / 2
        col, lw_ = (NAVY, 1.0) if lit else (LEAD, 0.75)
        if abs(yl - top) < 0.03:
            rule(g, x1 + 0.04, top, RX - 0.1, top, f"{role} leader", color=col, w=lw_)
        else:
            curve(g, [(x1 + 0.04, top), (RX - 0.34, top), (RX - 0.1, yl)], f"{role} leader", color=col, w=lw_, head=False)
        th = r["top_h"]
        write(g, RX, y + (th - r["vh"]) / 2, r["vw"], r["vh"], [(x["value"], 1, True)], f"{role} value", pt=r["vpt"], color=NAVY, anchor=MIDDLE)
        ex = RX + r["vw"] + 0.12
        sy = y + (th - 0.34 - r["eh"]) / 2
        nb = write(g, ex, sy, r["ew"], 0.34, [(x["name"], 1, True)], f"{role} name", pt=H_PT, color=NAVY, anchor=MIDDLE)
        if tail:
            lead_run(nb, tail, NAVY)
            if _width(x["name"], H_PT, True) + _width(tail, BODY_PT, False) > r["ew"] - 0.04:
                STATE["warn"].append(f"FIT slide {STATE['slide']}: the name of {x['name']} and its share run past one line; shorten it")
        tb = write(g, ex, sy + 0.34, r["ew"], r["eh"], [("".join(t for t, _, _ in r["parts"]), 1, True)], f"{role} sum", color=NAVY)
        runs(tb, r["parts"])
        ny = y + th
        if r["nh"]:
            write(g, RX, ny, w, r["nh"], [(x["note"], 1, False)], f"{role} source note", color=SOFT)
        if r["plan"]:
            p = r["plan"]
            frac = p["size"] / x["size"]
            by = ny + r["nh"] + 0.08
            bw = 2.4
            named(box(g, RX, by + 0.06, bw, 0.16, fill=TRACK), f"{role} plan track")
            named(box(g, RX, by + 0.06, bw * min(frac, 1.0), 0.16, fill=NAVY), f"{role} plan bar")
            lt = f"{p['line']} {p['value']}, {share(frac * 100)} of it"
            write(g, RX + bw + 0.12, by, w - bw - 0.12, 0.28, [(lt, 1, False)], f"{role} plan line", color=NAVY, anchor=MIDDLE)
            if frac > 1.0:
                STATE["warn"].append(f"FIT slide {STATE['slide']}: the plan is larger than the obtainable market; check the figures")
    gc = group(s, "Closing")
    rule(gc, RX, cy - 0.12, R_, cy - 0.12, "Closing rule", color=NAVY, w=1.0)
    tb = write(gc, RX, cy, w, ch, [(plain(c["close"]), 1, False)], "Closing line", color=INK)
    bold_leads(tb, [c["close"]])
    tidy_footer(s)


if __name__ == "__main__":
    make("tam_sam_som", draw, CONTENT, "tam_sam_som.pptx", NOTES)
    make("tam_sam_som", draw, [ALT, ALT2], "tam_sam_som_alt.pptx", NOTES)
    make("tam_sam_som", draw, [STRESS, CRIT], "tam_sam_som_stress.pptx", NOTES)
