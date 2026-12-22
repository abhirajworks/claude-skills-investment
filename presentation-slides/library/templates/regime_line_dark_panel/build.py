"""Regime line with dark panel.
Idea: one long line chart cut into named stretches of time, each on its own tinted band, and a dark panel beside it that
says what the turn means. Takes 2 to 5 stretches, 1 to 5 lines, 2 or 3 panel points."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

N1 = [27.2, 27.9, 28.6, 29.8, 30.8, 30.7, 29.0, 29.4, 27.8, 26.5, 26.8, 25.3, 25.1, 23.9, 23.2, 21.6, 21.4, 21.3, 20.2, 19.7, 18.9, 17.4, 17.9, 17.6,
      16.7, 15.6, 16.5, 16.0, 16.1, 16.2, 15.7, 15.7, 14.4, 14.4, 13.5, 13.9, 13.7, 11.9, 10.9, 10.5, 12.8, 13.3, 14.3, 14.7, 15.8]
N2 = [35.6, 37.0, 38.1, 39.3, 40.0, 39.5, 37.1, 36.5, 36.8, 35.9, 35.7, 33.6, 32.9, 31.8, 31.3, 30.7, 28.8, 27.8, 27.0, 27.4, 26.8, 24.8, 25.1, 23.5,
      23.5, 22.2, 21.0, 21.9, 20.7, 19.9, 20.7, 20.6, 19.2, 19.6, 18.6, 18.2, 16.8, 17.4, 16.9, 17.0, 18.0, 17.7, 18.3, 18.6, 20.3]
N3 = [20.8, 20.7, 21.2, 21.1, 21.6, 21.8, 21.0, 20.7, 20.0, 19.6, 18.9, 18.4, 18.1, 17.9, 17.1, 16.5, 16.3, 16.2, 15.7, 15.1, 15.0, 14.1, 14.0, 13.3,
      12.7, 12.1, 11.8, 11.9, 11.3, 11.2, 11.0, 10.6, 10.4, 9.8, 9.3, 9.1, 9.1, 8.8, 8.4, 8.3, 8.6, 8.8, 9.4, 9.8, 9.9]
N4 = [29.4, 30.3, 32.0, 32.2, 32.9, 33.8, 31.7, 30.6, 29.7, 28.8, 26.2, 24.7, 22.9, 23.7, 23.6, 22.0, 22.9, 23.0, 22.2, 21.6, 20.1, 18.9, 19.2, 18.1,
      17.6, 17.1, 16.2, 16.3, 16.1, 16.5, 15.7, 15.3, 14.5, 14.1, 13.1, 12.0, 12.6, 12.5, 11.8, 10.9, 10.6, 10.7, 11.2, 11.3, 13.1]
N5 = [24.3, 24.7, 25.1, 25.6, 25.3, 25.4, 25.5, 24.9, 24.9, 24.0, 23.6, 22.9, 22.3, 21.8, 21.8, 21.2, 20.0, 19.7, 19.2, 19.5, 19.4, 19.1, 18.9, 18.5,
      18.3, 17.9, 17.0, 17.0, 16.5, 16.4, 16.0, 15.5, 15.1, 14.8, 14.4, 13.8, 14.1, 14.1, 14.1, 13.7, 14.3, 15.3, 15.6, 16.8, 17.6]
CONTENT = dict(
    title="After three decades of cheaper food, families in all four regions now spend a larger part of their income on it",
    tag="Food in the family budget", axis_note="Y axis: share of income spent on food in four regions, in %",
    start=1980, step=2, lo=0, hi=40, tick=5, digits=0, unit="%",
    stretches=[dict(end=1986, years="1980-1986", name="Poor harvests,\ndear fuel"),
               dict(end=2006, years="1987-2006", name="Larger farms and open borders"),
               dict(end=2019, years="2007-2019", name="Low prices in all shops"),
               dict(end=2024, years="Present", name="Food costs more again", lit=True)],
    lines=[dict(name="Region A", code="RA", values=N1), dict(name="Region B", code="RB", values=N2),
           dict(name="Region C", code="RC", values=N3), dict(name="Region D", code="RD", values=N4)],
    panel_head="Food costs more now, and it may stay that way",
    points=[dict(icon="tractor^wheat", head="Why prices rise:", sub="Three costs went up on each farm at once",
                 text="Fuel, animal feed and wages have all gone up since 2020. Farms pass these costs on, because most of them keep less "
                      "than 4% of what they sell."),
            dict(icon="store>shopping-basket", head="What shops do:", sub="Own brands now fill half of the shelf",
                 text="Chains stock fewer goods and move to brands of their own, which cost a fifth less. Small makers are the first to "
                      "lose their place on the shelf."),
            dict(icon="chart-column>egg", head="What it means for owners:", sub="Basic food holds up better than treats",
                 text="Families give up snacks and meals out before they give up bread, milk and eggs, so makers of basic food keep "
                      "their sales in a weak year.")],
    foot_icon="wheat^circle-dollar-sign",
    foot="Groups that grew while farm prices fell need another way to earn their profit now, with less waste, shorter routes and goods that "
         "people buy each week",
    source="Source: sample data for this template. Replace with the real source and date.")
ALT = dict(CONTENT, title="Energy cost rose twice in twenty years, and the second rise has not come back down",
           tag="Energy cost index", axis_note="Y axis: cost index of two sample regions, Region A in 2005 = 100", start=2005, step=2, lo=60, hi=200, tick=20,
           digits=0, unit="",
           stretches=[dict(end=2012, years="2005-2012", name="First rise with demand"), dict(end=2020, years="2013-2020", name="Slow fall as supply grew"),
                      dict(end=2025, years="Present", name="Second rise that has held", lit=True)],
           lines=[dict(name="Region A", code="RA", values=[100, 108, 119, 141, 122, 131, 148, 152, 147, 141, 120, 108, 112, 121, 118, 96, 128, 176, 169, 171, 174]),
                  dict(name="Region B", code="RB", values=[84, 88, 95, 109, 101, 104, 112, 117, 114, 110, 98, 90, 92, 97, 95, 82, 104, 139, 141, 138, 143])],
           panel_head="Firms can cut the bill, but not the price",
           points=[dict(icon="factory^plug-zap", head="Where the power goes:", sub="Three machines use most of it",
                        text="Heat, cooling and pressed air take two thirds of the power in a normal plant. New motors and closed doors cut "
                             "that part by a fifth in the first year."),
                   dict(icon="sun>house", head="What firms build:", sub="Own power pays back in six years",
                        text="Solar roofs cover a quarter of the need by day, and a small battery helps in the first hours of the evening. "
                             "The rest is bought at a fixed price for three years.")],
           foot_icon="zap^circle-dollar-sign", foot="Plants that measured their power in each hall cut their bill twice as fast as plants that only looked at the total each month")
STRESS = dict(CONTENT, title=CONTENT["title"].replace("four", "five"), axis_note="Y axis: share of income spent on food in five regions, in %", stretches=[dict(end=1986, years="1980-1986", name="Poor harvests,\ndear fuel"),
                                  dict(end=1996, years="1987-1996", name="Larger farms and new machines"),
                                  dict(end=2007, years="1997-2007", name="Open borders and cheap transport"),
                                  dict(end=2019, years="2008-2019", name="Low prices\nin all shops"),
                                  dict(end=2024, years="Present", name="Food costs more again", lit=True)],
              lines=CONTENT["lines"] + [dict(name="Region E", code="RE", values=N5)])
NOTES = ("Regime line with dark panel. stretches: 2 to 5, each with its last year, and at least 5 years wide. lines: 1 to 5, one value "
         "a year from the start year. points: 2 or 3. The last value of each line is shown in a tag. lo, hi and tick set the axis.")


def apart(ys, need):
    """Push marks apart so that they never overlap, keeping their order."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    p = [ys[i] for i in order]
    for _ in range(60):
        for k in range(len(p) - 1):
            d = need - (p[k + 1] - p[k])
            if d > 0:
                p[k] -= d / 2
                p[k + 1] += d / 2
    out = [0] * len(ys)
    for i, v in zip(order, p):
        out[i] = v
    return out


def draw(s, c):
    leaf(s, c, 5)
    tag(s, 42, 130, 239, 28, c["tag"], fill=NAVY, color=WHITE, pt=12)
    txt(s, 304, 130, 500, 28, c["axis_note"], 12, INK, anchor="m", name="Axis note")
    n = max(len(q["values"]) for q in c["lines"])
    X0, X1, top, foot = 97, 778, 294, 602 if c["lo"] < 0 else 568
    p = Plot(X0, X1, foot, top, c["lo"], c["hi"], n)
    # the tinted stretches
    year_x = lambda y: p.x(y - c["start"])  # noqa: E731
    edges = [41] + [year_x(q["end"]) + (4 if i < len(c["stretches"]) - 1 else 0) for i, q in enumerate(c["stretches"][:-1])] + [816]
    tones = {4: ["BCD8F2", "E6E9F2", "D0D3D8", "BCD8F2"], 3: ["BCD8F2", "D0D3D8", "BCD8F2"], 2: ["D0D3D8", "BCD8F2"],
             5: ["BCD8F2", "E6E9F2", "D0D3D8", "E6E9F2", "BCD8F2"]}[len(c["stretches"])]
    regimes(s, edges, 258, 636, tones)
    for x in edges[1:-1]:
        seg(s, x, 166, x, 570, SLATE, 1.0, dash="dash", name="Stretch border")
    for i, q in enumerate(c["stretches"]):
        regime_head(s, edges[i], edges[i + 1], 163, 10, q["years"], q["name"], q.get("lit"), 12.5, 10.5, 249)
    # axes
    v = c["lo"]
    while v <= c["hi"] + 1e-9:
        txt(s, 41, p.y(v) - 9, 32, 18, f"{v:.{c['digits']}f}", 11, DARK, align="r", anchor="m", name="Axis value")
        v += c["tick"]
    base = p.y(max(0, c["lo"]))
    seg(s, X0 - 2, base, X1 + 4, base, INK, 1.25, name="Zero line")
    for i in range(0, n, c["step"]):
        slant(s, p.x(i) + 7, base + 12, c["start"] + i, 10, INK, 40)
    # lines, start plates, end tags
    cols = [BLUE, AMBER, TEAL, CORAL, "8D9197"]
    order = list(range(len(c["lines"])))
    for i in order:
        q = c["lines"][i]
        curve(s, [(p.x(k), p.y(a)) for k, a in enumerate(q["values"])], cols[i], 1.6, name=f"Line {q['name']}")
    ys = apart([p.y(q["values"][0]) for q in c["lines"]], 21)
    ye = apart([p.y(q["values"][-1]) for q in c["lines"]], 24)
    for i, q in enumerate(c["lines"]):
        rbox(s, 77, ys[i] - 9, 27, 18, 3, fill=cols[i], line=WHITE, lw=1, name="Line start plate")
        txt(s, 77, ys[i] - 9, 27, 18, q["code"], 10, on(cols[i]), True, align="c", anchor="m", name="Line start code")
        rbox(s, 769, ye[i] - 11, 45, 22, 4, fill=cols[i], line=WHITE, lw=1, name="Last value tag")
        txt(s, 769, ye[i] - 11, 45, 22, f"{q['values'][-1]:.{c['digits']}f}{c['unit']}", 11.5, on(cols[i]), True, align="c", anchor="m", name="Last value")
    w = sum(tw(q["name"], 11.5) + 40 for q in c["lines"]) + 28 * (len(c["lines"]) - 1)
    legend(s, 41 + (700 - w) / 2, 633, [(q["name"], cols[i]) for i, q in enumerate(c["lines"])], 11.5, 28, "line")
    # the dark panel
    rbox(s, 838, 166, 523, 479, 9, fill=NAVY, name="Dark panel")
    txt(s, 860, 180, 479, 34, c["panel_head"], 15.5, "A9C4E6", True, align="c", anchor="m", name="Panel head")
    seg(s, 862, 218, 1340, 218, MID, 1.0, name="Panel head rule")
    m = len(c["points"])
    ns = [lines_in(q["text"], 11, 404) for q in c["points"]]
    A, B, C, D = lh(13.5), lh(11), lh(11) * .92, 4
    hs = [A + D + B + D + n_ * C for n_ in ns]
    gap = (638 - 226 - sum(hs)) / m
    y = 226 + gap / 2
    for i, q in enumerate(c["points"]):
        ring_icon(s, q["icon"], 889, y + 36, 27, color=SKY)
        txt(s, 930, y, 404, A, q["head"], 13.5, WHITE, True, name="Point head")
        txt(s, 930, y + A + D, 404, B, q["sub"], 11, SKY, True, name="Point line")
        txt(s, 930, y + A + D + B + D, 404, ns[i] * C, q["text"], 11, WHITE, name="Point text", gap=.92)
        y += hs[i] + gap
        if i < m - 1:
            seg(s, 931, y - gap / 2, 1331, y - gap / 2, SKY, 1.0, dash="dash", name="Point divider")
    foot_banner(s, c["foot"], c["foot_icon"])


make("regime_line_dark_panel", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
