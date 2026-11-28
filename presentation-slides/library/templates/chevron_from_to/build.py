"""Template: stack of downward chevrons with From and To level with each stage. Form studied from a professional deck.
Blank template. The chevrons interlock down the left and name the stages. Each stage runs on as one row: a From arrow that points
into a To block in the stage's own colour, with a large number. A closing band sits at the foot.
Edit CONTENT only. draw() takes any number of stages. Duplicate a "Row n" group to add a row by hand."""
from rr_kit import (INK, BODY, GUT, HEADING, HERO, Inches, L, LEFT, MSO_SHAPE, NAVY, PAD, PALE, PALEST, R_, RIGHT, WHITE,
                    _width, box, group, icon, make, named, rgb, rr, rule, tx)

LEAD = "Lead phrase goes here"
LINE = "Short supporting line goes here, with a further clause that runs on to a second line"


def stage(i, heading="Heading one", hero="XX%"):
    return {"heading": heading, "line": "Short line here", "icon": i, "hero": hero, "label": "Short label",
            "from": {"lead": LEAD, "line": LINE, "hero": "XX%"}, "to": {"lead": LEAD, "line": LINE}}


CONTENT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "stack": {"heading": "Heading one", "line": "Short line here"},
    "from": {"heading": "From", "line": "Short line here"},
    "to": {"heading": "To", "line": "Short line here", "result": "Result"},
    "stages": [stage("database"), stage("layers", hero="XXx"), stage("refresh-cw"), stage("rocket", hero="XXx"), stage("settings")],
    "close": "Closing line states what the move from left to right means for the whole page",
}

SHORT = {"lead": "Lead phrase goes here", "line": "Short supporting line goes here", "hero": "XX%"}
ALT = dict(CONTENT, stages=[dict(stage(i), **{"from": SHORT, "to": SHORT}) for i in ("database", "layers", "refresh-cw", "rocket", "settings", "gauge", "workflow")])
ALT3 = dict(CONTENT, stages=[stage("database"), stage("layers"), stage("rocket")])

LONGER = {"lead": "Longer lead phrase goes here, in full", "line": "Longest realistic supporting line goes here, with a further clause on a second line", "hero": "Rs 1,250 to 1,500 Cr"}
STRESS = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence and runs on to a second line, as a long title will on a real page",
    "source": "Source: add source, with a longer line that names the data room file, the model tab and the date of the management call",
    "stack": {"heading": "Longer heading", "line": "Short line"},
    "from": {"heading": "From", "line": "Longer short line for this column"},
    "to": {"heading": "To", "line": "Longer short line for this column", "result": "Result"},
    "stages": [dict(stage(i, "Longer heading one", h), line="Longer short line here", label="Longer label", **{"from": LONGER, "to": LONGER})
               for i, h in (("database", "12.5%"), ("layers", "Rs 1,250 to 1,500 Cr"), ("refresh-cw", "12.5%"), ("rocket", "Rs 1,250 Cr"), ("settings", "12.5%"))],
    "close": "Longest realistic closing line states what the move from left to right means for the whole page, at full length",
}

NOTES = """How to fill this page.
Limits: title 90 characters. Stage heading 20. Stage line 24. Lead phrase 40. Supporting line 90, on two lines. From number: up to 10 characters prints at 16 pt; a range such as Rs 1,250 to 1,500 Cr prints at 12 pt on two lines in the same box. To number: up to 5 characters prints at 32 pt; a range prints at 16 pt on two lines in the same box. Number label 14. Closing line 110.
Add a stage: duplicate a Stage group and a Row group, or start from the alt file. The chevrons interlock, so keep the gap between them.
The From number is optional: delete it if the page has no starting value.
Start from: slide 2 of the alt file for 7 stages; slide 3 of the alt file for 3 stages."""

# grid, inches
TOP, HEAD, ROWS_END, CLOSE_Y, CLOSE_H = 1.12, 0.46, 6.27, 6.34, 0.4
STACK_W, FROM_SHARE = 2.72, 0.46
ROW_GAP, TIP = 0.07, 0.3
NUM_W, FROM_NUM_W = 1.22, 1.06             # number boxes are fixed slots: a range prints smaller on two lines in the same box


def fit_pt_(v, w, pt):
    """Heading size when the value fits its slot on one line, else body size on two lines."""
    return pt if _width(v, pt, True) + 0.04 <= w else BODY


def poly(s, pts, fill, name):
    """A straight sided shape from inch points. Edit Points in PowerPoint reshapes it."""
    p = [(Inches(x), Inches(y)) for x, y in pts]
    fb = s.shapes.build_freeform(p[0][0], p[0][1], scale=1.0)
    fb.add_line_segments(p[1:], close=True)
    sh = fb.convert_to_shape()
    sh.shadow.inherit = False
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    sh.line.fill.background()
    return named(sh, name)


def arrow_cell(s, role, x, y, w, h, fill):
    """Points right."""
    sh = named(box(s, x, y, w, h, fill=fill, kind=MSO_SHAPE.PENTAGON), role)
    sh.adjustments[0] = min(0.5, TIP / min(w, h))
    return sh


def notch_cell(s, role, x, y, w, h, fill):
    """Takes the point of the cell to its left."""
    return poly(s, [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x + TIP, y + h / 2)], fill, role)


def draw(s, c):
    stages = c["stages"]
    n = len(stages)
    sx = L + STACK_W + GUT                 # From left
    avail = R_ - sx
    fw = avail * FROM_SHARE + TIP
    tx0 = sx + fw - TIP + 0.07             # To left, its notch takes the From point
    tw = R_ - tx0

    # headers, in the same shapes as the rows
    y = TOP
    cn = c["stack"]
    g = group(s, "Stack header")
    lw = _width(cn["heading"], HEADING, True) + 0.14
    tx(g, "Stack heading", L + PAD, y, lw, HEAD, [(cn["heading"], 1, True)], pt=HEADING, floor=HEADING)
    tx(g, "Stack line", L + PAD + lw, y, STACK_W - PAD - lw, HEAD, [(cn["line"], 1, False)])
    g = group(s, "From header")
    arrow_cell(g, "From header arrow", sx, y, fw, HEAD, PALE)
    tx(g, "From header text", sx + PAD, y, fw - PAD - TIP - 0.06, HEAD, [(c["from"]["heading"], HEADING / BODY, True)], floor=BODY)
    lw = _width(c["from"]["heading"], HEADING, True) + 0.2
    tx(g, "From header line", sx + PAD + lw, y, fw - PAD - lw - TIP - 0.06, HEAD, [(c["from"]["line"], 1, False)])
    g = group(s, "To header")
    notch_cell(g, "To header notch", tx0, y, tw, HEAD, NAVY)
    lw = _width(c["to"]["heading"], HEADING, True) + 0.2
    tx(g, "To header text", tx0 + TIP + 0.1, y, lw, HEAD, [(c["to"]["heading"], HEADING / BODY, True)], color=WHITE, floor=BODY)
    tx(g, "To header line", tx0 + TIP + 0.1 + lw, y, tw - TIP - 0.1 - lw - PAD - NUM_W - 0.2, HEAD, [(c["to"]["line"], 1, False)], color=WHITE)
    if c["to"].get("result"):
        dx = R_ - PAD - NUM_W - 0.1
        rule(g, dx, y + 0.08, dx, y + HEAD - 0.08, WHITE, 0.75, "Result divider")
        tx(g, "Result heading", dx + 0.1, y, NUM_W, HEAD, [(c["to"]["result"], 1, True)], color=WHITE, align=RIGHT)

    y0 = TOP + HEAD + 0.08
    pitch = (ROWS_END - y0 + ROW_GAP) / n
    h = pitch - ROW_GAP
    d = min(0.16, h * 0.2)                 # depth of the chevron point
    fills = [NAVY] * n                     # like items, one navy

    for i, st in enumerate(stages):
        y = y0 + i * pitch
        fill = fills[i]

        # the stage: flat top on the first, then each takes the point of the one above
        role = f"Stage {i + 1}"
        g = group(s, role)
        cx = L + STACK_W / 2
        top = [(L, y), (L + STACK_W, y)] if i == 0 else [(L, y), (cx, y + d), (L + STACK_W, y)]
        poly(g, top + [(L + STACK_W, y + h), (cx, y + h + d), (L, y + h)], fill, role + " chevron")
        isz = min(0.44, h - 0.3)
        ty = y + (d if i else 0)
        th = h + d - (d if i else 0) - d * 0.5
        tx(g, role + " text", L + PAD, ty - 0.02, STACK_W - 2 * PAD - isz - 0.06, th + 0.04, [(st["heading"], HEADING / BODY, True), (st["line"], 1, False)], color=WHITE)
        named(icon(g, st["icon"], L + STACK_W - PAD - isz, ty + th / 2 - isz / 2, isz, color=WHITE, weight=1.5), role + " icon")

        # the row: From points into To
        role = f"Row {i + 1}"
        g = group(s, role)
        arrow_cell(g, role + " From", sx, y, fw, h, PALEST)
        f, t = st["from"], st["to"]
        fn = FROM_NUM_W if f.get("hero") else 0
        fx = sx + fw - TIP - 0.06 - fn
        tx(g, role + " From text", sx + PAD, y - 0.02, fx - sx - PAD - 0.08, h + 0.04, [(f["lead"], 1, True), (f["line"], 1, False)])
        if fn:
            tx(g, role + " From number", fx, y, fn, h, [(f["hero"], 1, True)], pt=fit_pt_(f["hero"], fn, HEADING), floor=BODY, align=RIGHT)
        notch_cell(g, role + " To", tx0, y, tw, h, fill)
        xr = R_ - PAD
        dx = xr - NUM_W - 0.1
        tx(g, role + " To text", tx0 + TIP + 0.1, y - 0.02, dx - 0.1 - tx0 - TIP - 0.1, h + 0.04, [(t["lead"], 1, True), (t["line"], 1, False)], color=WHITE)
        rule(g, dx, y + 0.1, dx, y + h - 0.1, WHITE, 0.75, role + " result divider")
        big = h >= 0.72
        pt = HERO if big and _width(st["hero"], HERO, True) + 0.06 <= NUM_W else HEADING
        nh = 0.62 if big else 0.34
        ny = y + h / 2 - (nh + 0.2) / 2
        tx(g, role + " number", xr - NUM_W, ny, NUM_W, nh, [(st["hero"], 1, True)], pt=pt, color=WHITE, floor=pt if big else BODY, align=RIGHT)
        tx(g, role + " label", xr - NUM_W, ny + nh - (0.08 if big else 0.04), NUM_W, 0.28, [(st["label"], 1, False)], color=WHITE, align=RIGHT)

    # closing band
    named(rr(s, sx, CLOSE_Y, R_ - sx, CLOSE_H, fill=NAVY, paras=[(c["close"], 1, False)], pt=BODY, color=WHITE, inset=PAD - 0.03, floor=11, align=LEFT), "Closing band")


def build():
    make("chevron_from_to", draw, [CONTENT], "chevron_from_to.pptx", "Chevron from to", NOTES)
    make("chevron_from_to", draw, [ALT, ALT3], "chevron_from_to_alt.pptx", "Chevron from to", NOTES)
    make("chevron_from_to", draw, [STRESS], "chevron_from_to_stress.pptx", "Chevron from to", NOTES)
    print("built")


if __name__ == "__main__":
    build()
