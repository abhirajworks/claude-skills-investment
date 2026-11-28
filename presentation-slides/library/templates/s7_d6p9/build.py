"""Blank design template: nested arc bands. Each driver is one blue band that starts at the top, sweeps round the left of a core
disc and runs out to the right along the foot. The driver names sit at the top tips of the bands, one per line. Lower down, a navy
enabler panel lies across all the bands, and the bands end in a pale outcome column with hero numbers.
Form taken from a professional deck (golden arcs round a globe, crossed by a digitization tag, ending in outcomes), made better: one blue in
place of glow and gradients, no star field or binary texture, the enabler has room for real lines, and outcomes carry numbers.
All words live in CONTENT; draw() holds layout only. Takes 4 to 6 drivers, 2 or 3 enablers, 2 or 3 outcomes.
Needs qkit.py in this folder. All editable PowerPoint freeforms, no pictures."""
from qkit import (Pt, rgb, RED, MID, BLUE, BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  arc_pts, bold_leads, box, group, make, mark, named, plain, poly, rule, tidy_footer, write)
from kit import _width  # noqa: E402
from dkit import ground

DRV = "Driver heading | short line on how this driver lifts the result and its basis"
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "core": {"icon": "globe", "heading": "Core", "line": "Short statement on how the drivers and the enabler combine to lift the result"},
    "drivers": ["Driver one | lifts output per worker each year", "Driver two | cuts the cost of each unit sold over time", "Driver three | widens the market it can reach abroad", "Driver four | speeds up how fast new ideas spread", "Driver five | deepens the capital in use per worker", "Driver six | builds skills across the whole workforce"],
    "enabler": {"label": "Enabler", "items": [{"heading": "Enabler heading one", "text": "Short line on what it adds"},
                                              {"heading": "Enabler heading two", "text": "Short line on what it adds"},
                                              {"heading": "Enabler heading three", "text": "Short line on what it adds"}]},
    "dest": {"heading": "Outcome heading", "text": "Short line on what the drivers deliver once they pass through the enabler"},
    "outcome": {"label": "Outcome measures", "items": [{"hero": "XX%", "heading": "Outcome one", "text": "Short line on the gain and its basis"},
                                                      {"hero": "Rs XX Cr", "heading": "Outcome two", "text": "Short line on the gain and its basis"},
                                                      {"hero": "XXx", "heading": "Outcome three", "text": "Short line on the gain and its basis"}]},
}
ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           drivers=CONTENT["drivers"][:4],
           enabler=dict(CONTENT["enabler"], items=CONTENT["enabler"]["items"][:2]),
           outcome=dict(CONTENT["outcome"], items=CONTENT["outcome"]["items"][:2]))
ALT2 = dict(CONTENT, drivers=CONTENT["drivers"][:5])
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "core": {"icon": "globe", "heading": "Core", "line": "A longer statement on how the drivers and the enabler combine to lift the result"},
    "drivers": ["A longer driver name | a longer supporting line on how this driver lifts the result, with its basis and the period it covers, to the end"] * 6,
    "enabler": {"label": "Longer enabler", "items": [{"heading": "A longer enabler heading", "text": "A longer line on what it adds"}] * 3},
    "dest": {"heading": "A longer outcome heading", "text": "A longer line on what the drivers deliver once they pass through the enabler, to the end"},
    "outcome": {"label": "A longer outcome heading", "items": [{"hero": h, "heading": "Longer outcome", "text": "A longer line on the gain"}
                                                               for h in ("Rs 1,250 to 1,500 Cr", "12.5%", "11.5x")]},
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Core word 8; core statement 80. Driver name 30, it sits inside the band; driver line 110, one line. Enabler label 16; enabler heading 28, enabler line 32. Outcome heading 26; hero number 20, for example Rs 1,250 to 1,500 Cr, it drops a size by itself; outcome name 20, outcome line 40.
Each driver is one group: one freeform band, its name and its line. To add a driver, start from the alt file rather than redrawing.
Bands step from dark outer to pale inner, so each driver reads as its own band; the first driver is the outer band. The enabler tag is navy because it lies across every band. Each outcome sits level with the arrow tips that reach it.
Start from the alt file: slide 2 has 4 drivers, 2 enablers and 2 outcomes; slide 3 has 5 drivers. The main file has 6 drivers."""

R0 = 0.74          # inner radius of the smallest band
OUTER = (BOTTOM - TOP - 0.2) / 2
CY = TOP + 0.12 + OUTER
CX = L + OUTER + 0.02
TX = 6.05          # the driver tongues end here; each driver's line runs on from it
FX = 9.95          # the measures column and the outcome destination share this left edge
OX = FX - 0.26     # the arrow tips touch the bracket just before it
ACC = "C42A1E"      # one accent: the enabler kicker, a deeper cut of the brand red
SOFT = "4E5D66"     # driver lines a step lighter than the band names
DARK, LIGHT = (0x0E, 0x4D, 0x74), (0x9C, 0xCB, 0xE4)


def mix(f):
    return "".join(f"{round(a + (b - a) * f):02X}" for a, b in zip(DARK, LIGHT))


def lum(col):
    c = [int(col[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def tone(i, n):
    """Outer band darkest, inner band palest, so each driver reads as its own band. The ramp jumps the mid tones that hold neither white nor dark text well."""
    fs = [k / 200 for k in range(201)]
    f1 = max(f for f in fs if lum(mix(f)) <= .178)
    f2 = min(f for f in fs if lum(mix(f)) >= .285)
    k = max(2, n - 2)                              # bands on the dark side of the jump: all but the two palest carry white names
    if i < k:
        return mix(f1 * i / max(k - 1, 1))
    return mix(f2 + (1 - f2) * (i - k) / max(n - k - 1, 1))


def ink_on(col):
    return WHITE if lum(col) <= .178 else INK


def band(s, i, n, ri, T, label):
    """One freeform per driver: a rounded tongue at the top, the sweep round the core, and the run out to an arrow tip."""
    role = f"Driver {i + 1}"
    g = group(s, role)
    ro = ri + T
    col = tone(i, n)
    cap = arc_pts(TX, CY - ri - T / 2, T / 2, 90, -90, 10)                # round end of the tongue
    upper = cap + arc_pts(CX, CY, ro, 270, 179, 26) + arc_pts(CX, CY, ri, 179, 270, 26)
    lower = arc_pts(CX, CY, ro, 181, 90, 26)
    lower += [(OX - 0.2, CY + ro), (OX, CY + ri + T / 2), (OX - 0.2, CY + ri)]
    lower += arc_pts(CX, CY, ri, 90, 181, 26)
    poly(g, upper, col, f"{role} band top")                              # two freeforms of one colour, overlapping by two degrees
    poly(g, lower, col, f"{role} band run")
    head, rest = (label.split(" | ", 1) + [""])[:2]
    y = CY - ro
    write(g, CX + 0.06, y, TX - CX - 0.06, T, [(head, 1, True)], f"{role} name", color=ink_on(col), floor=MIN_PT, anchor=MIDDLE)
    write(g, TX + T / 2 + 0.16, y - 0.03, FX - 0.30 - TX - T / 2 - 0.16, T + 0.06, [(rest[:1].upper() + rest[1:], 1, False)], f"{role} line", color=SOFT, floor=MIN_PT, anchor=MIDDLE)


def core(s, c, r):
    g = group(s, "Core")
    named(box(g, CX - r, CY - r, 2 * r, 2 * r, fill=NAVY, kind=MSO_SHAPE.OVAL), "Core disc")
    k = 0.40
    mark(g, c["icon"], CX - k / 2, CY - 0.46, k, WHITE, "Core icon", 1.6)
    write(g, CX - r + 0.06, CY - 0.03, 2 * r - 0.12, 0.5, [(c["heading"], 1, True)], "Core heading", color=WHITE, floor=MIN_PT,
          align=PP_ALIGN.CENTER, anchor=MIDDLE)



def enabler(s, e, lo):
    """A slanted navy tag laid across every band: the bands show on both sides of it."""
    g = group(s, "Enabler")
    sl = 0.42                       # slant
    x0 = CX + R0 + 0.30
    w = 3.03
    y0, y1 = CY - 0.40, CY + OUTER
    tag = named(box(g, x0, y0, w, y1 - y0, fill=WHITE, kind=MSO_SHAPE.PARALLELOGRAM), "Enabler tag")
    tag.line.color.rgb = rgb(NAVY)
    tag.line.width = Pt(2.25)
    tag.adjustments[0] = sl / (y1 - y0)
    tx, tw = x0 + sl + 0.12, w - 2 * sl - 0.1
    write(g, tx, y0 + 0.08, tw, 0.28, [(e["label"], 1, True)], "Enabler label", color=ACC, floor=MIN_PT, anchor=MIDDLE)
    rule(g, tx, y0 + 0.40, tx + 0.9, y0 + 0.40, "Enabler accent rule", color=ACC, w=2.25)
    items = e["items"]
    n = len(items)
    top = y0 + 0.52
    h = (y1 - 0.06 - top) / n
    for i, it in enumerate(items):
        write(g, tx - 0.09 * (i + 1), top + i * h, tw, h, [(it["heading"], H_PT / BODY_PT, False), (it["text"], 1, False)], f"Enabler item {i + 1}",
              color=NAVY, floor=MIN_PT, anchor=MIDDLE)


def destination(s, d, lo, hi):
    """The arrow tips touch one navy bracket rule; the bold outcome heading after it is where every band ends."""
    g = group(s, "Outcome destination")
    rule(g, OX + 0.02, TOP + 0.54, OX + 0.02, hi, "Outcome bracket", color=NAVY, w=2.25)
    x = FX
    write(g, x, lo, R_ - x, hi - lo, [(d["heading"], H_PT / BODY_PT, True), (d["text"], 1, False)], "Outcome destination text", color=NAVY,
          floor=MIN_PT, anchor=MIDDLE)


def measures(s, o, top, bot):
    """The measures sit in the top right beside the driver lines: one hero figure, then the others a size down, side by side."""
    g = group(s, "Outcome measures")
    x, w = FX, R_ - FX
    write(g, x, top, w, 0.38, [(o["label"], 1, True)], "Measures heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    rule(g, x, top + 0.42, R_, top + 0.42, "Measures heading rule", color=NAVY, w=2.0)
    items = o["items"]
    hero, rest = items[0], items[1:]
    y = top + 0.52
    hh = 0.96
    pt = next((z for z in (44, 36, 28, 24, 20, H_PT) if _width(hero["hero"], z, True) <= w - 0.04), H_PT)
    gh = group(g, "Outcome 1")
    write(gh, x, y, w, 0.70, [(hero["hero"], 1, True)], "Outcome 1 number", pt=pt, color=NAVY, floor=pt, anchor=MIDDLE)
    write(gh, x, y + 0.70, w, hh - 0.70 + 0.30, [(hero["heading"], 1, True), (hero["text"], 1, False)], "Outcome 1 text", color=INK, floor=MIN_PT)
    y += hh + 0.42
    rule(g, x, y - 0.10, R_, y - 0.10, "Measures rule", color=PALE, w=0.75)
    if rest:
        gap = 0.24
        cw = (w - gap * (len(rest) - 1)) / len(rest)
        pts = next((z for z in (22, H_PT, BODY_PT) if max(_width(it["hero"], z, True) for it in rest) <= cw - 0.04), BODY_PT)
        for i, it in enumerate(rest):
            gi = group(g, f"Outcome {i + 2}")
            cx = x + i * (cw + gap)
            write(gi, cx, y, cw, 0.46, [(it["hero"], 1, True)], f"Outcome {i + 2} number", pt=pts, color=NAVY, floor=pts, anchor=MIDDLE)
            write(gi, cx, y + 0.48, cw, bot - y - 0.48, [(it["heading"], 1, True), (it["text"], 1, False)], f"Outcome {i + 2} text", color=INK,
                  floor=MIN_PT)


def draw(slide, content):
    ground(slide)
    drivers = content["drivers"][:6]
    n = len(drivers)
    step = (OUTER - R0) / (n - 1 + 0.82)
    T = step * 0.82
    radii = [R0 + (n - 1 - i) * step for i in range(n)]      # first driver is the outer band, named at the top
    for i, (r, d) in enumerate(zip(radii, drivers)):
        band(slide, i, n, r, T, d)
    core(slide, content["core"], R0 - (step - T) - 0.03)
    lo = CY + R0
    enabler(slide, content["enabler"], lo)
    destination(slide, content["dest"], lo, CY + OUTER)
    measures(slide, content["outcome"], TOP + 0.12, lo - 0.12)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d6p9", draw, CONTENT, "s7_d6p9.pptx", NOTES)
    make("s7_d6p9", draw, [ALT, ALT2], "s7_d6p9_alt.pptx", NOTES)
    make("s7_d6p9", draw, STRESS, "s7_d6p9_stress.pptx", NOTES)
