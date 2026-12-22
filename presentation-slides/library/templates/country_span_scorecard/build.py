"""Country span scorecard.
Idea: one row for each country, and each measure drawn in its own way: a count, a share column that stands on the row line,
fading time bars for years taken, and a small time axis with marks. The last row is the home market and is lit.
Takes 3 to 6 countries."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Bottle return is five years old here, and older schemes show how far it can go",
    sub="We bring back 19% of our bottles, against 61% to 92% in four countries with older schemes",
    heads=["First\nlaw", "Points and\ndepots", "Bottles sold\nin a year¹", "Share that\ncomes back¹", "All shops take part", "Cans and cartons join", "Machines and phone refund"],
    span=30, axis=42, zero="Year 0",
    rows=[dict(year="1984", code="CA", name="Country A", count=[("9,400", "points"), ("31", "depots")], cap="6.2 Bn²", ratio=88,
               pension=dict(years=26, text="Small shops could stay out at first, and a new law brought them all in"),
               retail=dict(years=22, text="Cans joined in 2006, and cartons for milk followed in 2009"),
               marks=[(14, "First return\nmachine"), (33, "Refund\nby phone")]),
          dict(year="1991", code="CB", name="Country B", count=[("5,100", "points")], cap="1.9 Bn", ratio=74,
               pension=dict(years=17, text="Shops above 200 square metres must take back each bottle that they sell"),
               retail=dict(years=28, text="Cans came late, as makers had to agree on one shared mark first"),
               marks=[(24, ["First machine set up in 2012", "Refund by phone since 2015"])]),
          dict(year="2003", code="CC", name="Country C", count=[("7,800", "points")], cap="3.4 Bn", ratio=61,
               pension=dict(years=9, text="Petrol stations and kiosks joined once machines were cheap enough for them"),
               retail=dict(years=3, text="Cans were part of the plan almost from the start, with the same deposit"),
               marks=[(4, "Machines\n2007"), (19, "Refund\nby phone")]),
          dict(year="2005", code="CD", name="Country D", count=[("640", "points")], cap="0.8 Bn", ratio=92,
               pension=dict(years=None, points=["Shops do not take any bottles back", "Large return halls stand beside stations and car parks"]),
               retail=dict(years=7, text="Cans joined once the halls could sort metal from plastic"),
               marks=[(3, "Machines\n2008"), (19, "Refund\nby phone")]),
          dict(year="2019", code="HM", name="Home", count=[("380", "points"), ("6", "depots")], cap="2.7 Bn³", ratio=19, home=True,
               pension=dict(years=5, points=["Only large chains must take part", "Small shops may join, and they get their first machine free"]),
               retail=dict(years=2, text="Cans joined in 2021 with a deposit of USD 0.10, and cartons are still left out"),
               marks=[(4, "First return\nmachine"), (24, "No refund\nby phone yet", True)])],
    source="Source: sample data for this template. (1) Bottles and cans sold with a deposit in the last full year, and the share of them that came back. (2) Includes glass bottles that are "
           "washed and filled again. (3) Estimate, as small shops do not report yet. Replace with the real source, notes and dates.")
R = CONTENT["rows"]
S = [dict(q) for q in R]
S[0]["retail"] = dict(years=22, text="Cans joined in 2006, and cartons for milk followed later")
S[1]["marks"] = [(24, "First machine 2012,\nphone refund 2015")]
S[2]["pension"] = dict(years=9, text="Petrol stations joined once machines were cheap enough")
S[3]["pension"] = dict(years=None, points=["Shops do not take any bottles back", "Return halls stand beside stations"])
S[4]["pension"] = dict(years=5, points=["Only large chains must take part", "Small shops get a first machine free"])
S[4]["retail"] = dict(years=2, text="Cans joined in 2021 with a deposit of USD 0.10")
ALT = dict(CONTENT, title="Two older schemes show how far bottle return can go", sub="We bring back 19% of our bottles, against 74% and 88% in the two older schemes", rows=[R[0], R[1], R[4]])
STRESS = dict(CONTENT, title="Bottle return is new here, and the older schemes show how far it can still go", sub="We bring back 19% of our bottles, against 57% to 92% in five countries with older schemes", rows=S[:4] + [dict(S[2], code="CE", year="2006", pension=dict(years=8, text="Shops joined when a new depot opened in each region"), marks=[(3, "Machines\n2009"), (18, "Refund\nby phone")], name="Country E", ratio=57,
              count=[("2,950", "points")], cap="1.3 Bn"), S[4]])
NOTES = ("Country span scorecard. rows: 3 to 6, the home market last with home=True. ratio sets the column height (scaled to the largest). pension and retail: years sets the bar, None draws a cross with points. "
         "marks: 1 or 2 per row, (years after listing, words) and True as a third value draws a cross. span and axis set the full scale in years.")
COLS = [(38, 144), (149, 271), (279, 401), (409, 531), (539, 813), (823, 1092), (1099, 1377)]


def draw(s, c):
    leaf(s, c, 14, src_y=729, src_w=1040)
    n = len(c["rows"])
    y0, y1 = 183, 717
    hw = [1.0] * n
    st = (y1 - y0) / sum(hw)
    ys = [y0 + st * i for i in range(n + 1)]
    pt = 12.5 if n <= 3 else 11 if n <= 5 else 10.5
    push = max(0, st - 135) * .28
    # column frames and heads
    for i, (a, b) in enumerate(COLS):
        if i:
            rbox(s, a, 131, b - a, 586, 13, fill=WHITE, line=SKY, lw=1.5, name="Column frame")
            hx, hw_ = a + 4, b - a - 8
        else:
            hx, hw_ = a, b - a
        r = 11
        shape(s, [(hx, 183), (hx, 135 + r)] + arc(hx + r, 135 + r, r, 180, 270, 8) + arc(hx + hw_ - r, 135 + r, r, 270, 360, 8) + [(hx + hw_, 183)], fill=NAVY, name="Column head")
        txt(s, hx + 4, 135, hw_ - 8, 48, c["heads"][i], 13, WHITE, True, align="c", anchor="m", name="Column head text", gap=.92)
    kmax = max(q["ratio"] for q in c["rows"])
    for i, q in enumerate(c["rows"]):
        a, b = ys[i], ys[i + 1]
        m, home = (a + b) / 2, q.get("home")
        box(s, 38, a, 106, b - a, fill=mix(PALE, WHITE, .15) if home else "D9DBDE", name="Country cell")
        if i < n - 1:
            seg(s, 44, b, 140, b, WHITE, 1.5, name="Row rule")
            for x0, x1 in COLS[1:]:
                seg(s, x0 + 7, b, x1 - 10 if x1 - x0 > 130 else x1 - 14, b, GREY, 1.25, name="Row rule")
        k = min(1, st / 107)
        txt(s, 42, m - 47 * k, 98, 20, q["year"], 12.5, INK, True, align="c", anchor="m", name="Year")
        flag(s, 72, m - 21 * k, 38, 26, q["code"], MID if home else NAVY, 11)
        txt(s, 42, m + 17 * k, 98, 22, q["name"], 12.5, INK, True, align="c", anchor="m", name="Country name")
        # count, value
        k2 = len(q["count"])
        for j, (v, t) in enumerate(q["count"]):
            tb = txt(s, 153, m - 10 * k2 + 20 * j, 114, 20, f"{v} | {t}", 13, MID, True, align="c", anchor="m", name="Count")
            from pptx.dml.color import RGBColor
            tb.text_frame.paragraphs[0].runs[1].font.color.rgb = RGBColor.from_string(INK)
        txt(s, 283, m - 12, 114, 24, q["cap"], 13, INK, align="c", anchor="m", name="Market value")
        # the share column stands on the row line
        h = max(6, (st - 18) * q["ratio"] / kmax)
        foot = b - (1 if i < n - 1 else 16)
        h = min(h, foot - a - 10)
        small = h < 24
        box(s, 446, foot - h, 50, h, fill=NAVY if home else [(0, "DCE6F3"), (100, "93B2D8")], ang=90, name="Share column")
        txt(s, 440, foot - h - 20 if small else foot - h, 62, 18 if small else h, f"{q['ratio']}%", 11.5, MID if home and small else WHITE if home else INK, home and small, align="c", anchor="m", name="Share value")
        # the two time bars
        for key, (x0, x1) in (("pension", COLS[4]), ("retail", COLS[5])):
            d = q[key]
            bx, bw = x0 + 49, x1 - x0 - 58
            top = a + (13 if n <= 5 else 9) + push
            if d["years"] is None:
                cross(s, (x0 + x1) / 2, top + 7)
                yt = top + 21
            else:
                txt(s, x0 + 5, top, 42, 19, c["zero"], 10.5, INK, anchor="m", name="Year zero")
                w = bw * d["years"] / c["span"]
                f = [(0, "2F6FB3"), (100, "B9D1EA")] if home else [(0, "93B2D8"), (100, "DFE9F5")]
                box(s, bx, top, w, 19, fill=f, ang=0, name="Time bar")
                t = f"{d['years']} years"
                tl = tw(t, 12, True) + 4
                inside = w > bw - tl - 8
                txt(s, bx + (w - tl) / 2 if inside else bx + w + 7, top, tl, 19, t, 12, INK, True, align="c", anchor="m", name="Time value")
                yt = top + 25
            hh = b - yt - 5 - push
            if d.get("points"):
                tb = bul(s, x0 + 8, yt, x1 - x0 - 14, hh, d["points"], pt, INK, name="Cell points", indent=17, anchor="m")
                if d["years"] is None:
                    from pptx.dml.color import RGBColor
                    tb.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(MID)
            else:
                txt(s, x0 + 9, yt, x1 - x0 - 18, hh, d["text"], pt, INK, align="c", anchor="m", name="Cell text")
        # the small time axis
        x0, x1 = COLS[6]
        ax0, ax1, ay = x0 + 23, x1 - 13, a + (29 if n <= 5 else 24) + push
        txt(s, x0 + 8, ay - 23, 60, 16, c["zero"], 10.5, INK, anchor="m", name="Year zero")
        dart(s, [(ax0, ay), (ax1, ay)], INK, 1.0, name="Time axis")
        xs = [ax0 + (ax1 - ax0) * mk[0] / c["axis"] for mk in q["marks"]]
        cw = 118
        cx = [min(max(x, x0 + 6 + cw / 2), x1 - 8 - cw / 2) for x in xs]
        if len(cx) == 2 and cx[1] - cx[0] < cw + 4:          # the words move apart, the years stay under their dots
            cx[1] = min(cx[0] + cw + 4, x1 - 8 - cw / 2)
        for j, mk in enumerate(q["marks"]):
            no = len(mk) > 2 and mk[2]
            if no:
                cross(s, xs[j], ay, 6)
            else:
                disc(s, xs[j], ay, 5, fill=NAVY, name="Time mark")
            t0 = ay + 8
            wide = isinstance(mk[1], list)
            if not no:
                t = f"{mk[0]} year{'s' if mk[0] != 1 else ''}"
                lx = min(xs[j], x1 - 32)
                txt(s, lx - 34, t0, 68, 18, t, 11.5, INK, True, align="c", anchor="m", name="Mark years")
                t0 += 19 + push * .2
            if wide:
                bul(s, x0 + 12, t0 + 2, x1 - x0 - 20, b - t0 - 6, mk[1], pt, INK, name="Mark points", indent=17, anchor="m")
            else:
                wd = max(tw(z, pt) for z in mk[1].split("\n")) + 6 if "\n" in mk[1] else cw
                half = max(tw(z, pt) for z in mk[1].split("\n")) / 2          # short words stand right under their dot
                mx = xs[j] if xs[j] - half > x0 + 4 and xs[j] + half < x1 - 5 else min(max(xs[j], x0 + 5 + wd / 2), x1 - 6 - wd / 2) if "\n" in mk[1] else cx[j]
                txt(s, mx - wd / 2, t0, wd, b - t0 - 4, mk[1], pt, INK, align="c", name="Mark words", gap=.95)
    city(s, fade=False)
    corner_up(s)


make("country_span_scorecard", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
