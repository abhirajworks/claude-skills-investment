"""Blank design template: then and now, faced across a centre axis. A thin vertical axis runs down the page. Each row is a pair of capsules that
face each other across the axis: the old one fades from near white to pale as it comes in, the new one deepens from mid blue to navy as it goes out,
so tone rises left to right and the page reads as a shift, not a table. An icon disc sits over the outer end of each capsule, half on and half off.
The dimension that changes sits on the axis itself, on a white chip, so the axis reads as a spine. Two large period heads face each other over the axis.
Form taken from a professional deck (then against now, paired icon rows across a centre), made better: the busy photo field is gone, the rows are capsules with
open ends instead of a solid grid, each pair names its dimension on the axis, and tone carries the change.
All words live in CONTENT; draw() holds layout only. Takes 4 to 8 rows. Needs qkit.py in this folder. All editable PowerPoint."""
from pptx.enum.text import MSO_ANCHOR
from pptx.oxml.ns import qn
BOTTOMA = MSO_ANCHOR.BOTTOM
from qkit import (MID, BLUE, BODY_PT, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, group, make, mark, named, plain, rgb, rule, tidy_footer, write)

OLD = "Work was manual | short line on the old way"
NEW = "Work is digital | short line on the new way of working"
ICONS = [("package", "cloud"), ("factory", "globe"), ("hammer", "lightbulb"), ("truck", "wifi"), ("building-2", "store"),
         ("banknote", "share-2"), ("hourglass", "zap"), ("arrow-right", "repeat")]


DM = ["What moves", "Who takes part", "What it needs", "What carries it", "Who drives it", "How it is paid", "How ideas move", "Which way"]
OL = ["Goods moved", "Few markets", "Labour heavy", "Roads and ports", "Large firms led", "Paid deals", "Ideas spread slowly", "One way flow"]
NW = ["Data moves", "Many markets", "Know-how led", "Networks matter", "Small firms join", "Free exchange", "Ideas spread fast", "Two way flow"]


def rows(n, old=OLD, new=NEW, dim="Dimension {}"):
    words = ["one", "two", "three", "four", "five", "six", "seven", "eight"]
    return [{"dimension": (DM[i] if dim == "Dimension {}" else dim.format(words[i])), "old": old.replace("Work was manual", OL[i]), "new": new.replace("Work is digital", NW[i]), "old_icon": ICONS[i][0], "new_icon": ICONS[i][1]} for i in range(n)]


HEADS = {"old": {"heading": "Then", "text": "Short line on the old period"}, "new": {"heading": "Now", "text": "Short line on the new period"},
         "centre": "What changes"}
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "heads": HEADS,
    "rows": rows(8),
    "close": "What it means for the business: | short closing line on what the shift asks of it, in one full line",
}
ALT = dict(CONTENT, rows=rows(4), title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit")
ALT2 = dict(CONTENT, rows=rows(6, "Lead words | short line on the old way", "Lead words | short line on the new way"))
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "heads": {"old": {"heading": "Then, to FY2015", "text": "A longer line on the old period and its basis"},
              "new": {"heading": "Now, FY2016 on", "text": "A longer line on the new period and its basis"}, "centre": "What changes"},
    "rows": rows(8, "Lead words | a longer line on the old way of working, in detail", "Lead words | a longer line on the new way of working, in detail",
                 "Longer dim {}"),
    "close": "What it means: | a longer closing line on what the shift asks of the business, its owners and its plan, in one line",
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Period heading 18, period line 46. Dimension name on the axis 20. Old and new text 60 each with up to 6 rows, 48 with 7 or 8 rows. Closing line 110.
Each row is one group: the two capsules, the two icon discs, the two texts and the dimension chip on the axis. Copy a row group to add one, delete it to remove one, then close up the gaps and stretch the axis rule to the new last row.
The page sits on white. The axis is the thin vertical rule down the middle. Tone rises from left to right: the old capsule fades in from near white, the new capsule deepens to navy. Bold lead words: select the first words and bold them.
Start from the alt file for other counts: slide 2 has 4 rows, slide 3 has 6. The main file has 8."""

FIELD_BOT = 6.88                           # clear of the source line
CXM = (L + R_) / 2                         # the axis
CW = 1.58                                  # the open channel the axis runs down
AXL, AXR = CXM - CW / 2, CXM + CW / 2
BW = 11.40                                 # the block is narrower than the page, so white frames it
BX0, BX1 = CXM - BW / 2, CXM + BW / 2
OLD_IN, OLD_OUT = PALEST, PALE             # the old capsule fades in from near white
NEW_IN, NEW_OUT = MID, NAVY                # the new capsule deepens as it goes out
HEAD_H = 0.60
ROW_Y0, ROW_Y1 = 2.26, 6.14
CLOSE_H = 0.46
DISC = 0.46
PAD = 0.18


def grad(sh, a, b, angle=0):
    """Two stop linear fill across the shape, so the row changes tone instead of sitting in cells."""
    sh.fill.gradient()
    gl = sh._element.spPr.find(qn("a:gradFill")).find(qn("a:gsLst"))
    for gs in list(gl)[2:]:
        gl.remove(gs)
    st = sh.fill.gradient_stops
    st[0].position, st[1].position = 0.0, 1.0
    st[0].color.rgb, st[1].color.rgb = rgb(a), rgb(b)
    sh.fill.gradient_angle = angle
    return sh


def capsule(g, x, y, w, h, a, b, name, line=None):
    sh = box(g, x, y, w, h, fill=a, line=line, lw=0.75, kind=MSO_SHAPE.ROUNDED_RECTANGLE)
    try:
        sh.adjustments[0] = 0.5
    except Exception:
        pass
    grad(sh, a, b)
    return named(sh, name)


def heads(s, h):
    """Two large period heads that face each other across the axis, with the axis label between them."""
    g = group(s, "Period heads")
    y = TOP + 0.16
    write(g, BX0, y, AXL - BX0 - 0.14, HEAD_H, [(h["old"]["heading"], 1, True)], "Old heading", pt=28, color=MID, floor=28,
          anchor=BOTTOMA, align=PP_ALIGN.CENTER)
    write(g, AXR + 0.14, y, BX1 - AXR - 0.14, HEAD_H, [(h["new"]["heading"], 1, True)], "New heading", pt=28, color=NAVY, floor=28,
          anchor=BOTTOMA, align=PP_ALIGN.CENTER)
    write(g, BX0, y + HEAD_H + 0.04, AXL - BX0 - 0.14, 0.28, [(h["old"]["text"], 1, False)], "Old line", pt=BODY_PT, color=INK,
          floor=BODY_PT, align=PP_ALIGN.CENTER)
    write(g, AXR + 0.14, y + HEAD_H + 0.04, BX1 - AXR - 0.14, 0.28, [(h["new"]["text"], 1, False)], "New line", pt=BODY_PT, color=INK,
          floor=BODY_PT, align=PP_ALIGN.CENTER)
    write(g, AXL, y + HEAD_H + 0.04, CW, 0.28, [(h["centre"], 1, False)], "Axis label", pt=MIN_PT, color=MID, floor=MIN_PT,
          align=PP_ALIGN.CENTER)


def axis(s, n):
    g = group(s, "Axis")
    rule(g, CXM, ROW_Y0 - 0.14, CXM, ROW_Y1 + 0.10, "Axis rule", color=MID, w=1.0)
    named(box(g, CXM - 0.035, ROW_Y0 - 0.20, 0.07, 0.07, fill=MID, kind=MSO_SHAPE.OVAL), "Axis top dot")
    named(box(g, CXM - 0.035, ROW_Y1 + 0.09, 0.07, 0.07, fill=NAVY, kind=MSO_SHAPE.OVAL), "Axis foot dot")


def one_row(s, i, r, y, h):
    """One pair of capsules facing each other across the axis, an icon disc over each outer end."""
    role = f"Row {i + 1}"
    g = group(s, role)
    bh = min(h - 0.12, 0.62)
    by = y + (h - bh) / 2
    d = min(DISC, bh + 0.12)
    dy = by + (bh - d) / 2
    cl0, cl1 = BX0 + d + 0.13, AXL - 0.10               # the old capsule, between its end disc and the axis
    cr0, cr1 = AXR + 0.10, BX1 - d - 0.13               # the new capsule, between the axis and its end disc
    capsule(g, cl0, by, cl1 - cl0, bh, OLD_IN, OLD_OUT, f"{role} old capsule", line=MID)
    capsule(g, cr0, by, cr1 - cr0, bh, NEW_IN, NEW_OUT, f"{role} new capsule")
    named(box(g, BX0, dy, d, d, fill=PALE, kind=MSO_SHAPE.OVAL), f"{role} old disc")
    mark(g, r["old_icon"], BX0 + d * 0.22, dy + d * 0.22, d * 0.56, NAVY, f"{role} old icon", 1.5)
    named(box(g, BX1 - d, dy, d, d, fill=NAVY, kind=MSO_SHAPE.OVAL), f"{role} new disc")
    mark(g, r["new_icon"], BX1 - d + d * 0.22, dy + d * 0.22, d * 0.56, WHITE, f"{role} new icon", 1.7)
    write(g, cl0 + PAD, by, cl1 - cl0 - 2 * PAD, bh, [(plain(r["old"]), 1, False)], f"{role} old text", pt=BODY_PT, color=INK,
          floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
    tb = write(g, cr0 + PAD, by, cr1 - cr0 - 2 * PAD, bh, [(plain(r["new"]), 1, False)], f"{role} new text",
               pt=BODY_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    bold_leads(tb, [r["new"]])
    cw = CW - 0.16
    named(box(g, CXM - cw / 2, by + 0.02, cw, bh - 0.04, fill=WHITE), f"{role} axis chip")
    write(g, CXM - cw / 2, by, cw, bh, [(r["dimension"], 1, False)], f"{role} dimension", pt=MIN_PT, color=NAVY, floor=MIN_PT,
          align=PP_ALIGN.CENTER, anchor=MIDDLE)


def close(s, t):
    g = group(s, "Closing line")
    y = FIELD_BOT - 0.12 - CLOSE_H
    named(box(g, BX0 - 0.17, y + 0.04, 0.07, CLOSE_H - 0.08, fill=NAVY), "Closing bar")
    tb = write(g, BX0 + 0.05, y, BX1 - BX0, CLOSE_H, [(plain(t), 1, False)], "Closing text", pt=BODY_PT, color=INK, floor=MIN_PT,
               anchor=MIDDLE)
    bold_leads(tb, [t])


def draw(slide, content):
    heads(slide, content["heads"])
    rs = content["rows"][:8]
    n = len(rs)
    axis(slide, n)
    h = (ROW_Y1 - ROW_Y0) / n
    for i, r in enumerate(rs):
        one_row(slide, i, r, ROW_Y0 + i * h, h)
    close(slide, content["close"])
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d6p5", draw, CONTENT, "s7_d6p5.pptx", NOTES)
    make("s7_d6p5", draw, [ALT, ALT2], "s7_d6p5_alt.pptx", NOTES)
    make("s7_d6p5", draw, STRESS, "s7_d6p5_stress.pptx", NOTES)
