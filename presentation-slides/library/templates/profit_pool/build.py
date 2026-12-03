"""Blank design template: profit pool. The steps of an industry's value chain stand side by side on one base line. Each block is
as wide as the step's share of industry revenue and as tall as its operating margin, so the area of a block is the profit the step
keeps. Every block carries its margin above it and its share of the profit pool inside it, or under its name when the block is too
small. One step is lit, and its pool share is the hero, set at the top right with the line that says what it means. A dotted line
marks the industry average margin, worked from the steps. The findings hang as callouts over the blocks they are about, and a
closing line sits under a rule at the foot. Every figure is worked from the shares and margins, never typed.
All words live in CONTENT; draw() holds layout only. Works for 4 to 7 steps. Needs qkit.py (tool/kits). All editable PowerPoint."""
from qkit import (BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MIDDLE, NAVY, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, curve, group, make, named, plain, poly, rule, tidy_footer, write)
from kit import MSO_ANCHOR, STATE, _width, lines_needed  # noqa: E402

REST = "C9DEEC"                    # the steps that are not lit
LOSS = "D3D8DC"                    # a step that loses money: a grey, so the page keeps one focus

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "key": {"lit": "Step where the company plays", "rest": "Other steps in the chain", "avg": "Industry average margin"},
    "read": "Width is a step's share of industry revenue and height is its margin, so area is the profit it keeps",
    "y_axis": {"title": "Operating margin", "min": 0, "max": 30, "ticks": ["0%", "10%", "20%", "30%"]},
    "steps": [
        {"name": "Step name one", "share": 16, "margin": 7},
        {"name": "Step name two", "share": 22, "margin": 11},
        {"name": "Step name three", "share": 12, "margin": 15},
        {"name": "Step name four", "share": 19, "margin": 24},
        {"name": "Step name five", "share": 21, "margin": 9},
        {"name": "Step name six", "share": 10, "margin": 18},
    ],
    "lit": 3,
    "findings": [
        {"step": 1, "text": "Finding heading one | Short line on what this step shows, the figure behind it and why it matters"},
        {"step": 4, "text": "Finding heading two | Short line on what this step shows, the figure behind it and why it matters"},
    ],
    "close": "What it means | Closing line says what the pool means for the company, where it should play next and what that is worth",
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           y_axis={"title": "Operating margin", "min": -10, "max": 30, "ticks": ["-10%", "0%", "10%", "20%", "30%"]},
           steps=[dict(CONTENT["steps"][0], share=30, margin=-6), dict(CONTENT["steps"][1], share=25),
                  dict(CONTENT["steps"][3], share=28), dict(CONTENT["steps"][5], share=17)],
           lit=2, findings=[{"step": 0, "text": "Finding heading one | Short line on why this step loses money and what it would take to fix"},
                            {"step": 1, "text": "Finding heading two | Short line on what this step shows and why it matters"}])
ALT2 = dict(CONTENT, steps=[dict(s) for s in CONTENT["steps"][:5]] + [dict(CONTENT["steps"][5], share=6),
                                                                      dict(CONTENT["steps"][2], name="Step name seven", share=4, margin=21)],
            lit=0, findings=[{"step": 0, "text": "Finding heading one | Short line on the lit step and its thin margin"}] + CONTENT["findings"][1:] +
            [{"step": 2, "text": "Finding heading three | Short line on the third step and its margin"}])
ALT2["steps"][1]["share"] = 12

STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              key={"lit": "Step where the company plays today", "rest": "Other steps in the value chain", "avg": "Industry average margin"},
              read="Width is a step's share of industry revenue and height is its operating margin, so area is the profit it keeps",
              steps=[dict(s, name="A longer step name here") for s in CONTENT["steps"] + [dict(CONTENT["steps"][0], share=9, margin=13)]],
              hero_line="of the industry's profit sits in the one step where the company plays, which takes only a fifth of its revenue",
              findings=[{"step": k, "text": "A longer finding heading | A longer line on what this step shows, the figure and the period behind it"}
                        for k in (0, 4, 6)],
              close="What it means for us | A longer closing line says what the pool means for the company, where it should play next, by when and what it is worth")
for s in STRESS["steps"]:
    s["share"] = round(100 / 7, 2)

# the critic's round 1 case: a dye value chain, a loss step and an axis from -10% to 30%
CRIT = dict(CONTENT, title="Branded formulation keeps 44% of the dye industry's profit on a fifth of its revenue",
            key={"lit": "Where the company plays", "rest": "Other steps", "avg": "Industry average margin"},
            read="Width is each step's share of industry revenue in FY2025 and height its operating margin, so area is profit",
            y_axis={"title": "Operating margin", "min": -10, "max": 30, "ticks": ["-10%", "0%", "10%", "20%", "30%"]},
            steps=[{"name": "Raw material supply", "share": 31, "margin": 6}, {"name": "Bulk dye making", "share": 24, "margin": 4},
                   {"name": "Intermediates trading", "share": 6, "margin": -3}, {"name": "Branded formulation", "share": 19, "margin": 21},
                   {"name": "Distribution", "share": 15, "margin": 7}, {"name": "Technical service", "share": 5, "margin": 26}],
            lit=3, hero_line="of the dye industry's profit sits in branded formulation, which takes 19% of its revenue",
            findings=[{"step": 0, "text": "Second biggest pool | Raw material keeps 21% of profit on a 6% margin, because it is the largest step by revenue"},
                      {"step": 5, "text": "Richest margin | Technical service earns 26% but is only 5% of revenue, too small to carry the plan"}],
            close="What it means | The company already sits in the richest large pool, so the plan should add service before it adds bulk volume")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Key labels 34 each. Reading line 140, two lines at most. Step name 26, two lines at most.
Hero line 110, optional: left out, it is worked from the lit step. Finding 120 each, the lead words before the bar in bold. Closing line 140, the lead words before the bar in bold.
Steps: 4 to 7, in value chain order. share is the step's share of industry revenue (the shares add to 100). margin is its operating
margin in the units of the y axis; a negative margin hangs below the zero line in grey. The margin labels, the revenue shares, each
step's share of the profit pool, the hero number and the industry average are all worked from shares and margins, never typed.
y_axis min and max set the scale; ticks are spread evenly from min to max, so give one label per step of the scale.
lit is the step to light (0 is the first). findings: 1 to 3, each tied to a step by its number from 0; it hangs over that step on a
short leader, so tie findings to the shorter steps. Each step is one group (block, margin, pool, name); drag a group to move it."""

PX0, PX1 = L + 0.55, R_ - 0.05
GAP = 0.035
CWD = 2.45                          # finding callout width


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.02) * pt * 1.2 / 72 + 0.08


def fmt(v):
    return f"{v:.0f}" if abs(v - round(v)) < 0.05 or abs(v) >= 9.95 else f"{v:.1f}"


def block(g, x0, x1, ya, yb, fill, name):
    """A block with softly rounded outer corners: a data mark, not a background box."""
    r = min(0.05, (x1 - x0) / 4, abs(yb - ya) / 3)
    top, bot = min(ya, yb), max(ya, yb)
    if ya < yb:
        pts = [(x0, bot), (x0, top + r), (x0 + r * 0.3, top + r * 0.3), (x0 + r, top), (x1 - r, top), (x1 - r * 0.3, top + r * 0.3),
               (x1, top + r), (x1, bot)]
    else:
        pts = [(x0, top), (x1, top), (x1, bot - r), (x1 - r * 0.3, bot - r * 0.3), (x1 - r, bot), (x0 + r, bot), (x0 + r * 0.3, bot - r * 0.3),
               (x0, bot - r)]
    return poly(g, pts, fill, name)


def spread(want, w, lo, hi, gap):
    """Left edges for boxes of width w, kept in order, as near their wish as the room allows."""
    x = list(want)
    for i in range(len(x)):
        x[i] = max(x[i], lo if i == 0 else x[i - 1] + w[i - 1] + gap)
    if x[-1] + w[-1] > hi:
        x[-1] = hi - w[-1]
        for i in range(len(x) - 2, -1, -1):
            x[i] = min(x[i], x[i + 1] - w[i] - gap)
    return x


def hit(a, b, pad=0.05):
    return a[0] < b[2] + pad and b[0] < a[2] + pad and a[1] < b[3] + pad and b[1] < a[3] + pad


def key(s, c, avg):
    g = group(s, "Key")
    k = c["key"]
    x, y = PX0, TOP
    for i, (t, kind) in enumerate([(k["lit"], "lit"), (k["rest"], "rest"), (f"{k['avg']}, {fmt(avg)}%", "avg")]):
        tw = _width(t, BODY_PT, False) + 0.1
        if x + 0.42 + tw > 7.6:                     # the key wraps to a second row rather than run under the hero
            x, y = PX0, y + 0.34
        if kind == "avg":
            rule(g, x, y + 0.16, x + 0.34, y + 0.16, "Key average line", color=NAVY, w=1.25, dots=True)
            x += 0.42
        else:
            named(box(g, x, y + 0.07, 0.2, 0.2, fill=NAVY if kind == "lit" else REST), f"Key swatch {i + 1}")
            x += 0.28
        write(g, x, y, tw, 0.32, [(t, 1, False)], f"Key label {i + 1}", color=INK, anchor=MIDDLE)
        x += tw + 0.3
    rh = tall(c["read"], BODY_PT, 7.6 - PX0)
    write(g, PX0, y + 0.36, 7.6 - PX0, rh, [(c["read"], 1, False)], "Reading line", color=INK)
    return y + 0.36 + rh


def draw(s, c):
    st = c["steps"]
    n = len(st)
    lit_i = c["lit"]
    tot = sum(x["share"] for x in st)
    profit = [x["share"] * x["margin"] for x in st]
    pool_tot = sum(profit)
    avg = pool_tot / tot
    pool = [p_ / pool_tot * 100 for p_ in profit]
    band_end = key(s, c, avg)
    # the hero, top right: the lit step's share of the pool
    gh = group(s, "Hero")
    hx = 7.9
    num = f"{fmt(pool[lit_i])}%"
    nw = _width(num, HERO_PT, True) + 0.14
    hw = R_ - hx - nw - 0.1
    # the hero line is worked from the lit step when the content gives none, so no placeholder can print
    hl = c.get("hero_line") or (f"of the industry's profit sits in {st[lit_i]['name'].lower() if st[lit_i]['name'][1:].islower() else st[lit_i]['name']}, "
                                f"which takes {fmt(st[lit_i]['share'] / tot * 100)}% of its revenue")
    if "XX" in hl:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the hero line still holds XX; write it or leave it out to have it worked out")
    hh = max(tall(hl, BODY_PT, hw), 0.62)
    named(box(gh, hx, TOP + 0.04, 0.07, 0.58, fill=NAVY), "Hero marker")
    write(gh, hx + 0.18, TOP - 0.02, nw, 0.66, [(num, 1, True)], "Hero number", pt=HERO_PT, color=NAVY, anchor=MIDDLE)
    write(gh, hx + 0.2 + nw, TOP - 0.02 + max(0.0, (0.66 - hh) / 2), hw, hh, [(hl, 1, False)], "Hero line", color=INK)
    py0 = max(band_end, TOP - 0.02 + hh) + 0.62
    # the foot: a closing line under a rule
    fh = tall(c["close"], BODY_PT, R_ - L)
    fy = BOTTOM - fh
    floor = fy - 0.26
    # x layout
    span = PX1 - PX0
    edges = [PX0]
    for x in st:
        edges.append(edges[-1] + x["share"] / tot * span)
    xs0 = [edges[i] + GAP / 2 for i in range(n)]
    xs1 = [edges[i + 1] - GAP / 2 for i in range(n)]
    a = c["y_axis"]
    one_w = [_width(f"{fmt(pool[i])}% of profit", BODY_PT, False) + 0.12 for i in range(n)]
    def lay(py1):
        def ys(v):
            return py1 - (v - a["min"]) / (a["max"] - a["min"]) * (py1 - py0)
        base = ys(0)
        tops = [ys(x["margin"]) for x in st]
        obst = [(xs0[i], min(base, tops[i]), xs1[i], max(base, tops[i]) + (0.34 if st[i]["margin"] < 0 else 0)) for i in range(n)]
        nk = len(a["ticks"])
        obst += [(PX0 - 0.56, ys(a["min"] + (a["max"] - a["min"]) * k / (nk - 1)) - 0.14, PX0 - 0.08,
                  ys(a["min"] + (a["max"] - a["min"]) * k / (nk - 1)) + 0.14) for k in range(nk)]
        rects, lead, mode, paras = [], [], [], []
        for i in range(n):
            x = st[i]
            w, hgt = xs1[i] - xs0[i], abs(base - tops[i])
            # one rule for every step: inside a block at least 0.36 in tall, on one line where it fits, else as figure over word,
            # and under the name only when the block is too short or too narrow for either
            two_w = _width("of profit", BODY_PT, False) + 0.14
            if x["margin"] <= 0 or hgt < 0.36:
                m = "label"
            elif one_w[i] <= w and hgt < 0.66:
                m = "one"
            elif w >= two_w and hgt >= 0.66:
                m = "two"
            elif one_w[i] <= w:
                m = "one"
            else:
                m = "label"
            mode.append(m)
            ps_ = [(x["name"], 1, i == lit_i), (f"{fmt(x['share'])}% of revenue", 1, False)]
            if m == "label":                           # a small block: its pool share joins its name
                ps_.append((f"{fmt(pool[i])}% of profit", 1, False))
            lw = min(max(_width(t, BODY_PT, b) for t, _, b in ps_) + 0.14, max(w - 0.06, 1.25))
            paras.append((lw, ps_))
            h = sum(lines_needed(t, BODY_PT, b, lw - 0.02) * BODY_PT * 1.2 / 72 + 0.03 for t, _, b in ps_) + 0.07
            rects.append([0, 0, lw, h])
        # one row of names, each as close under its own block as its neighbours allow, kept in order
        want = [(xs0[i] + xs1[i]) / 2 - rects[i][2] / 2 for i in range(n)]
        lxs = spread(want, [r_[2] for r_ in rects], PX0 + 0.02, R_, 0.08)
        for i in range(n):
            lw, h = rects[i][2], rects[i][3]
            cx = (xs0[i] + xs1[i]) / 2
            low = obst[i][3]
            off = abs(lxs[i] + lw / 2 - cx) > 0.06
            y = low + (0.24 if off else 0.1)
            r_ = (lxs[i], y, lxs[i] + lw, y + h)
            tries = 0
            while any(hit(r_, q, 0.02) for j, q in enumerate(obst) if j != i) and tries < 12:
                y += 0.1
                r_ = (lxs[i], y, lxs[i] + lw, y + h)
                tries += 1
            rects[i] = r_
            lead.append((cx, low, y, lxs[i] + lw / 2))
        return ys, base, tops, rects, lead, mode, paras

    py1 = floor - 0.9
    for _ in range(8):
        ys, base, tops, rects, lead, mode, paras = lay(py1)
        over = max(r_[3] for r_ in rects) - floor
        if over <= 0.005:
            break
        py1 -= over + 0.01
    if max(r_[3] for r_ in rects) > floor + 0.01 or py1 - py0 < 2.2:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the step names need more height than the page has; shorten them")
    # the findings: callouts over the blocks they are about, as close to the block as the other blocks allow
    axis_w = _width(a["title"], BODY_PT, False) + 0.12
    callouts = [((L, py0 - 0.46, L + axis_w, py0 - 0.18), -1, "")]          # the axis title sits over the scale
    for f_ in c["findings"]:
        i = f_["step"]
        cx = (xs0[i] + xs1[i]) / 2
        best = None
        for cw in (CWD, 2.1, 1.8):
            h = tall(f_["text"], BODY_PT, cw)
            cands = sorted([cx - cw / 2 + d * 0.1 for d in range(-12, 13)], key=lambda v: abs(v + cw / 2 - cx))
            for x0 in cands:
                x0 = min(max(x0, PX0 + 0.05), PX1 - cw)
                if not (x0 + 0.15 <= cx <= x0 + cw - 0.15):
                    continue
                lim = min([min(base, tops[j]) - 0.4 for j in range(n) if xs0[j] < x0 + cw + 0.05 and xs1[j] > x0 - 0.05])
                for up in range(0, 30):                # as low as it can sit, else higher on a longer leader
                    r_ = (x0, lim - 0.12 - h - up * 0.1, x0 + cw, lim - 0.12 - up * 0.1)
                    if r_[1] < py0 - 0.3:
                        break
                    if not any(hit(r_, q[0], 0.1) for q in callouts):
                        best = r_
                        break
                if best:
                    break
            if best:
                break
        if best is None:                           # no room above: beside the block, over the lower steps next to it
            for side in ("left", "right"):
                for cw in (CWD, 2.1, 1.8, 1.6):
                    x0 = xs0[i] - 0.16 - cw if side == "left" else xs1[i] + 0.16
                    if x0 < PX0 + 0.05 or x0 + cw > PX1:
                        continue
                    ch = tall(f_["text"], BODY_PT, cw)
                    top_i = min(base, tops[i])
                    for y0 in sorted([top_i + 0.02 + k * 0.08 for k in range(-25, 25)], key=lambda v: abs(v - top_i)):
                        r_ = (x0, y0, x0 + cw, y0 + ch)
                        yl = max(y0 + 0.12, top_i + 0.1)          # the leader meets the block's side below its top
                        if r_[1] < py0 - 0.3 or yl > r_[3] - 0.08 or yl > max(base, tops[i]) - 0.08:
                            continue
                        under = [min(base, tops[j]) - 0.38 for j in range(n) if j != i and xs0[j] < r_[2] + 0.05 and xs1[j] > r_[0] - 0.05]
                        if all(r_[3] <= u for u in under) and not any(hit(r_, q[0], 0.1) for q in callouts):
                            best = r_ + (side, yl)
                            break
                    if best:
                        break
                if best:
                    break
        if best is None:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: the finding on {st[i]['name']} has no room over its block; tie it to a "
                                 f"shorter step or shorten it")
            continue
        callouts.append((best, i, f_["text"]))
    # axis
    g = group(s, "Axis")
    nk = len(a["ticks"])
    for k, t in enumerate(a["ticks"]):
        y = ys(a["min"] + (a["max"] - a["min"]) * k / (nk - 1))
        rule(g, PX0 - 0.06, y, PX0, y, f"Axis tick {k + 1}", color=NAVY, w=1.0)
        write(g, PX0 - 0.48, y - 0.14, 0.4, 0.28, [(t, 1, False)], f"Axis tick label {k + 1}", color=INK, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
    rule(g, PX0, py0, PX0, py1, "Axis vertical", color=NAVY, w=1.25)
    rule(g, PX0, base, PX1, base, "Axis base line", color=NAVY, w=1.5)
    write(g, L, py0 - 0.46, axis_w, 0.28, [(a["title"], 1, False)], "Axis title", color=NAVY, anchor=MIDDLE)
    # the industry average runs behind the blocks, and breaks round the margin values and the callouts it would cross
    ya = ys(avg)
    cuts = []
    for i, x in enumerate(st):
        vy = tops[i] - 0.32 if x["margin"] >= 0 else tops[i] + 0.04
        if vy + 0.02 <= ya <= vy + 0.28:
            cx = (xs0[i] + xs1[i]) / 2
            w0 = _width(f"{fmt(x['margin'])}%", BODY_PT, True) / 2 + 0.08
            cuts.append((cx - w0, cx + w0))
    for r_, _, _ in callouts[1:]:
        if r_[1] - 0.04 <= ya <= r_[3] + 0.04:
            cuts.append((r_[0] - 0.06, r_[2] + 0.06))
    xs_ = PX0
    for k, (p0, p1) in enumerate(sorted(cuts) + [(PX1, PX1)]):
        if p0 - xs_ > 0.05:
            rule(s, xs_, ya, p0, ya, f"Industry average line part {k + 1}", color=NAVY, w=1.25, dots=True)
        xs_ = max(xs_, p1)
    # the steps
    for i, x in enumerate(st):
        role = f"Step {i + 1}"
        g = group(s, role)
        x0, x1 = xs0[i], xs1[i]
        top = tops[i]
        lit = i == lit_i
        neg = x["margin"] < 0
        block(g, x0, x1, base, top, NAVY if lit else (LOSS if neg else REST), f"{role} block")
        w = x1 - x0
        vw = max(w, 0.6)
        vy = top - 0.32 if not neg else top + 0.04
        write(g, (x0 + x1) / 2 - vw / 2, vy, vw, 0.28, [(f"{fmt(x['margin'])}%", 1, True)], f"{role} margin value", color=NAVY,
              anchor=MIDDLE, align=PP_ALIGN.CENTER)
        hgt = abs(base - top)
        col = WHITE if lit else NAVY
        if mode[i] == "two":
            write(g, x0 + 0.04, top + 0.06, w - 0.08, 0.3, [(f"{fmt(pool[i])}%", 1, True)], f"{role} pool share", color=col,
                  align=PP_ALIGN.CENTER, anchor=MIDDLE)
            write(g, x0 + 0.04, top + 0.32, w - 0.08, 0.28, [("of profit", 1, False)], f"{role} pool word", color=col,
                  align=PP_ALIGN.CENTER, anchor=MIDDLE)
        elif mode[i] == "one":
            write(g, x0 + 0.04, top + max(0.04, (hgt - 0.28) / 2), w - 0.08, 0.28, [(f"{fmt(pool[i])}% of profit", 1, False)],
                  f"{role} pool share", color=col, align=PP_ALIGN.CENTER, anchor=MIDDLE)
        r_ = rects[i]
        write(g, r_[0], r_[1], r_[2] - r_[0], r_[3] - r_[1], paras[i][1], f"{role} name", color=NAVY if lit else INK, align=PP_ALIGN.CENTER)
        cx, low, ny, lc = lead[i]
        if abs(lc - cx) > 0.06:                    # moved aside to clear a neighbour: down from the block, then across
            curve(g, [(cx, low + 0.03), (cx, ny - 0.13), (lc, ny - 0.04)], f"{role} name leader", color=NAVY, w=0.75, head=False)
        elif ny - low > 0.16:
            rule(g, cx, low + 0.03, cx, ny - 0.03, f"{role} name leader", color=NAVY, w=0.75)
    # the callouts
    for k, (r_, i, t) in enumerate(callouts[1:]):
        g = group(s, f"Finding {k + 1}")
        cx = (xs0[i] + xs1[i]) / 2
        tb = write(g, r_[0], r_[1], r_[2] - r_[0], r_[3] - r_[1], [(plain(t), 1, False)], f"Finding {k + 1} text", color=INK)
        bold_leads(tb, [t])
        if len(r_) > 4:                           # beside the block: a flat leader to its side
            yl = r_[5]
            if r_[4] == "left":
                rule(g, r_[2] + 0.03, yl, xs0[i] - 0.02, yl, f"Finding {k + 1} leader", color=NAVY, w=0.75)
            else:
                rule(g, xs1[i] + 0.02, yl, r_[0] - 0.03, yl, f"Finding {k + 1} leader", color=NAVY, w=0.75)
        else:
            end = tops[i] - 0.34 if st[i]["margin"] >= 0 else base - 0.03     # a loss step hangs below zero: stop at the base line
            rule(g, cx, r_[3] + 0.02, cx, end, f"Finding {k + 1} leader", color=NAVY, w=0.75)
    gf = group(s, "Closing")
    rule(gf, L, fy - 0.12, R_, fy - 0.12, "Closing rule", color=NAVY, w=1.0)
    tb = write(gf, L, fy, R_ - L, fh, [(plain(c["close"]), 1, False)], "Closing line", color=INK)
    bold_leads(tb, [c["close"]])
    tidy_footer(s)


if __name__ == "__main__":
    make("profit_pool", draw, CONTENT, "profit_pool.pptx", NOTES)
    make("profit_pool", draw, [ALT, ALT2], "profit_pool_alt.pptx", NOTES)
    make("profit_pool", draw, [STRESS, CRIT], "profit_pool_stress.pptx", NOTES)
