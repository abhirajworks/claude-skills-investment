"""Blank design template: peer benchmark strips. One strip per measure, all turned so that right is stronger. Every peer is a grey
dot on the strip, overlapping its neighbours with a white edge rather than leaving the line; the middle half of the peers sits in
a pale capsule with the median ticked, and the company is the larger dot with its value printed over it. The measures the title
is about are lit: their company dot takes the one bright colour and their value is bold. Each row reads as two columns of words
only: the measure, its unit and the company's rank on the left, and a short note on the right. A closing line sits under a thin
rule at the foot. All words live in CONTENT; draw() holds layout only. Works for 3 to 6 measures and 5 to 20 peers. Needs qkit.py."""
import statistics

from qkit import (BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MSO_SHAPE, NAVY, PALE, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, curve, group, lead_run, make, named, plain, rule, tidy_footer, write)
from kit import RED, STATE, _width, lines_needed  # noqa: E402

PEER = "A7B4BF"                    # peers: one quiet grey
CAPS = "E3EEF5"                    # the middle half of the peers
QUIET = "5E86A3"                   # the company on the measures that are not lit
SOFT = "56636D"                    # the unit, after the rank


def kpi(name, unit, values, company, lo, hi, better="high"):
    return {"name": name, "unit": unit, "values": values, "company": company, "min": lo, "max": hi, "better": better,
            "ends": ["XX%", "XX%"], "company_label": "XX%", "median_label": "Median XX%", "rank": "Xth of XX peers",
            "note": "Short note on why the company sits here today and what would move it"}


P1 = [12, 15, 17, 18, 21, 22, 24, 26, 29, 31, 35]
P2 = [4, 6, 7, 9, 9, 11, 12, 14, 15, 18, 22]
P3 = [38, 41, 45, 47, 50, 52, 53, 57, 61, 66, 70]
P4 = [2.1, 2.6, 2.9, 3.3, 3.4, 3.8, 4.2, 4.4, 5.0, 5.6, 6.3]
P5 = [55, 58, 62, 64, 66, 69, 71, 74, 78, 81, 86]
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "key": {"lit": "Company, on the measures the title is about", "company": "Company, other measures", "peers": "Peers, one dot each",
            "middle": "Middle half of peers", "median": "Peer median"},
    "scale": {"weak": "Weaker", "strong": "Stronger"},
    "kpis": [
        kpi("Measure name one", "Unit, higher is better", P1, 30, 10, 40),
        kpi("Measure name two", "Unit, higher is better", P2, 16, 0, 25),
        kpi("Measure name three", "Unit, lower is better", P3, 43, 35, 75, better="low"),
        kpi("Measure name four", "Unit, higher is better", P4, 3.0, 1.5, 7),
        kpi("Measure name five", "Unit, lower is better", P5, 60, 50, 90, better="low"),
    ],
    "lit": [0, 3],
    "close": "What it means | Closing line says where the company leads its peers, where it trails, and which gap is worth closing first",
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           kpis=[dict(k, values=k["values"][::2], note="Short note on why the company sits here, what moves it, who owns it and what the next step is")
                 for k in CONTENT["kpis"][:3]], lit=[1])
ALT2 = dict(CONTENT, kpis=CONTENT["kpis"] + [kpi("Measure name six", "Unit, higher is better", [5, 8, 9, 12, 13, 15, 17, 20, 22, 25, 27], 24, 0, 30)],
            lit=[0, 2, 5])
ALT2["kpis"] = [dict(k, note="Short note on the reason the company sits here") for k in ALT2["kpis"]]

STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              key={"lit": "Longer company name, lit measures", "company": "Other measures", "peers": "Listed peers",
                   "middle": "Middle half of peers", "median": "Peer median"},
              kpis=[dict(k, name="A longer measure name", unit="Longer unit and period", ends=["XX.X%", "XX.X%"],
                         company_label="XX.X%", median_label="Median XX.X%", rank="XXth of XX", note="A longer note on the reason the company sits here",
                         values=sorted(k["values"] + [(a + b) / 2 for a, b in zip(k["values"], k["values"][1:])][:9]))
                    for k in ALT2["kpis"]],
              close="What it means for the deal | A longer closing line says where the company leads its peers, where it trails them, and which gap to close first")

# the critic's round 1 case: 6 measures, 14 listed peers each, one where lower is better, values and ranks worked from the data
CV = {
    "EBITDA margin": ([9.5, 10.2, 11.0, 11.8, 12.0, 12.1, 12.2, 12.3, 13.0, 13.9, 14.5, 15.8, 16.4, 18.0], 17.1, 8, 20, "high", "%"),
    "Revenue growth": ([4.0, 5.5, 6.1, 7.0, 7.4, 8.2, 8.8, 9.0, 9.6, 10.5, 11.2, 12.8, 14.0, 16.5], 6.3, 0, 20, "high", "%"),
    "Cash conversion": ([52, 58, 61, 63, 66, 68, 70, 71, 74, 76, 79, 82, 85, 88], 86, 50, 100, "high", "%"),
    "Working capital days": ([50, 62, 66, 71, 73, 75, 75, 78, 80, 84, 88, 92, 98, 110], 96, 40, 120, "low", " days"),
    "Export share": ([22, 35, 41, 48, 55, 62, 68, 73, 76, 80, 83, 85, 88, 91], 58, 0, 100, "high", "%"),
    "Return on capital": ([8, 9, 11, 12, 13, 14, 15, 15, 16, 18, 19, 21, 23, 26], 19, 0, 30, "high", "%"),
}


def crit_kpi(name, notes):
    vals, co, lo, hi, better, u = CV[name]
    med = statistics.median(vals)
    rank = 1 + sum(1 for v in vals if (v > co if better == "high" else v < co))
    sfx = {1: "st", 2: "nd", 3: "rd"}.get(rank if rank < 20 else rank % 10, "th")

    def fm(v):
        return f"{round(v, 1):g}{u}"
    return {"name": name, "unit": "FY2025, " + ("higher" if better == "high" else "lower") + " is better", "values": vals, "company": co,
            "min": lo, "max": hi, "better": better, "ends": [fm(lo if better == "high" else hi), fm(hi if better == "high" else lo)],
            "company_label": fm(co), "median_label": f"Median {fm(med)}", "rank": f"{rank}{sfx} of {len(vals) + 1}", "note": notes}


CRIT = dict(CONTENT, title="The company is stronger than its peers on margin and cash but weaker on working capital and growth",
            key={"lit": "Company, where the title points", "company": "Company, other measures", "peers": "Listed peers",
                 "middle": "Middle half of peers", "median": "Peer median"},
            kpis=[crit_kpi("EBITDA margin", "Price premium on branded lines"),
                  crit_kpi("Revenue growth", "Two mills lost in FY2024"),
                  crit_kpi("Cash conversion", "Low capex after FY2022 plant"),
                  crit_kpi("Working capital days", "Long credit to small mills"),
                  crit_kpi("Export share", "Middle of the pack"),
                  crit_kpi("Return on capital", "Old plant, mostly written off")],
            lit=[0, 1, 2, 3],
            close="What it means | Margin and cash fund the deal, but working capital ties up Rs 40 Cr that a buyer should price in")

# the critic's round 2 case: a company dot in the pack, a tenth of a point off the median
CV["Gross margin"] = ([5.1, 5.8, 6.2, 6.6, 6.9, 7.1, 7.3, 7.3, 7.5, 7.9, 8.4, 8.8, 9.6, 10.4], 7.2, 4, 12, "high", "%")
NEAR = dict(CRIT, title="The company sits in the pack on gross margin but leads on cash",
            kpis=[crit_kpi("Gross margin", "Same price list as the peers")] + CRIT["kpis"][2:5], lit=[0])

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Key labels 100 together. Scale words 10. Measure name 24. Rank and unit share one line: 34 together with 6 measures, 70 with 3 to 5.
End values, company value and median 12. Note 110 with 3 measures, 70 with 4 or 5, 44 with 6. Closing line 150, with the lead
words before the bar set in bold.
Measures: 3 to 6. values are the peers' figures (5 to 20 peers), company is the company's figure, min and max set the ends of the
strip. better is high or low: a measure where low is better is turned round, so right is always the stronger end. ends are the
printed values at the weaker end and the stronger end. Median and middle half are worked out from the peers' values.
lit lists the measures the title is about (0 is the first): their company dot takes the bright colour and their value turns bold.
Peer dots stay on the strip and overlap with a white edge. Each measure is one group."""

LX, LW = L, 2.75                   # measure name, unit and rank
SX0, SX1 = 3.95, 9.55              # the strips
NX = 10.5                          # notes
Y0 = TOP + 0.46                    # the scale row


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.02) * pt * 1.2 / 72 + 0.08


def pos(k, v):
    t = (v - k["min"]) / (k["max"] - k["min"])
    t = max(0.0, min(1.0, t))
    if k["better"] == "low":
        t = 1 - t
    return SX0 + t * (SX1 - SX0)


def dot(g, cx, cy, d, fill, name, line=None, lw=1.5):
    return named(box(g, cx - d / 2, cy - d / 2, d, d, fill=fill, line=line, lw=lw, kind=MSO_SHAPE.OVAL), name)


def hit(a, b, pad=0.03):
    return a[0] < b[2] + pad and b[0] < a[2] + pad and a[1] < b[3] + pad and b[1] < a[3] + pad


def header(s, c):
    g = group(s, "Key")
    k = c["key"]
    x, y = LX, TOP
    items = [("lit", k["lit"]), ("company", k["company"]), ("peers", k["peers"]), ("middle", k["middle"]), ("median", k["median"])]
    for i, (kind, t) in enumerate(items):
        tw = _width(t, BODY_PT, False) + 0.1
        if x + tw + 0.5 > R_:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: the key runs past the page; shorten its labels")
        if kind in ("lit", "company"):
            dot(g, x + 0.11, y + 0.16, 0.22, RED if kind == "lit" else QUIET, f"Key {kind} dot")
            x += 0.3
        elif kind == "peers":
            dot(g, x + 0.08, y + 0.16, 0.14, PEER, "Key peer dot")
            x += 0.24
        elif kind == "middle":
            sh = named(box(g, x, y + 0.06, 0.42, 0.2, fill=CAPS, kind=MSO_SHAPE.ROUNDED_RECTANGLE), "Key middle half")
            sh.adjustments[0] = 0.5
            x += 0.5
        else:
            rule(g, x + 0.06, y + 0.02, x + 0.06, y + 0.3, "Key median tick", color=NAVY, w=2.0)
            x += 0.18
        write(g, x, y, tw, 0.32, [(t, 1, False)], f"Key label {i + 1}", color=INK, anchor=MIDDLE)
        x += tw + 0.28
    gs = group(s, "Scale row")
    sc = c["scale"]
    ww = _width(sc["weak"], BODY_PT, True) + 0.1
    sw = _width(sc["strong"], BODY_PT, True) + 0.1
    yy = Y0
    write(gs, SX0, yy, ww, 0.3, [(sc["weak"], 1, True)], "Scale weaker end", color=NAVY, anchor=MIDDLE)
    write(gs, SX1 - sw, yy, sw, 0.3, [(sc["strong"], 1, True)], "Scale stronger end", color=NAVY, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
    curve(gs, [(SX0 + ww + 0.12, yy + 0.15), (SX1 - sw - 0.12, yy + 0.15)], "Scale arrow", color=NAVY, w=1.0)
    rule(gs, LX, yy + 0.38, R_, yy + 0.38, "Scale rule", color=NAVY, w=1.0)


def strip(s, i, k, yc, lit, taken):
    role = f"Measure {i + 1}"
    g = group(s, role)
    # left: the name, then the rank with the unit after it on one line, centred on the strip
    nh = tall(k["name"], H_PT, LW, True)
    sub = k["rank"] + ", " + k["unit"]
    uh = tall(sub, BODY_PT, LW, True)
    top = yc - (nh + uh - 0.04) / 2
    write(g, LX, top, LW, nh, [(k["name"], 1, True)], f"{role} name", pt=H_PT, color=NAVY)
    tb = write(g, LX, top + nh - 0.04, LW, uh, [(k["rank"], 1, lit)], f"{role} rank and unit", color=NAVY)
    lead_run(tb, ", " + k["unit"], SOFT)
    # the strip itself
    rule(g, SX0, yc, SX1, yc, f"{role} track", color=PALE, w=1.5)
    for j, (x, al) in enumerate([(SX0 - 0.82, PP_ALIGN.RIGHT), (SX1 + 0.08, PP_ALIGN.LEFT)]):
        write(g, x, yc - 0.14, 0.74, 0.28, [(k["ends"][j], 1, False)], f"{role} {'weaker' if j == 0 else 'stronger'} end value",
              color=INK, anchor=MIDDLE, align=al)
    q1, med, q3 = statistics.quantiles(k["values"], n=4, method="inclusive")
    xa, xb = sorted((pos(k, q1), pos(k, q3)))
    cap = named(box(g, xa - 0.11, yc - 0.17, xb - xa + 0.22, 0.34, fill=CAPS, kind=MSO_SHAPE.ROUNDED_RECTANGLE), f"{role} middle half")
    cap.adjustments[0] = 0.5
    xm = pos(k, med)
    mw = _width(k["median_label"], BODY_PT, False) + 0.12
    mx = min(max(xm - mw / 2, SX0), SX1 - mw)
    mbox = (mx, yc + 0.2, mx + mw, yc + 0.47)
    xc = pos(k, k["company"])
    # the company's value: always over its dot, centred, else nudged sideways (away from the median tick when the two are close),
    # never under the strip, where the median value sits
    vt = k["company_label"]
    vw = _width(vt, BODY_PT, True) + 0.12
    vy = yc - 0.45
    near = abs(xc - xm) < 0.3
    away = 1 if xc >= xm else -1
    shifts = ([away * (vw / 2 + 0.06)] if near else [0.0]) + [d * 0.08 * sg for d in range(1, 16) for sg in ((away, -away) if near else (1, -1))]
    vbox = None
    for dx in shifts:
        vx = min(max(xc - vw / 2 + dx, SX0 - 0.1), SX1 + 0.1 - vw)
        b_ = (vx, vy, vx + vw, vy + 0.27)
        if near and b_[0] < xm + 0.04 and b_[2] > xm - 0.04:
            continue
        if not any(hit(b_, t_) for t_ in taken):
            vbox = b_
            break
    if vbox is None:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the company value on {k['name']} has no clear spot over its dot; give the rows more room")
        vbox = (xc - vw / 2, vy, xc + vw / 2, vy + 0.27)
    write(g, mbox[0], mbox[1], mw, 0.27, [(k["median_label"], 1, False)], f"{role} median value", color=INK, align=PP_ALIGN.CENTER,
          anchor=MIDDLE)
    # peers stay on the strip: neighbours overlap with a white edge instead of stepping off it
    d = 0.15 if len(k["values"]) <= 12 else 0.13
    for j, x in enumerate(sorted(pos(k, v) for v in k["values"])):
        dot(g, x, yc, d, PEER, f"{role} peer dot {j + 1}", line=WHITE, lw=0.75)
    dot(g, xc, yc, 0.28, RED if lit else QUIET, f"{role} company dot", line=WHITE)
    rule(g, xm, yc - 0.21, xm, yc + 0.21, f"{role} median tick halo", color=WHITE, w=4.0)   # the tick stays readable over the dot
    rule(g, xm, yc - 0.21, xm, yc + 0.21, f"{role} median tick", color=NAVY, w=2.0)
    write(g, vbox[0], vbox[1], vw, 0.27, [(vt, 1, lit)], f"{role} company value", color=NAVY, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    return [mbox, vbox]


def note(s, i, k, yc, rh):
    g = group(s, f"Note {i + 1}")
    w = R_ - NX
    th = tall(k["note"], BODY_PT, w)
    if th > rh - 0.1:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the note on {k['name']} needs {th:.2f} in and its row has {rh - 0.1:.2f}; shorten it")
    write(g, NX, yc - th / 2, w, th, [(k["note"], 1, False)], f"Note {i + 1} text", color=INK)


def close(s, c):
    g = group(s, "Closing")
    h = tall(c["close"], BODY_PT, R_ - LX)
    y = BOTTOM - h
    rule(g, LX, y - 0.1, R_, y - 0.1, "Closing rule", color=NAVY, w=1.0)
    tb = write(g, LX, y, R_ - LX, h, [(plain(c["close"]), 1, False)], "Closing line", color=INK)
    bold_leads(tb, [c["close"]])
    return y - 0.1


def draw(slide, c):
    header(slide, c)
    yb = close(slide, c)
    ks = c["kpis"]
    y0 = Y0 + 0.58
    rh = (yb - 0.06 - y0) / len(ks)
    taken = [(SX0, Y0, SX1, Y0 + 0.39)]
    for i, k in enumerate(ks):
        yc = y0 + rh * (i + 0.5)
        lit = i in c.get("lit", [])
        nh = tall(k["name"], H_PT, LW, True) + tall(k["rank"] + ", " + k["unit"], BODY_PT, LW, True) - 0.04
        if nh > rh + 0.04:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: the name, unit and rank of {k['name']} need {nh:.2f} in and the row has "
                                 f"{rh:.2f}; shorten them")
        taken += strip(slide, i, k, yc, lit, taken)
        note(slide, i, k, yc, rh)
    tidy_footer(slide)


if __name__ == "__main__":
    make("peer_benchmark_strips", draw, CONTENT, "peer_benchmark_strips.pptx", NOTES)
    make("peer_benchmark_strips", draw, [ALT, ALT2], "peer_benchmark_strips_alt.pptx", NOTES)
    make("peer_benchmark_strips", draw, [STRESS, CRIT, NEAR], "peer_benchmark_strips_stress.pptx", NOTES)
