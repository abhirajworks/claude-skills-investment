"""Blank design template: a calendar grid. Callout boxes run across the top and drop leader lines onto a week grid.
The grid has a left column of activity rows, a band of week columns, coloured markers placed in the cells, one span bar
drawn across weeks, then a Count column and an audience column on the right. A key line reads the markers, two note
boxes and a split count bar sit below, and one closing bar ends the page. All words live in CONTENT.
draw() takes 4 to 8 activity rows and 3 to 6 week columns. At 6 rows and 4 weeks an audience line holds about 46
characters and an activity name about 30. All editable PowerPoint, no pictures.
"""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN,
                  R_, RED, TOP, TOPA, WHITE, box, group, make, named, rule, tidy_footer, write)

# ---------------------------------------------------------------- grid, inches
LBL = 2.46                    # left column of activity rows
AUDW = 2.86                   # audience column
CW = 0.66                     # count column
WX = L + LBL                  # first week column starts here
AX = R_ - AUDW                # audience column starts here
CX = AX - CW                  # count column starts here

CALL_Y, CALL_H = TOP, 0.72    # callout band across the top
BRACE_Y = 2.00                # the bracket that marks the repeated weeks
HY, HH = 2.12, 0.34           # week header row
GY, GH = HY + HH, 2.16        # week grid
GB = GY + GH
KY, KH = GB + 0.08, 0.38      # key line
NY, NH = KY + KH + 0.14, 0.94  # note boxes and the split count bar
CLOSE_H = 0.42                # closing bar, sitting on BOTTOM

PAD = 0.11
TILE = 0.64                   # count tile on the key line


def wx(p, ww):
    """Page x of a position measured in week columns from the first week."""
    return WX + p * ww


# ---------------------------------------------------------------- content
def row(name, marks, count="XX", span=None, aud="Group one, Group two and the staff"):
    return {"name": name, "marks": marks, "span": span or [], "count": count, "audience": aud}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "row_head": "Activities",
    "count_head": "Count",
    "aud_head": "Audience",
    "weeks": ["Week 1", "Week 2", "Week 3", "Week 4"],
    "rows": [
        row("Activity one", [(0.45, "a"), (2.45, "a")], aud="Group one, Group two and the staff"),
        row("Activity two", [(1.00, "a"), (3.00, "a")], span=[(0.52, 1.00), (2.52, 3.00)], aud="Group three only, no wider audience"),
        row("Activity three", [(1.18, "a"), (3.18, "a")], aud="Group one and Group two"),
        row("Activity four", [(1.38, "b"), (3.38, "b")], aud="Group two and the wider audience"),
        row("Activity five", [(0.40, "a"), (1.40, "a"), (2.40, "a"), (3.40, "a")], "XX", aud="Group two, Group four, Group five"),
        row("Activity six", [(0.40, "a"), (1.40, "a"), (2.40, "a"), (3.40, "a")], "XX", aud="Group two, Group four, Group five"),
    ],
    "gap": (1.04, 1.58, 2),         # from, to, the row boundary it sits on
    "bracket": (4, 6),              # the block of rows the dashed outline holds
    "callouts": [
        {"x": L, "w": 3.40, "anchor": 2.90, "text": "Short note on what this block of rows shows and why the timing of it matters here"},
        {"x": 3.84, "w": 1.68, "anchor": 4.62, "text": "Short note on the gap between two steps"},
        {"x": 5.68, "w": 3.32, "anchor": 6.60, "text": "Short note on what the markers in this column mean for the plan and for the team"},
        {"x": 9.18, "w": R_ - 9.18, "anchor": 9.70, "text": "Short note on how the later columns repeat the earlier ones, and what that leaves for preparation"},
    ],
    "key": [("a", "Marker type one"), ("b", "Marker type two"), ("bar", "Span across weeks"), ("rep", "Repeated weeks")],
    "total": "XX",
    "total_line": "What the total count stands for",
    "notes": [
        "Short note on the load the lower rows carry, and the change that would take it down",
        "Short note on what the middle rows do well, and where they still fall short of the aim",
    ],
    "split": {"head": "XX of the XX items sit in the first block of rows",
              "parts": [(8, "XX", "Group labels one and two"), (6, "XX", "Group labels three, four")]},
    "closing": "Closing line states the action the page asks for, in one plain sentence",
}


def alt_rows(n, weeks):
    out = []
    for i in range(n):
        p = 0.35 + 0.12 * (i % 4)
        marks = [(p + k, "b" if i % 4 == 3 else "a") for k in range(0, weeks, 1 if i >= n - 2 else 2)]
        out.append(row(f"Activity {i + 1}", marks, "XX", aud="Group one, Group two and the staff"))
    return out


ALT = {**CONTENT,
       "title": "Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
       "weeks": ["Week 1", "Week 2", "Week 3"],
       "rows": alt_rows(4, 3),
       "gap": (1.10, 1.62, 1),
       "bracket": (2, 4),
       "callouts": [{**c} for c in CONTENT["callouts"]]}
ALT["rows"][1]["span"] = [(0.50, 1.00)]

ALT2 = {**CONTENT,
        "weeks": [f"Week {i + 1}" for i in range(6)],
        "rows": alt_rows(8, 6),
        "gap": (1.06, 1.54, 3),
        "bracket": (6, 8)}
ALT2["rows"][1]["span"] = [(0.50, 1.00), (3.50, 4.00)]

LONG_AUD = "Group one, Group two and the staff"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "row_head": "Activities and steps",
    "count_head": "Count",
    "aud_head": "Audience for each row",
    "weeks": ["Week 1 of the plan", "Week 2 of the plan", "Week 3 of the plan", "Week 4 of the plan"],
    "rows": [row(f"A longer activity name {w}", m, "XXX", s, LONG_AUD) for w, m, s in (
        ("one", [(0.45, "a"), (2.45, "a")], None),
        ("two", [(1.00, "a"), (3.00, "a")], [(0.52, 1.00), (2.52, 3.00)]),
        ("three", [(1.18, "a"), (3.18, "a")], None),
        ("four", [(1.38, "b"), (3.38, "b")], None),
        ("five", [(0.40, "a"), (1.40, "a"), (2.40, "a"), (3.40, "a")], None),
        ("six", [(0.40, "a"), (1.40, "a"), (2.40, "a"), (3.40, "a")], None))],
    "gap": (1.04, 1.58, 2),
    "bracket": (4, 6),
    "callouts": [
        {"x": L, "w": 3.40, "anchor": 2.90, "text": "A much longer note on what this block of rows shows, why the timing matters and what it costs the team each week"},
        {"x": 3.84, "w": 1.68, "anchor": 4.62, "text": "A longer note on the gap between two of the steps here"},
        {"x": 5.68, "w": 3.32, "anchor": 6.60, "text": "A much longer note on what the markers in this column mean for the plan, for the team and for the weeks that follow"},
        {"x": 9.18, "w": R_ - 9.18, "anchor": 9.70, "text": "A much longer note on how the later columns repeat the earlier ones, and what that leaves for preparation by the team and by the wider audience"},
    ],
    "key": [("a", "A longer key label"), ("b", "A longer key label"), ("bar", "A longer key label"), ("rep", "A longer key label")],
    "total": "XXX",
    "total_line": "A longer line on what the count means",
    "notes": [
        "A much longer note on the load the lower rows carry, on the change that would take it down and on how long that change would take to land",
        "A much longer note on what the middle rows do well, where they still fall short of the aim, and what the team would have to add to close the difference",
    ],
    "split": {"head": "XXX of the XXX items sit in the first block",
              "parts": [(8, "XXX", "A longer group label"), (6, "XXX", "A longer group label")]},
    "closing": "Closing line states the action the page asks for, in one plain sentence that runs to the end of the band",
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Activity name 30 at 6 rows. Week heading 18. Count 3. Audience 34.
Callout 1 and 3 hold 115, callout 2 holds 55, callout 4 holds 145. Key label 18. Total line 40. Note box 140 each.
Split heading 50, split label 22, split number 3. Closing line 90.
Markers: each marker sits at a position measured in week columns from the left edge of the first week, so 1.40 is
40 per cent across the second week. Two marker shapes are built in: a triangle and a diamond. A span bar is drawn
from one position to another in the same way, and a row can hold more than one.
The pale panel behind the later weeks marks them as a repeat of the earlier ones. The dashed outline holds one block
of rows and ties to the split count bar at the foot.
To add or remove a row or a week, start from the alt file: slide 2 has 4 rows and 3 weeks, slide 3 has 8 rows and
6 weeks. Each row, each callout and the split panel is one group."""

MARKS = {"a": RED, "b": NAVY}


# ---------------------------------------------------------------- parts
def marker(g, kind, cx, cy, size, name):
    shape = MSO_SHAPE.ISOSCELES_TRIANGLE if kind == "a" else MSO_SHAPE.DIAMOND
    h = size * 0.92 if kind == "a" else size * 0.86
    return named(box(g, cx - size / 2, cy - h / 2, size, h, fill=MARKS[kind], kind=shape), name)


def callouts(s, cs):
    for i, c in enumerate(cs):
        role = f"Callout {i + 1}"
        g = group(s, role)
        named(box(g, c["x"], CALL_Y, c["w"], CALL_H, fill=PALEST, paras=[(c["text"], 1, False)], pt=BODY_PT,
                  color=INK, align=PP_ALIGN.CENTER, inset=0.10, floor=MIN_PT), f"{role} panel")


def leader(s, pts, name, dot=True):
    for k in range(len(pts) - 1):
        rule(s, pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], f"{name} line {k + 1}", color=MID, w=1.0)
    if dot:
        x, y = pts[-1]
        named(box(s, x - 0.045, y - 0.045, 0.09, 0.09, fill=MID, kind=MSO_SHAPE.OVAL), f"{name} dot")


def header(s, weeks, ww, rep, content):
    g = group(s, "Week header")
    write(g, L + 0.02, HY, LBL - 0.10, HH, [(content["row_head"], 1, True)], "Row column heading", pt=BODY_PT, color=INK, anchor=MIDDLE)
    for i, w in enumerate(weeks):
        back = i >= rep
        named(box(g, wx(i, ww) + 0.015, HY, ww - 0.03, HH, fill=PALE if back else NAVY,
                  paras=[(w, 1, True)], pt=BODY_PT, color=INK if back else WHITE, inset=0.04, floor=MIN_PT), f"Week {i + 1} heading")
    write(g, CX, HY, CW, HH, [(content["count_head"], 1, True)], "Count column heading", pt=BODY_PT, color=INK, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    write(g, AX + 0.10, HY, AUDW - 0.10, HH, [(content["aud_head"], 1, True)], "Audience column heading", pt=BODY_PT, color=INK, anchor=MIDDLE)


def grid(s, content, ww, rep, nw):
    rows = content["rows"]
    rh = GH / len(rows)
    size = min(0.24, rh * 0.62)
    named(box(s, wx(rep, ww), GY, wx(nw, ww) - wx(rep, ww), GH, fill=PALEST), "Repeat weeks panel")
    for i, r in enumerate(rows):
        role = f"Activity row {i + 1}"
        g = group(s, role)
        y = GY + i * rh
        named(box(g, L, y + 0.015, LBL - 0.06, rh - 0.03, fill=PALEST), f"{role} label panel")
        write(g, L + 0.10, y + 0.005, LBL - 0.26, rh - 0.01, [(r["name"], 1, True)], f"{role} label",
              pt=BODY_PT, color=INK, floor=MIN_PT, anchor=MIDDLE)
        rule(g, WX, y, R_, y, f"{role} rule", color=PALE, w=0.75)
        for k, (a, b) in enumerate(r["span"]):
            sh = named(box(g, wx(a, ww), y + rh / 2 - 0.105, wx(b, ww) - wx(a, ww), 0.21, fill=BLUE, kind=MSO_SHAPE.PENTAGON), f"{role} span bar {k + 1}")
            sh.adjustments[0] = 0.22
        for k, (p, kind) in enumerate(r["marks"]):
            marker(g, kind, wx(p, ww), y + rh / 2, size, f"{role} marker {k + 1}")
        write(g, CX, y, CW, rh, [(r["count"], 1, True)], f"{role} count", pt=H_PT, color=INK, floor=BODY_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)
        write(g, AX + 0.10, y, AUDW - 0.10, rh, [(r["audience"], 1, False)], f"{role} audience", pt=BODY_PT, color=INK, floor=MIN_PT, anchor=MIDDLE)
    rule(s, WX, GB, R_, GB, "Grid base rule", color=NAVY, w=1.0)
    rule(s, WX, HY, WX, GB, "Grid left rule", color=MID, w=0.75)
    for i in range(1, nw + 1):
        rule(s, wx(i, ww), HY, wx(i, ww), GB, f"Week divider {i}", color=PALE, w=0.75)
    a, b = content["bracket"]
    named(box(s, wx(0.18, ww), GY + a * rh, CX - wx(0.18, ww), (b - a) * rh, line=NAVY, lw=1.0, dash=True), "Block outline")
    f, t, br = content["gap"]
    named(box(s, wx(f, ww), GY + br * rh - 0.10, wx(t, ww) - wx(f, ww), 0.20, fill=PALE, line=MID, lw=0.75,
              kind=MSO_SHAPE.LEFT_RIGHT_ARROW), "Gap arrow")
    return rh


def key(s, content, ww, rep, nw, rh):
    g = group(s, "Key line")
    cy = KY + KH / 2
    x = WX + 0.50
    step = (CX - 0.16 - x) / len(content["key"])
    for i, (kind, label) in enumerate(content["key"]):
        kx = x + i * step
        if kind in MARKS:
            marker(g, kind, kx + 0.10, cy, 0.19, f"Key swatch {i + 1}")
        elif kind == "bar":
            named(box(g, kx + 0.01, cy - 0.055, 0.19, 0.11, fill=BLUE), f"Key swatch {i + 1}")
        else:
            named(box(g, kx + 0.01, cy - 0.07, 0.19, 0.14, fill=PALEST, line=PALE, lw=0.75), f"Key swatch {i + 1}")
        write(g, kx + 0.27, KY, step - 0.32, KH, [(label, 1, False)], f"Key label {i + 1}", pt=MIN_PT, color=MID, anchor=MIDDLE)
    named(box(g, CX + 0.01, KY, TILE, KH, fill=RED, paras=[(content["total"], 1, True)], pt=H_PT, color=WHITE), "Total tile")
    write(g, AX + 0.10, KY, AUDW - 0.10, KH, [(content["total_line"], 1, False)], "Total line", pt=BODY_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)


def notes(s, content):
    xs = [(L, 3.30), (3.76, 4.10)]
    for i, (x, w) in enumerate(xs):
        role = f"Note {i + 1}"
        g = group(s, role)
        named(box(g, x, NY, w, NH, fill=PALEST, paras=[(content["notes"][i], 1, False)], pt=BODY_PT, color=INK,
                  align=PP_ALIGN.CENTER, inset=0.12, floor=MIN_PT), f"{role} panel")
    return xs


def split(s, content):
    g = group(s, "Split panel")
    sp = content["split"]
    px = 7.96
    write(g, px, NY, 1.22, NH, [(sp["parts"][0][1], 1, True)], "Split hero number", pt=50, color=NAVY, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
    bx = px + 1.38
    bw = R_ - bx
    write(g, bx, NY, bw, 0.28, [(sp["head"], 1, True)], "Split heading", pt=BODY_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    tot = sum(p[0] for p in sp["parts"])
    x = bx
    for i, (share, num, label) in enumerate(sp["parts"]):
        w = bw * share / tot
        first = i == 0
        named(box(g, x, NY + 0.30, w - 0.04, 0.32, fill=None if first else NAVY, line=NAVY if first else None, lw=1.0,
                  dash=first, paras=[(num, 1, True)], pt=BODY_PT, color=NAVY if first else WHITE), f"Split bar {i + 1}")
        write(g, x, NY + 0.63, w - 0.04, 0.31, [(label, 1, False)], f"Split label {i + 1}", pt=MIN_PT, color=MID, floor=MIN_PT, anchor=TOPA)
        x += w


def draw(slide, content):
    rows = content["rows"][:8]
    weeks = content["weeks"][:6]
    nw = len(weeks)
    rep = max(1, nw // 2)
    ww = (CX - WX) / nw
    content = {**content, "rows": rows, "weeks": weeks}

    callouts(slide, content["callouts"])
    rh = grid(slide, content, ww, rep, nw)
    header(slide, weeks, ww, rep, content)
    key(slide, content, ww, rep, nw, rh)
    notes(slide, content)
    split(slide, content)
    named(box(slide, L, BOTTOM - CLOSE_H, R_ - L, CLOSE_H, fill=BLUE, paras=[(content["closing"], 1, False)],
              pt=H_PT, color=WHITE, align=PP_ALIGN.LEFT, inset=0.18, floor=BODY_PT), "Closing bar")

    # leader lines from the callouts down onto the grid, and from the notes up to it
    cs = content["callouts"]
    sp = content["rows"][1]["span"]
    t1 = ((wx(sp[0][0], ww) - 0.13) if sp else wx(0.5, ww), GY + 1.5 * rh)   # just left of the span bar, so the dot stays visible
    leader(slide, [(cs[0]["anchor"], CALL_Y + CALL_H), (cs[0]["anchor"], t1[1]), t1], "Callout 1 leader")
    f, t, br = content["gap"]
    leader(slide, [(cs[1]["anchor"], CALL_Y + CALL_H), (cs[1]["anchor"], GY + br * rh), (wx((f + t) / 2, ww), GY + br * rh)], "Callout 2 leader")
    m = content["rows"][0]["marks"][-1]
    leader(slide, [(cs[2]["anchor"], CALL_Y + CALL_H), (cs[2]["anchor"], GY + 0.5 * rh), (wx(m[0], ww) - 0.16, GY + 0.5 * rh)], "Callout 3 leader")
    leader(slide, [(cs[3]["anchor"], CALL_Y + CALL_H), (cs[3]["anchor"], BRACE_Y), (wx(rep, ww) + 0.02, BRACE_Y),
                   (wx(rep, ww) + 0.02, HY - 0.02)], "Repeat bracket", dot=False)
    rule(slide, CX - 0.02, BRACE_Y, CX - 0.02, HY - 0.02, "Repeat bracket line 4", color=MID, w=1.0)
    rule(slide, wx(rep, ww) + 0.02, BRACE_Y, CX - 0.02, BRACE_Y, "Repeat bracket line 5", color=MID, w=1.0)

    tidy_footer(slide)


if __name__ == "__main__":
    make("calendar_grid", draw, CONTENT, "calendar_grid.pptx", NOTES)
    make("calendar_grid", draw, [ALT, ALT2], "calendar_grid_alt.pptx", NOTES)
    make("calendar_grid", draw, STRESS, "calendar_grid_stress.pptx", NOTES)
