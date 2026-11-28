"""Blank design template: three options judged on the same rows, with one recommended. Options run across as numbered columns; rows run
down: what it is, reasons for (plus marks), reasons against (minus marks), then criteria rated on a three-step meter with a word. The recommended
column is the hero: wider, on a pale field inside a dashed frame that stands proud of the table, with a navy head and a tag.
Form taken from a professional deck page, and made clearer. All words live in CONTENT; draw() holds layout only.
Takes 2 to 4 options, 2 to 4 text rows and 2 to 4 rated rows. Needs qkit.py in this folder. All editable, no pictures.
Each row is one named group with its label, cells and rule; each column head is one group."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, TOPA, WHITE,
                  bold_leads, box, group, make, named, plain, rule, tidy_footer, write)
from kit import lines_needed  # noqa: E402
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

CTR = PP_ALIGN.CENTER
P1 = "Lead words | of this point run to two lines at this width, with what it means for the sale"
P2 = "Lead words | of a shorter point go here"
PLUS = "Lead words | of the reason for this option, in one or two lines"
MINUS = "Lead words | of the reason against this option, in one or two lines"


def opt(name):
    return {"name": name}


def trow(label, kind, cells):
    return {"label": label, "kind": kind, "cells": cells}


def rate(label, vals):
    return {"label": label, "kind": "rate", "cells": vals}


ROWS = [
    trow("Row heading one", "dot", [[P1, P2], [P1, P2], [P1, P1]]),
    trow("Reasons for", "plus", [[PLUS, P2], [PLUS, P2], [PLUS, P2]]),
    trow("Reasons against", "minus", [[MINUS, P2], [MINUS, P2], [MINUS, P2, P2]]),
    rate("Criterion one", [3, 2, 1]),
    rate("Criterion two", [3, 2, 1]),
    rate("Criterion three", ["Depends on the buyer", 2, 3]),
]

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "options": [opt("Option one"), opt("Option two"), opt("Option three")],
    "lead": 1,
    "tag": "Our recommendation",
    "scale": ["None", "Low", "Medium", "High"],
    "rows": ROWS,
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           options=CONTENT["options"][:2], lead=0,
           rows=[dict(r, cells=r["cells"][:2]) for r in ROWS])
ALT2 = dict(CONTENT, options=CONTENT["options"] + [opt("Option four")], lead=2,
            rows=[trow("Row heading one", "dot", [[P2, P2]] * 4), trow("Reasons for", "plus", [[PLUS, P2, P2]] * 4),
                  trow("Reasons against", "minus", [[MINUS, P2]] * 4), rate("Criterion one", [3, 2, 1, 2]), rate("Criterion two", [1, 2, 3, 2])])

LP = "Lead words | of a longer point on this option run on to say what it means for the sale and when"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "options": [opt("A longer option name one"), opt("A longer option name two"), opt("A longer option name three")],
    "lead": 1,
    "tag": "Our recommendation here",
    "scale": ["None", "Low", "Medium", "High"],
    "rows": [trow("A longer row heading", "dot", [[LP, LP]] * 3), trow("A longer reasons for", "plus", [[LP, LP, P2]] * 3),
             trow("A longer reasons against", "minus", [[LP, LP]] * 3), rate("A longer criterion name", [3, 2, 1]), rate("A longer criterion name", [3, 2, 1]),
             rate("A longer criterion name", ["Depends on the buyer", 2, 3])],
}


PHRASES = ["Price agreed", "Cash at close", "Stake held", "Vote needed", "Approvals sought", "Fee waived", "Date fixed", "Board backs",
           "Dividend kept", "Funding set", "Exit right", "Risk shared", "Scope limited", "Control kept", "Terms firm", "Buyer pays",
           "Staff retained", "Timing set", "Value held", "Costs capped", "Debt refinanced", "Lock-up agreed", "Rights kept", "Review done"]


def real_leads(node, k=[0]):
    """Placeholder lead words become short real-sounding phrases, each one different."""
    if isinstance(node, dict):
        return {a: real_leads(b, k) for a, b in node.items()}
    if isinstance(node, list):
        return [real_leads(b, k) for b in node]
    if isinstance(node, str) and node.startswith("Lead words | "):
        k[0] += 1
        return PHRASES[(k[0] - 1) % len(PHRASES)] + " | " + node[len("Lead words | "):]
    return node

CONTENT = real_leads(CONTENT)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Option name 26. Tag 24. Row label 26. Points 85 each, up to 4 a cell, in the hero column up to 100.
Rated rows take a number from 0 to 3, shown as a three-step meter with its word from scale, or a short text of 24 in its place.
Set lead to the column of the recommended option, from 0: it gets the pale field, dashed frame, navy head and tag. Leave it empty for no recommendation.
Row kinds: dot for plain points, plus for reasons for, minus for reasons against, rate for rated rows.
To change the count, start from the alt file: slide 2 has 2 options, slide 3 has 4 options. The main file has 3.
Each row is one group, so copy or delete a row and close up the gap. Rows share out the height by their text."""

LAB_W = 1.88
HEAD_H = 0.58
TAG_H = 0.30
PROUD = 0.08           # the frame stands proud of the table
RATE_H = 0.40
PAD = 0.14


def clear_art(slide):
    """A white field behind the content, under every other shape, so the template's pale art stays out of the content area."""
    sh = named(box(slide, 0, 0.98, 13.33, 6.52, fill=WHITE), "Content field")
    tree = slide.shapes._spTree
    tree.remove(sh._element)
    tree.insert(2, sh._element)


def marks(tb, kind):
    """Hanging marks: a square dot, a plus or a minus, in blue."""
    ch = {"dot": "▪", "plus": "+", "minus": "–"}[kind]
    for p in tb.text_frame.paragraphs:
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(Inches(0.17)))
        pPr.set("indent", str(-Inches(0.17)))
        c = pPr.makeelement(qn("a:buClr"), {})
        c.append(c.makeelement(qn("a:srgbClr"), {"val": BLUE}))
        pPr.append(c)
        pPr.append(pPr.makeelement(qn("a:buChar"), {"char": ch}))
        p.space_after = Pt(2.5)


def need(points, w):
    return sum(lines_needed(plain(t), BODY_PT, False, w - 0.2) * BODY_PT * 1.2 / 72 + 0.04 for t in points)


def draw(slide, c):
    clear_art(slide)
    opts = c["options"][:4]
    n = len(opts)
    lead = c.get("lead")
    x0 = L + LAB_W + 0.12
    room = R_ - x0 - 0.1
    wide = 1.22 if lead is not None else 1.0
    unit = room / (n - 1 + wide)
    ws = [unit * wide if i == lead else unit for i in range(n)]
    xs = [x0 + sum(ws[:i]) + (0.1 if lead is not None and i > lead else 0) for i in range(n)]
    head_y = TOP + (TAG_H - 0.04 if lead is not None else 0)
    body_top = head_y + HEAD_H
    rows = c["rows"]
    # the hero field goes down first, behind everything
    end = BOTTOM
    if lead is not None:
        fx, fw = xs[lead] - PROUD, ws[lead] + PROUD * 2 - 0.04
        named(box(slide, fx, head_y - 0.02, fw, end - head_y + 0.02, fill=PALEST, line=NAVY, lw=1.0, dash=True), "Recommended frame")
        tg = group(slide, "Recommended tag")
        named(box(tg, fx, TOP - 0.02, fw, TAG_H, fill=NAVY), "Tag fill")
        write(tg, fx, TOP - 0.02, fw, TAG_H, [(c["tag"], 1, True)], "Tag text", color=WHITE, floor=MIN_PT, anchor=MIDDLE, align=CTR)
    # column heads
    for i, o in enumerate(opts):
        g = group(slide, f"Option {i + 1} head")
        hero = i == lead
        d = 0.38
        named(box(g, xs[i] + 0.04, head_y + (HEAD_H - d) / 2 - 0.02, d, d, fill=NAVY if hero else BLUE, kind=MSO_SHAPE.OVAL, paras=[(str(i + 1), 1, True)], pt=BODY_PT,
                  color=WHITE, inset=0.0, floor=BODY_PT), f"Option {i + 1} number")
        write(g, xs[i] + d + 0.14, head_y, ws[i] - d - 0.24, HEAD_H - 0.04, [(o["name"], 1, True)], f"Option {i + 1} name", pt=21 if hero else H_PT, color=NAVY,
              floor=BODY_PT, anchor=MIDDLE)
    rule(slide, L, body_top, R_, body_top, "Head rule", color=NAVY, w=1.5)
    # row heights share out the room by their text
    text = [r for r in rows if r["kind"] != "rate"]
    rate_n = len(rows) - len(text)
    needs = [max(need(pts, ws[i]) for i, pts in enumerate(r["cells"][:n])) + 2 * 0.07 for r in text]
    room_h = end - body_top - rate_n * RATE_H - 0.04
    extra = (room_h - sum(needs)) / max(1, len(text))
    hs = iter([h + extra for h in needs])
    y = body_top
    for ri, r in enumerate(rows):
        role = f"Row {ri + 1}"
        g = group(slide, role)
        rated = r["kind"] == "rate"
        h = RATE_H if rated else next(hs)
        write(g, L, y + 0.03, LAB_W - 0.06, h - 0.06, [(r["label"], 1, True)], f"{role} label", pt=BODY_PT if rated else H_PT, color=NAVY, floor=MIN_PT,
              anchor=MIDDLE if rated else TOPA)
        for i, cell in enumerate(r["cells"][:n]):
            x, w = xs[i], ws[i]
            if rated:
                if isinstance(cell, str):
                    mx = x + (w - 0.1 - (3 * 0.5 + 2 * 0.05 + 0.1 + 0.72)) / 2      # starts on the meter's left edge
                    write(g, mx, y, w - 0.1 - (mx - x), h, [(cell, 1, False)], f"{role} cell {i + 1}", color=INK, floor=MIN_PT, anchor=MIDDLE)
                else:
                    seg, gp = 0.5, 0.05         # a three-step meter with its word: the row reads as a verdict
                    total = 3 * seg + 2 * gp + 0.1 + 0.72
                    sx = x + (w - 0.1 - total) / 2
                    bh = 0.2
                    for j in range(3):
                        kind = MSO_SHAPE.PENTAGON
                        sh = named(box(g, sx + j * (seg + gp), y + (h - bh) / 2, seg, bh, fill=(NAVY if i == lead else BLUE) if j < cell else PALE, kind=kind),
                                   f"{role} cell {i + 1} step {j + 1}")
                        sh.adjustments[0] = 0.35
                    write(g, sx + 3 * seg + 2 * gp + 0.1, y, 0.76, h, [(c["scale"][cell], 1, False)], f"{role} cell {i + 1} word", color=NAVY if i == lead else INK,
                          floor=MIN_PT, anchor=MIDDLE)
            else:
                tb = write(g, x + 0.02, y + 0.07, w - 0.16, h - 0.1, [(plain(t), 1, False) for t in cell], f"{role} cell {i + 1}", color=INK, floor=MIN_PT)
                bold_leads(tb, cell)
                marks(tb, r["kind"])
        if ri < len(rows) - 1:
            rule(g, L, y + h, R_, y + h, f"{role} rule", color=PALE, w=0.75)
        y += h
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d14p23", draw, CONTENT, "s7_d14p23.pptx", NOTES)
    make("s7_d14p23", draw, [ALT, ALT2], "s7_d14p23_alt.pptx", NOTES)
    make("s7_d14p23", draw, STRESS, "s7_d14p23_stress.pptx", NOTES)
