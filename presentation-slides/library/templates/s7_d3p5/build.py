"""Blank design template: maturity curve. One S curve climbs from the lower left to the upper right, with the area under it filled
in a tone that deepens as it rises. Each stage sits on the curve as a numbered disc that grows with the stage, its name set
large on the left of the disc and what it means on the right, on a thin level line. Height and size both say how far along a
stage is, and one marker shows where the subject stands today.
Form taken from a professional deck and made richer. All words live in CONTENT; draw() holds layout only.
Needs qkit.py and b7a_kit.py in this folder. All editable PowerPoint, no pictures. Each stage is one named group."""
import math

from qkit import bold_leads, plain
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP,
                  WHITE, box, curve, group, make, named, poly, rule, tidy_footer, write)
from b7a_kit import clean_page

DESC = "short line on what a firm at this stage does with what it has"


LEADS = ["Starts", "Builds", "Links", "Runs", "Leads"]


def stg(name, k=0):
    return {"name": name, "value": "XX% of firms", "body": LEADS[k] + " | " + DESC, "sign": "Sign | one short marker of this stage, and how to spot it"}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
        "stages": [stg("Stage one", 0), stg("Stage two", 1), stg("Stage three", 2), stg("Stage four", 3)],
    "today": 1,
    "today_label": "Where the subject stands today",
    "note": "Note: add a note on the stages",
    "key": ["Disc grows with each stage", "Ring marks today"],
}
ALT = dict(CONTENT, stages=CONTENT["stages"][:3], today=0)
ALT2 = dict(CONTENT, stages=[stg(f"Stage {w}", k) for k, w in enumerate(("one", "two", "three", "four", "five"))], today=-1)
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              stages=[{"name": "Longer stage", "value": "Rs 1,250 to 1,500 Cr", "body": "Longer lead | " + DESC + ", and one more clause", "sign": "Sign | one longer marker of this stage"} for _ in range(4)], today_label="A longer label for where the subject stands",
              note="Note: add a longer note on how each stage is defined and where the cut offs between stages fall")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Stage name 14, one line, set large. Value 22, under the name. Stage text 70, one line, with bold lead words before the bar. Sign line 60. Today label 40. Note 100.
Stages climb the curve in order. Discs grow with each stage and the last is deepest. Set today to the stage the subject has reached, from 0; the marker ring and label move with it.
To change counts, start from the alt file: slide 2 has 3 stages; slide 3 has 5. The main file has 4. Each stage is one group with its disc, name, line and text."""

NAME_W = 2.10
ACCENT = "A5281B"          # one warm accent marks where the subject stands today
NOTE_H = 0.28


def s_curve(t):
    """0..1 to 0..1, a soft S."""
    return 1 / (1 + math.exp(-9 * (t - 0.5)))


def draw(s, c):
    clean_page(s)
    st = c["stages"][:5]
    n = len(st)
    x0, x1 = L + NAME_W - 0.75, L + NAME_W + 4.20      # the curve climbs across this span, then runs level to the margin
    y0, y1 = BOTTOM - 0.62, TOP + 0.35          # bottom and top of the climb
    lo, hi = s_curve(0), s_curve(1)

    def at(t):
        return x0 + (x1 - x0) * t, y0 - (y0 - y1) * (s_curve(t) - lo) / (hi - lo)

    # stages sit at even heights, so the gaps between levels are equal
    ts = []
    for i in range(n):
        u = lo + (0.10 + 0.86 * i / (n - 1)) * (hi - lo)
        ts.append(0.5 - math.log(1 / u - 1) / 9)
    t0 = ts[0]
    RE = R_ - 0.28                              # the curve, its area and the level lines stop short of the margin
    pts = [at(t0 + (1 - t0) * i / 60) for i in range(61)] + [(RE, y1)]
    # the area under the curve, deepening as it rises
    g = group(s, "Curve")
    yb = BOTTOM
    # the area under the curve is cut into one band per stage at the level lines, deepening as it climbs
    lv = [at(t)[1] for t in ts]
    tones = ["F5FAFD", "E8F2F8", "D9E9F3", "CCE1EE", "C0DAEA"][-n:]
    for i in range(n):
        ylo = yb if i == 0 else lv[i - 1]
        yhi = lv[i] if i < n - 1 else y1 - 0.01
        seg = [p for p in pts if yhi - 1e-6 <= p[1] <= ylo + 1e-6]
        if not seg:
            continue
        band = [(seg[0][0], ylo)] + seg + [(seg[-1][0], yhi), (RE, yhi), (RE, ylo)]
        poly(g, band, tones[i], f"Curve band {i + 1}")
    curve(g, pts, "Curve line", color=BLUE, w=3.5, head=False)

    for i, (t, d) in enumerate(zip(ts, st)):
        cx, cy = at(t)
        r = 0.20 + 0.06 * i
        fill = NAVY if i == n - 1 else (BLUE if i else MID)
        g = group(s, f"Stage {i + 1}")
        now = i == c.get("today", -1) or (c.get("today", -1) < 0 and i == n + c.get("today", -1))
        rule(g, cx + r + (0.18 if now else 0.08), cy, RE, cy, f"Stage {i + 1} level line", color=ACCENT if now else PALE, w=1.5 if now else 1.0)
        if now:
            # today: a ring on the disc, and its row line turns navy and carries the label at its right end, inside the row
            named(box(g, cx - r - 0.10, cy - r - 0.10, 2 * r + 0.20, 2 * r + 0.20, fill=None, line=NAVY, lw=2.0, kind=MSO_SHAPE.OVAL), f"Stage {i + 1} today ring")
            g.shapes[-1].line.color.rgb = __import__("pptx.dml.color", fromlist=["RGBColor"]).RGBColor.from_string(ACCENT)
            write(g, cx + r + 0.22, cy - 0.38, 3.6, 0.34, [(c["today_label"], 1, True)], "Today label", pt=14, color=ACCENT, floor=MIN_PT, anchor=MIDDLE)
        named(box(g, cx - r, cy - r, 2 * r, 2 * r, fill=fill, line=WHITE, lw=2.0, kind=MSO_SHAPE.OVAL, paras=[(str(i + 1), 1, True)], pt=14, color=WHITE, inset=0.0), f"Stage {i + 1} disc")
        write(g, cx - r - 0.20 - NAME_W, cy - 0.44, NAME_W, 0.48, [(d["name"], 1, i == n - 1)], f"Stage {i + 1} name", pt=([14, 18, 22, 22] if n <= 4 else [14, 18, 18, 22, 22])[max(0, i - n + 4) if n <= 4 else i], color=NAVY, floor=H_PT, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
        write(g, cx - r - 0.20 - NAME_W, cy + 0.02, NAME_W, 0.34, [(d["value"], 1, False)], f"Stage {i + 1} value", pt=14, color=BLUE, floor=BODY_PT, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
        tx = cx + 0.72                      # one inset from every disc centre
        tb = write(g, tx, cy + 0.06, min(RE - tx, 7.2), 0.36, [(plain(d["body"]), 1, False)], f"Stage {i + 1} text", pt=14, color=INK, floor=BODY_PT)
        bold_leads(tb, [d["body"]])
        if d.get("sign"):
            write(g, tx, cy + 0.42, min(RE - tx, 7.2), 0.36, [(plain(d["sign"]), 1, False)], f"Stage {i + 1} sign", pt=14, color="4A5A64", floor=BODY_PT, anchor=MIDDLE)

    write(s, L, BOTTOM - 0.62, at(ts[0])[0] - L - 0.30, 0.62, [(c["note"], 1, False)], "Note line", pt=14, color="4A5A64", floor=BODY_PT, anchor=MIDDLE)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d3p5", draw, CONTENT, "s7_d3p5.pptx", NOTES)
    make("s7_d3p5", draw, [ALT, ALT2], "s7_d3p5_alt.pptx", NOTES)
    make("s7_d3p5", draw, STRESS, "s7_d3p5_stress.pptx", NOTES)
