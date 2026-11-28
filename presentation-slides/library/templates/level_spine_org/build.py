"""Blank design template: two or three org trees compared on one shared level grid. A Level column of numbers runs down the
left of each half, every tree hangs its boxes on those same level rows, and a level the new tree drops is shown as a lit row
that the tree crosses with no box, marked with a cross and one short reading. Side boxes carry the roles not drawn, a dashed
outline marks a new role, a key sits at the foot and one bar closes the page. All words live in CONTENT.
draw() takes 2 or 3 trees and 5 to 8 shared rows, the last of which is the item row. A level 5 box holds about 14 characters.
All editable PowerPoint, no pictures."""
from qkit import (BLUE, BODY_PT, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOPA,
                  WHITE, bold_leads, box, group, make, named, plain, poly, rule, tidy_footer, write)
from kit import GREY, LGREY, RED, RTINT, SLATE  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
SIDE1, SIDE2, SIDE3 = "Plus two other units", "Plus four other teams", "Plus six other teams"


def n(label, tier="light"):
    return {"label": label, "tier": tier}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "level_label": "Level",
    "item_label": "Items",
    "corner": "Short standing note for the reader, set in a few lines of italic text in the free corner of the page",
    "cut_notes": ["Our reading: level one removed | no box sits on this row in either proposed tree",
                   "Our reading: level two removed | the work on this row moves up to the team lead above it"],
    "takeaway": "Key changes: | two levels come out of the tree and each team lead carries more of the work",
    "note": "Note: add the one line of fine print the page needs, such as what is counted, what is left out and the date the structure was read",
    "keys": ["P: | now running", "P*: | in planning"],
    "swatches": [["New role", True], ["Outside team", False]],
    "counts": [
        "Seven levels today | three teams under each lead",
        "Five levels proposed | five teams under each lead, four in house and one outside",
    ],
    "trees": [
        {"name": "Structure one", "frame": 5, "rows": [
            {"nodes": [n("Role one", "dark")], "wide": True},
            {"nodes": [n("Role two", "dark")], "wide": True, "link": False},
            {"nodes": [n("Role three", "dark")], "wide": True, "link": False, "side": SIDE1},
            {"nodes": [n("Team lead", "mid"), n("Team lead", "mid")], "side": SIDE2, "maxw": 1.5},
            {"nodes": [n("Role five")] * 5},
            {"nodes": [n("Role six"), n("Role seven")], "from": 1, "maxw": 1.6},
            {"nodes": [n("Role eight")] * 4, "maxw": 1.2},
            {"marks": [(2, 1)] * 5},
        ]},
        {"name": "Structure two", "frame": 6, "rows": [
            {"nodes": [n("Role one", "dark")], "wide": True},
            {"nodes": [n("New role", "new")], "wide": True, "link": False},
            None,
            {"nodes": [n("Team lead", "mid")], "side": SIDE3, "maxw": 1.9},
            {"nodes": [n("Role five")] * 4},
            None,
            {"nodes": [n("New role", "new"), n("Role eight"), n("Role eight")], "from": 3, "maxw": 1.1},
            {"marks": [(1, 2), (2, 1), (2, 1)]},
        ]},
        {"name": "Structure three", "frame": 6, "rows": [
            None, None, None, None,
            {"nodes": [n("Role five", "out")], "link": False, "maxw": 1.3},
            None,
            {"nodes": [n("New role", "new")], "maxw": 1.5},
            {"marks": [(3, 2)]},
        ]},
    ],
    "handoff": [(1, 3, 0), (2, 4, 0)],
}

ALT = {
    "title": "Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    "source": "Source: add source",
    "level_label": "Level",
    "item_label": "Items",
    "corner": "",
    "cut_notes": ["Our reading: level removed | no box sits on this row in the proposed tree"],
    "takeaway": "Key changes: | one level comes out and each team lead carries two more units of work",
    "note": "Note: add the one line of fine print the page needs, such as what is counted and what is left out of the two trees drawn above",
    "keys": ["P: | now running", "P*: | in planning"],
    "swatches": [["New role", True], ["Outside team", False]],
    "counts": [
        "Six levels today | three units under each lead",
        "Five levels proposed | four units under each lead and one reviewer on every item",
    ],
    "trees": [
        {"name": "Structure one", "frame": 4, "rows": [
            {"nodes": [n("Role one", "dark")], "wide": True},
            {"nodes": [n("Role two", "dark")], "wide": True, "link": False, "side": SIDE1},
            {"nodes": [n("Team lead", "mid"), n("Team lead", "mid")], "side": SIDE2, "maxw": 1.5},
            {"nodes": [n("Role four")] * 4},
            {"nodes": [n("Role five"), n("Role six"), n("Role seven")], "from": 1, "maxw": 1.3},
            {"marks": [(2, 1)] * 3},
        ]},
        {"name": "Structure two", "frame": 4, "rows": [
            {"nodes": [n("Role one", "dark")], "wide": True},
            {"nodes": [n("New role", "new")], "wide": True, "link": False, "side": SIDE3},
            None,
            {"nodes": [n("Role four")] * 5, "maxw": 1.6},
            {"nodes": [n("New role", "new"), n("Role six"), n("Role seven")], "from": 2, "maxw": 1.6},
            {"marks": [(2, 1), (2, 1), (1, 2)]},
        ]},
    ],
    "handoff": [],
}

ALT2 = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "level_label": "Level",
    "item_label": "Items",
    "corner": "Short standing note for the reader, set in a few lines of italic text in the free corner of the page",
    "cut_notes": ["Our reading: level removed | no box sits on this row in either proposed tree"],
    "takeaway": "Key changes: | one level comes out and the work moves to two named team leads",
    "note": "Note: add the one line of fine print the page needs, such as what is counted and what is left out of the three trees above",
    "keys": ["P: | now running", "P*: | in planning"],
    "swatches": [["New role", True], ["Outside team", False]],
    "counts": [
        "Five levels today | two units under each lead",
        "Four levels proposed | three units under each lead and one run outside",
    ],
    "trees": [
        {"name": "Structure one", "frame": 3, "rows": [
            {"nodes": [n("Role one", "dark")], "wide": True},
            {"nodes": [n("Role two", "dark")], "wide": True, "link": False, "side": SIDE1},
            {"nodes": [n("Team lead", "mid"), n("Team lead", "mid")], "maxw": 1.5},
            {"nodes": [n("Role four")] * 4, "maxw": 1.2},
            {"marks": [(2, 1)] * 4},
        ]},
        {"name": "Structure two", "frame": 3, "rows": [
            {"nodes": [n("Role one", "dark")], "wide": True},
            None,
            {"nodes": [n("New role", "new")], "side": SIDE2, "maxw": 1.9},
            {"nodes": [n("Role four")] * 3, "maxw": 1.2},
            {"marks": [(2, 1)] * 3},
        ]},
        {"name": "Structure three", "frame": 3, "rows": [
            None, None,
            {"nodes": [n("Role four", "out")], "link": False, "maxw": 1.4},
            {"nodes": [n("New role", "new")], "maxw": 1.5},
            {"marks": [(2, 2)]},
        ]},
    ],
    "handoff": [],
}

LONGSIDE = "Plus fourteen other teams"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "level_label": "Level",
    "item_label": "Items",
    "corner": "A longer standing note for the reader, set in light italic text that runs to several full lines in the free corner of the page above the key",
    "cut_notes": ["Our reading: level one removed here | no box at all sits on this row in either of the proposed trees",
                   "Our reading: level two removed here | the work on this row moves up to the team lead above it"],
    "takeaway": "Key changes in the proposed structure: | two levels come out of the tree, each team lead carries more of the work than before and one unit of the work moves outside the firm",
    "note": "Note: add the one line of fine print the page needs, such as what is counted, what is left out, who signed the structure off and the date on which it was read",
    "keys": ["P: | running today", "P*: | still planned"],
    "swatches": [["New role here", True], ["Outside team", False]],
    "counts": [
        "Seven levels in the tree today | three teams per lead",
        "Five levels in the proposal | five teams under each lead, four in house and one outside",
    ],
    "trees": [
        {"name": "Structure name one", "frame": 5, "rows": [
            {"nodes": [n("Longer role name one", "dark")], "wide": True},
            {"nodes": [n("Longer role name two", "dark")], "wide": True, "link": False},
            {"nodes": [n("Longer role name three", "dark")], "wide": True, "link": False, "side": LONGSIDE},
            {"nodes": [n("Team lead", "mid"), n("Team lead", "mid")], "side": LONGSIDE, "maxw": 1.5},
            {"nodes": [n("Role five")] * 5},
            {"nodes": [n("Role six"), n("Role seven")], "from": 1, "maxw": 1.6},
            {"nodes": [n("Role eight")] * 4, "maxw": 1.2},
            {"marks": [(2, 2)] * 5},
        ]},
        {"name": "Structure name two", "frame": 6, "rows": [
            {"nodes": [n("Longer role name one", "dark")], "wide": True},
            {"nodes": [n("Longer new role name", "new")], "wide": True, "link": False},
            None,
            {"nodes": [n("Team lead", "mid")], "side": LONGSIDE, "maxw": 1.9},
            {"nodes": [n("Role five")] * 4},
            None,
            {"nodes": [n("New role", "new"), n("Role eight"), n("Role eight")], "from": 3, "maxw": 1.1},
            {"marks": [(2, 2), (2, 2), (2, 2)]},
        ]},
        {"name": "Structure name three", "frame": 6, "rows": [
            None, None, None, None,
            {"nodes": [n("Role five", "out")], "link": False, "maxw": 1.3},
            None,
            {"nodes": [n("New role", "new")], "maxw": 1.5},
            {"marks": [(3, 3)]},
        ]},
    ],
    "handoff": [(1, 3, 0), (2, 4, 0)],
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Structure name 20. Role label 14 in a small box, 30 in a wide top box. Side box 26. Cut note 86 with the bold lead, one for each level the proposed side drops. Left count line 54, right count line 90, both with the bold lead. Closing bar 170. Key line 18. Key swatch label 13. Corner note 140. Fine print 160.
The level column is the spine. Every tree hangs its boxes on the same rows, so level 4 in one tree sits level with level 4 in the next. A tree that drops a level has no row entry there: the row then lights up across the page, the level column shows a cross in place of a number, and the cut note explains it once. The level numbers are counted for you, so a dropped level renumbers the rest.
Tiers: dark for the top of a tree, mid for a team lead, light for a working role, new for a dashed outline on a role that does not exist today, out for a heavy solid outline on work run by an outside team. A side box carries the roles not drawn.
The item row at the foot hangs marks under each box of the last level row: give it one pair for each box, the count of running items and the count of planned items.
To add or remove a tree or a level, start from the alt file: slide 2 has 2 trees and 6 rows, slide 3 has 3 trees and 5 rows. Each tree is one group."""

# ---------------------------------------------------------------- grid, inches
HEAD_Y, HEAD_H, RULE_Y = 1.08, 0.34, 1.43
GRID_Y, GRID_H = 1.46, 3.88
STACK_H, LINK_H, SIDE_H, MARKS_H = 0.42, 0.50, 0.62, 0.42
BH_MAX = 0.58
LEVW = 0.50
A0, A1 = L + LEVW + 0.05, 5.46
WED0, WED1 = 5.50, 5.76
BLEV = 5.80
B0 = BLEV + LEVW + 0.05
SIDEW = 1.45
NGAP, LEAD, BUS = 0.08, 0.12, 0.07
CNT_Y, CNT_H = 5.40, 0.30
BAR_Y, BAR_H, BAR_X = 5.78, 0.64, 10.22
NOTE_Y, NOTE_H = 6.46, 0.28
CROSS = 0.19

TIERS = {
    "dark": (NAVY, WHITE, None, False, 1.0),
    "mid": (MID, WHITE, None, False, 1.0),
    "light": (PALE, INK, None, False, 1.0),
    "soft": (PALEST, INK, LGREY, False, 0.75),
    "new": (WHITE, INK, BLUE, True, 1.5),
    "out": (PALE, INK, NAVY, False, 2.5),
}


def is_marks(r):
    return bool(r) and "marks" in r


def first_row(t):
    return next((q for q, x in enumerate(t["rows"]) if x), 0)


def stacked(t, j):
    r = t["rows"][j]
    return j == first_row(t) or r.get("link") is False


def row_needs(trees, k):
    out = []
    for j in range(k):
        v = 0.0
        for t in trees:
            r = t["rows"][j] if j < len(t["rows"]) else None
            if not r:
                continue
            if is_marks(r):
                v = max(v, MARKS_H)
                continue
            v = max(v, STACK_H if stacked(t, j) else LINK_H)
            if r.get("side"):
                v = max(v, SIDE_H)
        out.append(v or STACK_H)
    return out


def rows_geom(need):
    f = GRID_H / sum(need)
    out, y = [], GRID_Y
    for v in need:
        out.append((y, v * f))
        y += v * f
    return out


def areas(k):
    if k <= 2:
        return [(A0, A1), (B0, R_)]
    sp = B0 + (R_ - B0) * 0.56
    return [(A0, A1), (B0, sp - 0.05), (sp + 0.05, R_)]


def layout(ax, bx, row, y, h, lead):
    """Box rectangles for one tree row: a list of (x, w), plus the side box."""
    side = row.get("side")
    end = bx - (SIDEW + 0.10 if side else 0.0)
    x0 = ax + 0.03
    aw = end - x0 - 0.03
    free = h - lead - 0.04
    bh = min(free, BH_MAX)
    by = y + lead + (free - bh) / 2
    sh = min(h - 0.08, BH_MAX)
    sb = (end + 0.10, y + (h - sh) / 2, SIDEW, sh) if side else None
    if row.get("wide"):
        return dict(xs=[(x0, aw)], y=by, h=bh, side=sb)
    k = len(row["nodes"])
    cell = aw / k
    w = min(cell - NGAP, row.get("maxw", 1.9))
    step = min(cell, w + 0.50)
    s0 = x0 + (aw - step * k) / 2
    return dict(xs=[(s0 + step * i + (step - w) / 2, w) for i in range(k)], y=by, h=bh, side=sb)


def centres(g):
    return [x + w / 2 for x, w in g["xs"]] + ([g["side"][0] + g["side"][2] / 2] if g["side"] else [])


def node_box(g, x, y, w, h, label, tier, name, pt=None):
    fill, ink, line, dash, lw = TIERS[tier]
    pt = pt or (BODY_PT if w >= 1.30 else MIN_PT)
    named(box(g, x, y, w, h, fill=fill, line=line, lw=lw, dash=dash, paras=[(label, 1, tier == "dark")],
              pt=pt, color=ink, floor=pt, inset=0.04), name)


def italic(tb):
    for p in tb.text_frame.paragraphs:
        for r in p.runs:
            r.font.italic = True
    return tb


# ---------------------------------------------------------------- parts
def headers(s, trees, ar, level_label):
    for i, t in enumerate(trees):
        a, b = ar[i]
        write(s, a, HEAD_Y, b - a, HEAD_H, [(t["name"], 1, True)], f"Tree {i + 1} heading",
              pt=H_PT, color=INK, anchor=MIDDLE, align=PP_ALIGN.CENTER)
        rule(s, a, RULE_Y, b, RULE_Y, f"Tree {i + 1} heading rule", color=BLUE, w=2.25)
    for tag, x in (("Left", L), ("Right", BLEV)):
        write(s, x, HEAD_Y, LEVW, HEAD_H, [(level_label, 1, True)], f"{tag} level column heading", pt=MIN_PT,
              color=GREY, anchor=MIDDLE, align=PP_ALIGN.CENTER)


def level_column(s, x, rs, live, item_label, tag):
    """Numbers down one half, a cross where that half drops a level, and the item row label at the foot."""
    g = group(s, f"{tag} level column")
    k = 0
    for i, (y, h) in enumerate(rs):
        if i == len(rs) - 1:
            write(g, x, y, LEVW, h, [(item_label, 1, False)], f"{tag} item row label", pt=MIN_PT, color=GREY,
                  anchor=MIDDLE, align=PP_ALIGN.CENTER)
        elif live[i]:
            k += 1
            write(g, x, y, LEVW, h, [(str(k), 1, True)], f"{tag} level {k} number", pt=BODY_PT, color=NAVY,
                  anchor=MIDDLE, align=PP_ALIGN.CENTER)
        else:
            named(box(g, x + (LEVW - CROSS) / 2, y + (h - CROSS) / 2, CROSS, CROSS, fill=RED,
                      kind=MSO_SHAPE.MATH_MULTIPLY), f"{tag} level dropped cross row {i + 1}")


def links(g, tag, geo, rows):
    """Thin lines from a parent box down to a bus, then into every box of the next live row."""
    present = [i for i, r in enumerate(rows) if r and not is_marks(r)]
    for a, b in zip(present, present[1:]):
        row, ga, gb = rows[b], geo[a], geo[b]
        if row.get("link") is False:
            continue
        cs = centres(gb)
        by = gb["y"] - BUS
        p = min(row.get("from", 0), len(ga["xs"]) - 1)
        px = ga["xs"][p][0] + ga["xs"][p][1] / 2
        rule(g, px, ga["y"] + ga["h"], px, by, f"{tag} stem into row {b + 1}", color=GREY, w=0.75)
        if len(cs) > 1:
            rule(g, min(cs + [px]), by, max(cs + [px]), by, f"{tag} bus row {b + 1}", color=GREY, w=0.75)
        for j, c in enumerate(cs):
            rule(g, c, by, c, gb["y"], f"{tag} drop row {b + 1} box {j + 1}", color=GREY, w=0.75)


def marks_row(g, tag, geo, rows, y, h, spec):
    """Small marks hung under each box of the last live level row."""
    leaves = None
    for i, r in enumerate(rows):
        if r and not is_marks(r):
            leaves = geo[i]
    if not leaves:
        return
    by = y + 0.05
    xs0 = leaves["xs"]
    pitch = (xs0[1][0] - xs0[0][0]) if len(xs0) > 1 else 1.60     # marks never run into the next box's marks
    for i, (bx, bw) in enumerate(xs0):
        if i >= len(spec):
            break
        run, plan = spec[i]
        m = run + plan
        cx = bx + bw / 2
        step = min(0.33, max(0.18, (pitch - 0.12) / m))
        xs = [cx + (j - (m - 1) / 2) * step for j in range(m)]
        rule(g, cx, leaves["y"] + leaves["h"], cx, by, f"{tag} item stem {i + 1}", color=GREY, w=0.75)
        if m > 1:
            rule(g, xs[0], by, xs[-1], by, f"{tag} item bus {i + 1}", color=GREY, w=0.75)
        for j, x in enumerate(xs):
            rule(g, x, by, x, by + 0.06, f"{tag} item drop {i + 1}.{j + 1}", color=GREY, w=0.75)
            star = j >= run
            write(g, x - 0.17, by + 0.06, 0.34, h - 0.11, [("P*" if star else "P", 1, False)],
                  f"{tag} item mark {i + 1}.{j + 1}", pt=MIN_PT, color=GREY if star else INK,
                  anchor=MIDDLE, align=PP_ALIGN.CENTER)


def tree(s, i, t, ar, rs):
    tag = f"Tree {i + 1}"
    g = group(s, tag)
    a, b = ar
    rows = t["rows"]
    geo = {}
    for k, r in enumerate(rows):
        if not r or is_marks(r):
            continue
        y, h = rs[k]
        geo[k] = layout(a, b, r, y, h, 0.04 if stacked(t, k) else LEAD)
    fr = t.get("frame")
    if fr is not None and fr in geo:
        fy = geo[fr]["y"] - BUS - 0.04
        named(box(g, a, fy, b - a, rs[-1][0] + rs[-1][1] - fy - 0.02, line=SLATE, lw=0.75, dash=True),
              f"{tag} team frame")
    links(g, tag, geo, rows)
    for k, r in enumerate(rows):
        if not r or is_marks(r):
            continue
        gg = geo[k]
        for j, (x, w) in enumerate(gg["xs"]):
            node_box(g, x, gg["y"], w, gg["h"], r["nodes"][j]["label"], r["nodes"][j]["tier"],
                     f"{tag} row {k + 1} box {j + 1}")
        if gg["side"]:
            sx, sy, sw, sh = gg["side"]
            node_box(g, sx, sy, sw, sh, r["side"], "soft", f"{tag} row {k + 1} side box", pt=MIN_PT)
    if is_marks(rows[-1]):
        marks_row(g, tag, geo, rows, rs[-1][0], rs[-1][1], rows[-1]["marks"])
    return geo


def foot(s, c):
    g = group(s, "Closing band")
    named(box(g, L, BAR_Y, BAR_X - L, BAR_H, fill=NAVY), "Closing bar fill")
    tb = write(g, L + 0.16, BAR_Y, BAR_X - L - 0.32, BAR_H, [(plain(c["takeaway"]), 1, False)],
               "Closing bar words", pt=H_PT, color=WHITE, anchor=MIDDLE)
    bold_leads(tb, [c["takeaway"]])
    named(box(g, BAR_X + 0.08, BAR_Y, R_ - BAR_X - 0.08, BAR_H, fill=WHITE, line=LGREY, lw=0.75), "Key panel")
    kb = write(g, BAR_X + 0.18, BAR_Y + 0.04, 1.18, BAR_H - 0.08, [(plain(k), 1, False) for k in c["keys"]],
               "Key mark lines", pt=MIN_PT, color=INK, anchor=MIDDLE)
    bold_leads(kb, c["keys"])
    sx = BAR_X + 1.46
    for j, (label, dash) in enumerate(c["swatches"]):
        y = BAR_Y + 0.09 + j * 0.30
        named(box(g, sx, y, 0.26, 0.17, fill=PALE, line=BLUE if dash else NAVY, lw=1.25 if dash else 2.5, dash=dash),
              f"Key swatch {j + 1}")
        write(g, sx + 0.30, y - 0.05, R_ - sx - 0.36, 0.27, [(label, 1, False)], f"Key swatch {j + 1} label",
              pt=MIN_PT, color=INK, anchor=MIDDLE)
    write(s, L, NOTE_Y, R_ - L, NOTE_H, [(c["note"], 1, False)], "Fine print", pt=MIN_PT, color=GREY, anchor=MIDDLE)


def draw(slide, content):
    trees = content["trees"][:3]
    ar = areas(len(trees))
    k = max(len(t["rows"]) for t in trees)
    rs = rows_geom(row_needs(trees, k))
    end = rs[-1][0] + rs[-1][1]
    live = [[any(trees[i]["rows"][j] for i in half) for j in range(k)] for half in (range(1), range(1, len(trees)))]

    # the lit rows go down first, so every tree sits on top of them
    for j in range(k - 1):
        if not (live[0][j] and live[1][j]):
            y, h = rs[j]
            named(box(slide, L, y, R_ - L, h, fill=RTINT), f"Dropped level band row {j + 1}")
    for j in range(k):
        y, h = rs[j]
        rule(slide, L, y + h, R_, y + h, f"Level row rule {j + 1}", color=LGREY, w=0.5)
    poly(slide, [(WED0, GRID_Y), (WED1, (GRID_Y + end) / 2), (WED0, end)], LGREY, "Compare wedge")

    headers(slide, trees, ar, content["level_label"])
    level_column(slide, L, rs, live[0], content["item_label"], "Left")
    level_column(slide, BLEV, rs, live[1], content["item_label"], "Right")
    geos = [tree(slide, i, t, ar[i], rs) for i, t in enumerate(trees)]

    # one reading on every row the proposed side drops
    notes = content["cut_notes"]
    q = 0
    for j in range(k - 1):
        if live[0][j] and not live[1][j]:
            t = notes[min(q, len(notes) - 1)]
            q += 1
            y, h = rs[j]
            tb = write(slide, B0 + 0.04, y + 0.02, R_ - B0 - 0.12, h - 0.04, [(plain(t), 1, False)],
                       f"Dropped level note row {j + 1}", pt=BODY_PT, color=INK, anchor=MIDDLE)
            bold_leads(tb, [t])

    # one handoff line, where a third tree hangs off the second
    hs = content.get("handoff") or []
    if len(hs) == 2:
        (t1, r1, n1), (t2, r2, n2) = hs
        if r1 in geos[t1] and r2 in geos[t2]:
            g1, g2 = geos[t1][r1], geos[t2][r2]
            x1 = g1["xs"][n1][0] + g1["xs"][n1][1] / 2
            x2 = g2["xs"][n2][0] + g2["xs"][n2][1] / 2
            by = g2["y"] - BUS
            rule(slide, x1, g1["y"] + g1["h"], x1, by, "Handoff stem", color=GREY, w=0.75)
            rule(slide, x1, by, x2, by, "Handoff bus", color=GREY, w=0.75)
            rule(slide, x2, by, x2, g2["y"], "Handoff drop", color=GREY, w=0.75)

    # the free corner, where the last tree starts below the top rows
    corner = content.get("corner")
    if corner and len(trees) > 2 and not trees[-1]["rows"][0]:
        a, b = ar[-1]
        bot = min((j for j, r in enumerate(trees[-1]["rows"]) if r), default=2)
        italic(write(slide, a + 0.06, GRID_Y + 0.03, b - a - 0.12, rs[bot][0] - GRID_Y - 0.16, [(corner, 1, False)],
                     "Corner note", pt=MIN_PT, color=INK, anchor=TOPA))

    for j, line in enumerate(content["counts"][:2]):
        x0, x1 = (L, A1) if j == 0 else (BLEV, R_)
        named(box(slide, x0, CNT_Y, x1 - x0, CNT_H, fill=PALE), f"Count band {j + 1}")
        tb = write(slide, x0 + 0.12, CNT_Y, x1 - x0 - 0.24, CNT_H, [(plain(line), 1, False)], f"Count line {j + 1}",
                   pt=MIN_PT, color=INK, anchor=MIDDLE)
        bold_leads(tb, [line])

    foot(slide, content)
    tidy_footer(slide)


if __name__ == "__main__":
    make("level_spine_org", draw, CONTENT, "level_spine_org.pptx", NOTES)
    make("level_spine_org", draw, [ALT, ALT2], "level_spine_org_alt.pptx", NOTES)
    make("level_spine_org", draw, STRESS, "level_spine_org_stress.pptx", NOTES)
