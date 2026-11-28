"""Blank design template: temple. A classical temple is drawn on the left half of the page: a pediment over a cornice band,
fluted columns with a capital and a base, and a plinth of two steps under them all, the lower step the wider. Each column
carries its name turned along the shaft and a lettered disc at its head. The right half reads the letters back as detail
blocks: heading, points, a figure and the owner, divided by hairline rules. The lead column is the deepest in tone.
Form taken from a professional deck and made richer. All words live in CONTENT; draw() holds layout only.
Needs qkit.py and b7a_kit.py in this folder. All editable PowerPoint, no pictures. Each pillar is one named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PP_ALIGN, R_, TOP,
                  WHITE, bold_leads, box, bullets, group, make, named, plain, poly, rule, tidy_footer, write)
from b7a_kit import clean_page
from qkit import MSO_ANCHOR
from kit import Pt, lines_needed  # noqa: E402

PTS = ["Short supporting point goes here, in two lines", "Short point on what must change", "Short point on what follows from it"]


def pillar(head, pts=PTS):
    return {"heading": head, "lead": "Detail heading here", "points": pts, "owner": "Owner | Name of who leads", "figure": "XX%", "fig_label": "Short label on it"}


DETAIL_HEAD = "What each pillar asks of us"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "roof": "Roof statement says what the pillars hold up",
    "detail_head": DETAIL_HEAD,
    "lead": 1,
    "pillars": [pillar("Pillar heading one"), pillar("Pillar heading two"), pillar("Pillar heading three")],
    "base": "Foundation heading says what every pillar stands on",
    "ground": "Second statement says who keeps the whole structure together, in one full line of words",
}
ALT = dict(CONTENT, lead=0, pillars=[pillar("Pillar heading one"), pillar("Pillar heading two")])
ALT2 = dict(CONTENT, lead=-1, pillars=[pillar(f"Pillar heading {w}", ["Short point goes here", "Short point on who acts", "Short point on what follows"]) for w in ("one", "two", "three", "four")])
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              roof="A longer roof statement says what the pillars hold up",
              detail_head="A longer heading on what each pillar asks of us",
              pillars=[dict(pillar("A longer pillar heading", ["A longer supporting point goes here, in up to two full lines of words", "A longer point on what must change and who is to do it", "A longer point on what follows from it in time"]), lead="A longer detail heading", owner="Owner | A longer name of who leads") for _ in range(3)],
              base="A longer foundation heading says what every pillar stands on",
              ground="A longer second statement says who keeps the whole structure together, and runs on to the very end")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Roof statement 50, over the temple. Detail heading 40, over the right column. Pillar heading 28, turned along the shaft. Detail heading 22, one line. Point 60, up to 3 a pillar. Owner line 30, with bold lead words before the bar. Figure 8 and figure label 20, on the right of each detail block. Foundation 60, on the upper step. Second statement 95, under the temple.
Set lead to the number of the pillar that matters most, from 0: its shaft is deepest in tone and its letter disc is solid. Set it to -1 for equal pillars.
Letters run by themselves, and the same letter marks the column and its detail block. Each pillar is one group: its capital, shaft, flutes, base and name move together.
To change counts, start from the alt file: slide 2 has 2 pillars; slide 3 has 4. The main file has 3."""

ROOF_H = 0.70      # the pediment
CORN_H = 0.14      # the cornice band under it
CAP_H = 0.18       # the capital block at the head of a column
BASE_H = 0.16      # the base block at its foot
STEP1_H = 0.44     # the upper step of the plinth, which carries the foundation line
STEP2_H = 0.26     # the lower step, always the wider
HEAD_H = 0.60
FLARE = 0.13
LETTER = 0.36
LW = 5.90          # width of the left half, which holds the temple


def turn(sh):
    """Stand a text box on end, reading up the page. The box is laid out flat, then the shape itself is turned."""
    sh.rotation = 270
    return sh


def draw(s, c):
    clean_page(s)
    ps = c["pillars"][:4]
    n = len(ps)
    lead = c.get("lead", -1)
    x1 = L + LW
    rx = x1 + 0.46

    g = group(s, "Headings")
    write(g, L, TOP, LW, HEAD_H, [(c["roof"], 1, True)], "Roof statement", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    rule(g, L, TOP + HEAD_H, x1, TOP + HEAD_H, "Roof rule", color=NAVY, w=2.0)
    write(g, rx, TOP, R_ - rx, HEAD_H, [(c.get("detail_head", DETAIL_HEAD), 1, True)], "Detail column heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    rule(g, rx, TOP + HEAD_H, R_, TOP + HEAD_H, "Detail column rule", color=NAVY, w=2.0)

    # ---- the temple, built from the ground up so every course sits on the one below
    ty = TOP + HEAD_H + 0.26
    ground_y = BOTTOM - 0.50
    s2_bot = ground_y - 0.14
    s1_bot = s2_bot - STEP2_H
    base_bot = s1_bot - STEP1_H
    shaft_bot = base_bot - BASE_H
    shaft_top = ty + ROOF_H + CORN_H + CAP_H
    cxm = L + LW / 2
    Wt = 5.00
    tx0, tx1 = cxm - Wt / 2, cxm + Wt / 2

    g = group(s, "Temple")
    poly(g, [(tx0, ty + ROOF_H), (cxm, ty), (tx1, ty + ROOF_H)], MID, "Pediment")
    named(box(g, tx0 - 0.08, ty + ROOF_H, Wt + 0.16, CORN_H, fill=NAVY), "Cornice band")

    cw = min(0.72, Wt / n - 0.52)
    for i, p in enumerate(ps):
        cx = tx0 + Wt * (i + 0.5) / n
        x = cx - cw / 2
        gg = group(s, f"Pillar {i + 1}")
        named(box(gg, x - FLARE, shaft_top - CAP_H, cw + 2 * FLARE, CAP_H, fill=NAVY), f"Pillar {i + 1} capital")
        named(box(gg, x, shaft_top, cw, shaft_bot - shaft_top, fill=NAVY if i == lead else BLUE), f"Pillar {i + 1} shaft")
        for k in (-1, 1):             # flutes: thin pale lines down the shaft, clear of the turned name
            fx = cx + k * cw * 0.30
            rule(gg, fx, shaft_top + 0.10, fx, shaft_bot - 0.10, f"Pillar {i + 1} flute {k + 2}", color=PALE, w=1.0)
        named(box(gg, x - FLARE, shaft_bot, cw + 2 * FLARE, BASE_H, fill=NAVY), f"Pillar {i + 1} base")
        lh, lw_ = cw - 0.08, shaft_bot - shaft_top - 0.66
        cyc = (shaft_top + 0.46 + shaft_bot) / 2        # the turned name is centred on the shaft below the disc
        turn(write(gg, cx - lw_ / 2, cyc - lh / 2, lw_, lh, [(p["heading"], 1, True)], f"Pillar {i + 1} heading",
                   pt=H_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER))
        solid = i == lead
        named(box(gg, cx - LETTER / 2, shaft_top + 0.04, LETTER, LETTER, fill=NAVY if solid else WHITE, line=WHITE if solid else NAVY, lw=1.5,
                  kind=MSO_SHAPE.OVAL, paras=[("abcd"[i], 1, False)], pt=BODY_PT, color=WHITE if solid else NAVY, inset=0.0), f"Pillar {i + 1} letter")

    g = group(s, "Plinth")
    named(box(g, tx0 - 0.16, base_bot, Wt + 0.32, STEP1_H, fill=BLUE), "Plinth upper step")
    write(g, tx0, base_bot + 0.04, Wt, STEP1_H - 0.08, [(c["base"], 1, False)], "Foundation heading", pt=H_PT, color=WHITE,
          floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    named(box(g, tx0 - 0.44, s1_bot, Wt + 0.88, STEP2_H, fill=PALE), "Plinth lower step")
    write(g, L, ground_y, LW, 0.50, [(c["ground"], 1, False)], "Second statement", color=INK, floor=MIN_PT,
          anchor=MIDDLE, align=PP_ALIGN.CENTER)

    # ---- the right column: one block a pillar, read back by its letter
    by = TOP + HEAD_H + 0.32
    bh = (BOTTOM - 0.10 - by) / n
    GUT = 1.30         # the left gutter of a block: its letter, then its figure
    tight = n >= 4     # with four blocks there is no room for a figure or an owner line
    for i, p in enumerate(ps):
        y = by + i * bh
        gg = group(s, f"Detail {i + 1}")
        if i:
            rule(gg, rx, y - 0.06, R_, y - 0.06, f"Detail {i + 1} rule", color=PALE, w=1.0)
        named(box(gg, rx, y + 0.01, LETTER, LETTER, fill=NAVY, kind=MSO_SHAPE.OVAL, paras=[("abcd"[i], 1, False)],
                  pt=BODY_PT, color=WHITE, inset=0.0), f"Detail {i + 1} letter")
        hx = rx + GUT + 0.16
        tw = R_ - hx
        write(gg, hx, y, tw, 0.34, [(p["lead"], 1, True)], f"Detail {i + 1} heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
        if p.get("figure") and not tight:
            write(gg, rx, y + 0.44, GUT, 0.44, [(p["figure"], 1, False)], f"Detail {i + 1} figure", pt=28,
                  color=BLUE, floor=H_PT, anchor=MSO_ANCHOR.BOTTOM)
            write(gg, rx, y + 0.90, GUT, 0.44, [(p["fig_label"], 1, False)], f"Detail {i + 1} figure label", color=MID, floor=MIN_PT)
        ph = sum(lines_needed(q, BODY_PT, False, tw - 0.24) for q in p["points"]) * BODY_PT * 1.22 / 72 + 0.05 * len(p["points"]) + 0.04
        ph = min(ph, bh - 0.34 - (0.44 if not tight else 0.08))
        tb = write(gg, hx, y + 0.34, tw, ph, [(q, 1, False) for q in p["points"]], f"Detail {i + 1} points", color=INK, floor=MIN_PT)
        bullets(tb, BLUE)
        for q in tb.text_frame.paragraphs:
            q.space_after = Pt(2)
        if not tight:                      # one owner baseline at the foot of every block
            oy = y + bh - 0.38
            rule(gg, hx, oy, R_, oy, f"Detail {i + 1} owner rule", color=PALE, w=1.0)
            ob = write(gg, hx, oy + 0.04, R_ - hx, 0.30, [(plain(p["owner"]), 1, False)], f"Detail {i + 1} owner", color=BLUE, floor=MIN_PT, anchor=MIDDLE)
            bold_leads(ob, [p["owner"]])
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d2p36", draw, CONTENT, "s7_d2p36.pptx", NOTES)
    make("s7_d2p36", draw, [ALT, ALT2], "s7_d2p36_alt.pptx", NOTES)
    make("s7_d2p36", draw, STRESS, "s7_d2p36_stress.pptx", NOTES)
