"""Return matrix with meters: a table where every row speaks its own language. One row is words, one is dashed chips over small fading columns
with a shared dashed line, one is ranges and one is a five block level meter. One idea: nine choices compared on five measures without a dull cell.
Heads are dark tabs with round tops, row names carry line icons in rings. Takes 5 to 10 columns."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Nine training courses compared by the pay rise that follows", "sub": "", "no": 37, "source": "(1) Points above 4%, the usual yearly pay rise without a course. Source: Survey of 2,400 learners one year after the course. Sample figures.",
    "corner": "Course", "line": 4.0,
    "rows": ["Form of Study", "Above Usual^^1^^", ("badge-percent", "Pay Rise"), ("clock", "Time to\nFinish"), ("triangle-alert", "Main Risk"), ("users-round", "Open Jobs\n(1 is few,\n5 is many)")],
    "cols": [("Welding", "Full Time\n(Grant Paid)", "9 to 11 pts", (13, 15), "6 months", "Few places\nin the class", 5), ("Nursing\nAide", "Full Time\n(Grant Paid)", "5 to 7 pts", (9, 11), "9 months", "Night shifts", 5),
             ("Truck\nDriving", "Weekend", "7 to 8 pts", (11, 12), "3 months", "Long wait\nfor the test", 4), ("Web Design", "Evening", "2 to 5 pts", (6, 9), "8 months", "Many rivals", 2),
             ("Book\nKeeping", "Evening", "1 to 3 pts", (5, 7), "5 months", "New software", 2), ("Heat Pump\nFitting", "Weekend", "10 to 13 pts", (14, 17), "4 months", "State support\nmay end", 5),
             ("Cooking", "Evening", "0 to 2 pts", (4, 6), "3 months", "Low first pay", 3), ("Languages", "Online\n(Own Pace)", "1 to 4 pts", (5, 8), "12 months", "Half of them\ndrop out", 3),
             ("Lab Work", "Full Time\n(Own Cost)", "4 to 6 pts", (8, 10), "10 months", "Few jobs in\nsmall towns", 1)],
    "close": ("graduation-cap", "Heat pumps, welding and truck driving bring the largest pay rise, and they take six months or less. All three also have many open jobs, so they should fill the new classrooms first.")}
ALT = dict(CONTENT, title="Six training courses compared by the pay rise that follows", cols=CONTENT["cols"][:2] + CONTENT["cols"][3:7], close=("graduation-cap", "Heat pump fitting and welding bring the largest pay rise, and both have many open jobs."))
STRESS = dict(CONTENT, title="Ten courses keep every chip, column and meter in its cell", cols=CONTENT["cols"] + [("Crane Work", "Weekend", "12 to 14 pts", (16, 18), "2 months", "Work at a\ngreat height", 4)],
              close=("graduation-cap", "Crane work, heat pumps, welding and truck driving bring the largest pay rise, and they take six months or less. All four also have many open jobs."))
NOTES = "5 to 10 columns: name, type (up to 3 lines), dashed chip, low and high return in %, range, risk (2 lines), level 1 to 5. The column height follows the middle of the range. The dashed line marks one shared rate on the same scale."


def draw(s, c):
    linepage(s, c, c["no"])
    n = len(c["cols"])
    x0, x1, lab = 40, 1361, 171
    w = (x1 - x0 - lab) / n
    X = [x0] + [x0 + lab + w * k for k in range(n + 1)]
    Y = [209, 279, 387, 469, 556, 639]
    for k in range(n + 1):
        a, b = X[k], X[k + 1]
        pol(s, corner(a, 138, b, 201, 12, "tl tr"), fill=[(0, "143A66"), (100, NAVY)], name="Column head")
        if k:
            ln(s, a, 151, a, 201, "44648A", .75, name="Head divider")
        rich(s, a + 3, 148, b - 3, 201, c["corner"] if k == 0 else c["cols"][k - 1][0], 13.5 if n < 10 else 12.5, WHITE, True, "c", "m", gap=.92, name="Column head text")
    box(s, x0, Y[0], x1, Y[-1], line="CFD2D7", lw=1.0, name="Table frame")
    for y in Y[1:-1]:
        ln(s, x0, y, x1, y, "CFD2D7", 1.0, name="Row rule")
    for x in X[1:-1]:
        ln(s, x, Y[0], x, Y[-1], "CFD2D7", 1.0, name="Column rule")
    r, ink = c["rows"], "1F3350"
    rich(s, 82, Y[0], 206, Y[1], r[0], 12, ink, anchor="m", name="Row name")
    chip(s, 50, 289, 201, 313, r[1], 11, ink, "7DA7DE", name="Chip name")
    for (icn, t), a, b in zip(r[2:], (321, 387, 469, 556), (387, 469, 556, 639)):
        ring_icon(s, icn, 79, (a + b) / 2, 25.5, "14294D", lw=1.5, weight=1.3)
        rich(s, 112, a + 2, 209, b - 2, t, 11.5, ink, anchor="m", gap=.94, name="Row name")
    base = 386
    unit = 50 / max(13, max(sum(q[3]) / 2 for q in c["cols"]))              # page units for one point of return
    pt = 11.5 if n < 10 else 10.5
    for q, a, b in zip(c["cols"], X[1:-1], X[2:]):
        m = (a + b) / 2
        _, kind, extra, (lo, hi), add, risk, lev = q
        rich(s, a + 3, Y[0], b - 3, Y[1], kind, pt, ink, align="c", anchor="m", gap=.94, name="Type")
        cw = min(92, w - 20)
        chip(s, m - cw / 2, 289, m + cw / 2, 313, extra, 11 if n < 10 else 10.5, "14294D", "7DA7DE", name="Extra return")
        h = (lo + hi) / 2 * unit
        box(s, m - 20.5, base - h, m + 20.5, base, fill=[(0, "159083"), (22, "3BA397"), (100, "C4E6E2")], ang=90, name="Return column")
        rich(s, a + 2, base - h - 18, b - 2, base - h, f"{lo}% to {hi}%", 11 if n < 10 else 10.5, "10161E", align="c", anchor="m", name="Return range")
        rich(s, a + 3, Y[2], b - 3, Y[3], add, 12 if n < 10 else 11, ink, align="c", anchor="m", name="Added return")
        rich(s, a + 3, Y[3], b - 3, Y[4], risk, pt + .5, ink, align="c", anchor="m", gap=.94, name="Main risk")
        meter(s, m, (Y[4] + Y[5]) / 2 + 2, lev, w=min(20, (w - 16) / 5), lit=AMBER, rest="CDD2DB")
    ty = base - c["line"] * unit
    ln(s, X[1] + 19, ty, x1 - 12, ty, "4B535D", 1.0, dash="dash", name="Shared rate line")
    swoop(s, 671, 741, c["close"][1], c["close"][0], 14)


make("return_matrix_meters", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
