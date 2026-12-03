"""Blank design template: cohort ribbons. The customers won in each year form one ribbon, laid on top of the ribbons of the years
before, so the stack is total revenue and each ribbon's thickness over time is what that year's customers still pay. A ribbon that
thins is churn; one that swells is customers buying more. One cohort is lit. Each ribbon is named at its right end with its value,
and the hero heads the column of end labels. The findings sit in the empty space above the early years when they clear the
ribbons, else in one row under the totals. Totals and end values are worked out from the data. A closing line sits under a rule at
the foot. All words live in CONTENT; draw() holds layout only. Works for 4 to 8 periods and 3 to 8 cohorts. Needs qkit.py."""
import math

from qkit import (BODY_PT, BOTTOM, HERO_PT, INK, L, MIDDLE, MSO_SHAPE, NAVY, PP_ALIGN, R_, TOP,
                  bold_leads, box, curve, group, make, named, plain, poly, rule, tidy_footer, write)
from kit import STATE, Pt, _width, lines_needed, rgb  # noqa: E402

TINTS = ["7FA9C8", "92B6D1", "A5C3DA", "B5CEE2", "C3D8E8", "CFE0EE", "D9E7F2", "E2EDF5"]   # oldest darkest, then lighter
EDGE = "FFFFFF"
LEAD = "8FA5B4"

PERIODS = ["FY19", "FY20", "FY21", "FY22", "FY23", "FY24", "FY25"]


def cohort(k, vals):
    return {"name": f"Cohort won in year {k + 1}", "start": k, "values": vals}


COHORTS = [
    cohort(0, [10, 8.6, 8.1, 7.9, 7.8, 7.6, 7.5]),
    cohort(1, [12, 10.5, 10.1, 9.8, 9.7, 9.5]),
    cohort(2, [14, 13.2, 13.6, 14.1, 14.5]),
    cohort(3, [16, 14.1, 13.5, 13.2]),
    cohort(4, [19, 16.8, 16.0]),
    cohort(5, [22, 19.5]),
    cohort(6, [26]),
]
LINE = "Short line says what this finding shows and the figure behind it"
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "read": "Each ribbon is the customers won in one year, and its thickness is what they still pay in each year after",
    "periods": [f"Year {t + 1}" for t in range(len(PERIODS))],
    "unit": {"pre": "Rs ", "post": " Cr", "short": "Rs Cr"},
    "total_label": "Total revenue",
    "cohorts": COHORTS,
    "lit": 2,
    "hero": {"number": "XX%", "line": "of its first year revenue the lit cohort still pays, as its customers buy more"},
    "points": [
        {"heading": "Finding heading one", "text": LINE},
        {"heading": "Finding heading two", "text": LINE},
    ],
    "close": "What it means | Closing line says what the ribbons mean for revenue the company can count on next year",
}

SHORT = "Short line on what this shows"
ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           periods=CONTENT["periods"][:4],
           cohorts=[dict(c, values=c["values"][:4 - c["start"]]) for c in COHORTS[:4]], lit=1,
           points=[{"heading": "Finding heading one", "text": SHORT},
                   {"heading": "Finding heading two", "text": SHORT},
                   {"heading": "Finding heading three", "text": SHORT}])
ALT2 = dict(CONTENT, periods=CONTENT["periods"] + ["Year 8"],
            cohorts=[dict(c, values=c["values"] + [round(c["values"][-1] * 0.97, 1)]) for c in COHORTS] + [cohort(7, [30])], lit=7,
            points=[{"heading": "Finding heading one", "text": LINE},
                    {"heading": "Finding heading two", "text": LINE}])

LONG = "A longer line says what this finding shows, the figure and the period behind it"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              read="Each ribbon is the customers won in one year, and its thickness is what those customers still pay in every year after",
              periods=["Year XXXX"] * 8, total_label="Total revenue each year",
              cohorts=[dict(c, name="Customers won in XXXX", values=[v * 40 for v in c["values"]]) for c in ALT2["cohorts"]],
              hero={"number": "XXX%", "line": "of what the lit cohort paid in its first year it still pays today, as its customers buy more"},
              points=[{"heading": "A longer finding heading", "text": LONG},
                      {"heading": "A longer finding heading", "text": LONG}],
              close="What it means for us | A longer closing line says what the ribbons mean for the revenue the company can count on next year and after")

# the critic's round 1 case: 8 fiscal years and 8 cohorts of mill customers, totals from Rs 42 Cr up to about Rs 456 Cr, a lit
# FY2020 cohort that grows, cohort names near 22 characters
FYS = [f"FY{y}" for y in range(2018, 2026)]
FIRST = [42, 46, 50, 52, 56, 60, 64, 68]


def crit_cohorts():
    out = []
    for k in range(8):
        f = [1.0, 1.18, 1.36, 1.55, 1.71, 1.84] if k == 2 else [1.0] + [0.86 * 0.97 ** j for j in range(7)]
        out.append({"name": f"Mill customers {FYS[k]}", "start": k, "values": [round(FIRST[k] * f[j]) for j in range(8 - k)]})
    return out


CC = crit_cohorts()
CRIT_HERO = round(100 * CC[2]["values"][-1] / CC[2]["values"][0])
CRIT = dict(CONTENT, title=f"Mills won in FY2020 now pay {CRIT_HERO}% of what they paid in their first year with the company",
            read="Each ribbon is the mill customers won in one year, and its height is what they paid in each year after",
            periods=FYS, cohorts=CC, lit=2, total_label="Revenue",
            hero={"number": f"{CRIT_HERO}%", "line": "of their first year revenue the FY2020 mills pay today, as they add dye lines"},
            points=[{"heading": "Older mills thin out", "text": "The FY2018 mills now pay about two thirds of their first year"},
                    {"heading": "New wins are small", "text": "Each new cohort starts at Rs 50 to 68 Cr"}],
            close="What it means | Growth rests on the FY2020 mills buying more, so the plan should test how far that can go")

BIG = dict(CONTENT, title="Action title states the finding in one full sentence",
           cohorts=[cohort(0, [40, 36, 33, 31, 30, 29, 28])] + COHORTS[1:], lit=2,
           points=[{"heading": "Finding heading one", "text": "Short line says what this finding shows"},
                   {"heading": "Finding heading two", "text": "Short line says what this finding shows"},
                   {"heading": "Finding heading three", "text": "Short line says what this finding shows"}])

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Reading line 120. Period 9. Total label 26. Cohort name 22. Hero number 5, hero line
110. Finding heading 26, finding text 80 with 1 or 2 findings, 40 with 3. Closing line 150, with the lead words before the bar set in bold.
periods: 4 to 8, oldest first. unit: the words before and after each figure, and the short form printed once in the total label
when there are more than 6 periods. cohorts: 3 to 8, oldest first. start is the period the cohort was won in (0 is the first
period) and values are what it paid in each period from its start on. The stack, the totals and the end values are all worked out
from these. lit is the cohort to light (0 is the oldest). The hero heads the column of end labels. points: 1 to 3 findings, each naming
the cohort it is about in its words. They sit in the space above the early years when they clear the
ribbons there, and otherwise in one row under the totals, so they never print on the stack. Each ribbon is one shape. Each end label is one group with its leader."""

CX0, CX1 = L + 0.45, 8.1            # the stack
LX0 = CX1 + 0.32                    # the end labels and the hero
FW = 3.3                            # finding width


def tall(t, pt, w, bold=False):
    return lines_needed(t, pt, bold, w - 0.02) * pt * 1.2 / 72 + 0.08


def fnum(v):
    return f"{v:,.0f}" if abs(v) >= 10 else f"{v:.1f}".rstrip("0").rstrip(".")


def spread(want, h, lo, hi, gap):
    """Tops for boxes of height h, kept in order, as near their wish as the room allows."""
    n = len(want)
    y = list(want)
    for i in range(n):
        y[i] = max(y[i], lo if i == 0 else y[i - 1] + h[i - 1] + gap)
    if y[-1] + h[-1] > hi:
        y[-1] = hi - h[-1]
        for i in range(n - 2, -1, -1):
            y[i] = min(y[i], y[i + 1] - h[i] - gap)
    return y


def ease(a, b, u):
    return a + (b - a) * (1 - math.cos(math.pi * u)) / 2


def close(s, c):
    g = group(s, "Closing")
    h = tall(plain(c["close"]), BODY_PT, R_ - L)
    y = BOTTOM - h
    rule(g, L, y - 0.1, R_, y - 0.1, "Closing rule", color=NAVY, w=1.0)
    tb = write(g, L, y, R_ - L, h, [(plain(c["close"]), 1, False)], "Closing line", color=INK)
    bold_leads(tb, [c["close"]])
    return y - 0.1


def draw(slide, c):
    ps, cs = c["periods"], c["cohorts"]
    n, m = len(ps), len(cs)
    u = c["unit"]
    short = n > 6
    val = [[0.0] * n for _ in cs]
    for k, co in enumerate(cs):
        for j, v in enumerate(co["values"]):
            if co["start"] + j < n:
                val[k][co["start"] + j] = v
    tot = [sum(val[k][t] for k in range(m)) for t in range(n)]
    gk = group(slide, "Reading line")
    rh = tall(c["read"], BODY_PT, R_ - L)
    write(gk, L, TOP, R_ - L, rh, [(c["read"], 1, False)], "Reading line", color=INK)
    yb = close(slide, c)
    y_top = TOP + rh + 0.2
    step = (CX1 - CX0) / (n - 1)
    xs = [CX0 + t * step for t in range(n)]
    # the findings go in the open space above the early years only if the whole stack of them clears the ribbons there,
    # otherwise they go in one row under the totals, so text is never drawn on the stack
    pts = c["points"]
    fh = [tall(p["heading"], BODY_PT, FW - 0.14, True) + tall(p["text"], BODY_PT, FW - 0.14) - 0.04 for p in pts]
    stack_h = sum(fh) + 0.2 * max(len(pts) - 1, 0)
    y_base = yb - 0.78
    scale = (y_base - y_top) / max(tot)
    top_ok = True
    if pts:
        reach = max(t for t in range(n) if xs[t] <= L + FW + step)
        top_ok = all(y_base - tot[t] * scale > y_top + stack_h + 0.15 for t in range(min(reach + 1, n)))
    if not top_ok:
        cw = (R_ - L - 0.35 * (len(pts) - 1)) / len(pts)
        fh = [tall(p["heading"], BODY_PT, cw - 0.14, True) + tall(p["text"], BODY_PT, cw - 0.14) - 0.04 for p in pts]
        y_base = yb - 0.78 - max(fh) - 0.16
        scale = (y_base - y_top) / max(tot)

    def boundary(level):
        pts = []
        for t in range(n - 1):
            for q in range(10):
                pts.append((xs[t] + step * q / 10, y_base - ease(level[t], level[t + 1], q / 10) * scale))
        pts.append((xs[-1], y_base - level[-1] * scale))
        return pts
    below = [0.0] * n
    mids, spans = [], []
    for k, co in enumerate(cs):
        lo = below[:]
        hi = [below[t] + val[k][t] for t in range(n)]
        s0 = co["start"]                          # a ribbon starts at the year its cohort was won, with a straight rise
        top_pts = [p for p in boundary(hi) if p[0] >= xs[s0] - 1e-6]
        bot_pts = [p for p in boundary(lo) if p[0] >= xs[s0] - 1e-6]
        lit = k == c["lit"]
        fill = NAVY if lit else TINTS[max(0, min(len(TINTS) - 1, round(k * (len(TINTS) - 1) / max(m - 1, 1))))]
        sh = poly(slide, top_pts + bot_pts[::-1], fill, f"Cohort {k + 1} ribbon")
        sh.line.color.rgb = rgb(EDGE)
        sh.line.width = Pt(0.75)
        mids.append((lo[-1] + hi[-1]) / 2)
        spans.append((lo, hi))
        below = hi
    # base line, periods and totals worked from the data
    ga = group(slide, "Period axis")
    rule(ga, CX0, y_base, CX1, y_base, "Period base line", color=NAVY, w=1.25)
    tw = min(max(step - 0.06, 0.6), 1.1)
    for t, p in enumerate(ps):
        rule(ga, xs[t], y_base, xs[t], y_base + 0.06, f"Period tick {t + 1}", color=NAVY, w=1.0)
        write(ga, xs[t] - tw / 2, y_base + 0.08, tw, 0.28, [(p, 1, False)], f"Period {t + 1}", color=INK, align=PP_ALIGN.CENTER,
              anchor=MIDDLE)
    gt = group(slide, "Totals")
    for t in range(n):
        tv = fnum(tot[t]) if short else u["pre"] + fnum(tot[t]) + u["post"]
        if _width(tv, BODY_PT, False) > step - 0.12:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: the totals run together at {n} periods; use a larger unit")
        write(gt, xs[t] - tw / 2, y_base + 0.36, tw, 0.28, [(tv, 1, False)], f"Total {t + 1}", color=NAVY, align=PP_ALIGN.CENTER,
              anchor=MIDDLE)
    tl = c["total_label"] + (", " + u["short"] if short else "")
    tlx = xs[-1] + tw / 2 + 0.12
    write(gt, tlx, y_base + 0.36, R_ - tlx, 0.28, [(tl, 1, False)], "Total label", color=INK, anchor=MIDDLE)
    # the hero heads the label column, and the end labels spread under it, one line each
    lw = R_ - LX0
    h = dict(c["hero"])
    lv = cs[c["lit"]]["values"]                       # the hero is worked out: what the lit cohort pays now against its first year
    got = f"{100 * lv[-1] / lv[0]:.0f}%" if lv and lv[0] else h["number"]
    if any(ch.isdigit() for ch in h["number"]) and h["number"].strip() != got:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the hero reads {h['number']} but the lit cohort's figures give {got}; check them")
    h["number"] = got
    hw = _width(h["number"], HERO_PT, True) + 0.14
    hl_w = lw - hw - 0.08
    hl_h = tall(h["line"], BODY_PT, hl_w)
    hy = y_top - 0.08
    gh = group(slide, "Hero")
    write(gh, LX0, hy, hw, 0.62, [(h["number"], 1, True)], "Hero number", pt=HERO_PT, color=NAVY, anchor=MIDDLE)
    write(gh, LX0 + hw + 0.08, hy + max(0.0, (0.62 - hl_h) / 2), hl_w, hl_h, [(h["line"], 1, False)], "Hero line", color=INK)
    lo_lab = hy + max(hl_h, 0.62) + 0.14
    lh = 0.27
    want = [y_base - mids[k] * scale - lh / 2 for k in range(m)][::-1]
    tops = spread(want, [lh] * m, lo_lab, y_base - 0.02, 0.04)[::-1]
    if min(tops) < lo_lab - 0.02:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the cohort labels need more height than the stack; use fewer cohorts")
    for k, co in enumerate(cs):
        g = group(slide, f"Cohort {k + 1} label")
        lit = k == c["lit"]
        ym = y_base - mids[k] * scale
        yl = tops[k] + lh / 2
        col, lwt = (NAVY, 1.0) if lit else (LEAD, 0.75)
        if abs(yl - ym) < 0.02:
            rule(g, CX1 + 0.04, ym, LX0 - 0.04, ym, f"Cohort {k + 1} leader", color=col, w=lwt)
        else:
            curve(g, [(CX1 + 0.04, ym), (CX1 + 0.14, ym), (LX0 - 0.12, yl), (LX0 - 0.04, yl)], f"Cohort {k + 1} leader",
                  color=col, w=lwt, head=False)
        t1 = co["name"] + ", " + u["pre"] + fnum(val[k][-1]) + u["post"]
        if _width(t1, BODY_PT, True) > lw - 0.05:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: the label of {co['name']} runs past the page; shorten the name")
        write(g, LX0, tops[k], lw, lh, [(t1, 1, lit)], f"Cohort {k + 1} name and value", color=NAVY if lit else INK, anchor=MIDDLE)
    # findings: above the early years when they clear the stack, else in one row under the totals
    if top_ok:
        spots, yy = [], y_top + 0.02
        for i in range(len(pts)):
            spots.append((L, yy, FW))
            yy += fh[i] + 0.2
    else:
        cw = (R_ - L - 0.35 * (len(pts) - 1)) / len(pts)
        spots = [(L + i * (cw + 0.35), y_base + 0.74, cw) for i in range(len(pts))]
    for i, p in enumerate(pts):
        gp = group(slide, f"Finding {i + 1}")
        x, yy, w = spots[i]
        hh = tall(p["heading"], BODY_PT, w - 0.14, True)
        th = tall(p["text"], BODY_PT, w - 0.14)
        bot = yy + hh + th - 0.04
        named(box(gp, x, yy + 0.04, 0.035, bot - yy - 0.08, fill=NAVY), f"Finding {i + 1} mark")
        write(gp, x + 0.14, yy, w - 0.14, hh, [(p["heading"], 1, True)], f"Finding {i + 1} heading", color=NAVY)
        write(gp, x + 0.14, yy + hh - 0.04, w - 0.14, th, [(p["text"], 1, False)], f"Finding {i + 1} text", color=INK)
    tidy_footer(slide)


if __name__ == "__main__":
    make("cohort_ribbon", draw, CONTENT, "cohort_ribbon.pptx", NOTES)
    make("cohort_ribbon", draw, [ALT, ALT2], "cohort_ribbon_alt.pptx", NOTES)
    make("cohort_ribbon", draw, [STRESS, CRIT, BIG], "cohort_ribbon_stress.pptx", NOTES)
