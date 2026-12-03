"""Blank design template: a root cause tree that asks why, then why again, from one problem down to its root causes, and
puts the fix under each root. The problem sits across the top with the number of cases behind it, added up from the
roots. Curved links fan out to 2 or 3 first causes, each first cause drops to 1 or 2 deeper causes, and each deeper
cause drops to one root cause. Under each root a bar shows its share of the cases, worked out from the counts, and the
fix for that root sits at the foot of its column. The root with the largest share is lit, with its whole chain back to
the problem in the accent colour. A plain closing line under a thin rule ends the page.
Form idea from consulting why trees and five whys charts. No words, numbers or art copied.
All words live in CONTENT, and draw() holds layout only. Takes 2 or 3 first causes and 3 to 6 roots in all.
Needs the shared kits (qkit, kit) from the tool's kits folder. All editable PowerPoint, no pictures."""
import re

from qkit import (INK, L, MID, MIDDLE, NAVY, PALE, R_, bold_leads, box, curve, make, named, plain, rule, tidy_footer,
                  write)
from kit import MSO_SHAPE, PP_ALIGN, RED, STATE, _width, lines_needed  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
WHY1 = "First cause, in a few words"
WHY2 = "Deeper cause that explains the one above it"
ROOT = "Root cause the team can fix at its source"
FIX = "Fix that removes this root, with its owner and date"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "problem": "The problem stated as one fact, with the period it covers",
    "cases_word": "cases in the period",
    "causes": [
        {"why": WHY1, "chains": [{"why": WHY2, "root": ROOT, "count": 42, "fix": FIX},
                                 {"why": WHY2, "root": ROOT, "count": 18, "fix": FIX}]},
        {"why": WHY1, "chains": [{"why": WHY2, "root": ROOT, "count": 27, "fix": FIX},
                                 {"why": WHY2, "root": ROOT, "count": 9, "fix": FIX}]},
        {"why": WHY1, "chains": [{"why": WHY2, "root": ROOT, "count": 14, "fix": FIX}]},
    ],
    "close": "What it means | short line on which root to fix first and what share of the problem that removes.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    problem="The problem stated as one fact, with the period it covers, here written out at more length to run on",
    causes=[
        {"why": WHY1, "chains": [{"why": WHY2, "root": ROOT, "count": "1,250", "fix": FIX},
                                 {"why": WHY2, "root": ROOT, "count": "2,040", "fix": FIX}]},
        {"why": WHY1, "chains": [{"why": WHY2, "root": ROOT, "count": "980", "fix": FIX}]},
    ],
)

L1 = "A longer first cause in full words"
L2 = "A longer deeper cause that explains the cause above it in full"
LR = "A longer root cause the team can fix at its source"
LF = "A longer fix that removes this root, with its owner and the date"
STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each count set out in one long line across the foot",
    problem="A longer problem stated as one fact, with the period it covers and the measure it uses, run to the limit",
    cases_word="cases in the period, all sites",
    causes=[
        {"why": L1, "chains": [{"why": L2, "root": LR, "count": 31, "fix": LF},
                               {"why": L2, "root": LR, "count": 12, "fix": LF}]},
        {"why": L1, "chains": [{"why": L2, "root": LR, "count": 26, "fix": LF},
                               {"why": L2, "root": LR, "count": 7, "fix": LF}]},
        {"why": L1, "chains": [{"why": L2, "root": LR, "count": 19, "fix": LF},
                               {"why": L2, "root": LR, "count": 5, "fix": LF}]},
    ],
    close="What it means | a longer closing line on which root to fix first, what share of the problem that removes, and what comes next.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Problem 110 over two lines. Cases word 30 on one line. First cause 34 over two lines.
Deeper cause 64 over three lines. Root cause 52 over three lines. Fix 66 over three lines. Closing line 150 over two
lines, with 'Lead words | rest' to bold the lead.
How to read it. Each level answers 'why' for the level above it. The problem sits across the top. Give 2 or 3 first
causes, each with 1 or 2 chains, and each chain one deeper cause, one root cause, its 'count' of cases and its fix.
3 to 6 roots in all. Counts are whole numbers, with commas only in groups of three. The page adds them up for the total beside the problem
and works out each root's share, so the shares always add to 100. Never type the total or the shares (a typed
'total_cases' that disagrees prints a FIT line). The root with the largest share is lit, with its chain back to the
problem in the accent colour. If two roots tie for the largest share none is lit and the build prints a NOTE.
The build prints a FIT line when the words run out of room."""

# ---------------------------------------------------------------- grid, inches
ACC = RED
LAB_W = 1.05                               # row labels
CX0, CX1 = L + LAB_W, R_
TOP_Y = 1.10
LINK = 0.22                                # height of a link between levels
BAR_H = 0.10
RULE_Y, CLOSE_Y, CLOSE_H = 6.04, 6.10, 0.62
LH = {12: 12 * 1.2 / 72 + 0.03, 16: 16 * 1.2 / 72 + 0.03}


def warn(msg):
    STATE["warn"].append(f"FIT slide {STATE['slide']}: {msg}")


def count_num(v, what):
    """The one number parser: digits, with commas only in groups of three (1,040 yes, 1,0 no).
    Anything else prints a FIT line."""
    t = str(v).strip()
    if not re.fullmatch(r"\d{1,3}(,\d{3})+|\d+", t):
        warn(f"{what} '{v}' is not a plain whole count (commas only in groups of three)")
        return 0
    return int(t.replace(",", ""))


def shares(counts):
    """Whole-number shares that add to exactly 100 (largest remainder)."""
    tot = sum(counts)
    if not tot:
        return [0] * len(counts)
    raw = [x * 100 / tot for x in counts]
    out = [int(r) for r in raw]
    for i in sorted(range(len(raw)), key=lambda i: raw[i] - out[i], reverse=True)[:100 - sum(out)]:
        out[i] += 1
    return out


def text_h(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.08) * LH[pt] + 0.06


def s_link(x0, y0, x1, y1, n=16):
    """A soft S from (x0, y0) down to (x1, y1)."""
    ym = (y0 + y1) / 2
    pts = []
    for k in range(n + 1):
        t = k / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        pts.append((a * x0 + b * x0 + c * x1 + d * x1, a * y0 + b * ym + c * ym + d * y1))
    return pts


def draw(slide, c):
    causes = c["causes"]
    chains = [(ci, ch) for ci, cz in enumerate(causes) for ch in cz["chains"]]
    n = len(chains)
    if not 2 <= len(causes) <= 3 or not 3 <= n <= 6 or max(len(cz["chains"]) for cz in causes) > 2:
        warn("the tree takes 2 or 3 first causes, 1 or 2 chains each, and 3 to 6 roots in all")
    counts = [count_num(ch["count"], f"count of root {i + 1}") for i, (_, ch) in enumerate(chains)]
    total = sum(counts)
    if "total_cases" in c and count_num(c["total_cases"], "typed total") != total:
        warn(f"the typed total {c['total_cases']} does not match the roots, which add to {total}")
    pct = shares(counts)
    best = max(counts)
    lit_i = counts.index(best) if counts.count(best) == 1 and best > 0 else None
    if lit_i is None:
        print(f"NOTE slide {STATE['slide']}: two or more roots tie for the largest share, so none is lit.")
    lit_c = chains[lit_i][0] if lit_i is not None else None

    col_w = (CX1 - CX0) / n
    xs = [CX0 + (j + 0.5) * col_w for j in range(n)]
    tw = col_w - 0.24
    cause_cols = [[j for j, (ci, _) in enumerate(chains) if ci == k] for k in range(len(causes))]
    cause_x = [sum(xs[j] for j in cols) / len(cols) for cols in cause_cols]
    cause_w = [len(cols) * col_w - 0.24 for cols in cause_cols]

    # ---- row heights, worked out from the words
    word_w = 3.40                          # the total and its word sit right after the problem words
    prob_w = CX1 - CX0 - word_w - 0.30
    p_th = text_h(c["problem"], 16, prob_w, True)
    h_prob = max(p_th, 0.46)
    h_c1 = max(text_h(cz["why"], 16, w) for cz, w in zip(causes, cause_w))
    h_c2 = max(text_h(ch["why"], 12, tw) for _, ch in chains)
    h_rt = max(text_h(ch["root"], 12, tw) for _, ch in chains)
    h_sh = LH[12] + 0.06 + BAR_H + 0.06
    h_fx = max(text_h(ch["fix"], 12, tw) for _, ch in chains)
    gap = 0.12
    need = h_prob + h_c1 + h_c2 + h_rt + h_sh + h_fx + 3 * LINK + 2 * gap
    if TOP_Y + need > RULE_Y - 0.08:
        warn("the levels need more room than the page has (shorter causes, roots or fixes)")
    slack = max(0.0, RULE_Y - 0.08 - TOP_Y - need)
    spare = min(0.30, slack / 5)              # spare room is shared by the three links and the two row gaps, so no dead
    link = LINK + spare                       # band sits under the fixes and no link runs long
    y_prob = TOP_Y
    y_c1 = y_prob + h_prob + link
    y_c2 = y_c1 + h_c1 + link
    y_rt = y_c2 + h_c2 + link
    more = spare
    y_sh = y_rt + h_rt + gap + more
    y_fx = y_sh + h_sh + gap + more

    # ---- row labels
    for yy, hh, word in ((y_prob, 0.30, "Problem"), (y_c1, 0.30, "Why"), (y_c2, 0.30, "Why"),
                         (y_rt, 0.30, "Root cause"), (y_sh, 0.30, "Share"), (y_fx, 0.30, "Fix")):
        write(slide, L, yy + (0.02 if hh else 0), LAB_W - 0.10, 0.30, [(word, 1, False)], f"Row label {word}", pt=12,
              color=MID)

    # ---- problem
    write(slide, CX0, y_prob, prob_w, h_prob, [(c["problem"], 1, True)], "Problem", pt=16, color=NAVY)
    p_lines = lines_needed(plain(c["problem"]), 16, True, prob_w - 0.08)
    p_w = prob_w if p_lines > 1 else _width(plain(c["problem"]), 16, True) + 0.08
    tx = CX0 + p_w + 0.30
    nw = _width(f"{total:,}", 28, True) + 0.10
    write(slide, tx, y_prob - 0.12, nw, 0.56, [(f"{total:,}", 1, True)], "Total cases", pt=28, color=NAVY)
    write(slide, tx + nw + 0.06, y_prob + 0.04, word_w - nw - 0.06, LH[12] + 0.08, [(c["cases_word"], 1, False)],
          "Total cases word", pt=12, color=INK)
    if lines_needed(c["cases_word"], 12, False, word_w - nw - 0.14) > 1:
        warn("the cases word runs past one line")
    hub_x = CX0 + p_w / 2                     # the links leave from under the middle of the problem words
    hub_y = y_prob + h_prob + 0.02
    rule(slide, hub_x, y_prob + p_th, hub_x, hub_y, "Problem stem", color=ACC if lit_c is not None else NAVY,
         w=2.0 if lit_c is not None else 1.25)
    named(box(slide, hub_x - 0.05, hub_y - 0.02, 0.10, 0.10, fill=ACC if lit_c is not None else NAVY,
              kind=MSO_SHAPE.OVAL), "Problem hub")
    hub_y += 0.08

    # ---- first causes
    for k, cz in enumerate(causes):
        lit = k == lit_c
        curve(slide, s_link(hub_x, hub_y, cause_x[k], y_c1 - 0.04), f"Link problem to cause {k + 1}",
              color=ACC if lit else PALE, w=2.0 if lit else 1.25, head=False)
        write(slide, cause_x[k] - cause_w[k] / 2, y_c1, cause_w[k], h_c1, [(cz["why"], 1, False)], f"Cause {k + 1}",
              pt=16, color=NAVY, align=PP_ALIGN.CENTER)
        c1_end = y_c1 + text_h(cz["why"], 16, cause_w[k]) + 0.02
        for j in cause_cols[k]:
            lj = j == lit_i
            curve(slide, s_link(cause_x[k], c1_end, xs[j], y_c2 - 0.04), f"Link cause {k + 1} to why {j + 1}",
                  color=ACC if lj else PALE, w=2.0 if lj else 1.25, head=False)

    # ---- chains
    for j, (ci, ch) in enumerate(chains):
        lit = j == lit_i
        x = xs[j] - tw / 2
        write(slide, x, y_c2, tw, h_c2, [(ch["why"], 1, False)], f"Why {j + 1}", pt=12, color=INK,
              align=PP_ALIGN.CENTER)
        c2_end = y_c2 + text_h(ch["why"], 12, tw) + 0.02
        rule(slide, xs[j], c2_end, xs[j], y_rt - 0.04, f"Link why {j + 1} to root {j + 1}",
             color=ACC if lit else PALE, w=2.0 if lit else 1.25)
        write(slide, x, y_rt, tw, h_rt, [(ch["root"], 1, False)], f"Root {j + 1}", pt=12, color=NAVY,
              align=PP_ALIGN.CENTER)
        bar_w = tw * pct[j] / 100
        sb = write(slide, x, y_sh, tw, LH[12] + 0.06, [(f"{pct[j]}%  {counts[j]:,} cases", 1, False)],
                   f"Root {j + 1} share", pt=12, color=NAVY)
        bold_leads(sb, [f"{pct[j]}% | {counts[j]:,} cases"])
        by = y_sh + LH[12] + 0.06
        named(box(slide, x, by, tw, BAR_H, fill=PALE), f"Root {j + 1} share track")
        named(box(slide, x, by, max(bar_w, 0.02), BAR_H, fill=ACC if lit else NAVY), f"Root {j + 1} share bar")
        tb = write(slide, x, y_fx, tw, h_fx, [(ch["fix"], 1, False)], f"Fix {j + 1}", pt=12, color=INK,
                   align=PP_ALIGN.CENTER)

    rule(slide, L, RULE_Y, R_, RULE_Y, "Closing rule", color=MID, w=1.0)
    tb = write(slide, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=16, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])
    tidy_footer(slide)


if __name__ == "__main__":
    make("root_cause_tree", draw, CONTENT, "root_cause_tree.pptx", NOTES)
    make("root_cause_tree", draw, ALT, "root_cause_tree_alt.pptx", NOTES)
    make("root_cause_tree", draw, STRESS, "root_cause_tree_stress.pptx", NOTES)
