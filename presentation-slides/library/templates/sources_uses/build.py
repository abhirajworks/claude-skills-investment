"""Blank design template: sources and uses of funds. Two stacked towers stand like the pylons of a bridge: the money in
on the left, where it goes on the right, each segment as tall as its share, so equal heights say the two sides balance.
A thin arch joins the two towers under the total. Every segment is named on its outer side, amount nearest the tower,
by a short leader, and its share sits inside the tower. Source tone says the kind of money (equity, hybrid, debt); the
uses tower is one quiet tone. Between the towers, under the arch, two or three deal figures say what the split means.
One segment, on either side, is lit.
Every amount, share and the total are worked out from the sizes, and the build prints a FIT line when the two towers
do not add up to the same total.
All words live in CONTENT; draw() holds layout only. Takes 2 to 5 sources, 2 to 5 uses and 2 or 3 deal figures.
Uses qkit.py from the skill's tool/kits folder. All editable PowerPoint, no pictures."""
import re

from qkit import (BLUE, INK, L, MID, MIDDLE, NAVY, PALE, PALEST, PP_ALIGN, R_, RED, WHITE, bold_leads, make,
                  plain, poly, rule, tidy_footer, write)
from kit import Pt, _width, lines_needed, rgb  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
SRC_LINE = "Short line on who puts it in, on what terms"
USE_LINE = "Short line on what this money pays for"
SRC5 = "Short line on who puts it in and why"     # 38 at most when a tower has five segments

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "money": "Rs {} Cr",                          # how an amount prints; every number comes from a size
    "heads": ["Sources of funds", "Uses of funds"],
    "sources": [                                  # kind: equity, hybrid or debt
        {"name": "Sponsor equity", "kind": "equity", "size": 380, "line": SRC_LINE, "lit": True},
        {"name": "Rolled over stake", "kind": "equity", "size": 120, "line": SRC_LINE},
        {"name": "Mezzanine notes", "kind": "hybrid", "size": 140, "line": SRC_LINE},
        {"name": "Senior term loan", "kind": "debt", "size": 360, "line": SRC_LINE},
    ],
    "uses": [
        {"name": "Fees and costs", "size": 40, "line": USE_LINE},
        {"name": "Cash to the balance sheet", "size": 80, "line": USE_LINE},
        {"name": "Debt refinanced", "size": 220, "line": USE_LINE},
        {"name": "Shares bought", "size": 660, "line": USE_LINE},
    ],
    "total": {"line": "Raised and spent at close, so the two towers stand at the same height"},
    "facts": [                                    # a typed figure needs data from outside the page; a share is worked out
        {"figure": "XX.Xx", "line": "Price paid as a multiple of last year's operating profit"},
        {"figure": "XX.Xx", "line": "Net debt at close as a multiple of that same profit"},
        {"share": ["Sponsor equity", "Rolled over stake"], "line": "Share of all the money raised that is equity"},
    ],
    "close": "What it means | one sentence on how the deal is paid for, with XX% and Rs XX Cr as the key numbers.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    sources=[{"name": "Sponsor equity", "kind": "equity", "size": 450, "line": SRC_LINE},
             {"name": "Senior term loan", "kind": "debt", "size": 550, "line": SRC_LINE}],
    uses=[{"name": "Fees and costs", "size": 60, "line": USE_LINE},
          {"name": "Debt refinanced", "size": 300, "line": USE_LINE},
          {"name": "Shares bought", "size": 640, "line": USE_LINE, "lit": True}],
    facts=[CONTENT["facts"][0], {"share": ["Shares bought"], "line": "Share of the money that goes to buy the shares"}],
)
ALT2 = dict(
    CONTENT,
    sources=[{"name": "Sponsor equity", "kind": "equity", "size": 300, "line": SRC5, "lit": True},
             {"name": "Co-investor equity", "kind": "equity", "size": 100, "line": SRC5},
             {"name": "Rolled over stake", "kind": "equity", "size": 80, "line": SRC5},
             {"name": "Mezzanine notes", "kind": "hybrid", "size": 140, "line": SRC5},
             {"name": "Senior term loan", "kind": "debt", "size": 380, "line": SRC5}],
    uses=[{"name": "Fees and costs", "size": 30, "line": USE_LINE},
          {"name": "Cash to the balance sheet", "size": 50, "line": USE_LINE},
          {"name": "Earn out held back", "size": 70, "line": USE_LINE},
          {"name": "Debt refinanced", "size": 200, "line": USE_LINE},
          {"name": "Shares bought", "size": 650, "line": USE_LINE}],
    facts=CONTENT["facts"][:2] + [{"share": ["Sponsor equity", "Co-investor equity", "Rolled over stake"],
                                   "line": "Share of all the money raised that is equity"}],
)

LONG_S = "A longer line on who puts it in, its terms"
LONG_U = "A longer line on what it pays for at close"
STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
    heads=["Sources of funds at close", "Uses of funds at close"],
    sources=[{"name": "Sponsor equity, long", "kind": "equity", "size": 3850, "line": LONG_S, "lit": True},
             {"name": "Rolled over stake, long", "kind": "equity", "size": 1150, "line": LONG_S},
             {"name": "Mezzanine notes, long", "kind": "hybrid", "size": 1400, "line": LONG_S},
             {"name": "Senior term loan, long", "kind": "debt", "size": 3600, "line": LONG_S}],
    uses=[{"name": "Fees and deal costs", "size": 400, "line": LONG_U},
          {"name": "Cash to the balance sheet", "size": 850, "line": LONG_U},
          {"name": "Debt refinanced, long", "size": 2150, "line": LONG_U},
          {"name": "Shares bought, long", "size": 6600, "line": LONG_U}],
    total={"line": "Raised and spent at close, so the two towers stand at exactly the same height here"},
    facts=[{"figure": "XX.Xx", "line": "A longer line: price paid as a multiple of last year's operating profit"},
           {"figure": "XX.Xx", "line": "A longer line: net debt at close as a multiple of operating profit"},
           {"share": ["Sponsor equity, long", "Rolled over stake, long"],
            "line": "A longer line: share of all the money raised that is the sponsor's equity"}],
    close="What it means | one longer sentence on how the deal is paid for, with XX.X% and Rs X,XXX Cr as the key numbers.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Tower head 26. Segment name 26; its amount prints beside it on one line.
Segment line 46 on one line, 38 when a tower has five segments; a segment under 5% of the total prints no line
(the build prints a NOTE naming it), so put its key term in its name instead.
Total line 90 on one line. Deal figure 6, its line 75 over two lines. Closing line 120.
Counts. Sources 2 to 5 and uses 2 to 5, listed from the top of the tower down: equity at the top and the senior debt at
the foot for sources, the biggest use at the foot for uses. Deal figures 2 or 3.
Numbers. Type only sizes, as plain numbers in the unit set by money (for example "Rs {} Cr"). Every amount, every
share and the total print from the sizes. The build prints a FIT line when the sources and uses do not add up to the
same total. A deal figure is either typed (a multiple that needs data from outside the page) or "share": a list of
segment names, whose share of the total is worked out.
Tone. A source's kind sets its tone: equity mid blue, hybrid blue, debt navy. Uses are one pale tone.
With no kind typed, the name sets it: loan, bond, debt or facility is debt, notes, preference or mezzanine is hybrid.
Light one segment with "lit": true, on either tower: the sponsor's cheque, or the use the story is about. It is the only
accent on the page. Labels keep their order; when two segments are thin, their labels step apart and the leaders bend.
Start from the alt file for other counts: slide 2 has 2 sources, 3 uses, a lit use and 2 figures; slide 3 has 5 and 5."""

# ---------------------------------------------------------------- grid, inches
HEAD_PT, NAME_PT, FIG_PT, HERO_PT, BODY_PT = 14, 14, 20, 48, 12
LAB_W, GAP_L, PW = 3.10, 0.34, 1.30
LX = L                                   # left labels
P1 = LX + LAB_W + GAP_L                  # left tower
C0 = P1 + PW                             # centre
P2 = R_ - LAB_W - GAP_L - PW             # right tower
RX = P2 + PW + GAP_L                     # right labels
MIDX = (C0 + P2) / 2
HERO_Y, HERO_H = 1.10, 0.87
TY0, TY1 = 2.66, 5.92
SEG_GAP = 0.035
TAB = 0.11                               # the pointer each block puts out towards its label
CLOSE_RULE, CLOSE_Y, CLOSE_H = 6.20, 6.25, 0.32
KIND = {"equity": MID, "hybrid": BLUE, "debt": NAVY}


def kind_of(it):
    """The kind typed, or read from the name when it is left out, so equity and debt never share a tone."""
    if it.get("kind") in KIND:
        return it["kind"]
    n = it.get("name", "").lower()
    if any(w in n for w in ("mezz", "note", "prefer", "convertible", "hybrid", "subordinated")):
        return "hybrid"
    if any(w in n for w in ("loan", "debt", "bond", "facility", "credit", "debenture", "borrow", "bank", "lender")):
        return "debt"
    return "equity"     # source tone says the kind of money; uses are one pale tone
SMALL = 5.0                              # a segment under this share of the total prints no line


def warn(msg):
    print("FIT slide: " + msg)


def fmt(v, dp=None):
    if dp is None:
        dp = 0 if abs(v - round(v)) < 1e-9 else 1
    return f"{v:,.{dp}f}"


def typed(label, text, value, tol):
    """A figure typed with digits must match the one worked out. A minus anywhere before the first digit counts,
    so "\u2212Rs 180 Cr" reads as minus 180."""
    t = str(text or "").replace("\u2212", "-")
    m = re.search(r"\d[\d,]*(\.\d+)?", t)
    if not m:
        return
    v = float(m.group().replace(",", ""))
    if "-" in t[:m.start()]:
        v = -v
    if abs(v - value) > tol:
        warn(f"{label} is typed as {text} but the sizes give {fmt(round(value, 1))}")

def prepare(c):
    """Every amount, share and the total from the sizes, and the check that the two towers balance."""
    c = dict(c)
    ts, tu = sum(it["size"] for it in c["sources"]), sum(it["size"] for it in c["uses"])
    if abs(ts - tu) > 0.5:
        warn(f"the sources add up to {fmt(ts)} but the uses add up to {fmt(tu)}; the towers would not balance")
    money = lambda v: c["money"].format(fmt(v)).replace("Rs ", "Rs\u00a0").replace(" Cr", "\u00a0Cr")
    for side, tot in (("sources", ts), ("uses", tu)):
        out = []
        for i, it in enumerate(c[side]):
            sh = 100 * it["size"] / tot
            typed(f"{side} {i + 1} amount", it.get("amount"), it["size"], 0.5)
            typed(f"{side} {i + 1} share", it.get("share"), sh, 0.05)
            out.append(dict(it, amount=money(it["size"]), share=f"{fmt(round(sh, 1))}%", small=sh < SMALL))
        c[side] = out
        for it in out:
            if it["small"] and it.get("line"):          # said, not a fault: the writer moves the term into the name
                print(f"NOTE slide: '{it['name']}' is under {fmt(SMALL)}% of the total, so its line does not print")
        lim = 38 if len(out) >= 5 else 46
        for it in out:
            if not it["small"] and len(it.get("line", "")) > lim:
                warn(f"the line of '{it['name']}' runs past {lim} characters; at five segments keep lines to 38")
    if sum(1 for it in c["sources"] + c["uses"] if it.get("lit")) > 1:
        warn("light only one segment")
    typed("the total", c["total"].get("amount"), ts, 0.5)
    c["total"] = dict(c["total"], amount=money(ts))
    names = {it["name"]: it["size"] for it in c["sources"] + c["uses"]}
    facts = []
    for f in c["facts"]:
        if "share" in f:
            miss = [n for n in f["share"] if n not in names]
            if miss:
                warn(f"the deal figure names {miss}, which are not segments on the page")
            v = 100 * sum(names.get(n, 0) for n in f["share"]) / ts
            typed("a deal figure", f.get("figure"), v, 0.05)
            f = dict(f, figure=f"{fmt(round(v, 1))}%")
        facts.append(f)
    c["facts"] = facts
    return c


def th(paras, w):
    """Height of a text box holding (text, pt, bold) rows, as the kit measures it."""
    return 0.05 + sum(lines_needed(t, pt, b, w) * pt * 1.2 / 72 + 0.03 for t, pt, b in paras)


def runs(tb, parts):
    """Rewrite the first paragraph of a text box as runs of (text, bold)."""
    p = tb.text_frame.paragraphs[0]
    r0 = p.runs[0]
    size, color, font = r0.font.size, r0.font.color.rgb, r0.font.name
    for r in list(p.runs)[1:]:
        r._r.getparent().remove(r._r)
    r0.text, r0.font.bold = parts[0][0], parts[0][1]
    for t, b in parts[1:]:
        r = p.add_run()
        r.text = t
        r.font.size, r.font.bold, r.font.name = size, b, font
        r.font.color.rgb = color


def tower(s, items, x, side):
    """One tower: blocks from the top down, each as tall as its share and each putting out a small pointer on its outer
    side towards its label; the lit block takes the accent."""
    tot = sum(it["size"] for it in items)
    room = TY1 - TY0 - SEG_GAP * (len(items) - 1)
    left = side == "Source"
    y, segs = TY0, []
    for i, it in enumerate(items):
        h = room * it["size"] / tot
        fill = RED if it.get("lit") else (KIND[kind_of(it)] if side == "Source" else PALE)
        nm = f"{side} block {i + 1}"
        cy, a = y + h / 2, min(0.09, h / 2 - 0.004)
        if left:
            pts = [(x, y), (x + PW, y), (x + PW, y + h), (x, y + h), (x, cy + a), (x - TAB, cy), (x, cy - a)]
        else:
            pts = [(x, y), (x + PW, y), (x + PW, cy - a), (x + PW + TAB, cy), (x + PW, cy + a), (x + PW, y + h), (x, y + h)]
        poly(s, pts, fill, nm, line=PALE if fill == PALEST else None, lw=0.75)
        if h >= 0.34:
            write(s, x, cy - 0.17, PW, 0.34, [(it["share"], 1, True)], nm + " share", pt=NAME_PT,
                  color=INK if fill in (PALE, PALEST) else WHITE, anchor=MIDDLE, align=PP_ALIGN.CENTER)
        segs.append((y, h))
        y += h + SEG_GAP
    return segs


def place(segs, hs):
    """Label centres: as near each segment's centre as they can sit without touching, top to bottom."""
    gap = 0.10
    ys = []
    for (y, h), lh in zip(segs, hs):
        want = y + h / 2 - lh / 2
        if ys:
            want = max(want, ys[-1][0] + ys[-1][1] + gap)
        ys.append([max(want, TY0 - 0.10), lh])
    over = ys[-1][0] + ys[-1][1] - (TY1 + 0.05)
    if over > 0:                                  # push the stack back up from the foot
        ys[-1][0] -= over
        for i in range(len(ys) - 2, -1, -1):
            ys[i][0] = min(ys[i][0], ys[i + 1][0] - gap - ys[i][1])
    if ys[0][0] < TY0 - 0.12:
        warn("the labels of one tower need more height than the tower has; shorten the lines")
    return [y for y, _ in ys]


def labels(s, items, segs, side):
    """Name and amount on one line, amount nearest the tower, the line under; a leader from the tower to each."""
    left = side == "Source"
    x = LX if left else RX
    rows = [[(f"{it['amount']}  {it['name']}", NAME_PT, False)] + ([] if it["small"] else [(it["line"], BODY_PT, False)])
            for it in items]
    hs = [th(r, LAB_W) for r in rows]
    for it in items:
        if lines_needed(f"{it['amount']}  {it['name']}", NAME_PT, True, LAB_W) > 1:
            warn(f"{side}: '{it['name']}' and its amount must sit on one line")
    ys = place(segs, hs)
    for i, (it, (sy, sh), y, h) in enumerate(zip(items, segs, ys, hs)):
        nm = f"{side} {i + 1}"
        al = PP_ALIGN.RIGHT if left else PP_ALIGN.LEFT
        paras = [(f"{it['name']}  {it['amount']}" if left else f"{it['amount']}  {it['name']}", NAME_PT / BODY_PT, False, NAVY)]
        if not it["small"]:
            paras.append((it["line"], 1, False, INK))
        tb = write(s, x, y, LAB_W, h, paras, nm + " label", pt=BODY_PT, color=INK, align=al)
        runs(tb, [(it["name"] + "  ", False), (it["amount"], True)] if left else [(it["amount"], True), ("  " + it["name"], False)])
        cy, ly = sy + sh / 2, y + 0.15
        if left:
            pts = [(P1 - TAB, cy), (P1 - 0.20, ly), (x + LAB_W + 0.04, ly)]
        else:
            pts = [(P2 + PW + TAB, cy), (P2 + PW + 0.20, ly), (x - 0.04, ly)]
        leader(s, pts, nm + " leader")


def leader(s, pts, name):
    from pptx.util import Inches
    p = [(Inches(a), Inches(b)) for a, b in pts]
    fb = s.shapes.build_freeform(p[0][0], p[0][1], scale=1.0)
    fb.add_line_segments(p[1:], close=False)
    sh = fb.convert_to_shape()
    sh.name = name
    sh.shadow.inherit = False
    sh.fill.background()
    sh.line.color.rgb = rgb(MID)
    sh.line.width = Pt(0.75)
    return sh


def arch(s):
    """The bridge: one thin arch that springs from the inner side of each tower and crowns above their tops."""
    from pptx.util import Inches
    x0, x1 = C0, P2
    spring, crown = TY0 + 0.30, TY0 - 0.30
    n = 32
    pts = []
    for i in range(n + 1):
        u = i / n
        pts.append((Inches(x0 + (x1 - x0) * u), Inches(spring + (crown - spring) * 4 * u * (1 - u))))
    fb = s.shapes.build_freeform(pts[0][0], pts[0][1], scale=1.0)
    fb.add_line_segments(pts[1:], close=False)
    sh = fb.convert_to_shape()
    sh.name = "Bridge arch"
    sh.shadow.inherit = False
    sh.fill.background()
    sh.line.color.rgb = rgb(MID)
    sh.line.width = Pt(1.5)
    return crown + 0.06


def centre(s, c, under):
    """The total on the crown of the arch, with its line; under the arch, the deal figures."""
    tot = c["total"]
    hw = P2 - C0 + 2 * PW
    if _width(tot["amount"], HERO_PT, True) > hw - 0.2:
        warn("the total is too wide for the crown of the arch")
    write(s, MIDX - hw / 2, HERO_Y, hw, HERO_H, [(tot["amount"], 1, True)], "Total amount", pt=HERO_PT,
          color=NAVY, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    lw = hw + 1.0
    if lines_needed(tot["line"], BODY_PT, False, lw) > 1:
        warn("the total line must sit on one line")
    write(s, MIDX - lw / 2, HERO_Y + HERO_H, lw, 0.28, [(tot["line"], 1, False)], "Total line", pt=BODY_PT, color=INK,
          align=PP_ALIGN.CENTER)
    w = P2 - C0 - 0.16
    y = under + 0.36
    facts = c["facts"]
    hs = [th([(f["figure"], FIG_PT, True), (f["line"], BODY_PT, False)], w) for f in facts]
    gap = (TY1 - y - sum(hs)) / max(len(facts), 1)
    if gap < 0.12:
        warn("the deal figures need more height than the centre has")
    y += gap / 2
    for i, (f, h) in enumerate(zip(facts, hs)):
        if i:
            rule(s, MIDX - 0.5, y - gap / 2, MIDX + 0.5, y - gap / 2, f"Deal figure {i + 1} rule", color=PALE, w=1.0)
        write(s, C0 + 0.08, y, w, h, [(f["figure"], FIG_PT / BODY_PT, True, NAVY), (f["line"], 1, False, INK)],
              f"Deal figure {i + 1}", pt=BODY_PT, color=INK, align=PP_ALIGN.CENTER)
        y += h + gap


def heads(s, c):
    hy = TY0 - 0.62
    write(s, LX, hy, LAB_W, 0.32, [(c["heads"][0], 1, False)], "Sources head", pt=HEAD_PT, color=NAVY, anchor=MIDDLE,
          align=PP_ALIGN.RIGHT)
    write(s, RX, hy, LAB_W, 0.32, [(c["heads"][1], 1, False)], "Uses head", pt=HEAD_PT, color=NAVY, anchor=MIDDLE)
    rule(s, LX + LAB_W - 1.2, hy + 0.36, LX + LAB_W, hy + 0.36, "Sources head rule", color=NAVY, w=1.5)
    rule(s, RX, hy + 0.36, RX + 1.2, hy + 0.36, "Uses head rule", color=NAVY, w=1.5)


def close(s, c):
    rule(s, L, CLOSE_RULE, R_, CLOSE_RULE, "Closing rule", color=PALE, w=0.75)
    tb = write(s, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=NAME_PT, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])


def draw(slide, c):
    s = slide
    c = prepare(c)
    heads(s, c)
    under = arch(s)
    a = tower(s, c["sources"], P1, "Source")
    b = tower(s, c["uses"], P2, "Use")
    labels(s, c["sources"], a, "Source")
    labels(s, c["uses"], b, "Use")
    centre(s, c, under)
    close(s, c)
    tidy_footer(s)


if __name__ == "__main__":
    make("sources_uses", draw, CONTENT, "sources_uses.pptx", NOTES)
    make("sources_uses", draw, [ALT, ALT2], "sources_uses_alt.pptx", NOTES)
    make("sources_uses", draw, STRESS, "sources_uses_stress.pptx", NOTES)
