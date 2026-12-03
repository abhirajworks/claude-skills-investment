"""Blank design template: an issue tree whose leaves are ranked by impact and ease, so the reader sees which few to work
first. The question sits on the left. A curly brace opens to 2 to 4 branches, and a second brace from each branch opens
to its leaves. Each leaf carries a numbered disc, and each lit leaf its score, impact times ease, worked out by the page. On the right
the same numbered discs sit on an impact by ease plot, and a curved cut line (every point where impact times ease equals
the cut score) marks off the top leaves, which are lit in the accent colour in both the tree and the plot.
A plain closing line under a thin rule ends the page.
Form idea from consulting issue trees and prioritisation grids. No words, numbers or art copied.
All words live in CONTENT, and draw() holds layout only. Takes 2 to 4 branches, 1 to 3 leaves each, 4 to 9 in all.
Needs the shared kits (qkit, kit) from the tool's kits folder. All editable PowerPoint, no pictures."""
import re

from qkit import (INK, L, MID, MIDDLE, NAVY, PALE, PALEST, R_, bold_leads, box, curve, make, named, plain, poly, rule,
                  tidy_footer, write)
from kit import MSO_SHAPE, PP_ALIGN, RED, STATE, _width, lines_needed  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
LEAF = "Leaf issue stated as one thing the team can act on"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "question": "The question this page answers, written as one full question",
    "top": 3,
    "branches": [
        {"name": "Branch one", "split": "First way of cutting the question",
         "leaves": [{"text": LEAF, "short": "Price list", "impact": 5, "ease": 4},
                    {"text": LEAF, "short": "Mix", "impact": 3, "ease": 2},
                    {"text": LEAF, "short": "Freight", "impact": 2, "ease": 5}]},
        {"name": "Branch two", "split": "Second way of cutting the question",
         "leaves": [{"text": LEAF, "short": "Rebates", "impact": 4, "ease": 4},
                    {"text": LEAF, "short": "Returns", "impact": 2, "ease": 2}]},
        {"name": "Branch three", "split": "Third way of cutting the question",
         "leaves": [{"text": LEAF, "short": "Credit terms", "impact": 5, "ease": 2},
                    {"text": LEAF, "short": "Stock", "impact": 4, "ease": 5}]},
    ],
    "close": "What it means | short line on which leaves to work first and what the team stops doing as a result.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    question="The question this page answers, written as one full question that runs on to a third line",
    top=2,
    branches=[
        {"name": "Branch one", "split": "First way of cutting it",
         "leaves": [{"text": LEAF, "short": "Price list", "impact": 4, "ease": 3},
                    {"text": LEAF, "short": "Mix", "impact": 2, "ease": 4}]},
        {"name": "Branch two", "split": "Second way of cutting it",
         "leaves": [{"text": LEAF, "short": "Freight", "impact": 5, "ease": 3},
                    {"text": LEAF, "short": "Rebates", "impact": 3, "ease": 3}]},
    ],
)

LL = "A longer leaf issue the team can act on"
LS = "Sixteen letters"
STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each score set out in one long line across the foot",
    question="A longer question this page answers, written as one full question to follow",
    top=4,
    branches=[
        {"name": "Branch one, longer", "split": "First way of cutting the question",
         "leaves": [{"text": LL, "short": LS, "impact": 5, "ease": 5}, {"text": LL, "short": LS, "impact": 5, "ease": 5},
                    {"text": LL, "short": LS, "impact": 1, "ease": 1}]},
        {"name": "Branch two, longer", "split": "Second way of cutting the question",
         "leaves": [{"text": LL, "short": LS, "impact": 4, "ease": 4}, {"text": LL, "short": LS, "impact": 3, "ease": 5}]},
        {"name": "Branch three, longer", "split": "Third way of cutting the question",
         "leaves": [{"text": LL, "short": LS, "impact": 2, "ease": 3}, {"text": LL, "short": LS, "impact": 5, "ease": 1}]},
        {"name": "Branch four, longer", "split": "Fourth way of cutting the question",
         "leaves": [{"text": LL, "short": LS, "impact": 3, "ease": 3}, {"text": LL, "short": LS, "impact": 4, "ease": 2}]},
    ],
    close="What it means | a longer closing line on which leaves to work first, which to park, and what the team stops doing as a result.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Question 80 over five lines. Branch name 20 on one line. Split line 36 over
two lines. Leaf 60 over two lines with up to 7 leaves, 40 on one line with 8 or 9.
Short name 16 on one line: it labels the lit discs on the plot (the first words of the leaf if left out). Closing line 150 over two lines, with 'Lead words | rest' to bold the lead.
How to read it. The question sits on the left and its branches split it one way, with no gaps and no overlap. Each leaf
is one issue the team can act on. Give each leaf 'impact' and 'ease' as whole numbers from 1 to 5 (5 is the most impact
and the easiest). The page numbers the leaves, works out each score as impact times ease, writes the
score after each lit leaf, and places each numbered disc on the plot at the right, with the short name beside the lit ones. 'top' sets how many leaves to light (default 3). The curved line on the plot runs through every
point that scores the cut, so the lit leaves sit on or above it. If leaves tie at the cut the page lights only those
above the tie and prints a FIT line: break the tie in the data or change 'top'. Never type the scores.
2 to 4 branches, 1 to 3 leaves each, 4 to 9 in all. The build prints a FIT line when the rows run out of room."""

# ---------------------------------------------------------------- grid, inches
ACC = RED
Q_X, Q_W = L, 1.55
B1_X = Q_X + Q_W + 0.08                    # first brace
BR_X, BR_W = B1_X + 0.32, 2.00             # branches
B2_X = BR_X + BR_W + 0.04                  # second braces
D = 0.34                                   # leaf disc
D_X = B2_X + 0.28
LEAF_X, LEAF_W = D_X + D + 0.08, 3.30
PX0, PX1 = 9.10, 13.02                     # plot, ease 0.5 to 5.5
PY0, PY1 = 1.50, 5.30                      # plot, impact 5.5 at top to 0.5 at the axis
ROW_Y0, ROW_Y1 = 1.08, 5.94
GROUP_GAP = 0.10
PAD_MIN, PAD_MAX = 0.04, 0.40
RULE_Y, CLOSE_Y, CLOSE_H = 6.04, 6.10, 0.62
LH12 = 12 * 1.2 / 72 + 0.03


def warn(msg):
    STATE["warn"].append(f"FIT slide {STATE['slide']}: {msg}")


def score_int(v, what):
    """The one number parser: a whole number from 1 to 5, or a FIT line."""
    t = str(v).strip()
    if not re.fullmatch(r"[1-5]", t):
        warn(f"{what} '{v}' must be a whole number from 1 to 5")
        return 1
    return int(t)


def brace_pts(x, y0, y1, ym, w=0.18):
    """A curly brace that opens to the right: its tip points left at ym, its two ends reach right at y0 and y1."""
    r = min(0.12, (y1 - y0) / 6)
    xm = x + w / 2

    def q(p0, p1, p2, n=8):
        return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                 (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]
    top = q((x + w, y0), (xm, y0), (xm, y0 + r)) + q((xm, ym - r), (xm, ym), (x, ym))[:-1]
    bot = q((x, ym), (xm, ym), (xm, ym + r))[1:] + q((xm, y1 - r), (xm, y1), (x + w, y1))
    return top + [(x, ym)] + bot


def text_h(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.08) * (pt * 1.2 / 72 + 0.03) + 0.06


def name_split_h(b):
    return text_h(b["name"], 16, BR_W, True) - 0.02, text_h(b["split"], 12, BR_W)


def px(e):
    return PX0 + (e - 0.5) / 5 * (PX1 - PX0)


def py(i):
    return PY1 - (i - 0.5) / 5 * (PY1 - PY0)


def rank(scores, top):
    """Which leaves to light: the top `top` by score. A tie at the cut lights only the leaves above it."""
    order = sorted(scores, reverse=True)
    top = max(1, min(top, len(scores) - 1))
    cut = order[top - 1]
    tie = top < len(order) and order[top] == cut
    if tie:
        above = [s for s in order if s > cut]
        warn(f"leaves tie at score {cut} for the last lit place, so "
             f"{('only the ' + str(len(above)) + ' above it are') if above else 'none are'} lit. Break the tie in the data or change 'top'.")
        cut = min(above) if above else None
    return cut


def short_of(t, n=18):
    """The first words of a leaf, up to n characters, when no 'short' name is given."""
    out = ""
    for w in plain(t).rstrip(".").split():
        if len(out) + len(w) + (1 if out else 0) > n:
            break
        out = f"{out} {w}".strip()
    return out or plain(t)[:n]


def disc(s, x, y, num, lit, name):
    named(box(s, x, y, D, D, fill=ACC if lit else PALE, kind=MSO_SHAPE.OVAL), name)
    write(s, x - 0.04, y, D + 0.08, D, [(str(num), 1, True)], name + " number", pt=14, color=NAVY, anchor=MIDDLE,
          align=PP_ALIGN.CENTER)


def draw(slide, c):
    bs_ = c["branches"]
    n = sum(len(b["leaves"]) for b in bs_)
    if not 2 <= len(bs_) <= 4 or not 4 <= n <= 9 or max(len(b["leaves"]) for b in bs_) > 3:
        warn("the tree takes 2 to 4 branches, 1 to 3 leaves each and 4 to 9 in all")
    leaves = []
    for bi, b in enumerate(bs_):
        for li, lf in enumerate(b["leaves"]):
            num = len(leaves) + 1
            imp = score_int(lf["impact"], f"impact of leaf {num}")
            eas = score_int(lf["ease"], f"ease of leaf {num}")
            leaves.append(dict(lf, num=num, bi=bi, imp=imp, eas=eas, score=imp * eas))
    top = str(c.get("top", 3)).strip()
    if not re.fullmatch(r"[1-9]", top):
        warn(f"top '{top}' must be a whole number from 1 to 9")
        top = "3"
    cut = rank([x["score"] for x in leaves], int(top))
    for x in leaves:
        x["lit"] = cut is not None and x["score"] >= cut
    lit_n = sum(x["lit"] for x in leaves)

    # ---- tree rows
    for x in leaves:
        x["words"] = plain(x["text"]).rstrip(".") + (f". Score {x['score']}" if x["lit"] else "")
    hs = [[max(text_h(x["words"], 12, LEAF_W), D + 0.02) for x in leaves if x["bi"] == bi] for bi in range(len(bs_))]
    bhs = [sum(name_split_h(b)) + 0.04 for b in bs_]
    room = ROW_Y1 - ROW_Y0 - GROUP_GAP * (len(bs_) - 1)

    def groups(pad):                      # each group is as tall as its rows or its branch words, whichever is more
        return [max(sum(x) + pad * len(x), bh) for x, bh in zip(hs, bhs)]
    lo, hi = 0.0, PAD_MAX
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if sum(groups(mid)) <= room else (lo, mid)
    if sum(groups(PAD_MIN)) > room:
        warn("the rows need more room than the page has (shorter leaves, or fewer rows)")
    gh = groups(max(lo, PAD_MIN))
    used = sum(gh) + GROUP_GAP * (len(bs_) - 1)
    y = max(ROW_Y0, ROW_Y0 + (ROW_Y1 - ROW_Y0 - used) / 2)
    spans = []
    for bi, b in enumerate(bs_):
        mine = [x for x in leaves if x["bi"] == bi]
        y_top = y
        pad = (gh[bi] - sum(hs[bi])) / len(mine)
        for x, rh in zip(mine, hs[bi]):
            hy = y + pad / 2
            m = f"Leaf {x['num']}"
            disc(slide, D_X, hy + (LH12 + 0.06 - D) / 2, x["num"], x["lit"], m + " disc")
            tb = write(slide, LEAF_X, hy, LEAF_W, rh, [(x["words"], 1, False)], m, pt=12,
                       color=NAVY if x["lit"] else INK)
            if x["lit"]:                              # 'Score 20' closes the lit leaf, the number bold
                p = tb.text_frame.paragraphs[0]
                last = p.runs[-1]
                tail = f"Score {x['score']}"
                last.text = last.text[: -len(tail)] + "Score "
                r = p.add_run()
                r.text = str(x["score"])
                r.font.size, r.font.bold = last.font.size, True
                r.font.color.rgb = __import__("kit").rgb(NAVY)
            y += rh + pad
        y_bot = y
        ym = (y_top + y_bot) / 2
        lit_b = any(x["lit"] for x in mine)
        curve(slide, brace_pts(B2_X, y_top + 0.06, y_bot - 0.06, ym), f"Branch {bi + 1} brace",
              color=ACC if lit_b else MID, w=1.5, head=False)
        nh, sh = name_split_h(b)
        by = ym - (nh + sh) / 2
        write(slide, BR_X, by, BR_W, nh, [(b["name"], 1, True)], f"Branch {bi + 1} name", pt=16, color=NAVY)
        write(slide, BR_X, by + nh, BR_W, sh, [(b["split"], 1, False)], f"Branch {bi + 1} split", pt=12, color=INK)
        spans.append(ym)
        y += GROUP_GAP
    ya, yb = spans[0], spans[-1]
    qm = (ya + yb) / 2
    curve(slide, brace_pts(B1_X, ya - 0.20, yb + 0.20, qm, w=0.24), "Question brace", color=NAVY, w=1.75, head=False)
    qh = text_h(c["question"], 16, Q_W, True)
    write(slide, Q_X, qm - qh / 2, Q_W, qh, [(c["question"], 1, True)], "Question", pt=16, color=NAVY)

    # ---- plot
    if cut is not None:
        e_lo = max(cut / 5.5, 0.5)
        pts = [(e_lo + (5.5 - e_lo) * k / 24) for k in range(25)]
        line = [(px(e), py(min(cut / e, 5.5))) for e in pts]
        poly(slide, line + [(px(5.5), py(5.5)), (px(e_lo), py(5.5))], PALEST, "Top leaves area")
        curve(slide, line, "Cut line", color=ACC, w=1.5, head=False)
    rule(slide, PX0, PY0, PX0, PY1, "Impact axis", color=MID, w=1.0)
    rule(slide, PX0, PY1, PX1, PY1, "Ease axis", color=MID, w=1.0)
    for k in range(1, 6):
        write(slide, PX0 - 0.30, py(k) - 0.15, 0.22, 0.30, [(str(k), 1, False)], f"Impact tick {k}", pt=12, color=INK,
              align=PP_ALIGN.RIGHT)
        write(slide, px(k) - 0.15, PY1 + 0.06, 0.30, 0.30, [(str(k), 1, False)], f"Ease tick {k}", pt=12, color=INK,
              align=PP_ALIGN.CENTER)
    write(slide, PX0 - 0.30, PY0 - 0.40, 2.40, 0.30, [("Impact, low to high", 1, False)], "Impact axis label", pt=12,
          color=NAVY)
    write(slide, PX1 - 2.40, PY1 + 0.34, 2.40, 0.30, [("Ease, hard to easy", 1, False)], "Ease axis label", pt=12,
          color=NAVY, align=PP_ALIGN.RIGHT)
    if cut is not None:
        write(slide, PX1 - 1.90, PY0 - 0.40, 1.90, 0.30, [(f"Top {lit_n}: score {cut} or more", 1, False)],
              "Cut label", pt=12, color=NAVY, align=PP_ALIGN.RIGHT)
    cells = {}
    for x in leaves:
        cells.setdefault((x["imp"], x["eas"]), []).append(x)
    for (imp, eas), group in cells.items():
        k = len(group)
        if k > 2:
            warn(f"{k} leaves share impact {imp} and ease {eas}: the plot takes 2 a point")
        for j, x in enumerate(group):
            cx = px(eas) + (j - (k - 1) / 2) * (D + 0.04)
            cx -= max(0.0, px(eas) + (k - 1) / 2 * (D + 0.04) + D / 2 - (PX1 - 0.04))   # keep a pair inside the plot
            disc(slide, cx - D / 2, py(imp) - D / 2, x["num"], x["lit"], f"Leaf {x['num']} plot disc")
            x["at"] = (cx, py(imp))
    # short names beside the lit discs: under, over, left or right, whichever is first clear of every disc and name
    taken = [(x["at"][0] - D / 2, x["at"][1] - D / 2, x["at"][0] + D / 2, x["at"][1] + D / 2) for x in leaves]
    if cut is not None:                    # names keep off the cut line too
        for k in range(121):
            e = e_lo + (5.5 - e_lo) * k / 120
            ix, iy = px(e), py(min(cut / e, 5.5))
            taken.append((ix - 0.02, iy - 0.02, ix + 0.02, iy + 0.02))

    def clear(r):
        inside = r[0] >= PX0 + 0.04 and r[2] <= R_ and r[1] >= PY0 - 0.12 and r[3] <= PY1 - 0.02
        return inside and all(r[2] <= t[0] or r[0] >= t[2] or r[3] <= t[1] or r[1] >= t[3] for t in taken)
    for x in [x for x in leaves if x["lit"]]:
        words = x.get("short") or short_of(x["text"])
        w = _width(words, 12, False) + 0.08
        cx, cy = x["at"]
        under, over = cy + D / 2 + 0.01, cy - D / 2 - 0.31
        spots = [(cx - w / 2, under, PP_ALIGN.CENTER), (cx - w / 2, over, PP_ALIGN.CENTER),
                 (cx + D / 2 - w, under, PP_ALIGN.RIGHT), (cx + D / 2 - w, over, PP_ALIGN.RIGHT),
                 (cx - D / 2, under, PP_ALIGN.LEFT), (cx - D / 2, over, PP_ALIGN.LEFT),
                 (cx - D / 2 - 0.04 - w, cy - 0.15, PP_ALIGN.RIGHT), (cx + D / 2 + 0.04, cy - 0.15, PP_ALIGN.LEFT)]
        for sx, sy, al in spots:
            r = (sx, sy, sx + w, sy + 0.30)
            if clear(r):
                break
        else:
            warn(f"no clear spot on the plot for the name '{words}' (shorter name)")
        taken.append(r)
        write(slide, sx, sy, w, 0.30, [(words, 1, False)], f"Leaf {x['num']} plot name", pt=12, color=NAVY, align=al)

    rule(slide, L, RULE_Y, R_, RULE_Y, "Closing rule", color=MID, w=1.0)
    tb = write(slide, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=16, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])
    tidy_footer(slide)


if __name__ == "__main__":
    make("issue_tree_prioritised", draw, CONTENT, "issue_tree_prioritised.pptx", NOTES)
    make("issue_tree_prioritised", draw, ALT, "issue_tree_prioritised_alt.pptx", NOTES)
    make("issue_tree_prioritised", draw, STRESS, "issue_tree_prioritised_stress.pptx", NOTES)
