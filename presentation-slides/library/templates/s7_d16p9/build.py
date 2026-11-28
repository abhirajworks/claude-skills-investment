"""Blank design template: an alternatives tree on three tinted levels. The root is the wide navy hero at the top; right-angled lines
fan out to lettered alternatives on the middle level, and on to sub-options on the bottom level. Each level is set off by a thin rule and
named at the left, so a node's height says what kind of choice it is. A dashed frame cuts across branches to mark the options that
could stand alone, and a key at the foot says so. A branch with no sub-options carries a short note in the bottom band.
Form taken from a professional deck page, and made fuller. All words live in CONTENT; draw() holds layout only.
Takes 3 to 6 alternatives and up to 7 sub-options. Needs qkit.py in this folder. All editable, no pictures.
Each alternative is one named group with its lines, letter and block; each sub-option is one group. Lines are plain connectors."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  box, bullets, group, make, mark, named, rule, tidy_footer, write)

CTR = PP_ALIGN.CENTER


def alt(name, letter=None, kids=(), note=None, stand=False, line="Short line on this route", lead=False):
    return {"name": name, "letter": letter, "line": line, "kids": list(kids), "note": note, "stand": stand, "lead": lead}


def kid(name="Sub-option name", line="Short line on how it works", stand=False):
    return {"name": name, "line": None, "stand": stand, "points": ["Point on cost", "Point on timing", "Point on risk"]}


NOTE = "Short note on why it stops"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "levels": ["Entity", "Alternatives", "Structures"],
    "root": {"icon": "building-2", "name": "Company name", "line": "Short line on the question all these alternatives answer"},
    "alternatives": [alt("Base case route", None, note=NOTE, stand=True),
                     alt("Route one", "A", note=NOTE),
                     alt("Alternative two", "B", [kid(stand=True), kid(stand=True), kid()], lead=True),
                     alt("Route three", "C", note=NOTE),
                     alt("Alternative four", "D", [kid(stand=True), kid(stand=True)])],
    "key": "Dashed frames mark the options that could go ahead on a standalone basis",
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           alternatives=[alt("Alternative one", "A", note=NOTE, stand=True), alt("Alternative two", "B", [kid(), kid()]), alt("Alternative three", "C", [kid(stand=True), kid(stand=True)])])
ALT2 = dict(CONTENT, alternatives=[alt("Base case route", None, note=NOTE, stand=True), alt("Alternative one", "A", [kid()]), alt("Alternative two", "B", [kid(stand=True), kid(stand=True)]),
                                   alt("Route three", "C", note=NOTE), alt("Alternative four", "D", [kid(), kid()]), alt("Alternative five", "E", [kid(stand=True)])])

LK = kid("A longer sub-option name", "A longer line on how it works", True)
LN = "A longer note on why this route has no sub-options, what it would take and who decides"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "levels": ["Whole entity", "Main alternatives", "Possible structures"],
    "root": {"icon": "building-2", "name": "A longer company name", "line": "A longer line on the question all these alternatives answer, and by when"},
    "alternatives": [alt("A longer alternative name", None, note=LN, stand=True, line="A longer line on this route"),
                     alt("A longer alternative name", "A", note=LN, line="A longer line on this route"),
                     alt("A longer alternative name", "B", [LK, LK, dict(LK, stand=False)], line="A longer line on this route"),
                     alt("A longer alternative name", "C", note=LN, line="A longer line on this route"),
                     alt("A longer alternative name", "D", [LK, LK], line="A longer line on this route")],
    "key": "Dashed frames mark the options that could go ahead on a standalone basis, without the other routes on this page",
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Level name 20. Root name 26, root line 60. Alternative name 24 and line 26. Sub-option name 24 and three points of 16 (a line of 32 is optional). Set lead on the advised alternative: it turns navy. Note 30, in two lines. Key 110.
Each alternative takes up room by its sub-options, so the tree stays balanced. Letters are optional: leave one empty for a base case.
Set stand to true on an alternative or sub-option to put it inside a dashed frame; side-by-side sub-options under one branch share one frame.
An alternative with no sub-options takes a note in the bottom band.
To change the count, start from the alt file: slide 2 has 3 alternatives, slide 3 has 6. The main file has 5.
Each alternative and each sub-option is one group. The lines are plain connectors: move them with their block or redraw them straight."""

LEV_W = 0.46            # level tab
GX = L + LEV_W + 0.14   # tree starts
CELL_GAP = 0.14
HAIR = "8FA3AE"         # hairline grey for every connector in the tree
Y_ROOT, ROOT_BH = 1.28, 0.84
RAIL1 = 2.62
Y_ALT, ALT_BH = 2.98, 0.96
RAIL2 = 4.38
Y_KID, KID_BH = 4.72, 1.18
Y_KEY = 6.24
NAME_PT, LINE_PT = 12, 11


def clear_art(slide):
    """A white field behind the content, under every other shape, so the template's pale art stays out of the content area."""
    sh = named(box(slide, 0, 0.98, 13.33, 6.52, fill=WHITE), "Content field")
    tree = slide.shapes._spTree
    tree.remove(sh._element)
    tree.insert(2, sh._element)


def upright(tb):
    tb.text_frame._txBody.bodyPr.set("vert", "vert270")
    return tb


def draw(slide, c):
    clear_art(slide)
    alts = c["alternatives"][:6]
    # no level rules and no frames round the levels: the white between them does the separating
    # columns: each alternative takes room by its sub-options, but every drawn box is the same small size
    units = [max(1, len(a["kids"])) for a in alts]
    room = R_ - GX - 0.24
    cw = (room - CELL_GAP * (sum(units) - 1)) / sum(units)
    x = GX + 0.06
    spans = []
    for u in units:
        w = cw * u + CELL_GAP * (u - 1)
        spans.append((x, w))
        x += w + CELL_GAP
    centres = [sx + sw / 2 for sx, sw in spans]
    # root, the one hero: a little wider than an alternative, never taller than the page needs
    rw = min(4.5, max(centres) - min(centres))
    rx = (min(centres) + max(centres)) / 2 - rw / 2
    g = group(slide, "Root")
    ry = Y_ROOT
    named(box(g, rx, ry, rw, ROOT_BH, fill=NAVY), "Root block")
    k = 0.34
    mark(g, c["root"]["icon"], rx + 0.18, ry + (ROOT_BH - k) / 2, k, WHITE, "Root icon", 1.5)
    write(g, rx + 0.64, ry + 0.05, rw - 0.80, ROOT_BH - 0.10, [(c["root"]["name"], 1, True), (c["root"]["line"], LINE_PT / 14, False)], "Root text", pt=14, color=WHITE,
          floor=14, anchor=MIDDLE)
    # trunk and rail, both hairlines
    cx = rx + rw / 2
    tg = group(slide, "Trunk")
    rule(tg, cx, ry + ROOT_BH, cx, RAIL1, "Trunk line", color=HAIR, w=0.75)
    rule(tg, min(centres), RAIL1, max(centres), RAIL1, "Rail line", color=HAIR, w=0.75)
    frames = []
    for i, a in enumerate(alts):
        role = f"Alternative {i + 1}"
        g = group(slide, role)
        ccx = centres[i]
        bx = ccx - cw / 2                                            # every alternative box is the same width and height
        rule(g, ccx, RAIL1, ccx, Y_ALT, f"{role} line", color=HAIR, w=0.75)
        lead = bool(a.get("lead"))
        named(box(g, bx, Y_ALT, cw, ALT_BH, fill=NAVY if lead else BLUE), f"{role} block")
        if a.get("letter"):
            d = 0.32
            named(box(g, bx - 0.05, Y_ALT - 0.26, d, d, fill=NAVY, line=WHITE, lw=1.0, kind=MSO_SHAPE.OVAL, paras=[(a["letter"], 1, True)], pt=12, color=WHITE, inset=0.0,
                      floor=12), f"{role} letter")
        write(g, bx + 0.08, Y_ALT + 0.05, cw - 0.16, ALT_BH - 0.10, [(a["name"], 1, True), (a["line"], 1, False)], f"{role} text", pt=LINE_PT, color=WHITE,
              floor=LINE_PT, anchor=MIDDLE, align=CTR)
        if a.get("stand"):
            frames.append((bx - 0.05, Y_ALT - 0.05, cw + 0.10, ALT_BH + 0.10, role))
        ks = a["kids"]
        if ks:
            sx, sw = spans[i]
            kx = [sx + j * (cw + CELL_GAP) for j in range(len(ks))]
            kc = [q + cw / 2 for q in kx]
            rule(g, ccx, Y_ALT + ALT_BH, ccx, RAIL2, f"{role} stem", color=HAIR, w=0.75)
            if len(ks) > 1:
                rule(g, min(kc), RAIL2, max(kc), RAIL2, f"{role} rail", color=HAIR, w=0.75)
            run = []
            for j, q in enumerate(ks):
                kg = group(slide, f"{role} option {j + 1}")
                rule(kg, kc[j], RAIL2, kc[j], Y_KID, f"{role} option {j + 1} line", color=HAIR, w=0.75)
                # the outcome row is the row that matters: a pale accent field and a thin rule, never a heavy fill
                named(box(kg, kx[j], Y_KID, cw, KID_BH, fill=PALEST, line=BLUE, lw=0.75), f"{role} option {j + 1} block")
                tb = write(kg, kx[j] + 0.09, Y_KID + 0.05, cw - 0.18, KID_BH - 0.10, [(q["name"], 1, True)] + ([(q["line"], 1, False)] if q.get("line") else []) + [(p, 1, False) for p in q.get("points", [])],
                           f"{role} option {j + 1} text", pt=LINE_PT, color=INK, floor=LINE_PT, anchor=MIDDLE)
                bullets(tb, BLUE, skip=2 if q.get("line") else 1)
                if q.get("stand"):
                    run.append(j)
            if run:
                a0, a1 = run[0], run[-1]
                frames.append((kx[a0] - 0.05, Y_KID - 0.05, kx[a1] + cw - kx[a0] + 0.10, KID_BH + 0.10, f"{role} options"))
        elif a.get("note"):
            rule(g, ccx, Y_ALT + ALT_BH, ccx, Y_KID + 0.02, f"{role} note line", color=HAIR, w=0.75, dots=True)
            write(g, bx - 0.06, Y_KID + 0.06, cw + 0.12, Y_KEY - 0.18 - Y_KID, [(a["note"], 1, False)], f"{role} note", pt=LINE_PT, color=INK, floor=LINE_PT, align=CTR)
    for k, (fx, fy, fw, fh, role) in enumerate(frames):
        named(box(slide, fx, fy, fw, fh, line=NAVY, lw=1.0, dash=True), f"{role} frame")
    g = group(slide, "Key")
    named(box(g, GX, Y_KEY, 0.30, 0.16, line=NAVY, lw=1.0, dash=True), "Key sample")
    write(g, GX + 0.40, Y_KEY - 0.06, R_ - GX - 0.44, 0.28, [(c["key"], 1, False)], "Key text", pt=LINE_PT, color=INK, floor=LINE_PT, anchor=MIDDLE)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d16p9", draw, CONTENT, "s7_d16p9.pptx", NOTES)
    make("s7_d16p9", draw, [ALT, ALT2], "s7_d16p9_alt.pptx", NOTES)
    make("s7_d16p9", draw, STRESS, "s7_d16p9_stress.pptx", NOTES)
