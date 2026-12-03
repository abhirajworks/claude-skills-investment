"""Blank design template: a flow of funds. Five headed columns run left to right: where the money starts, an
intermediate layer that passes part of it on, a second funding layer, one tall central pool, and where it lands.
Bands whose width is the amount carry the money left to right into the pool, and the pool fans out to the end uses,
whose blocks are as tall as their share of the pool. One return loop runs along the foot from the last end use back to
the last source, with its own amount tag, and it is the only thing in the accent colour. The pool is the one block
in a mid tint. A coloured edge on each source and funding block says the kind of money, keyed in the corner the loop wraps.
Every amount on the page is worked out from the sizes, the pool is the part passed on plus the funding, and the build
prints a FIT line when the stages do not balance.
Form taken from a bank flow of funds page; only the form is used, none of its words, figures or marks.
All words live in CONTENT; draw() holds layout only. Takes 1 or 2 sources, 1 or 2 parts in the intermediate block,
1 or 2 funding blocks and 2 to 4 end uses.
Uses qkit.py from the skill's tool/kits folder. All editable PowerPoint, no pictures."""
import re

from qkit import (BLUE, INK, L, MID, MIDDLE, NAVY, PALE, PP_ALIGN, R_, RED, WHITE, bold_leads, box, curve, make,
                  named, plain, poly, rule, tidy_footer, write)
from kit import MSO_SHAPE, Pt, _width, lines_needed  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
LINE = "Short line on what it buys"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "money": "Rs {} Cr",                         # how an amount prints; every number comes from a size
    "heads": ["Where money starts", "Intermediate layer", "Second funding layer", "Where it pools", "Where it lands"],
    "key": {"head": "Edge colour says whose money it is", "earned": "Earned by the business itself",
            "inside": "Inside money, from the group", "outside": "Outside money, from investors or lenders"},
    "sources": [
        {"name": "Earned cash", "size": 40, "line": "", "kind": "earned"},
        {"name": "Outside capital", "size": 260, "kind": "outside", "line": "Short line on the kind of capital"},
    ],
    "layer": {"name": "Intermediate block", "parts": [
        {"size": 200, "line": "Passed on to the pool"},
        {"size": 100, "line": "Kept for its own uses"}]},
    "funding": [
        {"name": "Inside funding", "size": 450, "kind": "inside", "line": "Short line on where this cash comes from"},
        {"name": "Outside funding", "size": 350, "kind": "outside", "line": "Short line on the lenders behind it"},
    ],
    "pool": {"name": "Central pool", "line": "Short line on what the pool spends on and who runs it"},
    "uses": [
        {"name": "End use one", "size": 450, "line": LINE},
        {"name": "End use two", "size": 350, "line": LINE},
        {"name": "End use three", "size": 200, "line": LINE},
    ],
    "loop": {"size": 80, "line": "Short line on the money that flows back to the start"},
    "close": "What it means | one sentence on the flow of money, with XX% and Rs XX Cr as the key numbers.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    sources=[{"name": "Outside capital", "size": 400, "kind": "outside", "line": "Short line on the kind of capital"}],
    layer={"name": "Intermediate block", "parts": [{"size": 400, "line": "All of it passed on to the pool"}]},
    funding=[{"name": "Inside funding", "size": 600, "kind": "inside", "line": "Short line on where this cash comes from"}],
    uses=[{"name": "End use one", "size": 600, "line": LINE},
          {"name": "End use two", "size": 400, "line": LINE}],
    loop={"size": 60, "line": "Short line on the money that flows back to the start"},
)
ALT2 = dict(
    CONTENT,
    uses=[{"name": "End use one", "size": 300},
          {"name": "End use two", "size": 250},
          {"name": "End use three", "size": 250},
          {"name": "End use four", "size": 200}],
)

STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
    heads=["Where it all starts", "Intermediate layers", "Second funding layer", "Where it all pools", "Where it all lands"],
    key={"head": "Edge colour says whose money it is here", "earned": "Earned by the business, from its trade",
         "inside": "Inside money, from the group and owners", "outside": "Outside money, from investors and lenders"},
    sources=[{"name": "Earned cash long", "size": 500, "line": "", "kind": "earned"},
             {"name": "Outside capital X", "size": 2000, "kind": "outside", "line": "A longer line on the capital"}],
    layer={"name": "Intermediate block X", "parts": [
        {"size": 1500, "line": "Passed on to the pool"},
        {"size": 1000, "line": "Kept back for its uses"}]},
    funding=[{"name": "Inside funding XX", "size": 4200, "kind": "inside", "line": "A longer line on its main sources"},
             {"name": "Outside funding X", "size": 3300, "kind": "outside", "line": "A longer line on its main lenders"}],
    pool={"name": "Central pool, long name", "line": "A longer line on what the pool spends on, who runs it and over which years"},
    uses=[{"name": "End use one, a long name", "size": 4000, "line": "A longer line on what it buys"},
          {"name": "End use two, a long name", "size": 3200, "line": "A longer line on what it buys"},
          {"name": "End use three, long name", "size": 1800, "line": "A longer line on what it buys"}],
    loop={"size": 1250, "line": "A longer line on the money that flows back to the start of the chain, and why it matters"},
    close="What it means | one longer sentence on the flow of money, with XX.X% and Rs X,XXX Cr as the key numbers here.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Column head 20. Name of a source or funding block 17 on one line; of the
intermediate block 20; of an end use 24; of the pool 24. Line in a source or funding block 34 over two lines; in a part
of the intermediate block 22 on one line; in an end use 32 on one line at 2 or 3 uses, and none at 4 uses; in the pool
80. Loop line 100. Key heading 40, each key line 42. Closing line 120.
Counts. Sources 1 or 2, parts in the intermediate block 1 or 2 (the first part is the one passed on to the pool),
funding blocks 1 or 2, end uses 2 to 4.
Numbers. Type only sizes, as plain numbers in the unit set by money (for example "Rs {} Cr"). Every amount prints from
its size, and the pool is worked out: the part passed on plus the funding blocks. The build prints a FIT line, with
both totals, when the sources do not add up to the intermediate block's parts or the end uses do not add up to the
pool. If you type an "amount" with digits, it is checked against its size too.
Scale. Every band is drawn on one scale, so a band twice as wide carries twice the money. End use blocks are as tall as
their share of the pool, with a floor for their words; source and funding blocks are as tall as their words, not to scale.
Kind. earned, inside or outside sets the colour of a block's left edge, keyed in the corner. The return loop is the only
accent on the page: it leaves the last end use and comes back to the last source, so put the end use that sends money
back last. Each band is one shape and can be stretched by hand. Start from the alt file for other counts: slide 2 has
1 source, 1 part, 1 funding block and 2 end uses; slide 3 has 4 end uses."""

# ---------------------------------------------------------------- grid, inches
NAME_PT, AMT_PT, POOL_PT, BODY_PT = 14, 22, 32, 12
COLW = [1.70, 1.85, 1.72, 2.50, 2.26]
GAPX = 0.70
CX = [L + sum(COLW[:i]) + GAPX * i for i in range(5)]
HEAD_Y, HEAD_H, HEAD_RULE = 1.14, 0.32, 1.50
Y0, Y1 = 1.66, 5.80
PAD = 0.10
LOOP_Y = 6.08
CLOSE_RULE, CLOSE_Y, CLOSE_H = 6.42, 6.44, 0.32
TONE = {"earned": MID, "inside": BLUE, "outside": NAVY}     # the colour of a block's left edge says the kind of money
EDGE = 0.07
BAND = PALE
POOL_TINT = "7DB3D3"                       # the hero: one mid tint, deeper than every pale block, light enough never to be a dark panel


def th(text, pt, bold, w):
    """Height a text takes at pt over width w, as the kit measures it, plus the box margin."""
    if not text:
        return 0.0
    return lines_needed(text, pt, bold, w) * pt * 1.2 / 72 + 0.08


def paras(it, iw):
    """The words of one block as (text, size, bold, key) rows: name, amount, line."""
    rows = [(it["name"], NAME_PT, False, "name"), (it["amount"], AMT_PT, True, "amount")]
    if it.get("line"):
        rows.append((it["line"], BODY_PT, False, "line"))
    return rows


def need(it, w):
    """Height one block needs: its words in one text box, as the kit measures them, plus the padding."""
    iw = w - 2 * PAD
    return 2 * PAD + 0.05 + sum(lines_needed(t, pt, b, iw) * pt * 1.2 / 72 + 0.03 for t, pt, b, _ in paras(it, iw))


def warn(msg):
    print("FIT slide: " + msg)


def fmt(v):
    return f"{v:,.0f}" if abs(v - round(v)) < 1e-9 else f"{v:,.1f}"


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

def amount(c, it, label):
    typed(label, it.get("amount"), it["size"], 0.5)
    return c["money"].format(fmt(it["size"])).replace("Rs ", "Rs\u00a0").replace(" Cr", "\u00a0Cr")


def prepare(c):
    """Every amount from its size, the pool from the part passed on plus the funding, and the balance checks."""
    c = dict(c)
    c["sources"] = [dict(it, amount=amount(c, it, f"source {i + 1}")) for i, it in enumerate(c["sources"])]
    parts = [dict(p, amount=amount(c, p, f"part {j + 1}")) for j, p in enumerate(c["layer"]["parts"])]
    c["layer"] = dict(c["layer"], parts=parts)
    c["funding"] = [dict(it, amount=amount(c, it, f"funding {i + 1}")) for i, it in enumerate(c["funding"])]
    size = parts[0]["size"] + sum(it["size"] for it in c["funding"])
    typed("the pool", c["pool"].get("size"), size, 0.5)
    c["pool"] = dict(c["pool"], size=size)
    c["pool"]["amount"] = amount(c, {"size": size}, "the pool")
    c["uses"] = [dict(it, amount=amount(c, it, f"end use {j + 1}")) for j, it in enumerate(c["uses"])]
    c["loop"] = dict(c["loop"], amount=amount(c, c["loop"], "the loop"))
    a, b = sum(it["size"] for it in c["sources"]), sum(p["size"] for p in parts)
    if abs(a - b) > 0.5:
        warn(f"the sources add up to {fmt(a)} but the intermediate block's parts add up to {fmt(b)}")
    u = sum(it["size"] for it in c["uses"])
    if abs(u - size) > 0.5:
        warn(f"the end uses add up to {fmt(u)} but the pool is {fmt(size)} (the part passed on plus the funding)")
    return c


def use_heights(c, ug):
    """End use blocks as tall as their share of the pool, each with a floor for its words."""
    uses = c["uses"]
    n = len(uses)
    room = Y1 - Y0 - ug * (n - 1)
    sizes = [it["size"] for it in uses]
    floors = [need(it, COLW[4]) for it in uses]
    if sum(floors) > room + 0.01:
        warn(f"the end use words need {sum(floors):.2f} in and the column has {room:.2f}; shorten their lines")
    h = [room * v / sum(sizes) for v in sizes]
    fixed = set()
    for _ in range(n):
        short = [j for j in range(n) if j not in fixed and h[j] < floors[j]]
        if not short:
            break
        fixed |= set(short)
        free = [j for j in range(n) if j not in fixed]
        left = room - sum(floors[j] for j in fixed)
        ft = sum(sizes[j] for j in free)
        for j in fixed:
            h[j] = floors[j]
        for j in free:
            h[j] = left * sizes[j] / ft if ft else 0
    return h


# ---------------------------------------------------------------- shapes
def band(s, x0, a0, a1, x1, b0, b1, name):
    """A band of money from the edge x0 (a0 to a1) to the edge x1 (b0 to b1): flat where it leaves and lands, an S between."""
    n = 24
    top, bot = [], []
    for i in range(n + 1):
        t = i / n
        k = t * t * (3 - 2 * t)
        x = x0 + (x1 - x0) * t
        top.append((x, a0 + (b0 - a0) * k))
        bot.append((x, a1 + (b1 - a1) * k))
    return poly(s, top + bot[::-1], BAND, name)


def head(s, x, cy, name, color=NAVY, size=0.16, left=False):
    """A small arrow head that says which way the money runs."""
    d = size * 0.8
    pts = [(x + d, cy - size / 2), (x, cy), (x + d, cy + size / 2)] if left else [(x, cy - size / 2), (x + d, cy), (x, cy + size / 2)]
    return poly(s, pts, color, name)


def block(s, it, x, y, w, h, name, edge=None, anchor=None):
    """One block of money: name, amount and a short line in one text box, set from the top or the middle. A source or
    funding block carries a coloured left edge that says the kind of money."""
    named(box(s, x, y, w, h, fill=PALE), f"{name} block")
    if edge:
        named(box(s, x, y, EDGE, h, fill=edge), f"{name} kind edge")
    iw = w - 2 * PAD
    col = {"name": NAVY, "amount": NAVY, "line": INK}
    rows = [(t, pt / BODY_PT, b, col[k]) for t, pt, b, k in paras(it, iw)]
    if lines_needed(it["amount"], AMT_PT, True, iw) > 1:
        warn(f"{name}: the amount {it['amount']} must sit on one line")
    if anchor:
        write(s, x + PAD, y + PAD, iw, h - 2 * PAD, rows, f"{name} words", pt=BODY_PT, color=INK, anchor=anchor)
    else:
        write(s, x + PAD, y + PAD, iw, h - 2 * PAD, rows, f"{name} words", pt=BODY_PT, color=INK)


# ---------------------------------------------------------------- the page
def heads(s, c):
    for i, (h, x, w) in enumerate(zip(c["heads"], CX, COLW)):
        hw = w + GAPX - 0.10                             # a head may run into half of each gap beside its column
        hw = min(hw, 2 * (x + w / 2 - L), 2 * (R_ - x - w / 2))   # but never past the page margins
        write(s, x + w / 2 - hw / 2, HEAD_Y, hw, HEAD_H, [(h, 1, False)], f"Column {i + 1} head", pt=NAME_PT, color=NAVY,
              anchor=MIDDLE, align=PP_ALIGN.CENTER)
    rule(s, L, HEAD_RULE, R_, HEAD_RULE, "Column head rule", color=NAVY, w=1.0)


def scale(c, fits):
    """One scale for every band: the widest band still sits inside its block with room to spare."""
    k = 0.52 * (Y1 - Y0) / c["pool"]["size"]
    for size, room in fits:
        k = min(k, (room - 0.22) / size)
    return k


def draw(slide, c):
    s = slide
    c = prepare(c)
    heads(s, c)
    # --- column 1, the sources: stacked from the top, each as tall as its words
    src = []
    y = Y0
    for it in c["sources"]:
        h = need(it, COLW[0])
        src.append((it, CX[0], y, COLW[0], h))
        y += h + 0.12
    src_bottom = y - 0.12
    # --- column 2, the intermediate block: name, then each part with its amount and line
    lay = c["layer"]
    iw2 = COLW[1] - 2 * PAD
    rows, yy = [], Y0 + PAD - 0.02
    nh = th(lay["name"], NAME_PT, False, iw2)
    rows.append(("name", lay["name"], NAME_PT, False, yy, nh))
    yy += nh
    for j, p in enumerate(lay["parts"]):
        if j:
            yy += 0.10
            rows.append(("rule", None, 0, False, yy, 0))
            yy += 0.08
        ah, lh = th(p["amount"], AMT_PT, True, iw2), th(p["line"], BODY_PT, False, iw2)
        rows.append((f"part {j + 1} amount", p["amount"], AMT_PT, True, yy, ah))
        rows.append((f"part {j + 1} line", p["line"], BODY_PT, False, yy + ah, lh))
        yy += ah + lh
    layer_bottom = max(yy + PAD - 0.06, src_bottom if len(src) > 1 else 0)
    pass_cy = rows[1][4] + rows[1][5] / 2                       # the band leaves level with the first part's amount
    # --- column 5, the end uses: each block as tall as its share of the pool
    nu = len(c["uses"])
    ug = 0.10
    uhs = use_heights(c, ug)
    uys = [Y0 + sum(uhs[:j]) + ug * j for j in range(nu)]
    # --- the scale, from the tightest place each band must fit
    fund_h = [need(it, COLW[2]) for it in c["funding"]]
    fits = [(it["size"], h) for it, _, _, _, h in src] + [(it["size"], h) for it, h in zip(c["uses"], uhs)]
    fits.append((lay["parts"][0]["size"], 2 * (pass_cy - Y0)))
    fits += [(it["size"], h) for it, h in zip(c["funding"], fund_h)]
    k = scale(c, fits)
    t_pass = lay["parts"][0]["size"] * k
    # --- column 3, the funding blocks: below the band that passes over them, bottom aligned
    r3 = pass_cy + t_pass / 2 + 0.34
    nf = len(fund_h)
    free = Y1 - r3 - sum(fund_h)
    if free < 0.08 * (nf - 1):
        warn(f"funding blocks need {sum(fund_h):.2f} in and have {Y1 - r3:.2f}; shorten their words")
    gap = min(free / max(nf - 1, 1), 0.55) if nf > 1 else 0
    y = Y1 - sum(fund_h) - gap * (nf - 1) if nf > 1 else r3 + free / 2
    fund = []
    for it, h in zip(c["funding"], fund_h):
        fund.append((it, CX[2], y, COLW[2], h))
        y += h + gap

    # bands first, so every block sits over the ends of its bands
    for i, (it, x, y, w, h) in enumerate(src):
        t = max(it["size"] * k, 0.04)
        cy = y + h / 2
        ty = min(max(cy, Y0 + t / 2 + 0.06), layer_bottom - t / 2 - 0.06)
        band(s, x + w, cy - t / 2, cy + t / 2, CX[1], ty - t / 2, ty + t / 2, f"Band source {i + 1} to layer")
        head(s, CX[1] - 0.24, ty, f"Band source {i + 1} arrow head")
    band(s, CX[1] + COLW[1], pass_cy - t_pass / 2, pass_cy + t_pass / 2, CX[3], pass_cy - t_pass / 2, pass_cy + t_pass / 2,
         "Band layer to pool")
    head(s, CX[3] - 0.30, pass_cy, "Band layer to pool arrow head")
    for i, (it, x, y, w, h) in enumerate(fund):
        t = it["size"] * k
        cy = y + h / 2
        band(s, x + w, cy - t / 2, cy + t / 2, CX[3], cy - t / 2, cy + t / 2, f"Band funding {i + 1} to pool")
        head(s, CX[3] - 0.30, cy, f"Band funding {i + 1} arrow head")
    ts = [it["size"] * k for it in c["uses"]]
    og = 0.12
    yo = (Y0 + Y1) / 2 - (sum(ts) + og * (nu - 1)) / 2
    for j, (it, t) in enumerate(zip(c["uses"], ts)):
        cy = uys[j] + uhs[j] / 2
        band(s, CX[3] + COLW[3], yo, yo + t, CX[4], cy - t / 2, cy + t / 2, f"Band pool to end use {j + 1}")
        head(s, CX[4] - 0.24, cy, f"Band pool to end use {j + 1} arrow head")
        yo += t + og

    # blocks
    for i, (it, x, y, w, h) in enumerate(src):
        block(s, it, x, y, w, h, f"Source {i + 1}", edge=TONE[it.get("kind", "earned")])
    named(box(s, CX[1], Y0, COLW[1], layer_bottom - Y0, fill=PALE), "Intermediate block")
    for key, txt, pt, bold, y, h in rows:
        if key == "rule":
            rule(s, CX[1] + PAD, y, CX[1] + COLW[1] - PAD, y, "Intermediate block part rule", color=MID, w=1.0, dots=True)
            continue
        col = NAVY if pt != BODY_PT else INK
        write(s, CX[1] + PAD, y, iw2, h, [(txt, 1, bold)], f"Intermediate block {key}", pt=pt, color=col)
    for i, (it, x, y, w, h) in enumerate(fund):
        block(s, it, x, y, w, h, f"Funding {i + 1}", edge=TONE[it.get("kind", "inside")])
    pool(s, c["pool"])
    for j, it in enumerate(c["uses"]):
        block(s, it, CX[4], uys[j], COLW[4], uhs[j], f"End use {j + 1}", anchor=MIDDLE)

    loop(s, c, src[-1], Y1)
    edge_key(s, c, src, max(layer_bottom, src_bottom))
    close(s, c)
    tidy_footer(s)


def pool(s, p):
    """The hero: the one tall block every band runs into, with its name, total and line centred in it."""
    x, w = CX[3], COLW[3]
    named(box(s, x, Y0, w, Y1 - Y0, fill=POOL_TINT), "Central pool block")
    iw = w - 2 * PAD
    rows = [(p["name"], NAME_PT / BODY_PT, False, NAVY), (p["amount"], POOL_PT / BODY_PT, True, NAVY), (p["line"], 1, False, INK)]
    if _width(p["amount"], POOL_PT, True) > iw - 0.12:
        warn(f"the pool amount {p['amount']} must sit on one line")
    h = 0.05 + sum(lines_needed(t, r * BODY_PT, b, iw) * r * BODY_PT * 1.2 / 72 + 0.03 for t, r, b, _ in rows)
    write(s, x + PAD, (Y0 + Y1) / 2 - h / 2, iw, h, rows, "Central pool words", pt=BODY_PT, color=INK, align=PP_ALIGN.CENTER)


def loop(s, c, last_src, use_bottom):
    """The return loop, the one lit object: it leaves the last end use, runs along the foot and climbs into the last source."""
    it, x, y, w, h = last_src
    xs = x + w / 2
    xu = CX[4] + COLW[4] / 2
    curve(s, [(xu, use_bottom), (xu, LOOP_Y), (xs, LOOP_Y), (xs, y + h)], "Return loop line", color=RED, w=2.25)
    head(s, CX[3] + COLW[3] / 2, LOOP_Y, "Return loop arrow head", color=RED, size=0.18, left=True)
    d = c["loop"]
    tw = _width(d["amount"], NAME_PT, True) + 0.40
    tx = CX[1] + 0.10
    named(box(s, tx, LOOP_Y - 0.18, tw, 0.36, fill=RED, paras=[(d["amount"], 1, True)], pt=NAME_PT, color=WHITE,
              floor=NAME_PT, kind=MSO_SHAPE.ROUNDED_RECTANGLE, inset=0.04), "Return loop amount tag")
    write(s, tx + tw + 0.14, LOOP_Y + 0.06, CX[4] - 0.30 - tx - tw - 0.14, 0.28, [(d["line"], 1, False)],
          "Return loop line text", pt=BODY_PT, color=INK)


def edge_key(s, c, src, bottom):
    """The key to the edge colours, in the open corner the loop wraps: only the kinds on the page."""
    x = src[-1][1] + src[-1][3] / 2 + 0.30
    w = CX[2] - 0.30 - x
    y = bottom + 0.30
    kinds = []
    for it in c["sources"] + c["funding"]:
        k = it.get("kind", "earned")
        if k not in kinds:
            kinds.append(k)
    kinds = [k for k in ("earned", "inside", "outside") if k in kinds]
    hh = th(c["key"]["head"], BODY_PT, False, w)
    write(s, x, y, w, hh, [(c["key"]["head"], 1, False)], "Key heading", pt=BODY_PT, color=MID)
    y += hh + 0.04
    for k in kinds:
        t = c["key"][k]
        lh = th(t, BODY_PT, False, w - 0.20)
        named(box(s, x, y + 0.05, EDGE, lh - 0.12, fill=TONE[k]), f"Key {k} edge")
        write(s, x + 0.20, y, w - 0.20, lh, [(t, 1, False)], f"Key {k} words", pt=BODY_PT, color=INK)
        y += lh + 0.02
    if y > LOOP_Y - 0.24:
        warn("the key runs into the return loop; shorten its lines")


def close(s, c):
    rule(s, L, CLOSE_RULE, R_, CLOSE_RULE, "Closing rule", color=PALE, w=0.75)
    tb = write(s, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=NAME_PT, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])


if __name__ == "__main__":
    make("flow_of_funds", draw, CONTENT, "flow_of_funds.pptx", NOTES)
    make("flow_of_funds", draw, [ALT, ALT2], "flow_of_funds_alt.pptx", NOTES)
    make("flow_of_funds", draw, STRESS, "flow_of_funds_stress.pptx", NOTES)
