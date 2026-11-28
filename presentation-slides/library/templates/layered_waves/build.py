"""Blank design template: overlapping waves rise across periods, each newer wave starting later and sitting in front.
A text ladder on the left names the stages. Each wave carries its name at its right end and a value in the column beyond.
All words live in CONTENT. draw() takes 3 to 6 waves and 3 to 5 periods. Each wave is one group with its name, leader and value.
Needs qkit.py in this folder (shared kit). All editable PowerPoint freeforms, no pictures."""
from qkit import (BLUE, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PP_ALIGN, R_, TOP, WHITE,
                  box, curve, group, make, named, poly, rule, tidy_footer, write)

MIDSIZE = 22
RUNG = "Short supporting line goes here, to say what this stage proved and what it opened"


def wave(name, start, value="XX%"):
    return {"name": name, "note": "Short line on this wave", "start": start, "value": value, "value_note": "Short line on this value"}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "periods": ["Period one", "Period two", "Period three", "Period four"],
    "measure": "Measure heading",
    "intro": "Short framing line goes here, to say what the ladder and the waves show together",
    "ladder": [{"heading": "Stage four", "text": RUNG}, {"heading": "Stage three", "text": RUNG},
               {"heading": "Stage two", "text": RUNG}, {"heading": "Stage one", "text": RUNG}],
    "waves": [wave("Wave name one", 0.0, "Rs XX Cr"), wave("Wave name two", 0.65), wave("Wave name three", 1.2, "XXx"),
              wave("Wave name four", 1.7), wave("Wave name five", 2.15, "Rs XX Cr")],
}

ALT = {
    "title": "Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    "source": "Source: add source",
    "periods": ["Period one", "Period two", "Period three"],
    "measure": "Measure heading",
    "intro": "Short framing line goes here, to say what the ladder and the waves show together",
    "ladder": [{"heading": "Stage three", "text": RUNG}, {"heading": "Stage two", "text": RUNG}, {"heading": "Stage one", "text": RUNG}],
    "waves": [wave("Wave name one", 0.0, "Rs XX Cr"), wave("Wave name two", 0.7), wave("Wave name three", 1.4, "XXx")],
}

ALT2 = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "periods": ["Period one", "Period two", "Period three", "Period four", "Period five"],
    "measure": "Measure heading",
    "intro": "Short framing line goes here, to say what the ladder and the waves show together",
    "ladder": [{"heading": f"Stage {w}", "text": RUNG} for w in ("five", "four", "three", "two", "one")],
    "waves": [wave(f"Wave name {w}", s) for w, s in (("one", 0.0), ("two", 0.6), ("three", 1.2), ("four", 1.8), ("five", 2.4), ("six", 2.9))],
}

LONG_RUNG5 = "Longest supporting line runs to two full lines of this rung, with its proof"
LONG_RUNG = "Longest supporting line runs to three full lines of this rung, with the stage, its proof and what came next"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "periods": ["FY2016 to FY2018", "FY2019 to FY2021", "FY2022 to FY2024", "FY2025 to FY2027", "FY2028 onwards"],
    "measure": "Longer measure heading",
    "intro": "Longest framing line runs to two full lines here, to say what the ladder and the waves show together",
    "ladder": [{"heading": "A longer stage heading", "text": LONG_RUNG5} for _ in range(5)],
    "waves": [{"name": "A longer wave name", "note": "A longer line on this wave", "start": s, "value": v, "value_note": "A longer line on this value"}
              for s, v in ((0.0, "Rs 1,250 to 1,500 Cr"), (0.6, "12.5%"), (1.2, "11.5x to 14.5x"), (1.8, "Rs 1,250 Cr"), (2.4, "12.5% to 18.5%"), (2.9, "XX%"))],
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Period label 18. Measure heading 24. Framing line 110. Stage heading 24. Stage line 110 with 4 stages or fewer, 80 with 5 stages. Wave name 20. Wave line 28. Value 20, for example Rs 1,250 to 1,500 Cr. Value line 28.
The waves are in time order: the first wave is the oldest and tallest, each newer wave starts later and sits in front. Set start in CONTENT in period units: 0 is the left edge, 1 is the first period line. The last period is the wide column where every wave stands at full height and carries its name, so a wave must start at least 1.2 inches before it; a later start is pulled back to that point.
Colour steps from pale to deep with the order of the waves, so keep the order. Ladder stages read from the top, latest first.
To add or remove a wave or a period, start from the alt file: slide 2 has 3 waves and 3 periods, slide 3 has 6 waves and 5 periods, and the main file has 5 waves and 4 periods. Each wave is one group with its name, leader and value, but the curves are drawn for each count, so rebuild from CONTENT rather than stretch a curve by hand."""

# grid, inches
HEAD_Y = TOP + 0.02             # period labels
RULE_Y = TOP + 0.40             # top rule under the period labels
PT_Y = TOP + 0.62               # top of the tallest wave
BASE = BOTTOM - 0.10            # wave baseline
LAD_X = L + 0.36                # ladder text edge
LAD_R = 3.55
X0, X1 = 3.92, 10.72            # wave field
VX = 11.02                      # value column
LABEL_W = 2.05                  # wave name slot at the right end of each wave
FLAT = LABEL_W + 0.15           # the latest period: every wave is flat here, so its name sits inside it
MIN_RISE = 1.2                  # the newest wave rises over at least this width


def shades(n):
    """Pale to deep, in time order. Pale waves carry ink text, deep waves carry white."""
    full = ["B9D9EA", "8DB9D3", MID, "1C6593", "0B5078", "083B5A"]     # direct values, in clear steps after soften.py
    pick = {3: [0, 2, 4], 4: [0, 2, 3, 4], 5: [0, 1, 2, 3, 4], 6: [0, 1, 2, 3, 4, 5]}[n]
    return [full[i] for i in pick]


def rise(t):
    """Soft start off the baseline, steep middle, long flat crest."""
    return 0.6 * (1 - (1 - t) ** 2.2) + 0.4 * (3 * t * t - 2 * t ** 3)


def wave_pts(xs, top, n_pts=40):
    """Outline of one wave: up from the baseline at xs, flattening to top before the right edge, then down and back."""
    xr = min(xs + max(MIN_RISE, 0.8 * (X1 - FLAT - xs)), X1 - FLAT)
    h = BASE - top
    pts = [(xs + (xr - xs) * i / n_pts, BASE - h * rise(i / n_pts)) for i in range(n_pts + 1)]
    return pts + [(X1, top), (X1, BASE)]


def size_for(values, room):
    from kit import _width
    for pt in (MIDSIZE, H_PT):
        if max(_width(v, pt, True) for v in values) <= room:
            return pt
    return H_PT


def header(s, c, per, pw):
    g = group(s, "Period header")
    rule(g, L, RULE_Y, R_, RULE_Y, "Top rule", color=NAVY, w=1.75)
    for i, p in enumerate(per):
        write(g, X0 + i * pw, HEAD_Y, pw if i < len(per) - 1 else FLAT, 0.34, [(p, 1, True)], f"Period {i + 1} label", color=INK, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)
        if i:
            rule(g, X0 + i * pw, RULE_Y - 0.28, X0 + i * pw, RULE_Y, f"Period {i + 1} tick", color=NAVY, w=1)
    write(g, VX, HEAD_Y, R_ - VX, 0.34, [(c["measure"], 1, True)], "Measure heading", color=INK, floor=MIN_PT, anchor=MIDDLE)
    lines = group(s, "Period lines")
    for i in range(1, len(per)):
        rule(lines, X0 + i * pw, RULE_Y + 0.04, X0 + i * pw, BASE, f"Period {i + 1} line", color=MID, w=0.75, dots=True)


def ladder(s, c):
    g = group(s, "Ladder")
    tb = write(g, L, RULE_Y + 0.12, LAD_R - L, 0.56, [(c["intro"], 1, False)], "Framing line", color=INK, floor=MIN_PT)
    for r in tb.text_frame.paragraphs[0].runs:
        r.font.italic = True
    rungs = c["ladder"]
    top, bot = RULE_Y + 0.86, BASE
    step = (bot - top) / len(rungs)
    ax = L + 0.1
    curve(g, [(ax, bot - 0.06), (ax, top - 0.12)], "Ladder arrow", color=BLUE, w=1.75)
    for i, r in enumerate(rungs):
        y = top + i * step
        q = f"Stage {len(rungs) - i}"
        named(box(g, ax - 0.09, y + 0.08, 0.18, 0.18, fill=WHITE, line=BLUE, lw=2, kind=MSO_SHAPE.OVAL), f"{q} ring")
        write(g, LAD_X, y, LAD_R - LAD_X, 0.34, [(r["heading"], 1, True)], f"{q} heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
        write(g, LAD_X, y + 0.34, LAD_R - LAD_X, step - 0.38, [(r["text"], 1, False)], f"{q} line", color=INK, floor=MIN_PT)
        if i:
            rule(g, LAD_X, y - 0.04, LAD_R, y - 0.04, f"{q} rule", color=PALE, w=0.75)


def draw(slide, c):
    per = c["periods"][:5]
    waves = c["waves"][:6]
    n = len(waves)
    pw = (X1 - FLAT - X0) / (len(per) - 1)
    header(slide, c, per, pw)
    ladder(slide, c)
    band = (BASE - PT_Y) / n
    cols = shades(n)
    vpt = size_for([w["value"] for w in waves], R_ - VX)
    for i, w in enumerate(waves):
        q = f"Wave {i + 1}"
        g = group(slide, q)
        xs = min(X0 + w["start"] * pw, X1 - FLAT - MIN_RISE)
        if i:
            xs = max(xs, prev + 0.3)
        prev = xs
        top = PT_Y + i * band
        poly(g, wave_pts(xs, top), cols[i], f"{q} shape", line=WHITE, lw=1.5)
        ink = INK if cols[i] in ("B9D9EA", "8DB9D3") else WHITE
        tb = write(g, X1 - LABEL_W - 0.14, top + 0.06, LABEL_W, band - 0.12, [(w["name"], H_PT / 12, True), (w["note"], 1, False)],
                   f"{q} name", color=ink, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
        mid = top + band / 2
        rule(g, X1, mid, VX - 0.1, mid, f"{q} leader", color=cols[i] if i else MID, w=1.5)
        named(box(g, VX - 0.13, mid - 0.04, 0.08, 0.08, fill=cols[i] if i else MID, kind=MSO_SHAPE.OVAL), f"{q} dot")
        write(g, VX, top + 0.04, R_ - VX, band - 0.08, [(w["value"], vpt / 12, True, BLUE), (w["value_note"], 1, False)],
              f"{q} value", color=INK, floor=MIN_PT, anchor=MIDDLE)
    rule(slide, X0 - 0.12, BASE, X1, BASE, "Baseline", color=NAVY, w=2.5)
    tidy_footer(slide)


if __name__ == "__main__":
    make("layered_waves", draw, CONTENT, "layered_waves.pptx", NOTES)
    make("layered_waves", draw, [ALT, ALT2], "layered_waves_alt.pptx", NOTES)
    make("layered_waves", draw, STRESS, "layered_waves_stress.pptx", NOTES)
