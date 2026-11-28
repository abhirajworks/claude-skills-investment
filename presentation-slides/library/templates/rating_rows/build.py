"""Template: grouped rating rows with side takeaways. Form studied from a professional deck.
Blank template. Group blocks on the left, one quiet band of rows per group, a rating symbol with its value in each lane,
a takeaway panel level with each group, a key. A rating is coded once: by its symbol.
Edit CONTENT only. draw() works with any number of groups, rows and lanes. Every shape is native PowerPoint.
To add a row by hand in PowerPoint: duplicate a "Row n" group. Each row, panel and block moves as one piece."""
import os
import sys

TOOL = os.environ.get("PRESENTATION_SLIDES_TOOL") or next(  # finds the skill's tool folder on any PC
    (p for p in (os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * k, "tool")) for k in range(5))
     if os.path.isfile(os.path.join(p, "build_slides.py"))),
    os.path.join(os.path.expanduser("~"), ".claude", "skills", "presentation-slides", "tool"))
sys.path.insert(0, TOOL)
import build_slides as bs  # noqa: E402
from icons import icon  # noqa: E402
from kit import (L, MSO_ANCHOR, MSO_CONNECTOR, MSO_SHAPE, PP_ALIGN, Inches, Presentation, Pt, R_, _width, box, qn, rgb, shape, text)  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE_TYPE  # noqa: E402
from pptx.enum.text import MSO_AUTO_SIZE  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

S = "Short supporting line"
LONG = "Short supporting line goes here"
LANE = {"name": "Heading two", "line": "Short line here", "weight": 1}

CONTENT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "question": "Overall question this page answers",
    "side": {"name": "Heading two", "line": "Short line here"},
    "lanes": [LANE, LANE, LANE],  # each lane is one thing rated. weight sets the lane width
    "ratings": [  # strongest first. a cell names its rating by position in this list
        {"name": "Rating one", "symbol": "check"},
        {"name": "Rating two", "symbol": "trending-up"},
        {"name": "Rating three", "symbol": "x"},
    ],
    "key_count": "X of 7: rows at rating one",
    "key_risk": "Main risk",
    "key_blank": "Not rated",
    "groups": [  # cells: {lane: (rating, value, label)}. leave a lane out for not rated. risk: the one lane with the main risk
        {"heading": "Heading one", "line": "Short line here", "verdict": "Heading one", "hero": "XX%", "note": S, "icon": "badge-check",
         "points": ["Short supporting point here", "Short supporting point here", "Short supporting point here"],
         "rows": [
             {"no": "01", "name": "Heading two", "line": LONG, "icon": "layers",
              "cells": {0: (0, "XX%", S), 1: (0, "Rs XX Cr", S), 2: (1, "XXx", S)}},
             {"no": "02", "name": "Heading two", "line": LONG, "icon": "globe",
              "cells": {0: (0, "Rs XX Cr", S), 1: (1, "XX%", S), 2: (0, "XX%", S)}},
             {"no": "03", "name": "Heading two", "line": LONG, "icon": "users",
              "cells": {0: (1, "XXx", S), 1: (0, "XX%", S), 2: (2, "Rs XX Cr", S)}},
         ]},
        {"heading": "Heading one", "line": "Short line here", "verdict": "Heading one", "hero": "XX%", "note": LONG, "icon": "route",
         "rows": [
             {"no": "04", "name": "Heading two", "line": LONG, "icon": "calculator",
              "cells": {0: (0, "XX%", S), 1: (1, "XXx", S)}},
             {"no": "05", "name": "Heading two", "line": LONG, "icon": "target",
              "cells": {0: (1, "XX%", S), 1: (1, "Rs XX Cr", S), 2: (2, "XXx", S)}},
         ]},
        {"heading": "Heading one", "line": "Short line here", "verdict": "Heading one", "hero": "XXx", "note": LONG, "icon": "scale",
         "rows": [
             {"no": "06", "name": "Heading two", "line": LONG, "icon": "shield-alert", "risk": 1,
              "cells": {0: (1, "Rs XX Cr", S), 1: (2, "XX%", S), 2: (2, "XX%", S)}},
             {"no": "07", "name": "Heading two", "line": LONG, "icon": "handshake",
              "cells": {0: (2, "XXx", S), 1: (1, "XX%", S), 2: (2, "Rs XX Cr", S)}},
         ]},
    ],
}

ALT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "question": "Overall question this page answers",
    "side": {"name": "Heading two", "line": "Short line here"},
    "lanes": [LANE, LANE],
    "ratings": [{"name": "Rating one", "symbol": "check"}, {"name": "Rating two", "symbol": "x"}],
    "key_count": "X of 8: rows at rating one",
    "key_blank": "Not rated",
    "groups": [
        {"heading": "Heading one", "line": "Short line here", "verdict": "Heading one", "hero": "XX%", "note": LONG, "icon": i,
         "rows": [{"no": f"{g}{r}", "name": "Heading two", "line": LONG, "icon": "circle-dot",
                   "cells": {(g + r) % 2: (r % 2, "XX%", S)}} for r in range(1, n + 1)]}
        for g, n, i in ((1, 2, "layers"), (2, 1, "globe"), (3, 3, "users"), (4, 2, "wallet"))
    ],
}


def stress(row_counts, line, label, note):
    """Longest realistic text. The same slot set as CONTENT, with values such as Rs 1,250 to 1,500 Cr."""
    vals = ["Rs 1,250 to 1,500 Cr", "12.5%", "Rs 1,250 Cr"]
    n = sum(row_counts)
    no = iter(range(1, n + 1))
    return {
        "tracker": "TEMPLATE TEST",
        "title": "Action title states the finding in one full sentence and runs on to a second line, as a long title will on a real page",
        "source": "Source: add source, with a longer line that names the data room file, the model tab and the date of the management call",
        "question": "Overall question this page answers, at full length",
        "side": {"name": "Longer heading two", "line": "Longer short line here"},
        "lanes": [{"name": "Longer heading", "line": "Longer short line", "weight": 1}] * 3,
        "row_w": 2.3, "side_w": 2.4,
        "ratings": CONTENT["ratings"],
        "key_count": f"X of {n}: rows at rating one",
        "key_risk": "Main risk",
        "key_blank": "Not rated",
        "groups": [
            {"heading": "Longer heading one", "line": "Longer short line", "verdict": "Longer heading one", "hero": h, "note": note, "icon": "badge-check",
             "points": ["Longer supporting point here", "Longer supporting point here"] if g == 0 and rows > 2 else [],
             "rows": [{"no": f"{next(no):02d}", "name": "Longer heading two here", "line": line, "icon": "layers", "risk": 1 if g == 1 and r == 0 else None,
                       "cells": {i: ((r + i) % 3, vals[(g + r + i) % 3], label) for i in range(3)}} for r in range(rows)]}
            for g, (rows, h) in enumerate(zip(row_counts, ["12.5%", "Rs 1,250 to 1,500 Cr", "XXx", "12.5%"]))
        ],
    }


ALT2 = dict(ALT, lanes=[LANE, LANE, LANE], ratings=CONTENT["ratings"], key_count="X of 6: rows at rating one", key_risk="Main risk",
            groups=[{"heading": "Heading one", "line": "Short line here", "verdict": "Heading one", "hero": "XX%", "note": LONG, "icon": i,
                     "rows": [{"no": f"{g}{r}", "name": "Heading two", "line": LONG, "icon": "circle-dot", "risk": 2 if (g, r) == (1, 2) else None,
                               "cells": {k: ((r + k) % 3, "XX%", S) for k in range(3)}} for r in range(1, 4)]}
                    for g, i in ((1, "layers"), (2, "globe"))])

NOTES = """How to fill this page.
Limits: title 90 characters. Page question 40. Lane heading 14. Lane line 16. Block heading 16. Block line 18. Row heading 28. Row line 32. Cell value: up to 8 characters prints at 16 pt; a range such as Rs 1,250 to 1,500 Cr prints at 12 pt in the same box. Cell label 22. Takeaway heading 20. Takeaway number: up to 5 characters prints at 32 pt; a longer value prints at 16 pt on its own line. Takeaway line 34. Each point 30.
Add a row: duplicate a Row group, move it down, and stretch the band, strip, block and panel to match. Remove a row the same way.
Ratings: copy a symbol from the key. Ring only one main risk: move the red ring to that cell. Leave a cell empty for not rated.
Start from: slide 2 of the alt file for 4 groups and 2 lanes; slide 3 of the alt file for 2 groups and 3 lanes."""

# grid, inches. One gutter for all columns, one gap between groups
TOP, HEAD, ROWS_END, KEY_Y, KEY_H = 1.12, 0.5, 6.36, 6.46, 0.28
BLOCK_W, ROW_W, SIDE_W = 1.44, 2.54, 2.5
GUT, GROUP_GAP, PAD, RADIUS = 0.12, 0.14, 0.12, 0.1
MIN_GROUP_H = 1.1
SYM, ROW_ICON, PANEL_ICON, MARK_GAP = 0.3, 0.3, 0.3, 0.07
TITLE, HERO, HEADING, BODY = 22, 32, 16, 12
NAVY, BLUE, MID, PALE, PALEST, INK, WHITE, RED = "002E47", "005A84", "2E7AA6", "B9D9EA", "E6F1F7", "1F2A30", "FFFFFF", "EE3224"
STEPS = [NAVY, BLUE, MID]


def rr(s, x, y, w, h, r=RADIUS, **k):
    k.setdefault("kind", MSO_SHAPE.ROUNDED_RECTANGLE)
    sh = box(s, x, y, w, h, **k)
    sh.adjustments[0] = min(0.5, r / min(w, h))
    return sh


def named(sh, name):
    sh.name = name
    return sh


def group(s, name):
    return named(s.shapes.add_group_shape(), name)


def rule(s, x1, y, x2, color, w, name):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y), Inches(x2), Inches(y))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(w)
    c._element.spPr.append(c._element.spPr.makeelement(qn("a:effectLst"), {}))
    return named(c, name)


def rating_mark(k, n):
    """Disc and glyph colour. Strongest is navy, weakest is pale, so the strong ratings form the pattern at a squint."""
    if k == 0:
        return NAVY, WHITE
    if k == n - 1:
        return PALE, INK
    return MID, WHITE


def symbol(s, name, x, y, size, disc, mark, role):
    g = group(s, role)
    named(shape(g, MSO_SHAPE.OVAL, x, y, size, size, fill=disc), role + " disc")
    p = size * 0.2
    named(icon(g, name, x + p, y + p, size - 2 * p, color=mark, weight=1.75), role + " glyph")
    return g


def not_rated(s, x, y, size, role):
    return named(shape(s, MSO_SHAPE.OVAL, x + size * 0.15, y + size * 0.15, size * 0.7, size * 0.7, line=MID, lw=1), role)


def bullets(tb):
    """Native bullets, so a point is one paragraph an analyst can type over."""
    for p in tb.text_frame.paragraphs:
        pr = p._p.get_or_add_pPr()
        pr.set("marL", "137160")
        pr.set("indent", "-137160")
        e = pr.makeelement(qn("a:buChar"), {"char": "\u2022"})
        pr.append(e)
        p.space_before = Pt(2)


def row_heights(groups):
    """One row height. Only a group of one row gets a floor, so its takeaway panel fits."""
    y0 = TOP + HEAD + 0.1
    room = ROWS_END - y0 - GROUP_GAP * (len(groups) - 1)
    rows_n = sum(len(g["rows"]) for g in groups)
    h = room / rows_n
    singles = sum(1 for g in groups if len(g["rows"]) == 1)
    if h >= MIN_GROUP_H or not singles or singles == rows_n:
        return y0, h, h
    return y0, (room - MIN_GROUP_H * singles) / (rows_n - singles), MIN_GROUP_H


def panel(s, gr, idx, x, y, w, h, fill, hw, short):
    """Takeaway: icon and heading, then the large number beside its line, then points. Number column is shared by all panels.
    On a dense page (short) the number drops to heading size. A value too long for the column sits above its line."""
    role = f"Takeaway {idx}"
    g = group(s, role)
    named(rr(g, x, y, w, h, fill=fill), role + " panel")
    iw = w - 2 * PAD
    top = y + (0.06 if short else PAD - 0.02)
    isz = 0.26 if short else PANEL_ICON
    named(icon(g, gr["icon"], x + PAD, top, isz, color=WHITE, weight=1.5), role + " icon")
    named(text(g, x + PAD + isz + 0.08, top - 0.03, iw - isz - 0.08, isz + 0.06, [(gr["verdict"], 1, True)], pt=HEADING, color=WHITE, anchor=MSO_ANCHOR.MIDDLE, inset=0.0, floor=BODY), role + " heading")
    pts = gr.get("points") or []
    hy = top + isz + (0.03 if short else 0.04)
    end = y + h - (0.03 if short else PAD - 0.06)

    def line(px, py, pw, ph, anchor):
        named(text(g, px, py, pw, ph, [(gr["note"], 1, False)], pt=BODY, color=WHITE, anchor=anchor, inset=0.0, floor=11), role + " line")

    def number(pt, px, py, pw, ph):
        named(text(g, px, py, pw, ph, [(gr["hero"], 1, True)], pt=pt, color=WHITE, anchor=MSO_ANCHOR.MIDDLE, inset=0.0, floor=BODY), role + " number")

    pt = HEADING if short else HERO
    nw = _width(gr["hero"], pt, True) + 0.06
    col = nw if short else hw
    if nw <= col and nw <= iw - 1.12:          # number beside its line
        hh = (0.42 if short else 0.62) if pts else max(0.62 if not short else 0.3, end - hy)
        number(pt, x + PAD, hy, col, hh)
        line(x + PAD + col + 0.08, hy, iw - col - 0.08, hh, MSO_ANCHOR.MIDDLE)
        ty = hy + hh
    elif short and not pts:                    # dense page, long value: one box, top down
        named(text(g, x + PAD, hy - 0.05, iw, end - hy + 0.08, [(gr["hero"], 1, True), (gr["note"], 1, False)], pt=BODY, color=WHITE, anchor=MSO_ANCHOR.TOP, inset=0.0, floor=11), role + " number and line")
        return
    else:                                      # long value on its own line, its line under it
        number(HEADING, x + PAD, hy, iw, 0.32)
        nh = 0.42 if pts else end - hy - 0.32
        line(x + PAD, hy + 0.32, iw, nh, MSO_ANCHOR.TOP)
        ty = hy + 0.32 + nh
    if pts:
        tb = text(g, x + PAD, ty - 0.02, iw, y + h - 0.06 - ty + 0.02, [(p, 1, False) for p in pts], pt=BODY, color=WHITE, inset=0.0, floor=11)
        bullets(named(tb, role + " points"))


def header(s, x, w, count, name, line, role):
    g = group(s, role)
    cw = _width(count, HEADING, True) + 0.1 if count else 0
    if count:
        named(text(g, x, TOP, cw, HEAD - 0.04, [(count, 1, True)], pt=HEADING, color=INK, anchor=MSO_ANCHOR.MIDDLE, inset=0.0, floor=HEADING), role + " count")
    named(text(g, x + cw, TOP - 0.02, w - cw, HEAD, [(name, 1, False), (line, 1, False)], pt=BODY, color=INK, anchor=MSO_ANCHOR.MIDDLE, inset=0.0, floor=11), role + " text")
    rule(g, x, TOP + HEAD, x + w, BLUE, 2, role + " rule")


def row_text(g, row, role, x, y, w, h, pad):
    tb = text(g, x, y - pad, w, h + 2 * pad, [(row["name"], 1, False, BLUE), (row["line"], 1, False)], pt=BODY, color=INK, anchor=MSO_ANCHOR.MIDDLE, inset=0.0, floor=11)
    if row.get("no"):  # the number sits ahead of the row heading
        p = tb.text_frame.paragraphs[0]
        first = p.runs[0]
        r = p.add_run()
        r.text = f'{row["no"]}  '
        r.font.name, r.font.size, r.font.bold = first.font.name, first.font.size, False
        r.font.color.rgb = rgb(BLUE)
        first._r.addprevious(r._r)
    return named(tb, role + " text")


def draw(s, c):
    lanes, groups, ratings = c["lanes"], c["groups"], c["ratings"]
    n, nr = len(lanes), len(ratings)
    rows_n = sum(len(g["rows"]) for g in groups)
    row_w, side_w = c.get("row_w", ROW_W), c.get("side_w", SIDE_W)
    bx = L + BLOCK_W + GUT                  # band left
    sx = R_ - side_w                        # takeaway left
    be = sx - GUT                           # band right
    rx = bx + PAD
    lx = rx + row_w + GUT
    area = be - PAD - lx - GUT * (n - 1)
    tw = sum(a["weight"] for a in lanes)
    ws = [area * a["weight"] / tw for a in lanes]
    xs = [lx + sum(ws[:i]) + GUT * i for i in range(n)]
    y0, h, single_h = row_heights(groups)
    sym = min(SYM, h - 0.12)
    pad = 0.03                              # text may use the row padding, so three lines fit
    cell_tw = min(ws) - sym - MARK_GAP
    vals = [v for g in groups for r in g["rows"] for _, v, _l in r["cells"].values()]
    value_pt = HEADING if h >= 0.5 and all(_width(v, HEADING, True) <= cell_tw for v in vals) else BODY
    fits = [_width(g["hero"], HERO, True) + 0.06 for g in groups if _width(g["hero"], HERO, True) + 0.06 <= side_w - 2 * PAD - 1.12]
    hw = max(fits) if fits else 0
    short = min((single_h if len(g["rows"]) == 1 else h * len(g["rows"])) for g in groups) < 1.2

    # header line: the question points at the lanes, each lane counts its top rating
    sh = box(s, L, TOP, lx - GUT - L, HEAD, fill=NAVY, paras=[(c["question"], 1, True)], pt=HEADING, color=WHITE, kind=MSO_SHAPE.PENTAGON, align=PP_ALIGN.LEFT, inset=PAD, floor=BODY)
    sh.adjustments[0] = 0.32
    named(sh, "Page question")
    for i, a in enumerate(lanes):
        count = sum(1 for g in groups for r in g["rows"] if i in r["cells"] and r["cells"][i][0] == 0)
        header(s, xs[i], ws[i], f"{count} of {rows_n}", a["name"], a["line"], f"Lane {i + 1} header")
    if c.get("side"):
        header(s, sx, side_w, None, c["side"]["name"], c["side"]["line"], "Takeaway header")

    fills = [STEPS[min(i, 2)] for i in range(len(groups))]
    y, no = y0, 0
    for gi, gr in enumerate(groups):
        fill = fills[gi]
        rows = gr["rows"]
        rh = single_h if len(rows) == 1 else h
        gh = len(rows) * rh

        # block, band and panel share one top and one bottom
        paras = [(gr["heading"], HEADING / BODY, True)] + ([(gr["line"], 1, False)] if gr.get("line") else [])
        named(rr(s, L, y, BLOCK_W, gh, fill=fill, paras=paras, pt=BODY, color=WHITE, inset=PAD - 0.03, floor=11, align=PP_ALIGN.LEFT), f"Block {gi + 1}")
        named(rr(s, bx, y, be - bx, gh, fill=PALEST), f"Band {gi + 1}")
        named(rr(s, bx, y, rx + row_w + 0.06 - bx, gh, fill=PALE), f"Band {gi + 1} row strip")
        panel(s, gr, gi + 1, sx, y, side_w, gh, fill, hw, short)

        for r, row in enumerate(rows):
            no += 1
            ry = y + r * rh
            cy = ry + rh / 2
            role = f"Row {no}"
            g = group(s, role)
            if r:
                rule(g, rx, ry, be - PAD, PALE, 0.75, role + " rule")
            named(icon(g, row["icon"], rx, cy - ROW_ICON / 2, ROW_ICON, color=BLUE, weight=1.5), role + " icon")
            row_text(g, row, role, rx + ROW_ICON + MARK_GAP, ry, row_w - ROW_ICON - MARK_GAP, rh, pad)
            for i in range(n):
                cell = f"{role} rating {i + 1}"
                if i not in row["cells"]:
                    if c.get("key_blank"):
                        not_rated(g, xs[i], cy - sym / 2, sym, cell + " not rated")
                    continue
                k, value, label = row["cells"][i]
                if row.get("risk") == i:
                    named(rr(g, xs[i] - 0.07, ry + 0.02, ws[i] + 0.14, rh - 0.04, fill=WHITE, line=RED, lw=2), cell + " main risk ring")
                disc, mark = rating_mark(k, nr)
                symbol(g, ratings[k]["symbol"], xs[i], cy - sym / 2, sym, disc, mark, cell + " symbol")
                named(text(g, xs[i] + sym + MARK_GAP, ry - pad, ws[i] - sym - MARK_GAP, rh + 2 * pad, [(value, value_pt / BODY, True), (label, 1, False)], pt=BODY, color=INK, anchor=MSO_ANCHOR.MIDDLE, inset=0.0, floor=11), cell + " text")
        y += gh + GROUP_GAP

    # key, plain on the page, spread along the band grid
    size = 0.22
    cy = KEY_Y + KEY_H / 2
    items = [("rating", k, a["name"]) for k, a in enumerate(ratings)]
    if c.get("key_risk"):
        items.append(("risk", 0, c["key_risk"]))
    if c.get("key_blank"):
        items.append(("blank", 0, c["key_blank"]))
    if c.get("key_count"):
        items.append(("text", 0, c["key_count"]))
    mark_w = {"rating": size, "risk": 0.34, "blank": size, "text": 0}
    width = [mark_w[kind] + (0.07 if mark_w[kind] else 0) + _width(t, BODY, False) + 0.06 for kind, _, t in items]
    step = min(0.9, (R_ - L - sum(width)) / max(1, len(items) - 1))
    kx = L
    for j, ((kind, k, t), w) in enumerate(zip(items, width)):
        role = f"Key item {j + 1}"
        g = group(s, role)
        if kind == "rating":
            disc, mark = rating_mark(k, nr)
            symbol(g, ratings[k]["symbol"], kx, cy - size / 2, size, disc, mark, role + " symbol")
        elif kind == "risk":
            named(rr(g, kx, cy - 0.09, 0.34, 0.18, r=0.05, fill=WHITE, line=RED, lw=2), role + " ring")
        elif kind == "blank":
            not_rated(g, kx, cy - size / 2, size, role + " symbol")
        tx = kx + mark_w[kind] + (0.07 if mark_w[kind] else 0)
        named(text(g, tx, KEY_Y, kx + w - tx, KEY_H, [(t, 1, False)], pt=BODY, color=INK, anchor=MSO_ANCHOR.MIDDLE, inset=0.0, floor=11), role + " text")
        kx += w + step

    # template footer at the source size
    for sh in s.placeholders:
        if sh.has_text_frame and "Confidential" in sh.text_frame.text:
            for p in sh.text_frame.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)


def rating_rows(s, d):
    draw(s, d["content"])
    s.notes_slide.notes_text_frame.text = NOTES


bs.STRUCTURES["rating_rows"] = rating_rows


def finish(path):
    """Role names for what the kit adds, names for icon strokes, and shrink on overflow on every text frame."""
    prs = Presentation(path)
    for sl in list(prs.slides)[1:]:
        def walk(shapes, parent):
            for i, sh in enumerate(shapes):
                if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
                    walk(sh.shapes, sh.name)
                    continue
                if parent and sh.name.startswith("Freeform"):
                    sh.name = f"{parent} stroke {i + 1}"
                if getattr(sh, "has_text_frame", False) and sh.text_frame.text.strip():
                    t = sh.text_frame.text
                    if not sh.is_placeholder:
                        if t.startswith("Source"):
                            sh.name = "Source line"
                        elif t.isupper():
                            sh.name = "Section tracker"
                        sh.text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
                        sh.text_frame.word_wrap = True
        walk(sl.shapes, None)
    prs.save(path)


def make(contents, name):
    spec = [dict(structure="rating_rows", tracker=c["tracker"], title=c["title"], source=c["source"], content=c) for c in contents]
    bs.STATE["warn"].clear()
    path = os.path.join(HERE, name)
    bs.build(spec, "Template test", "Rating rows", path)
    finish(path)
    for w in bs.STATE["warn"]:
        print(name, w)


if __name__ == "__main__":
    make([CONTENT], "rating_rows.pptx")
    make([ALT, ALT2], "rating_rows_alt.pptx")
    make([stress([3, 2, 2, 2], "Longer supporting line for row", "Longer label line here", "Longer supporting line for this takeaway"),
          stress([3, 2, 2], "Longest realistic supporting line for this row, on two lines", "Longest realistic label, on a second line", "Longest realistic supporting line for this takeaway")],
         "rating_rows_stress.pptx")
    print("built")
