"""Blank design template: governance with workstreams. A top body sits over a lead team; a decision cell joins from the left
and a dashed advisory panel from the right; a bus drops to 4 to 7 workstream columns, each a tinted head with an icon and a
list of its scope; solid arrows at the foot group the workstreams into phases. Form taken from a professional deck (nerve centre), made
lighter: one strong colour for the line, a dashed shape for advice, solid phase arrows at the foot.
All words live in CONTENT; draw() holds layout only. Needs qkit.py in this folder. All editable PowerPoint, no pictures."""
from qkit import (BLUE, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PP_ALIGN, Pt, R_, TOP, WHITE,
                  bold_leads, box, bullets, curve, group, make, mark, named, plain, rule, tidy_footer, write)
from kit import lines_needed  # noqa: E402
from pptx.enum.dml import MSO_LINE  # noqa: E402

ITEM = "Pricing | review of the scope item goes here"


LEADS = ["Pricing | review across each product line", "Supply | plan for the next two quarters", "Cash | forecast at weekly detail",
         "Staff | rota and the skills gaps", "Sites | list with the reopening order", "Data | feed for the weekly report",
         "Risk | log with owner and date", "Vendor | terms and the backups", "Customer | messages for each group"]
STREAM_N = {"one": 0, "two": 1, "three": 2, "four": 3, "five": 4, "six": 5, "seven": 6}


def ws(n, ic, k=4):
    o = STREAM_N.get(n, 0)
    return {"heading": f"Workstream {n}", "icon": ic, "items": [LEADS[(o + j * 4) % len(LEADS)] for j in range(min(k, 3))]}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "top": "Top body name goes here",
    "lead": "Lead team name goes here",
    "decide": {"label": "Side label", "heading": "Decision cell heading",
               "items": ["Short point on its authority", "Short point on its cadence", "Short point on what it tracks", "Short point on what it reports"]},
    "advise": {"heading": "Advisory panel heading", "items": ["Adviser type one", "Adviser type two", "Adviser type three", "Adviser type four"],
               "note": "Short line on how often the panel meets and to whom it reports"},
    "streams": [ws("one", "map", 4), ws("two", "compass", 4), ws("three", "users", 4), ws("four", "truck", 4), ws("five", "handshake", 4),
                ws("six", "wallet", 4)],
    "phases": [{"label": "Phase one", "span": [0, 0]}, {"label": "Phase two", "span": [1, 1]}, {"label": "Phase three", "span": [2, 5]}],
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           streams=[ws("one", "map", 4), ws("two", "compass", 4), ws("three", "users", 4), ws("four", "truck", 4)],
           phases=[{"label": "Phase one", "span": [0, 1]}, {"label": "Phase two", "span": [2, 3]}])
ALT2 = dict(CONTENT, streams=[dict(x, items=x["items"][:3]) for x in CONTENT["streams"]] + [ws("seven", "shield-check", 3)],
            phases=[{"label": "Phase one", "span": [0, 1]}, {"label": "Phase two", "span": [2, 4]}, {"label": "Phase three", "span": [5, 6]}])

LONG = "Lead | word of a longer scope item goes here"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              top="A longer top body name goes here", lead="A longer lead team name goes here",
              decide={"label": "A longer side label", "heading": "A longer decision cell heading", "items": [LONG] * 4},
              advise={"heading": "A longer advisory panel heading", "items": ["A longer adviser type"] * 4,
                      "note": "A longer line on how often the panel meets and to whom it reports"},
              streams=[dict(s, heading="A longer workstream heading", items=[LONG] * min(4, len(s["items"]))) for s in CONTENT["streams"]],
              phases=[dict(p, label="A longer phase label") for p in CONTENT["phases"]])

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Top body and lead team 34 each. Side label 20. Decision heading 30, 4 points at 32.
Advisory heading 32, 4 adviser types at 22. Workstream heading 30 over two lines. Scope items: 4 two line items at 45 each, with a bold lead word. Select the first word of an item and bold it.
Phases: span gives the first and last workstream it covers, counted from 0. Phase label 22.
To add or remove a workstream, start from the alt file: slide 2 has 4 workstreams, slide 3 has 7. The main file has 6.
Each workstream is one group with its drop line, head, icon and list, so copy or delete it and space the columns evenly."""

TOP_W, TOP_H = 3.30, 0.52        # the top command box
LEAD_W, LEAD_H = 3.80, 0.68      # the lead team under it: the hero node
CX = (L + R_) / 2
Y_TOP, Y_LEAD = TOP + 0.06, TOP + 0.84
PANEL_H = 1.86
BUS_Y = TOP + 2.06                # the horizontal spine, clear of both side panels
CARD_Y = BUS_Y + 0.26             # the workstream cards hang off the spine on short drops
CARD_B = 6.12                     # every card ends on the same line
HEAD_PT, BODY = 14, 12
GUT = 0.18


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.04) * pt * 1.2 / 72 + 0.08


def dashed(sh):
    sh.line.dash_style = MSO_LINE.DASH
    return sh


def nodes(s, top, lead):
    """Two command boxes, one under the other, joined by a short arrow: the body that decides and the team that runs it."""
    g = group(s, "Top body")
    named(box(g, CX - TOP_W / 2, Y_TOP, TOP_W, TOP_H, fill=BLUE), "Top body fill")
    write(g, CX - TOP_W / 2 + 0.12, Y_TOP, TOP_W - 0.24, TOP_H, [(top, 1, True)], "Top body name", pt=HEAD_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE,
          align=PP_ALIGN.CENTER)
    curve(g, [(CX, Y_TOP + TOP_H + 0.02), (CX, Y_LEAD - 0.03)], "Top body arrow", color=NAVY, w=1.5)
    g = group(s, "Lead team")
    named(box(g, CX - LEAD_W / 2, Y_LEAD, LEAD_W, LEAD_H, fill=NAVY), "Lead team fill")
    write(g, CX - LEAD_W / 2 + 0.12, Y_LEAD, LEAD_W - 0.24, LEAD_H, [(lead, 1, True)], "Lead team name", pt=20, color=WHITE, floor=HEAD_PT,
          anchor=MIDDLE, align=PP_ALIGN.CENTER)


def decide(s, d):
    g = group(s, "Decision cell")
    w = 3.45
    x = L
    y = Y_TOP + TOP_H / 2
    h = PANEL_H
    write(g, x, y + 0.06, w, 0.3, [(d["label"], 1, True)], "Decision cell label", color=BLUE, floor=MIN_PT, anchor=MIDDLE)
    write(g, x, y + 0.36, w, 0.34, [(d["heading"], 1, True)], "Decision cell heading", pt=HEAD_PT, color=NAVY, floor=MIN_PT,
          anchor=MIDDLE)
    tb = write(g, x, y + 0.74, w, h - 0.8, [(t, 1, False) for t in d["items"]], "Decision cell points", color=INK, floor=MIN_PT)
    bullets(tb, BLUE)
    # one bracket joins the cell to both leadership nodes
    y1, y2 = Y_TOP + TOP_H / 2, Y_LEAD + LEAD_H / 2
    rule(g, x, y1, x + 2.4, y1, "Decision top rule", color=NAVY, w=2.25)
    hy = y + 0.53
    rule(g, x + 2.6, hy, CX - LEAD_W / 2, hy, "Decision link to lead team", color=NAVY, w=1.5)


def advise(s, a):
    g = group(s, "Advisory panel")
    w = 3.75
    x = R_ - w
    y = TOP + 0.04
    h = PANEL_H
    dashed(named(box(g, x, y, w, h, fill=WHITE, line=BLUE, lw=1.25), "Advisory panel outline"))
    write(g, x + 0.18, y + 0.1, w - 0.36, 0.34, [(a["heading"], 1, True)], "Advisory panel heading", pt=HEAD_PT, color=NAVY, floor=MIN_PT,
          anchor=MIDDLE)
    items = a["items"]
    half = (len(items) + 1) // 2
    cw = (w - 0.36) / 2
    for k, part in enumerate((items[:half], items[half:])):
        tb = write(g, x + 0.18 + k * cw, y + 0.48, cw - 0.06, h - 1.1, [(t, 1, False) for t in part], f"Advisory panel items {k + 1}",
                   color=INK, floor=MIN_PT)
        bullets(tb, BLUE)
    rule(g, x + 0.18, y + h - 0.6, x + w - 0.18, y + h - 0.6, "Advisory panel note rule", color=PALE, w=0.75)
    write(g, x + 0.18, y + h - 0.56, w - 0.36, 0.5, [(a["note"], 1, False)], "Advisory panel note", color=INK, floor=MIN_PT, anchor=MIDDLE)
    ly = Y_LEAD + LEAD_H / 2
    c = rule(g, CX + LEAD_W / 2, ly, x, ly, "Advisory panel link", color=BLUE, w=1.25)
    c.line.dash_style = MSO_LINE.DASH


def stream(s, i, st, x, w, y1):
    """One real card of the same size as its neighbours: a short drop from the spine, an icon, a heading, a hairline, its points inside."""
    role = f"Workstream {i + 1}"
    g = group(s, role)
    rule(g, x + w / 2, BUS_Y, x + w / 2, CARD_Y, f"{role} drop line", color=NAVY, w=1.25)
    h = y1 - CARD_Y
    named(box(g, x, CARD_Y, w, h, fill=NAVY), f"{role} card")
    ic = 0.28
    mark(g, st["icon"], x + 0.16, CARD_Y + 0.16, ic, WHITE, f"{role} icon", 1.5)
    write(g, x + 0.16, CARD_Y + 0.48, w - 0.32, 0.48, [(st["heading"], 1, True)], f"{role} heading", pt=HEAD_PT, color=WHITE, floor=MIN_PT)
    rule(g, x + 0.16, CARD_Y + 0.98, x + w - 0.16, CARD_Y + 0.98, f"{role} card rule", color=MID, w=0.75)
    ty = CARD_Y + 1.08
    tb = write(g, x + 0.16, ty, w - 0.32, h - (ty - CARD_Y) - 0.14, [(plain(t), 1, False) for t in st["items"]], f"{role} scope", pt=BODY, color=WHITE, floor=MIN_PT)
    bold_leads(tb, st["items"])
    bullets(tb, PALE)
    for p in tb.text_frame.paragraphs:
        p.space_after = Pt(10)


def phases(s, ps, xs, w):
    """A labelled bracket under the workstreams each phase covers: a hairline with a short tick turned up at each end."""
    y = CARD_B + 0.22
    for k, p in enumerate(ps):
        a, b = p["span"]
        x0, x1 = xs[a], xs[b] + w
        g = group(s, f"Phase {k + 1}")
        rule(g, x0, y, x1, y, f"Phase {k + 1} bracket", color=NAVY, w=1.25)
        rule(g, x0, y - 0.12, x0, y, f"Phase {k + 1} left tick", color=NAVY, w=1.25)
        rule(g, x1, y - 0.12, x1, y, f"Phase {k + 1} right tick", color=NAVY, w=1.25)
        write(g, x0, y + 0.06, x1 - x0, 0.32, [(p["label"], 1, False)], f"Phase {k + 1} label", pt=BODY, color=NAVY, floor=MIN_PT, anchor=MIDDLE,
              align=PP_ALIGN.CENTER)


def draw(slide, content):
    named(box(slide, 0, TOP - 0.02, 13.333, BOTTOM - TOP + 0.06, fill=WHITE), "Content backdrop")
    nodes(slide, content["top"], content["lead"])
    decide(slide, content["decide"])
    advise(slide, content["advise"])
    sts = content["streams"][:7]
    n = len(sts)
    w = (R_ - L - (n - 1) * GUT) / n
    xs = [L + i * (w + GUT) for i in range(n)]
    rule(slide, CX, Y_LEAD + LEAD_H, CX, BUS_Y, "Spine drop", color=NAVY, w=1.5)
    rule(slide, xs[0] + w / 2, BUS_Y, xs[-1] + w / 2, BUS_Y, "Spine", color=NAVY, w=1.5)
    y1 = CARD_B
    for i, st in enumerate(sts):
        stream(slide, i, st, xs[i], w, y1)
    phases(slide, content["phases"], xs, w)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d4p45", draw, CONTENT, "s7_d4p45.pptx", NOTES)
    make("s7_d4p45", draw, [ALT, ALT2], "s7_d4p45_alt.pptx", NOTES)
    make("s7_d4p45", draw, STRESS, "s7_d4p45_stress.pptx", NOTES)
