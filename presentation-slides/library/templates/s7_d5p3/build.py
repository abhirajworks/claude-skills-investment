"""Blank design template: nested share circles with an evidence ladder. Circles sit inside each other on one tangent point at the
foot, so each measure reads as part of the next. Leaders tie the circles to their callouts on the left, and one leader
climbs out of the outer circle and turns into the head of a ranked list on the right: the evidence for the outer number.
Form taken from a professional deck (size of the digital economy), made stronger: tonal circles, a real hero, a clean ranked ladder.
All words live in CONTENT; draw() holds layout only. Takes 2 or 3 circles and 6 to 11 bars.
Needs qkit.py in this folder. All editable PowerPoint, no pictures."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  box, group, make, named, plain, rule, tidy_footer, write)
from kit import RED, _width, lines_needed  # noqa: E402

ONE = "Example measure goes here in one line"
TWO = "Longer example measure goes here and runs on to a second line"


def bar(label, share, value="XX%", flag=False):
    return {"label": label, "share": share, "value": value, "flag": flag}


SHARES = [0.13, 0.17, 0.28, 0.36, 0.42, 0.51, 0.64, 0.73, 0.85, 0.90, 0.98]
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "lead": "Lead line on the three circles",
    "circles": [
        {"value": "XX%", "text": "Short line on what this outer measure counts, over two lines"},
        {"value": "XX%", "text": "Short line on what this middle measure counts, over two lines"},
        {"value": "XX%", "text": "Short line on what this inner measure counts, over two lines"},
    ],
    "ladder": {"value": "Up to XX%", "heading": "Ladder heading goes here", "from": "Lowest", "to": "Highest"},
    "bars": [bar(TWO if i in (1, 3, 5, 10) else ONE, s, flag=i < 2) for i, s in enumerate(SHARES)],
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           circles=CONTENT["circles"][:2], bars=[bar(TWO if i % 3 == 1 else ONE, s, flag=i == 0) for i, s in enumerate(SHARES[::2])])
ALT2 = dict(CONTENT, bars=[bar(TWO, s, flag=i == 0) for i, s in enumerate(SHARES[2:])])

LONGC = "A longer line on what this measure counts, run to three lines at the most"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              lead="A longer lead on the circles",
              circles=[{"value": "12.5%", "text": LONGC}, {"value": "12.5%", "text": LONGC}, {"value": "12.5%", "text": LONGC}],
              ladder={"value": "Rs 1,250 to 1,500 Cr", "heading": "A longer ladder heading goes here"},
              bars=[bar(TWO, s, "12.5%", i < 2) for i, s in enumerate(SHARES)])

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Lead line 32, on one line. Circle number 6. Callout text 75, three callouts. Ladder number 22, ladder heading 40.
Bar label: 60 over two lines with up to 11 bars; 80 with 9 or fewer. Bar value 6.
Keep the rows in rank order. Values sit in one column on the right margin.
Circles: the first is the outer one. Sizes are set for the look, not to scale; drag the inner circles and keep them on the foot point.
To change the counts, start from the alt file: slide 2 has 2 circles and 6 bars, slide 3 has 3 circles and 9 bars. The main file has 3 circles and 11 bars.
Each bar is one group with its label, track, fill and value, so copy or delete it and close the rows up."""

# grid, inches
R1 = 2.22                      # outer circle radius
CX = 4.24
FOOT = BOTTOM                 # all circles touch here
RATIO = [1.0, 0.53, 0.25]     # radius of each circle against the outer one
LAD_X = 6.72                  # ladder starts
LAB_W = 3.0
BAR_X = LAD_X + LAB_W + 0.12
HEAD_H = 0.5
TONES = [BLUE, PALE, NAVY]
INKS = [WHITE, NAVY, WHITE]
SIZES = [40, 22, H_PT]


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.04) * pt * 1.2 / 72 + 0.08


def circles(s, cs):
    n = len(cs)
    ratio = RATIO if n == 3 else [1.0, 0.42]
    sizes = SIZES if n == 3 else [40, 22]
    g = group(s, "Nested circles")
    geo = []
    for i, c in enumerate(cs):
        r = R1 * ratio[i]
        cy = FOOT - r
        named(box(g, CX - r, cy - r, 2 * r, 2 * r, fill=TONES[i], kind=MSO_SHAPE.OVAL), f"Circle {i + 1}")
        geo.append((r, cy))
    # each number sits in the part of its circle that the next circle leaves open
    for i, c in enumerate(cs):
        r, cy = geo[i]
        top = cy - r
        nxt = geo[i + 1][1] - geo[i + 1][0] if i + 1 < n else cy + r
        pt = sizes[i]
        while _width(c["value"], pt, True) > 2 * r * 0.72 and pt > H_PT:
            pt = {40: 22, 22: H_PT}[pt]
        h = pt * 1.25 / 72 + 0.14
        y = (top + nxt) / 2 - h / 2 + (0.1 if i == 0 else 0)
        write(g, CX - r, y, 2 * r, h, [(c["value"], 1, True)], f"Circle {i + 1} number", pt=pt, color=INKS[i], floor=pt, anchor=MIDDLE,
              align=PP_ALIGN.CENTER)
    return geo


def callouts(s, cs, geo):
    """Number and text on the left, a leader running into the circle's edge."""
    w = 1.68
    n = len(cs) - 1
    for i in range(len(cs)):
        role = f"Callout {i + 1}"
        g = group(s, role)
        r, cy = geo[i]
        ty = FOOT - (n - i + 1) * 1.14 + 0.04
        write(g, L, ty - 0.04, w, 0.48, [(cs[i]["value"], 1, True)], f"{role} number", pt=22, color=BLUE, floor=H_PT, anchor=MIDDLE)
        write(g, L, ty + 0.42, w, 0.68, [(cs[i]["text"], 1, False)], f"{role} text", color=INK, floor=MIN_PT)
        ly = ty + 0.21
        if i == 0:
            continue                      # the outer circle's dot belongs to the ladder leader, so this note needs no second leader
        ex = CX - (r * r - min(r * 0.86, abs(ly - cy)) ** 2) ** 0.5 + 0.12 if i else CX - (r * r - (ly - cy) ** 2) ** 0.5 + 0.2
        x0 = L + _width(cs[i]["value"], 22, True) + 0.14
        rule(g, x0, ly, ex, ly, f"{role} leader", color=NAVY, w=1.5)
        named(box(g, ex - 0.06, ly - 0.06, 0.12, 0.12, fill=NAVY, line=WHITE, lw=0.75, kind=MSO_SHAPE.OVAL), f"{role} leader dot")


def ladder(s, c, bars, geo):
    role = "Ladder"
    g = group(s, f"{role} head")
    ld = c["ladder"]
    hy = TOP + 0.04
    # the leader climbs out of the outer circle and turns into the head of the ladder
    r, cy = geo[0]
    ly = hy + HEAD_H / 2 - 0.04
    dy = cy - r + 0.34
    rule(g, CX, dy, CX, ly, f"{role} leader rise", color=NAVY, w=1.5)
    rule(g, CX, ly, LAD_X - 0.08, ly, f"{role} leader run", color=NAVY, w=1.5)
    named(box(g, CX - 0.07, dy - 0.07, 0.14, 0.14, fill=NAVY, line=WHITE, lw=0.75, kind=MSO_SHAPE.OVAL), f"{role} leader dot")
    vw = min(_width(ld["value"], 22, True) + 0.14, R_ - LAD_X - 1.8)
    write(g, LAD_X, hy - 0.04, vw, HEAD_H, [(ld["value"], 1, True)], f"{role} number", pt=22, color=NAVY, floor=H_PT, anchor=MIDDLE)
    write(g, LAD_X + vw + 0.08, hy - 0.04, R_ - LAD_X - vw - 0.08, HEAD_H, [(ld["heading"], 1, False)], f"{role} heading", pt=H_PT, color=INK,
          floor=MIN_PT, anchor=MIDDLE)
    y0 = hy + HEAD_H + 0.04
    rule(g, LAD_X, y0 - 0.03, R_, y0 - 0.03, f"{role} rule", color=NAVY, w=1.5)
    n = len(bars)
    pitch = (BOTTOM - 0.14 - y0) / n
    vw = 1.0                              # one value column on the right margin; no bars
    for i, b in enumerate(bars):
        rr = f"Row {i + 1}"
        gb = group(s, rr)
        y = y0 + i * pitch
        write(gb, LAD_X, y - 0.02, R_ - LAD_X - vw - 0.1, pitch + 0.04, [(b["label"], 1, False)], f"{rr} label", color=INK, floor=MIN_PT, anchor=MIDDLE)
        write(gb, R_ - vw, y, vw, pitch, [(b["value"], 1, True)], f"{rr} value", color=NAVY, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
        if i < n - 1:
            rule(gb, LAD_X, y + pitch, R_, y + pitch, f"{rr} rule", color=PALE, w=0.75)


def draw(slide, content):
    named(box(slide, 0, TOP - 0.02, 13.333, BOTTOM - TOP + 0.06, fill=WHITE), "Content backdrop")
    write(slide, L, TOP + 0.02, CX - L - 0.2, 0.4, [(content["lead"], 1, True)], "Lead line", pt=H_PT, color=NAVY, floor=MIN_PT)
    cs = content["circles"][:3]
    geo = circles(slide, cs)
    callouts(slide, cs, geo)
    ladder(slide, content, content["bars"][:11], geo)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d5p3", draw, CONTENT, "s7_d5p3.pptx", NOTES)
    make("s7_d5p3", draw, [ALT, ALT2], "s7_d5p3_alt.pptx", NOTES)
    make("s7_d5p3", draw, STRESS, "s7_d5p3_stress.pptx", NOTES)
