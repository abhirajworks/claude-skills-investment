"""Blank design template: option decision path. A ladder of yes or no questions runs down the left. At each question one answer
leaves to the right for a recommended option, and the other drops to the next question; the last question's other answer goes to the last
option. The options stand in a column on the right, each level with the question that leads to it. The company's own answers are
given, so its route through the ladder is worked out, drawn in the one bright colour, and ends at the option it lands on, marked by a bright bar. A closing line sits under a rule at the foot. All words live in CONTENT; draw() holds layout only. Works for 3 to 5
options (2 to 4 questions). Needs qkit.py."""
from qkit import (BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MSO_SHAPE, NAVY, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, curve, group, lead_run, make, named, plain, rule, tidy_footer, write)
from kit import RED, STATE, _width, lines_needed  # noqa: E402

GREY = "A7B4BF"
PALE = "D5DCE2"
SOFT = "56636D"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "read": "Read down the questions. The company's answers trace the bright route to the option it should take",
    "words": {"yes": "Yes", "no": "No", "pick": "Recommended"},
    "questions": [
        {"q": "Question one asks a plain yes or no test", "exit": "no", "why": "short line on the company's answer and the fact behind it"},
        {"q": "Question two asks the next test", "exit": "yes", "why": "short line on the company's answer and the fact behind it"},
        {"q": "Question three asks the last test", "exit": "yes", "why": "short line on the company's answer and the fact behind it"},
    ],
    "answers": ["yes", "no", "yes"],
    "options": [
        {"name": "Option one", "line": "Short line on what this option means and what it costs"},
        {"name": "Option two", "line": "Short line on what this option means and what it costs"},
        {"name": "Option three", "line": "Short line on what this option means and what it costs"},
        {"name": "Option four", "line": "Short line on what this option means and what it costs"},
    ],
    "close": "What it means | Closing line says what the recommended option needs next, and which answer would change it",
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           questions=CONTENT["questions"][:2], answers=["yes", "yes"],
           options=[dict(o, line="A longer line on what this option means, what it costs and how long it takes") for o in CONTENT["options"][:3]])
ALT2 = dict(CONTENT, questions=CONTENT["questions"] + [{"q": "Question four asks one more test", "exit": "no",
                                                         "why": "short line on the company's answer and the fact behind it"}],
            answers=["yes", "no", "no", "no"], options=CONTENT["options"] + [{"name": "Option five", "line": "Short line on what this option means and what it costs"}])

STRESS = dict(ALT2, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              read="Read down the questions from the top. The company's own answers trace the bright route to the option it should take",
              questions=[dict(q, q="A longer question asks a plain yes or no test of the deal", why="a longer line on the company's answer and the fact that settles it")
                         for q in ALT2["questions"]],
              options=[{"name": "A longer option name", "fig": "Rs 1,200 Cr", "line": "A longer line on what this option means, what it costs and when"} for _ in range(5)],
              close="What it means for the deal | A longer closing line says what the recommended option needs next, and which single answer would change it")

# a real case: how to fund a second plant
CASE = dict(CONTENT, title="With debt under 2 times EBITDA and a willing founder, the plant should be funded by a bank loan",
            read="Four funding routes for the Rs 120 Cr plant, tested in the order a lender would ask",
            questions=[
                {"q": "Is net debt over 2 times EBITDA after the plant?", "exit": "yes", "why": "1.4 times on the FY2026 plan"},
                {"q": "Will the founder give up control?", "exit": "no", "why": "up to 26% to a minority investor"},
                {"q": "Does the plant pay back inside five years?", "exit": "yes", "why": "in four years at 70% use"},
            ],
            answers=["no", "yes", "yes"],
            options=[{"name": "Raise equity first", "fig": "26% given up", "line": "A minority round before any new debt"},
                     {"name": "Lease the plant", "fig": "about 13%", "line": "Keep it off the books, at a higher cost"},
                     {"name": "Bank term loan", "fig": "about 10%", "line": "Rs 120 Cr over seven years at about 10%"},
                     {"name": "Phase the plant", "fig": "Rs 60 Cr now", "line": "Build half now and the rest from cash"}],
            close="What it means | A term loan fits today, but a slower payback would push the plant into two phases")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Reading line 110. Question 60. Why line 70. Option name 26, option figure 16 (optional, printed after the name only when given), option line 60. Closing
line 150, with the lead words before the bar in bold.
questions: 2 to 4, top to bottom. exit is the answer (yes or no) that leaves the ladder at that question for its own option; the
other answer goes on to the next question. The last question's other answer leads to the last option, so there is one more option
than questions. answers are the company's own answers, one per question; its route, the option it lands on and the hero are worked
out from them, never typed. why is the fact behind the company's answer. The answer word is put in front of it, so do not start with yes or no. Each question is one group, each option is one group."""

QX = L + 0.42                      # the diamonds, the spine words to their left
QW = 5.4                           # question text
OX = 8.85                          # the options
DM = 0.3                           # diamond


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.02) * pt * 1.2 / 72 + 0.08


def draw(s, c):
    qs, ops, ans = c["questions"], c["options"], c["answers"]
    n = len(qs)
    if len(ops) != n + 1:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: {n} questions need {n + 1} options and there are {len(ops)}")
    if len(ans) != n:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: give one answer per question")
    # walk the company's answers to its option
    land, stop = n, n - 1
    for i, q in enumerate(qs):
        if ans[i] == q["exit"]:
            land, stop = i, i
            break
    if land == n and ans[-1] == qs[-1]["exit"]:
        land = n - 1
    w = c["words"]
    other = {"yes": w["no"], "no": w["yes"]}
    gr = group(s, "Reading line")
    rh = tall(c["read"], BODY_PT, R_ - L)
    write(gr, L, TOP, R_ - L, rh, [(c["read"], 1, False)], "Reading line", color=SOFT)
    gf = group(s, "Closing")
    fh = tall(c["close"], BODY_PT, R_ - L)
    fy = BOTTOM - fh
    rule(gf, L, fy - 0.12, R_, fy - 0.12, "Closing rule", color=NAVY, w=1.0)
    tb = write(gf, L, fy, R_ - L, fh, [(plain(c["close"]), 1, False)], "Closing line", color=INK)
    bold_leads(tb, [c["close"]])
    # rows: one per question, plus one for the last option
    y0, y1 = TOP + rh + 0.35, fy - 0.4
    rows = n + 1
    first, last = y0 + 0.2, y1 - 0.45
    step = (last - first) / (rows - 1)
    ys = [first + step * k for k in range(rows)]
    if step < 0.78:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: {n} questions need more height than the page has; use fewer")
    dx = QX + DM / 2
    tx = QX + DM + 0.16                                        # question text and answer line
    for i, q in enumerate(qs):
        g = group(s, f"Question {i + 1}")
        y = ys[i]
        on = i <= stop
        named(box(g, QX, y - DM / 2, DM, DM, fill=NAVY if on else WHITE, line=NAVY if on else GREY, lw=1.5, kind=MSO_SHAPE.DIAMOND),
              f"Question {i + 1} diamond")
        # the exit runs as one line from the diamond's right point to its option, the question above it, the answer below
        taken_exit = on and ans[i] == q["exit"]
        col, lw = (RED, 2.25) if taken_exit else (GREY if on else PALE, 1.0)      # a question never asked fades
        curve(g, [(QX + DM, y), (OX - 0.14, y)], f"Question {i + 1} exit line", color=col, w=lw)
        qh = tall(q["q"], H_PT, QW)
        write(g, tx, y - 0.06 - qh, QW, qh, [(q["q"], 1, False)], f"Question {i + 1} text", pt=H_PT, color=NAVY if on else SOFT)
        if qh > 0.4:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: question {i + 1} runs past one line; shorten it")
        ew = _width(w[q["exit"]], BODY_PT, False) + 0.1
        write(g, tx + QW + 0.12, y - 0.33, ew, 0.27, [(w[q["exit"]], 1, False)], f"Question {i + 1} exit word",
              color=NAVY if taken_exit else SOFT, anchor=MIDDLE)
        if on:
            a = ans[i]
            tb = write(g, tx, y + 0.06, QW, 0.28, [(w[a], 1, True)], f"Question {i + 1} answer and why", color=NAVY, anchor=MIDDLE)
            lead_run(tb, ", " + q["why"], INK)
            if _width(w[a], BODY_PT, True) + _width(", " + q["why"], BODY_PT, False) > QW - 0.05:
                STATE["warn"].append(f"FIT slide {STATE['slide']}: the why line of question {i + 1} runs past one line; shorten it")
        # the other answer drops down the spine to the next question, or for the last question on to the last option
        down_taken = on and ans[i] != q["exit"]
        col, lw = (RED, 2.25) if down_taken else (GREY if on else PALE, 1.0)
        if i < n - 1:
            curve(g, [(dx, y + DM / 2), (dx, ys[i + 1] - DM / 2 - 0.03)], f"Question {i + 1} next line", color=col, w=lw)
        else:
            curve(g, [(dx, y + DM / 2), (dx, ys[n]), (OX - 0.14, ys[n])], f"Question {i + 1} last line", color=col, w=lw)
        ow = dx - 0.08 - L                                     # the spine word sits just under the diamond it leaves, left of the spine
        write(g, L, y + DM / 2 + 0.01, ow, 0.27, [(other[q["exit"]], 1, False)], f"Question {i + 1} other word",
              color=NAVY if down_taken else SOFT, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
        if _width(other[q["exit"]], BODY_PT, False) > ow:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: the answer words are too long for the spine; keep them short")
    # the options: each level with the question that leads to it, the company's in the bright colour
    for k, o in enumerate(ops):
        g = group(s, f"Option {k + 1}")
        y = ys[min(k, rows - 1)]
        hit = k == land
        ow = R_ - OX
        nm = o["name"]
        lh = tall(o["line"], BODY_PT, ow)
        if hit:                                   # the company's option: a bar in the bright colour, the pick word on the line in
            rule(g, OX - 0.1, y - 0.18, OX - 0.1, y + 0.13 + lh - 0.06, f"Option {k + 1} pick bar", color=RED, w=3.0)
            pw = _width(w["pick"], BODY_PT, True) + 0.1
            write(g, OX - 0.22 - pw, y - 0.31, pw, 0.28, [(w["pick"], 1, True)], f"Option {k + 1} pick word", color=NAVY, anchor=MIDDLE,
                  align=PP_ALIGN.RIGHT)
        tb = write(g, OX, y - 0.2, ow, 0.34, [(nm, 1, True)], f"Option {k + 1} name", pt=H_PT, color=NAVY if hit else SOFT)
        fw = 0.0
        if o.get("fig"):                          # an optional figure after the name, printed only when given
            lead_run(tb, ", " + o["fig"], NAVY if hit else SOFT)
            fw = _width(", " + o["fig"], BODY_PT, False)
        write(g, OX, y + 0.13, ow, lh, [(o["line"], 1, False)], f"Option {k + 1} line", color=INK if hit else SOFT)
        if lh > 0.6 or _width(nm, H_PT, True) + fw > ow:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: option {k + 1} runs past its room; shorten it")
    tidy_footer(s)


if __name__ == "__main__":
    make("option_decision_path", draw, CONTENT, "option_decision_path.pptx", NOTES)
    make("option_decision_path", draw, [ALT, ALT2], "option_decision_path_alt.pptx", NOTES)
    make("option_decision_path", draw, [STRESS, CASE], "option_decision_path_stress.pptx", NOTES)
