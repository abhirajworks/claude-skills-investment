"""Blank design template: a question broken into key questions and sub questions, each answered by a verdict mark and the
line of evidence behind it. The tree runs down the page: the question sits at the top beside a navy question disc, with
the overall answer on the right. One trunk drops from the question disc and a bus carries it across to each key question.
Each key question hangs its sub questions on its own spine, and every sub question sits on that spine as a bead whose
mark is its verdict: a filled disc with a tick holds, an open disc with a cross fails, a dashed ring with a question mark
is still open. So the reader scans the beads down each spine and sees the pattern of the answer before reading a word.
The one test the answer turns on is lit: one accent path runs from the question disc down to its bead, and its words
sit on a pale accent band. The foot counts the beads by verdict and closes the page.
Form idea from consulting issue trees and hypothesis trees. No words, numbers or art copied.
All words live in CONTENT, and draw() holds layout only. Takes 2 or 3 key questions with 1 to 3 sub questions each, or 4
key questions with 1 or 2 each: 4 to 9 sub questions in all. Needs the shared kits (qkit, kit) from the tool's kits folder. All editable PowerPoint, no pictures."""
from qkit import (BLUE, INK, L, MID, MIDDLE, NAVY, PALE, PP_ALIGN, R_, WHITE, bold_leads, box, curve, make, named,
                  plain, rule, tidy_footer, write)
from kit import MSO_SHAPE, RED, STATE, lines_needed  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
EVID = "Evidence line: the fact, the figure or the source that settles this test"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "question": "The question this page answers, written as one full question the reader can say yes or no to?",
    "answer": {"verdict": "true", "head": "Answer in a few words",
               "line": "Short line on why the answer holds and on what it still depends"},
    "marks": {"true": "holds", "false": "fails", "open": "still open"},
    "branches": [
        {"question": "Key question one, put so a fact can settle it", "verdict": "true",
         "subs": [{"question": "Sub question one", "verdict": "true", "evidence": EVID},
                  {"question": "Sub question two", "verdict": "true", "evidence": EVID},
                  {"question": "Sub question three", "verdict": "false", "evidence": EVID}]},
        {"question": "Key question two, put so a fact can settle it", "verdict": "true",
         "subs": [{"question": "Sub question four", "verdict": "true", "evidence": EVID, "lit": True},
                  {"question": "Sub question five", "verdict": "true", "evidence": EVID}]},
        {"question": "Key question three, put so a fact can settle it", "verdict": "open",
         "subs": [{"question": "Sub question six", "verdict": "open", "evidence": EVID},
                  {"question": "Sub question seven", "verdict": "false", "evidence": EVID},
                  {"question": "Sub question eight", "verdict": "true", "evidence": EVID}]},
    ],
    "close": "What it means | the answer turns on sub question four, and the one open test is what the next round of work must settle.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    answer={"verdict": "false", "head": "Answer in a few words",
            "line": "Short line on why the answer fails and what would have to change"},
    branches=[
        {"question": "Key question one, put so a fact can settle it", "verdict": "false",
         "subs": [{"question": "Sub question one", "verdict": "false", "evidence": EVID, "lit": True},
                  {"question": "Sub question two", "verdict": "true", "evidence": EVID},
                  {"question": "Sub question three", "verdict": "false", "evidence": EVID}]},
        {"question": "Key question two, put so a fact can settle it", "verdict": "open",
         "subs": [{"question": "Sub question four", "verdict": "open", "evidence": EVID},
                  {"question": "Sub question five", "verdict": "true", "evidence": EVID}]},
    ],
    close="What it means | the answer fails on sub question one, and no other test can make up for it.",
)

LQ = "A longer sub question on one line"
LE = "A longer evidence line: the fact, the figure or the source that settles it"
STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    question="The longer question this page answers, written as one full question the reader can say yes or no to, here?",
    answer={"verdict": "open", "head": "Answer in a few more words",
            "line": "A longer line on why the answer is not yet settled and what it depends on"},
    marks={"true": "hold up", "false": "fail", "open": "still open"},
    branches=[
        {"question": "Key question one, put so that a fact can settle it here", "verdict": "true",
         "subs": [{"question": LQ, "verdict": "true", "evidence": LE},
                  {"question": LQ, "verdict": "true", "evidence": LE},
                  {"question": LQ, "verdict": "false", "evidence": LE}]},
        {"question": "Key question two, put so that a fact can settle it here", "verdict": "false",
         "subs": [{"question": LQ, "verdict": "false", "evidence": LE, "lit": True},
                  {"question": LQ, "verdict": "true", "evidence": LE},
                  {"question": LQ, "verdict": "open", "evidence": LE}]},
        {"question": "Key question three, put so that a fact can settle it", "verdict": "open",
         "subs": [{"question": LQ, "verdict": "open", "evidence": LE},
                  {"question": LQ, "verdict": "true", "evidence": LE},
                  {"question": LQ, "verdict": "open", "evidence": LE}]},
    ],
    close="What it means | the answer turns on the lit test, and the three open tests are what the next round of work must settle first.",
)

KQ4 = "Key question {}, put to settle it"            # 34 characters, the limit at four key questions
SQ4 = "Sub question {}, put in a line"                # 31, the limit at four is 32
SE = "Evidence line: the fact or figure that settles this test"     # 56, the limit at four is 60
ALT2 = dict(
    CONTENT,
    branches=[
        {"question": KQ4.format("one"), "verdict": "true",
         "subs": [{"question": SQ4.format("one"), "verdict": "true", "evidence": SE},
                  {"question": SQ4.format("two"), "verdict": "true", "evidence": SE}]},
        {"question": KQ4.format("two"), "verdict": "true",
         "subs": [{"question": SQ4.format("three"), "verdict": "true", "evidence": SE, "lit": True},
                  {"question": SQ4.format("four"), "verdict": "false", "evidence": SE}]},
        {"question": KQ4.format("three"), "verdict": "false",
         "subs": [{"question": SQ4.format("five"), "verdict": "false", "evidence": SE},
                  {"question": SQ4.format("six"), "verdict": "false", "evidence": SE}]},
        {"question": KQ4.format("four"), "verdict": "open",
         "subs": [{"question": SQ4.format("seven"), "verdict": "open", "evidence": SE},
                  {"question": SQ4.format("eight"), "verdict": "true", "evidence": SE}]},
    ],
    close="What it means | three of four key questions are settled, and the fourth turns on one open test that a site visit can close.",
)

SQ3 = "Sub question {}, set to the limit at nine"    # 44 at the most, the limit at nine sub questions
SE3 = "Evidence: the fact or the figure that settles this test here"   # 60 at the most
KQ3 = "Key question {}, put so a fact can settle it, here"     # up to 52
ALT3 = dict(
    CONTENT,
    branches=[{"question": KQ3.format(k), "verdict": v,
               "subs": [{"question": SQ3.format(n), "verdict": sv, "evidence": SE3, **({"lit": True} if n == "four" else {})}
                        for n, sv in subs]}
              for k, v, subs in (("one", "true", (("one", "true"), ("two", "true"), ("three", "false"))),
                                 ("two", "false", (("four", "false"), ("five", "true"), ("six", "open"))),
                                 ("three", "open", (("seven", "open"), ("eight", "true"), ("nine", "open"))))],
    close="What it means | the answer turns on the lit test, and the three open tests are what the next round of work must settle.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Question 110 over two lines. Answer head 30, answer line 75 over two lines.
With 2 or 3 key questions: key question 52 over two lines, sub question 60, evidence 85 over two lines.
With 3 key questions that hold 8 or 9 sub questions in all: sub question 44 and evidence 60.
With 4 key questions: key question 34, sub question 32, evidence 60. Verdict words 12.
Closing line 140, with 'Lead words | rest' to bold the lead. In Empacta (Aptos, a wider font) take about a tenth off
each sub question and evidence limit.
How to read it. The question sits at the top beside the navy question disc, the overall answer on the right with its own
mark. The trunk drops from the question disc and the bus carries it to 2 to 4 key questions. Each key question carries its
own verdict mark, and its sub questions hang on its spine as beads: 1 to 3 per key question with 2 or 3 key questions,
1 or 2 with 4 key questions, 4 to 9 in all. The rows share one gap, which opens up to fill the page when the columns are short.
Verdicts: 'true' is a navy disc with a tick, 'false' a white disc with a cross, 'open' a dashed ring with a question mark.
The shape carries the verdict, so it still reads in black and white. Set 'lit': true on the one sub question the answer
turns on: one accent path runs from the question disc to its bead, the bead takes the accent colour and its words sit on
a pale accent band. Light one only. The counts at the foot are made from the beads: never type them.
The build prints a FIT line when a column runs past the foot, or when a page breaks the counts above, and then marks the
page itself with an accent 'Over the limits' note at the foot, so a broken page cannot be sent by mistake."""

# ---------------------------------------------------------------- grid, inches
ACC = RED
Q_D, Q_Y = 0.80, 1.20                      # the question disc
QX, QW = 1.32, 7.60                        # question text
AX = 9.30                                  # answer block
BUS_Y = 2.26
KQ_Y, KQ_H = 2.38, 0.62                    # key question row
SUB_Y0, SUB_Y1 = 3.20, 5.94
COL_GAP = 0.34
ROLL_D, BEAD_D = 0.46, 0.34
SPINE_DX = Q_D / 2                         # every spine sits this far in from its column edge, so the trunk is straight
TEXT_DX = 0.78
ROW_GAP = 0.12
GAP_MAX = 1.00                             # short columns open their gaps up to this, so the beads fill the page
ACC_TINT = "FCE2DE"                        # pale accent band behind the lit test; rebrand moves it to the accent hue
LIT_W = 2.5
RULE_Y, CLOSE_Y, CLOSE_H = 6.04, 6.10, 0.62
TALLY_W = 3.70


# ---------------------------------------------------------------- the verdict mark
def mark(s, cx, cy, d, verdict, name, lit=False):
    """A verdict mark: tick in a filled disc, cross in an open disc, question mark in a dashed ring."""
    x, y = cx - d / 2, cy - d / 2
    if verdict == "true":
        named(box(s, x, y, d, d, fill=ACC if lit else NAVY, kind=MSO_SHAPE.OVAL), name)
        k = d / 2
        curve(s, [(cx - 0.42 * k, cy + 0.02 * k), (cx - 0.12 * k, cy + 0.32 * k), (cx + 0.44 * k, cy - 0.30 * k)],
              name + " tick", color=WHITE, w=max(1.5, d * 5.5), head=False)
    elif verdict == "false":
        named(box(s, x, y, d, d, fill=ACC if lit else WHITE, line=ACC if lit else NAVY, lw=1.5, kind=MSO_SHAPE.OVAL),
              name)
        k = d * 0.20
        c = WHITE if lit else NAVY
        rule(s, cx - k, cy - k, cx + k, cy + k, name + " cross one", color=c, w=max(1.5, d * 5.0))
        rule(s, cx - k, cy + k, cx + k, cy - k, name + " cross two", color=c, w=max(1.5, d * 5.0))
    else:
        named(box(s, x, y, d, d, fill=ACC if lit else WHITE, line=ACC if lit else MID, lw=1.5, dash=not lit,
                  kind=MSO_SHAPE.OVAL), name)
        pt = (16 if lit else 12) if d < 0.5 else 16  # white on the accent: 16 pt bold counts as large text
        write(s, x, y, d, d, [("?", 1, lit)], name + " sign", pt=pt, color=WHITE if lit else MID, anchor=MIDDLE,
              align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------- parts of the page
def head(s, c):
    named(box(s, L, Q_Y, Q_D, Q_D, fill=NAVY, kind=MSO_SHAPE.OVAL, paras=[("?", 1, True)], pt=32, color=WHITE,
              floor=32, inset=0.0), "Question disc")
    write(s, QX, Q_Y - 0.06, QW, 0.92, [(c["question"], 1, False)], "Question", pt=22, color=NAVY, anchor=MIDDLE)
    rule(s, AX - 0.24, Q_Y, AX - 0.24, Q_Y + Q_D, "Answer divider", color=PALE, w=1.0)
    a = c["answer"]
    mark(s, AX + 0.30, Q_Y + 0.30, 0.60, a["verdict"], "Answer mark")
    write(s, AX + 0.76, Q_Y - 0.04, R_ - AX - 0.76, 0.36, [(a["head"], 1, True)], "Answer head", pt=16, color=NAVY,
          anchor=MIDDLE)
    write(s, AX + 0.76, Q_Y + 0.34, R_ - AX - 0.76, 0.50, [(a["line"], 1, False)], "Answer line", pt=12, color=INK)


def columns(n):
    w = (R_ - L - COL_GAP * (n - 1)) / n
    return [L + i * (w + COL_GAP) for i in range(n)], w


def heights(b, tw):
    """Height of each sub question and of its evidence, measured in the font at the column width."""
    # Aptos (Empacta): the page check measures it up to 7.5% wider than kit does, so measure on a narrower column
    m = (tw - 0.02) / (1.075 if __import__("kit").FONT == "Aptos" else 1.0)
    return [(lines_needed(sub["question"], 12, True, m) * 0.20 + 0.08,
             lines_needed(sub["evidence"], 12, False, m) * 0.20 + 0.08) for sub in b["subs"]]


def branch(s, b, i, x, w, k0, tops):
    """One key question: its roll-up mark on the bus, its words, its spine and the beads that hang on it."""
    n = f"Key question {i + 1}"
    sx = x + SPINE_DX
    rule(s, sx, BUS_Y, sx, KQ_Y + 0.08, n + " drop", color=MID, w=1.25)
    mark(s, sx, KQ_Y + 0.08 + ROLL_D / 2, ROLL_D, b["verdict"], n + " mark")
    write(s, x + TEXT_DX, KQ_Y, w - TEXT_DX, KQ_H, [(b["question"], 1, False)], n, pt=16, color=NAVY)
    tw = w - TEXT_DX
    beads = []
    for j, sub in enumerate(b["subs"]):
        m = f"Sub question {k0 + j + 1}"
        qh, eh = heights(b, tw)[j]
        y = tops[j]
        lit = sub.get("lit", False)
        if lit:
            named(box(s, x + TEXT_DX - 0.10, y - 0.05, w - TEXT_DX + 0.10, qh + eh + 0.06, fill=ACC_TINT), m + " lit band")
        write(s, x + TEXT_DX, y, tw, qh, [(sub["question"], 1, True)], m, pt=12, color=NAVY if lit else INK)
        write(s, x + TEXT_DX, y + qh - 0.02, tw, eh, [(sub["evidence"], 1, False)], m + " evidence", pt=12,
              color=NAVY if lit else INK)
        beads.append((y + 0.13, sub, m))
    if y + qh + eh > SUB_Y1 + 0.01:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: {n} runs past the foot of the page (shorten its sub questions "
                             "or evidence, or give it fewer sub questions)")
    top = KQ_Y + 0.08 + ROLL_D
    rule(s, sx, top, sx, beads[-1][0], n + " spine", color=MID, w=1.25)
    for cy, sub, m in beads:
        lit = sub.get("lit", False)
        if lit:
            rule(s, sx, top, sx, cy, n + " spine lit", color=ACC, w=LIT_W)
        rule(s, sx, cy, x + TEXT_DX - 0.10, cy, m + " twig", color=ACC if lit else MID, w=LIT_W if lit else 1.25)
    for cy, sub, m in beads:
        mark(s, sx, cy, BEAD_D, sub["verdict"], m + " bead", lit=sub.get("lit", False))


def tree(s, c):
    bs = c["branches"]
    xs, w = columns(len(bs))
    trunk_x = L + Q_D / 2
    rule(s, trunk_x, Q_Y + Q_D, trunk_x, BUS_Y, "Trunk", color=MID, w=1.25)
    rule(s, trunk_x, BUS_Y, xs[-1] + SPINE_DX, BUS_Y, "Bus", color=MID, w=1.25)
    rule(s, L, KQ_Y + KQ_H + 0.10, R_, KQ_Y + KQ_H + 0.10, "Key question rule", color=PALE, w=0.75)
    lit_b = next((i for i, b in enumerate(bs) if any(sub.get("lit") for sub in b["subs"])), None)
    if lit_b is not None:                         # one accent path from the question to the test it turns on
        lx = xs[lit_b] + SPINE_DX
        rule(s, trunk_x, Q_Y + Q_D, trunk_x, BUS_Y, "Trunk lit", color=ACC, w=LIT_W)
        if lx > trunk_x:
            rule(s, trunk_x, BUS_Y, lx, BUS_Y, "Bus lit", color=ACC, w=LIT_W)
        rule(s, lx, BUS_Y, lx, KQ_Y + 0.08, f"Key question {lit_b + 1} drop lit", color=ACC, w=LIT_W)
    if len(bs) == 4 and max(len(b["subs"]) for b in bs) > 2:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: at four key questions each takes 2 sub questions at most")
    if not 2 <= len(bs) <= 4 or max(len(b["subs"]) for b in bs) > 3:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the tree takes 2 to 4 key questions and 3 sub questions at most each")
    # sub questions line up in rows across the columns; spare room under the rows opens the gaps, up to a limit
    hs = [heights(b, w - TEXT_DX) for b in bs]
    rows = max(len(b["subs"]) for b in bs)
    row_h = [max(q + e for h in hs if j < len(h) for q, e in [h[j]]) for j in range(rows)]
    gap = ROW_GAP if rows < 2 else min(GAP_MAX, max(ROW_GAP, (SUB_Y1 - SUB_Y0 - sum(row_h)) / (rows - 1)))
    tops, y = [], SUB_Y0
    for h in row_h:
        tops.append(y)
        y += h + gap
    k = 0
    for i, (b, x) in enumerate(zip(bs, xs)):
        branch(s, b, i, x, w, k, tops)
        k += len(b["subs"])


def foot(s, c):
    rule(s, L, RULE_Y, R_, RULE_Y, "Closing rule", color=MID, w=1.0)
    counts = {"true": 0, "false": 0, "open": 0}
    for b in c["branches"]:
        for sub in b["subs"]:
            counts[sub["verdict"]] += 1
    x = L
    slot = TALLY_W / 3
    cy = CLOSE_Y + CLOSE_H / 2
    for v in ("true", "false", "open"):
        mark(s, x + 0.15, cy, 0.30, v, f"Count {v} mark")
        write(s, x + 0.40, cy - 0.15, slot - 0.44, 0.30, [(f"{counts[v]} {c['marks'][v]}", 1, False)],
              f"Count {v}", pt=12, color=INK, anchor=MIDDLE)
        x += slot
    rule(s, L + TALLY_W + 0.10, CLOSE_Y + 0.06, L + TALLY_W + 0.10, CLOSE_Y + CLOSE_H - 0.06, "Count divider",
         color=PALE, w=1.0)
    tb = write(s, L + TALLY_W + 0.30, CLOSE_Y, R_ - L - TALLY_W - 0.30, CLOSE_H, [(plain(c["close"]), 1, False)],
               "Closing line", pt=16, color=NAVY, anchor=MIDDLE)
    bold_leads(tb, [c["close"]])


def draw(slide, c):
    n0 = len(STATE["warn"])
    head(slide, c)
    tree(slide, c)
    foot(slide, c)
    tidy_footer(slide)
    if len(STATE["warn"]) > n0:                     # a page over its limits is marked on the slide, so it cannot go out
        named(box(slide, 8.40, 6.66, R_ - 8.40, 0.36, fill=WHITE, line=ACC, lw=2.0,
                  paras=[("Over the limits: see the FIT lines. Do not send", 1, True)], pt=14, color=ACC, floor=14,
                  inset=0.06), "Over the limits note")


if __name__ == "__main__":
    make("issue_tree_verdicts", draw, CONTENT, "issue_tree_verdicts.pptx", NOTES)
    make("issue_tree_verdicts", draw, [ALT, ALT2, ALT3], "issue_tree_verdicts_alt.pptx", NOTES)
    make("issue_tree_verdicts", draw, STRESS, "issue_tree_verdicts_stress.pptx", NOTES)
