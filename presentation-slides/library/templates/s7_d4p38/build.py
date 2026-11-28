"""Blank design template: watch, then act. Stage one lists the signals to watch for, each a navy tag with check box points;
a blue gate arrow says when to move on; stage two lists the actions to start, each a blue tag with check box points.
Form taken from a professional deck (signals before the return), made lighter and clearer: two stages side by side with a real gate,
not a dark page of equal boxes. All words live in CONTENT; draw() holds layout only. Takes 2 to 5 rows a stage.
Needs qkit.py in this folder. All editable PowerPoint, no pictures."""
from qkit import (BLUE, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, group, make, mark, named, plain, poly, rule, tidy_footer, write)
from pptx.oxml.ns import qn  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402

P1 = "Demand recovers | when the first point goes here, then the rest"
P2 = "Short second point goes in one line"


def row(label, ic, pts=None, lead="Demand recovers"):
    return {"label": label, "icon": ic, "points": pts or [P1.replace("Demand recovers", lead), P2]}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "stages": [
        {"heading": "Stage heading one", "text": "Short line on what to watch for first, and why",
         "rows": [row("Sales trend", "trending-down", ["Demand recovers | for two quarters running", "Orders back above XX% of plan for two months"]),
                  row("Cost base", "activity", ["Costs settle | at or below the new budget", "Input prices flat for XX weeks in a row"]),
                  row("Risk level", "shield-check", ["Risk eases | across all main markets", "No new site closures for XX days or more"])]},
        {"heading": "Stage heading two", "text": "Short line on what to start once the signals hold firm",
         "rows": [row("People", "users", ["Rehire staff | in the order of demand", "Retrain teams on the new process and tools"]),
                  row("Customers", "handshake", ["Reopen accounts | with the top XX clients", "Share a clear plan for service and delivery"]),
                  row("Supply chain", "truck", ["Restart supply | from two sources at once", "Rebuild stock to XX weeks of cover at each site"]),
                  row("Operating model", "refresh-cw", ["Refresh plans | for the next twelve months", "Keep the changes that worked through the downturn"])]},
    ],
    "gate": "Then act",
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           stages=[dict(CONTENT["stages"][0], rows=CONTENT["stages"][0]["rows"][:2]), dict(CONTENT["stages"][1], rows=CONTENT["stages"][1]["rows"][:3])])
ALT2 = dict(CONTENT, stages=[dict(CONTENT["stages"][0], rows=CONTENT["stages"][0]["rows"] + [row("Signal heading four", "gauge")]),
                             dict(CONTENT["stages"][1], rows=CONTENT["stages"][1]["rows"] + [row("Action heading five", "target", [P1])])])

LONG = "Lead words | of a longer point go here, then the rest runs on to two lines"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "stages": [dict(st, heading="A longer stage heading here", text="A longer line on what this stage covers, run to the end",
                    rows=[dict(r, label="A longer row heading here", points=[LONG, LONG]) for r in st["rows"]]) for st in CONTENT["stages"]],
    "gate": "When signals hold",
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Stage heading 30, stage line 60. Gate label 18, on up to two short lines.
Row heading 30. Points: 2 a row at 75 each with up to 4 rows; 1 or 2 short points at 55 with 5 rows.
Bold lead words: select the first words of a point and bold them. The check boxes are bullets: tick them by hand if you need to.
To add or remove a row, start from the alt file: slide 2 has 2 and 3 rows, slide 3 has 4 and 5. The main file has 3 and 4.
Each row is one group with its tag, icon and points, so copy or delete it and close the rows up."""

# grid, inches
LEFT_W = 5.5        # stage one, on white
PANEL_X = 6.54       # stage two is one solid panel, entered through the gate wedge
NOTCH = 0.32         # how deep the wedge bites into the panel
NOTCH_H = 0.43       # half height of the notch
HEAD_H = 0.74


def boxes(tb, color):
    """Check box bullets: a hollow square from Wingdings, coloured, hanging."""
    for p in tb.text_frame.paragraphs:
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(Inches(0.24)))
        pPr.set("indent", str(-Inches(0.24)))
        c = pPr.makeelement(qn("a:buClr"), {})
        c.append(c.makeelement(qn("a:srgbClr"), {"val": color}))
        pPr.append(c)
        pPr.append(pPr.makeelement(qn("a:buSzPct"), {"val": "110000"}))
        pPr.append(pPr.makeelement(qn("a:buFont"), {"typeface": "Wingdings", "pitchFamily": "2", "charset": "2"}))
        pPr.append(pPr.makeelement(qn("a:buChar"), {"char": "o"}))
        p.space_after = Pt(4)


def head(s, k, st, x, w, y, fill, num_fill, num_ink, ink, sub):
    g = group(s, f"Stage {k + 1} head")
    d = 0.46
    named(box(g, x, y + 0.02, d, d, fill=num_fill, kind=MSO_SHAPE.OVAL, paras=[(str(k + 1), 1, True)], pt=H_PT, color=num_ink, inset=0,
              floor=H_PT), f"Stage {k + 1} number")
    write(g, x + d + 0.14, y - 0.06, w - d - 0.14, 0.36, [(st["heading"], 1, True)], f"Stage {k + 1} heading", pt=H_PT, color=ink,
          floor=MIN_PT, anchor=MIDDLE)
    write(g, x + d + 0.14, y + 0.28, w - d - 0.14, 0.3, [(st["text"], 1, False)], f"Stage {k + 1} line", color=sub, floor=MIN_PT,
          anchor=MIDDLE)


def rows(s, k, st, x, w, y0, y1, label_w, tab, ink, sub, rule_c, box_c):
    """Rows share out the height of their stage, so neither stage leaves a hole."""
    rs = st["rows"][:5]
    n = len(rs)
    h = (y1 - y0) / n
    for i, r in enumerate(rs):
        role = f"Stage {k + 1} row {i + 1}"
        gr = group(s, role)
        y = y0 + i * h
        ic = 0.4
        ix = x
        mark(gr, r["icon"], ix, y + (h - ic) / 2, ic, ink, f"{role} icon", 1.7)
        lx = ix + ic + 0.14
        write(gr, lx, y + 0.06, label_w, h - 0.12, [(r["label"], 1, True)], f"{role} heading", pt=H_PT, color=ink, floor=MIN_PT, anchor=MIDDLE)
        px = lx + label_w + 0.12
        tb = write(gr, px, y + 0.04, x + w - px, h - 0.08, [(plain(t), 1, False) for t in r["points"]], f"{role} points", color=sub,
                   floor=MIN_PT, anchor=MIDDLE)
        bold_leads(tb, r["points"])
        boxes(tb, box_c)
        if i < n - 1:
            rule(gr, x, y + h, x + w, y + h, f"{role} rule", color=rule_c, w=0.75)


def panel(s, mid):
    """One solid shape: straight on three sides, cut on the left where the gate wedge enters."""
    t, b = TOP, BOTTOM
    return poly(s, [(PANEL_X, t), (R_, t), (R_, b), (PANEL_X, b), (PANEL_X, mid + NOTCH_H), (PANEL_X + NOTCH, mid), (PANEL_X, mid - NOTCH_H)],
                NAVY, "Stage 2 panel")


def wedge(s, text, mid):
    g = group(s, "Gate")
    gap = 0.09
    tip = PANEL_X + NOTCH - gap
    sh = tip - NOTCH
    x0 = L + LEFT_W + 0.12
    poly(g, [(x0, mid - NOTCH_H), (sh, mid - NOTCH_H), (tip, mid), (sh, mid + NOTCH_H), (x0, mid + NOTCH_H)], BLUE, "Gate wedge")
    write(g, x0 + 0.03, mid - 0.5, tip - x0 - 0.1, 1.0, [(text, 1, True)], "Gate label", pt=H_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE,
          align=PP_ALIGN.CENTER)


def draw(slide, content):
    st = content["stages"]
    named(box(slide, 0, TOP - 0.02, 13.333, BOTTOM - TOP + 0.06, fill=WHITE), "Content backdrop")
    y0 = TOP + HEAD_H + 0.1
    mid = (TOP + BOTTOM) / 2
    head(slide, 0, st[0], L, LEFT_W, TOP + 0.14, BLUE, BLUE, WHITE, NAVY, INK)
    rule(slide, L, y0 + 0.02, L + LEFT_W, y0 + 0.02, "Stage 1 rule", color=BLUE, w=1.5)
    rows(slide, 0, st[0], L, LEFT_W, y0 + 0.08, BOTTOM, 2.0, BLUE, NAVY, INK, PALE, BLUE)
    panel(slide, mid)
    wedge(slide, content["gate"], mid)
    ix = PANEL_X + NOTCH + 0.12
    w = R_ - ix - 0.2
    head(slide, 1, st[1], ix, w, TOP + 0.14, WHITE, WHITE, NAVY, WHITE, WHITE)
    rule(slide, ix, y0 + 0.02, ix + w, y0 + 0.02, "Stage 2 rule", color=PALE, w=1.0)
    rows(slide, 1, st[1], ix, w, y0 + 0.08, BOTTOM - 0.1, 2.06, None, WHITE, WHITE, MID, PALE)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d4p38", draw, CONTENT, "s7_d4p38.pptx", NOTES)
    make("s7_d4p38", draw, [ALT, ALT2], "s7_d4p38_alt.pptx", NOTES)
    make("s7_d4p38", draw, STRESS, "s7_d4p38_stress.pptx", NOTES)
