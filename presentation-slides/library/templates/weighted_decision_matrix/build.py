"""Blank design template: options scored on weighted criteria, where the weighted total picks one.
Width is weight: each criterion owns a slot across the page as wide as its weight, so the ruler at the top is the weight
bar and the heaviest test is the widest slot. Fill is score: in each option's row, every slot fills from the left as far
as the option scored on that test, along a thin baseline with a tick at full score, with the score at the fill's end. So
the row's filled ink is its weighted total, and the eye can see which option fills the page and which tests it loses on.
The total sits at the end of each row over a stacked bar of the points each test adds, made from the data. The highest
total is the pick and is the one thing lit in the accent colour. When the top two totals tie, nothing is lit and both
carry the tie word. Two plain lines under a thin rule say why it wins and what would change the pick.
Form idea from consulting decision matrices, recast so weights and scores are drawn, not tabled. No words, numbers or art
copied. All words live in CONTENT, and draw() holds layout only. Takes 3 to 6 criteria and 2 to 5 options.
Needs the shared kits (qkit, kit) from the tool's kits folder. All editable PowerPoint, no pictures."""
from qkit import (BLUE, INK, L, MID, MIDDLE, NAVY, PALE, PALEST, PP_ALIGN, R_, WHITE, bold_leads, box, make, named,
                  plain, rule, tidy_footer, write)
from kit import MSO_SHAPE, RED, STATE, _width, lines_needed  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
OPT = "Short line on what this option is and what it would cost"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "ruler_head": "Each criterion is as wide as its weight",
    "total_head": "Weighted score, out of 100",
    "scale": 5,
    "pick_word": "the pick",
    "tie_word": "level at the top",
    "criteria": [{"name": "Criterion one", "weight": 30}, {"name": "Criterion two", "weight": 25},
                 {"name": "Criterion three", "weight": 20}, {"name": "Criterion four", "weight": 15},
                 {"name": "Criterion five", "weight": 10}],
    "options": [{"letter": "A", "name": "Option one", "line": OPT, "scores": [3, 4, 2, 5, 3]},
                {"letter": "B", "name": "Option two", "line": OPT, "scores": [5, 4, 4, 3, 2]},
                {"letter": "C", "name": "Option three", "line": OPT, "scores": [2, 3, 5, 4, 5]},
                {"letter": "D", "name": "Option four", "line": OPT, "scores": [4, 2, 3, 2, 4]}],
    "why": "Why it wins | option two leads on the two heaviest criteria, and no other option comes within ten points of it.",
    "change": "What would change the pick | if criterion three were weighted above XX%, option three would draw level with option two.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    criteria=[{"name": "Criterion one", "weight": 50}, {"name": "Criterion two", "weight": 30},
              {"name": "Criterion three", "weight": 20}],
    options=[{"letter": "A", "name": "Option one", "line": "Short line on what this option is and what it costs", "scores": [4, 3, 5]},
             {"letter": "B", "name": "Option two", "line": "Short line on what this option is and what it costs", "scores": [3, 5, 2]}],
    why="Why it wins | option one wins on the criterion that carries half the weight, and loses only on criterion two.",
    change="What would change the pick | option two would win only if criterion two carried more weight than criterion one.",
)

STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    ruler_head="Each criterion is as wide as its weight in the decision",
    total_head="Weighted score, out of 100 points",
    criteria=[{"name": "Criterion one, longer", "weight": 25}, {"name": "Criterion two, longer", "weight": 20},
              {"name": "Criterion three", "weight": 20}, {"name": "Criterion four", "weight": 15},
              {"name": "Criterion five", "weight": 10}, {"name": "Criterion six", "weight": 10}],
    options=[{"letter": "A", "name": "Option one, longer", "line": "A longer line on this option", "scores": [3, 4, 2, 5, 3, 4]},
             {"letter": "B", "name": "Option two, longer", "line": "A longer line on this option", "scores": [5, 4, 4, 3, 2, 3]},
             {"letter": "C", "name": "Option three, longer", "line": "A longer line on this option", "scores": [2, 3, 5, 4, 5, 2]},
             {"letter": "D", "name": "Option four, longer", "line": "A longer line on this option", "scores": [4, 2, 3, 2, 4, 5]},
             {"letter": "E", "name": "Option five, longer", "line": "A longer line on this option", "scores": [3, 3, 3, 3, 3, 3]}],
    why="Why it wins | option two leads on the two heaviest criteria, and no other option of the five comes within ten points of it.",
    change="What would change the pick | if criterion three were weighted above XX%, option three would draw level with option two.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Ruler head 60. Total head 34. Criterion name 22 over two lines; a slot under
12% takes 10 a line. Option name 20, option line 30 on one line at five options, 60 over two lines at four or fewer. Pick word and tie word 20.
Why line and change line 130 each, with 'Lead words | rest' to bold the lead.
How to read it. Give each criterion its 'weight' as a plain number; they should add to 100. Each criterion's slot is as
wide as its weight. Give each option one score per criterion, on the scale in 'scale' (5 means 0 to 5). A slot fills as far
as the score. The totals are made from the data: weight times score over the scale, added up, out of 100. The highest
total is lit as the pick; do not type the totals. If the top two totals tie, nothing is lit, both carry the tie word,
and the build prints a NOTE line: rewrite the why line, since the numbers do not pick one. Beside each total a stacked
bar shows the points each test adds, in order from the left. 3 to 6 criteria, each 10% or more; 2 to 5 options. Rows sit
under the ruler, no taller than 1.10 in (1.45 in at two options), with thin bars, and the why and change lines follow
straight under them, side by side, set at 16 pt when there are only two options."""

# ---------------------------------------------------------------- grid, inches
ACC = RED
LAB_X, LAB_W = L, 2.95
MX0, MX1 = 3.38, 10.66                     # the weighted slots: 100 points of weight across this span
SLOT_GAP = 0.06
TOT_X = 10.92
RULER_Y = 1.14
ROWS_Y0, ROWS_Y1 = 2.36, 5.76
FOOT_H = 0.76
DISC = 0.40
TRACK = 0.40                               # the height of a score track
SOFT = "93BCD6"                            # the fill of an option that is not the pick
TOT_BAR = 1.50                             # a total of 100 is this long
PITCH_MAX = 1.10                           # the row pitch at three options; the bars stay thin
PITCH_TWO = 1.45                           # the row pitch at two options


def slots(cs):
    total = sum(c["weight"] for c in cs)
    span = MX1 - MX0 - SLOT_GAP * (len(cs) - 1)
    out, x = [], MX0
    for c in cs:
        w = span * c["weight"] / total
        out.append((x, w))
        x += w + SLOT_GAP
    return out, total


def ruler(s, c, sl, total):
    """The weight bar: every criterion's name and weight over a strip as wide as its weight."""
    write(s, LAB_X, RULER_Y + 0.50, LAB_W, 0.50, [(c["ruler_head"], 1, False)], "Ruler head", pt=12, color=MID)
    for i, (cr, (x, w)) in enumerate(zip(c["criteria"], sl)):
        n = f"Criterion {i + 1}"
        write(s, x, RULER_Y, w, 0.48, [(cr["name"], 1, False)], n + " name", pt=12, color=INK)
        write(s, x, RULER_Y + 0.48, w, 0.36, [(f"{100 * cr['weight'] / total:.0f}%", 1, True)], n + " weight", pt=16,
              color=NAVY, anchor=MIDDLE)
        named(box(s, x, RULER_Y + 0.90, w, 0.12, fill=MID), n + " weight bar")
    write(s, TOT_X, RULER_Y + 0.48, R_ - TOT_X, 0.50, [(c["total_head"], 1, False)], "Total head", pt=12, color=MID)


def row(s, c, o, i, y, h, pitch, sl, wts, total_w, win, top, tied):
    n = f"Option {i + 1}"
    track = min(0.50, max(TRACK, TRACK + (h - 0.56) * 0.5))
    named(box(s, LAB_X, y + h / 2 - DISC / 2, DISC, DISC, fill=ACC if win else NAVY, kind=MSO_SHAPE.OVAL,
              paras=[(o["letter"], 1, True)], pt=16, color=WHITE, floor=16, inset=0.0), n + " letter")
    tx, tw_ = LAB_X + DISC + 0.14, LAB_W - DISC - 0.14
    lh = lines_needed(o["line"], 12, False, tw_ - 0.08) * 0.20 + 0.07
    if 0.34 + lh > pitch - 0.02:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the line of {o['name']} is too long for its row")
    ty = y + h / 2 - (0.34 + lh) / 2                  # name and line as one block, centred on the row
    write(s, tx, ty, tw_, 0.36, [(o["name"], 1, True)], n + " name", pt=16, color=NAVY, anchor=MIDDLE)
    write(s, tx, ty + 0.34, tw_, lh, [(o["line"], 1, False)], n + " line", pt=12, color=INK)
    scale = c["scale"]
    pts = []
    ty0 = y + (h - track) / 2                         # the track sits in the middle of the row
    base = ty0 + track
    for j, ((x, w), sc) in enumerate(zip(sl, o["scores"])):
        m = f"{n} criterion {j + 1}"
        rule(s, x, base, x + w, base, m + " baseline", color=PALE, w=0.75)
        rule(s, x + w, base, x + w, base - 0.10, m + " full score tick", color=PALE, w=0.75)
        fw = w * sc / scale
        if fw > 0:
            named(box(s, x, ty0, fw, track, fill=NAVY if top else SOFT), m + " fill")
        sw = _width(str(sc), 12, False) + 0.08
        if fw + sw + 0.06 <= w:
            write(s, x + fw + 0.05, ty0 + track / 2 - 0.14, sw, 0.28, [(str(sc), 1, False)], m + " score", pt=12,
                  color=NAVY, anchor=MIDDLE)
        else:
            write(s, x + fw - sw - 0.04, ty0 + track / 2 - 0.14, sw, 0.28, [(str(sc), 1, False)], m + " score", pt=12,
                  color=WHITE if top else NAVY, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
        pts.append(100 * wts[j] * sc / scale / total_w)
    tot = sum(pts)
    t = f"{tot:.0f}"
    cy = y + h / 2
    tw = _width(t, 22, True) + 0.12
    write(s, TOT_X, cy - 0.23, tw, 0.46, [(t, 1, True)], n + " total", pt=22, color=ACC if win else NAVY, anchor=MIDDLE)
    bx = TOT_X + 0.70                                 # the points each test adds, stacked in order from the left
    for j, p in enumerate(pts):
        if p > 0:
            named(box(s, bx, cy - 0.08, TOT_BAR * p / 100, 0.16, fill=ACC if win else (NAVY if top else SOFT),
                      line=WHITE, lw=0.75), f"{n} points from criterion {j + 1}")
        bx += TOT_BAR * p / 100
    word = c["pick_word"] if win else (c.get("tie_word", "level") if tied else "")
    if word:
        write(s, TOT_X + 0.70, cy + 0.10, R_ - TOT_X - 0.70, 0.28, [(word, 1, True)], n + " pick", pt=12, color=NAVY,
              anchor=MIDDLE)


def draw(slide, c):
    cs, os_ = c["criteria"], c["options"]
    sl, total_w = slots(cs)
    wts = [cr["weight"] for cr in cs]
    if abs(total_w - 100) > 0.5:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the weights add to {total_w:g}, not 100")
    ruler(slide, c, sl, total_w)
    totals = [round(100 * sum(w * sc for w, sc in zip(wts, o["scores"])) / c["scale"] / total_w) for o in os_]
    hi = max(totals)
    tops = [i for i, t in enumerate(totals) if t == hi]
    tied = len(tops) > 1
    if tied:
        print(f"NOTE slide {STATE['slide']}: the top totals tie at {hi}, so nothing is lit; rewrite the why line")
    n = len(os_)
    big = n <= 2                                      # two options: taller rows and the reasons at 16 pt fill the page
    pitch = min(PITCH_TWO if big else PITCH_MAX, (ROWS_Y1 - ROWS_Y0) / n)
    h = pitch - 0.12
    for i, o in enumerate(os_):
        row(slide, c, o, i, ROWS_Y0 + i * pitch + 0.06, h, pitch, sl, wts, total_w, i in tops and not tied, i in tops,
            tied and i in tops)

    rule_y = ROWS_Y0 + n * pitch + 0.12
    foot_y = rule_y + 0.08
    rule(slide, L, rule_y, R_, rule_y, "Foot rule", color=MID, w=1.0)
    half = (R_ - L - 0.40) / 2
    keys = (("why", "Why it wins"), ("change", "What would change the pick"))
    pt = 16 if big else 12
    fh = FOOT_H
    if big:
        fh = max(lines_needed(plain(c[k]), 16, False, half - 0.08) for k, _ in keys) * (16 * 1.2 / 72 + 0.03) + 0.10
        if foot_y + fh > 6.74:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: the why and change lines run into the source line")
    for k, (key, name) in enumerate(keys):
        x, y, w = L + k * (half + 0.40), foot_y, half
        tb = write(slide, x, y, w, fh, [(plain(c[key]), 1, False)], name, pt=pt, color=INK, anchor=MIDDLE)
        bold_leads(tb, [c[key]])
        for para in tb.text_frame.paragraphs:
            if para.runs:
                para.runs[0].font.color.rgb = __import__("kit").rgb(NAVY)
    rule(slide, L + half + 0.20, foot_y + 0.08, L + half + 0.20, foot_y + fh - 0.08, "Foot divider", color=PALE, w=1.0)
    tidy_footer(slide)


if __name__ == "__main__":
    make("weighted_decision_matrix", draw, CONTENT, "weighted_decision_matrix.pptx", NOTES)
    make("weighted_decision_matrix", draw, ALT, "weighted_decision_matrix_alt.pptx", NOTES)
    make("weighted_decision_matrix", draw, STRESS, "weighted_decision_matrix_stress.pptx", NOTES)
