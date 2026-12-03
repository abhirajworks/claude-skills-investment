"""Blank design template: price leakage, from list price down to pocket price, drawn as a leaking pipe. The price runs down
the page as one band as wide as the price, its right edge a navy step line. At the top a navy cap holds the list price; at
the foot a navy cap holds the pocket price. Each leak peels off the right side of the band as a ribbon as thick as what
it takes, turns and runs out to its name, so the band narrows step by step on the way down. A leak too small to see is
drawn at a set width with a dotted edge, and a note says so. A line across the band marks the invoice price between the
leaks taken on the invoice and those paid back after the sale. A dotted line keeps the full list price width all the way
down, so the gap that opens beside the band is the money lost, closed at the foot by a bracket. One leak is lit. On the
right, the share that leaks as the display figure, and three points.
Every value on the page is worked out from the sizes: each leak, the invoice and pocket prices and the share leaked.
All words live in CONTENT; draw() holds layout only. Takes 2 or 3 leaks on the invoice and 2 or 3 after it.
Uses qkit.py from the skill's tool/kits folder. All editable PowerPoint, no pictures."""
import re

from qkit import (BLUE, INK, L, MID, MIDDLE, NAVY, PALE, PALEST, PP_ALIGN, R_, RED, WHITE, arc_pts, bold_leads, box, make,
                  named, plain, poly, rule, tidy_footer, write)
from kit import Pt, _width, lines_needed, rgb  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "money": "Rs {}",                             # how a price prints; every number comes from a size
    "unit": "Rs a unit, average over the year",
    "floor_note": "Dotted edge: a leak too small to see, drawn wider than to scale",
    "list": {"name": "List price", "size": 1000},
    "on_invoice": {"name": "Taken off the invoice", "leaks": [
        {"name": "Dealer discount", "note": "on every order", "size": 90},
        {"name": "Volume discount", "note": "above XX units", "size": 60},
        {"name": "Order discount", "note": "on large orders", "size": 15},
    ]},
    "invoice": {"name": "Invoice price"},
    "off_invoice": {"name": "Paid back after the sale", "leaks": [
        {"name": "Year end rebate", "note": "paid on targets", "size": 70, "lit": True},
        {"name": "Payment terms", "note": "XX days of credit", "size": 8},
        {"name": "Freight paid", "note": "on small drops", "size": 45},
    ]},
    "pocket": {"name": "Pocket price"},
    "leak": {"value": "{}%", "tag": "{}% leaked", "line": "of the list price never reaches the pocket"},
    "points": ["First point | short line on the leak that is largest and who grants it",
               "Second point | short line on the leaks the invoice does not show",
               "Third point | short line on the first leak to close and what it is worth"],
    "close": "What it means | one sentence on the price that is really earned, with XX% and Rs XX as the key numbers.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    on_invoice={"name": "Taken off the invoice", "leaks": [
        {"name": "Dealer discount", "note": "on every order", "size": 100},
        {"name": "Volume discount", "note": "above XX units", "size": 60}]},
    off_invoice={"name": "Paid back after the sale", "leaks": [
        {"name": "Year end rebate", "note": "paid on targets", "size": 80, "lit": True},
        {"name": "Freight paid", "note": "on small drops", "size": 40}]},
)
ALT2 = dict(
    CONTENT,
    off_invoice={"name": "Paid back after the sale", "leaks": [
        {"name": "Year end rebate", "note": "paid on targets", "size": 120, "lit": True},
        {"name": "Joint marketing", "note": "with dealers", "size": 6}]},
)

STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
    unit="Rs a unit, average over the whole of the year",
    floor_note="Dotted edge: a leak too small to see at this scale, drawn wider",
    list={"name": "List price, long", "size": 6400},
    on_invoice={"name": "Taken off the invoice itself", "leaks": [
        {"name": "Dealer discount", "note": "on every order X", "size": 576},
        {"name": "Volume discounts", "note": "over XXXX units", "size": 384},
        {"name": "Order discounts", "note": "on large orders", "size": 51}]},
    invoice={"name": "Invoice price, long"},
    off_invoice={"name": "Paid back after the sale is made", "leaks": [
        {"name": "Year end rebates", "note": "paid on targets", "size": 448, "lit": True},
        {"name": "Payment terms XX", "note": "XXX days credit", "size": 45},
        {"name": "Freight paid, XX", "note": "on small drops X", "size": 320}]},
    pocket={"name": "Pocket price, long"},
    leak={"value": "{}%", "tag": "{}% leaked", "line": "of the list price never reaches the pocket of the seller"},
    points=["First point | a longer line on the leak that is largest and who grants it",
            "Second point | a longer line on the leaks the invoice does not show",
            "Third point | a longer line on the first leak to close and its worth"],
    close="What it means | one longer sentence on the price that is really earned, with XX.X% and Rs X,XXX as the key numbers.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Unit line 50. Floor note 70. Group name 32 over three lines. Price name 20;
its value prints beside it in its cap. Leak name 16 and its note 15, on one line with its value. Leak line 60. Each point
80 over three lines. Closing line 120.
Counts. Leaks on the invoice 2 or 3, leaks after the sale 2 or 3, in the order they are taken. A leak bigger than a
tenth of the list price needs more height, so with big leaks keep to 2 and 2.
Numbers. Type only sizes, as plain numbers in the unit set by money (for example "Rs {}"). The page works out the rest:
each leak's value, the invoice price (list less the leaks on the invoice), the pocket price (invoice less the leaks
after the sale) and the share leaked. A typed "value" with digits is checked and prints a FIT line when it differs.
A leak under about 2% of the list price is drawn at a set width with a dotted edge, and the floor note appears.
Light the leak that matters with "lit": true; it is the only accent on the page.
Start from the alt file for other counts: slide 2 has 2 and 2 leaks, slide 3 has 3 and 2."""

# ---------------------------------------------------------------- grid, inches
NAME_PT, VAL_PT, HERO_PT, BODY_PT = 14, 14, 48, 12
GX, GW = L, 1.70                         # names of the two kinds of leak, right aligned
BRK = GX + GW + 0.12                     # their brackets
BX = BRK + 0.27                          # left edge of the band
BW = 3.80                                # band width at the list price
EXIT = BX + BW + 0.55                    # every ribbon ends here
LX = EXIT + 0.12                         # leak words, on one line each
LW = 3.55
PX = 10.68                               # right column
PW = R_ - PX
Y_TOP, Y_FOOT = 1.56, 5.66               # top of the list cap, foot of the pocket cap
CAP_H = 0.36
TURN = 0.10                              # inner radius of a ribbon's turn
INV_GAP = 0.42                           # room for the invoice line between the two kinds of leak
FLOOR = 0.08                             # thinnest a ribbon is drawn, so a small leak still reads as money leaving
CLOSE_RULE, CLOSE_Y, CLOSE_H = 6.24, 6.29, 0.32


def warn(msg):
    print("FIT slide: " + msg)


def fmt(v, dp=None):
    if dp is None:
        dp = 0 if abs(v - round(v)) < 1e-9 else 1
    return f"{v:,.{dp}f}"


def typed(label, text, value, tol=0.5):
    """A figure typed with digits must match the one worked out. A minus anywhere before the first digit counts,
    so "\u2212Rs 180 Cr" reads as minus 180."""
    t = str(text or "").replace("\u2212", "-")
    m = re.search(r"\d[\d,]*(\.\d+)?", t)
    if not m:
        return
    v = float(m.group().replace(",", ""))
    if "-" in t[:m.start()]:
        v = -v
    if abs(abs(v) - abs(value)) > tol:
        warn(f"{label} is typed as {text} but the sizes give {fmt(round(value, 1))}")

def prepare(c):
    """Every value from the sizes: each leak, the invoice and pocket prices and the share leaked."""
    c = dict(c)
    money = lambda v: c["money"].format(fmt(v)).replace("Rs ", "Rs ").replace(" Cr", " Cr")
    lp = c["list"]["size"]
    out = {}
    for g in ("on_invoice", "off_invoice"):
        leaks = []
        for i, it in enumerate(c[g]["leaks"]):
            typed(f"the leak '{it['name']}'", it.get("value"), it["size"])
            leaks.append(dict(it, value="\u2212" + money(it["size"])))
        out[g] = dict(c[g], leaks=leaks)
    inv = lp - sum(it["size"] for it in out["on_invoice"]["leaks"])
    pocket = inv - sum(it["size"] for it in out["off_invoice"]["leaks"])
    if pocket <= 0:
        warn("the leaks add up to more than the list price")
    share = 100 * (lp - pocket) / lp
    typed("the invoice price", c["invoice"].get("value"), inv)
    typed("the pocket price", c["pocket"].get("value"), pocket)
    typed("the share leaked", c["leak"].get("figure"), share, 0.05)
    c.update(out)
    c["list"] = dict(c["list"], value=money(lp))
    c["invoice"] = dict(c["invoice"], value=money(inv))
    c["pocket"] = dict(c["pocket"], value=money(pocket))
    sh = fmt(round(share, 1))
    for k in ("value", "tag"):
        if "{}" not in c["leak"][k]:
            typed(f"the leak {k}", c["leak"][k], share, 0.05)
    c["leak"] = dict(c["leak"], value=c["leak"]["value"].format(sh), tag=c["leak"]["tag"].format(sh))
    return c


def th(rows, w):
    return 0.05 + sum(lines_needed(t, pt, b, w) * pt * 1.2 / 72 + 0.03 for t, pt, b in rows)


def nb(t):
    return t.replace("Rs ", "Rs ")


def path(s, pts, name, color=MID, w=1.0, dots=False):
    from pptx.util import Inches
    from pptx.enum.dml import MSO_LINE
    p = [(Inches(a), Inches(b)) for a, b in pts]
    fb = s.shapes.build_freeform(p[0][0], p[0][1], scale=1.0)
    fb.add_line_segments(p[1:], close=False)
    sh = fb.convert_to_shape()
    sh.name = name
    sh.shadow.inherit = False
    sh.fill.background()
    sh.line.color.rgb = rgb(color)
    sh.line.width = Pt(w)
    if dots:
        sh.line.dash_style = MSO_LINE.ROUND_DOT
    return sh


def two_runs(tb, a, b, size_b, color_b, bold_a=True):
    """First paragraph as a bold lead a and a plain tail b in its own size and colour."""
    p = tb.text_frame.paragraphs[0]
    r0 = p.runs[0]
    r0.text, r0.font.bold = a, bold_a
    r1 = p.add_run()
    r1.text = b
    r1.font.size, r1.font.bold, r1.font.name = Pt(size_b), False, r0.font.name
    r1.font.color.rgb = rgb(color_b)


def ribbon(s, xr, y, t, name, fill):
    """A leak: the slice [xr - t, xr] of the band turns right at y and runs out to EXIT, keeping its thickness t."""
    cx, cy = xr + TURN, y
    inner = arc_pts(cx, cy, TURN, 180, 90, 10)            # from (xr, y) round to (xr + TURN, y + TURN)
    outer = arc_pts(cx, cy, TURN + t, 90, 180, 10)        # from (xr + TURN, y + TURN + t) back to (xr - t, y)
    pts = inner + [(EXIT, y + TURN), (EXIT, y + TURN + t)] + outer
    poly(s, pts, fill, name)
    return y + TURN + t / 2                               # the middle of the run, where its words sit


def draw(slide, c):
    s = slide
    c = prepare(c)
    k = BW / c["list"]["size"]
    groups = [c["on_invoice"]["leaks"], c["off_invoice"]["leaks"]]
    flat = [(gi, it) for gi, g in enumerate(groups) for it in g]
    n = len(flat)
    # vertical plan: each leak needs its turn, its thickness and a gap; spare height is shared out evenly
    body0, body1 = Y_TOP + CAP_H + 0.14, Y_FOOT - CAP_H - 0.24
    need = [max(TURN + max(it["size"] * k, FLOOR) + 0.08, 0.38) for _, it in flat]
    spare = (body1 - body0) - sum(need) - INV_GAP
    if spare < 0:
        warn("the leaks need more height than the band has; use fewer leaks")
    pad = max(spare, 0) / (n + 1)
    write(s, BX, Y_TOP - 0.38, BW, 0.30, [(c["unit"], 1, False)], "Unit line", pt=BODY_PT, color=MID, anchor=MIDDLE)
    right = [(BX + BW, Y_TOP)]
    w, y = BW, body0 + pad / 2
    leaks, inv_y = [], None
    for i, ((gi, it), nd) in enumerate(zip(flat, need)):
        if i and gi != flat[i - 1][0]:
            inv_y = y + INV_GAP / 2 - 0.02
            y += INV_GAP
        t = it["size"] * k
        right += [(BX + w, y), (BX + w - t, y)]
        leaks.append((it, BX + w, y, t))
        w -= t
        y += nd + pad
    pocket_w = w
    right += [(BX + w, Y_FOOT)]
    poly(s, [(BX, Y_TOP)] + right + [(BX, Y_FOOT)], PALEST, "Price band")
    path(s, right, "Price band edge", color=NAVY, w=2.0)
    # the full list price width, kept all the way down: the gap beside the band is what leaked
    path(s, [(BX + BW, Y_TOP + CAP_H), (BX + BW, Y_FOOT + 0.10)], "List price edge", color=MID, w=1.0, dots=True)
    # the ribbons and their words, value, name and note on one line
    floored = False
    for i, (it, xr, yl, t) in enumerate(leaks):
        nm = f"Leak {i + 1}"
        mid = ribbon(s, xr, yl, max(t, FLOOR), nm + " ribbon", RED if it.get("lit") else MID)
        if t < FLOOR:                                  # drawn wider than to scale: a dotted edge says so
            floored = True
            rb = s.shapes[-1]
            rb.line.color.rgb = rgb(NAVY)
            rb.line.width = Pt(0.75)
            from pptx.enum.dml import MSO_LINE
            rb.line.dash_style = MSO_LINE.ROUND_DOT
        v, a, b = nb(it["value"]), "  " + it["name"], "  " + it["note"]
        if _width(v, VAL_PT, True) + _width(a, NAME_PT, False) + _width(b, BODY_PT, False) > LW - 0.06:
            warn(f"'{it['name']}', its value and its note must sit on one line")
        tb = write(s, LX, mid - 0.16, LW, 0.32, [(v + a + b, 1, False)], nm + " words", pt=NAME_PT, color=NAVY, anchor=MIDDLE)
        two_runs(tb, v, a, NAME_PT, NAVY)
        r2 = tb.text_frame.paragraphs[0].add_run()
        r2.text = b
        r2.font.size, r2.font.bold, r2.font.name = Pt(BODY_PT), False, tb.text_frame.paragraphs[0].runs[0].font.name
        r2.font.color.rgb = rgb(BLUE)
    # caps and the invoice line, with their words inside the band
    cap(s, c["list"], BX, Y_TOP, BW, "List price cap")
    cap(s, c["pocket"], BX, Y_FOOT - CAP_H, pocket_w, "Pocket price cap")
    inv_x1 = BX + BW - sum(it["size"] for it in groups[0]) * k
    rule(s, BX, inv_y, inv_x1, inv_y, "Invoice price line", color=NAVY, w=2.0)
    tb = write(s, BX + 0.12, inv_y - 0.36, inv_x1 - BX - 0.2, 0.32, [(f"{c['invoice']['name']}  {nb(c['invoice']['value'])}", 1, False)],
               "Invoice price words", pt=NAME_PT, color=NAVY, anchor=MIDDLE)
    two_runs(tb, c["invoice"]["name"], "  " + nb(c["invoice"]["value"]), NAME_PT, NAVY, bold_a=False)
    tb.text_frame.paragraphs[0].runs[1].font.bold = True
    # brackets on the left that gather the two kinds of leak
    first2 = len(groups[0])
    spans = [(leaks[0][2], leaks[first2 - 1]), (leaks[first2][2], leaks[-1])]
    for j, (g, (ya, last)) in enumerate(zip(("on_invoice", "off_invoice"), spans)):
        yb = last[2] + TURN + last[3] + 0.02
        ya -= 0.02
        path(s, [(BRK + 0.08, ya), (BRK, ya), (BRK, yb), (BRK + 0.08, yb)], f"Leak kind {j + 1} bracket", color=NAVY, w=1.25)
        name = c[g]["name"]
        h = th([(name, BODY_PT, False)], GW)
        if h > yb - ya + 0.3:
            warn(f"the name '{name}' is taller than its bracket")
        write(s, GX, (ya + yb) / 2 - h / 2, GW, h, [(name, 1, False)], f"Leak kind {j + 1} name", pt=BODY_PT, color=NAVY,
              align=PP_ALIGN.RIGHT)
    # the gap at the foot: everything that leaked
    xb0, xb1, yb = BX + pocket_w + 0.04, BX + BW, Y_FOOT + 0.10
    path(s, [(xb0, yb), (xb0, yb + 0.12), (xb1, yb + 0.12), (xb1, yb)], "Leak bracket", color=NAVY, w=1.5)
    d = c["leak"]
    write(s, xb1 + 0.12, yb - 0.06, 1.8, 0.32, [(d["tag"], 1, True)], "Leak bracket words", pt=NAME_PT,
          color=NAVY, anchor=MIDDLE)
    if floored:
        fh = th([(c["floor_note"], BODY_PT, False)], LW)
        write(s, LX, Y_TOP - 0.40, LW, fh, [(c["floor_note"], 1, False)], "Floor note", pt=BODY_PT, color=MID)
    side(s, c)
    close(s, c)
    tidy_footer(s)


def cap(s, it, x, y, w, name):
    named(box(s, x, y, w, CAP_H, fill=NAVY), name)
    t = f"{it['name']}  {nb(it['value'])}"
    if _width(t, NAME_PT, True) > w - 0.2:
        warn(f"the words of the {name.lower()} do not fit it")
    tb = write(s, x + 0.12, y, w - 0.2, CAP_H, [(t, 1, False)], name + " words", pt=NAME_PT, color=WHITE, anchor=MIDDLE)
    two_runs(tb, it["name"], "  " + nb(it["value"]), NAME_PT, WHITE, bold_a=False)
    tb.text_frame.paragraphs[0].runs[1].font.bold = True


def side(s, c):
    d = c["leak"]
    rule(s, PX - 0.22, Y_TOP - 0.36, PX - 0.22, Y_FOOT + 0.30, "Side column rule", color=PALE, w=1.0)
    y = Y_TOP - 0.40
    rows = [(d["value"], HERO_PT, True), (d["line"], NAME_PT, False)]
    h = th(rows, PW)
    write(s, PX, y, PW, h, [(d["value"], HERO_PT / BODY_PT, True, NAVY), (d["line"], NAME_PT / BODY_PT, False, NAVY)],
          "Display figure", pt=BODY_PT, color=NAVY)
    y += h + 0.16
    rule(s, PX, y, PX + 1.0, y, "Points rule", color=NAVY, w=1.25)
    y += 0.10
    pts = c["points"]
    ph = th([(plain(p), BODY_PT, False) for p in pts], PW) + 0.05 * len(pts)
    if y + ph > Y_FOOT + 0.3:
        warn("the points run past the foot of the column")
    tb = write(s, PX, y, PW, ph, [(plain(p), 1, False) for p in pts], "Points", pt=BODY_PT, color=INK)
    for p in tb.text_frame.paragraphs:
        p.space_after = Pt(5)
    bold_leads(tb, pts)


def close(s, c):
    rule(s, L, CLOSE_RULE, R_, CLOSE_RULE, "Closing rule", color=PALE, w=0.75)
    tb = write(s, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=NAME_PT, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])


if __name__ == "__main__":
    make("price_leakage", draw, CONTENT, "price_leakage.pptx", NOTES)
    make("price_leakage", draw, [ALT, ALT2], "price_leakage_alt.pptx", NOTES)
    make("price_leakage", draw, STRESS, "price_leakage_stress.pptx", NOTES)
