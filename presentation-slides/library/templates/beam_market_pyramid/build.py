"""Beam and market pyramid: a lighthouse throws a beam onto a white pyramid of named operators.
One idea: the tower is the whole market cut by share, the beam picks out its small organised part, and the pyramid with the
share column on the right opens that part up. Takes 2 or 3 tower parts, 2 or 3 pyramid tiers, 3 to 8 shares."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Language schools are still a market of small firms and private tutors",
    "sub": "Nine of every hundred dollars go to a chain, and three chains take 62% of that part", "icon": "languages", "no": 105,
    "source": "Source: School survey, tax records", "note": "Note: (1) A chain has five or more schools and over $5m of fees in FY25", "report": "Report name  |  Month Year",
    "left": ("Spend on classes", "FY25: $6.4bn"), "right": ("Fees paid to chains", "FY25: $576m"),
    "lit": ("School chains^^(1)^^", "9%"),
    "tower": [("Single\nschools", "54%", 54), ("Private\ntutors", "37%", 37)],
    "tiers": [("Above $50m", 3, [["Operator A"], ["Operator B", "Operator C"]]),
              ("$5m to $50m", 4, [["Operator D", "Operator E"], ["Operator F", "Operator G", "Operator H", "Operator I"]])],
    "shares": [("Operator A", 28), ("Operator B", 19), ("Operator C", 15), ("All other school chains", 38)]}
ALT = dict(CONTENT, title="Pet care chains come in three sizes, and the smallest group has the most names", sub="Chains take 15% of all pet care spending, and the top three make up 46% of that part", icon="paw-print", no=114,
           note="Note: (1) A chain has five or more sites and over $5m of sales in FY25", source="Source: Shop survey, tax records",
           left=("Pet care and\ngrooming spend", "FY25: $3.2bn"), right=("Sales of the chains\nby operator", "FY25: $480m"),
           lit=("Pet care\nchains^^(1)^^", "15%"), tower=[("Single\nshops", "85%", 85)],
           tiers=[("Above $50m", 2.2, [["Operator A"], ["Operator B", "Operator C"]]),
                  ("$20m to $50m", 1.6, [["Operator D", "Operator E"], ["Operator F", "Operator G"]]),
                  ("$5m to $20m", 2.7, [["Operator H", "Operator I", "Operator J"], ["Operator K", "Operator L", "Operator M", "Operator N"], ["Operator O", "Operator P", "Operator Q", "Operator R"]])],
           shares=[("Operator A", 22), ("Operator B", 13), ("Operator C", 11), ("Operator D", 8), ("Operator E", 6), ("Operator F", 5), ("Operator G", 5), ("All smaller chains", 30)])
STRESS = dict(ALT, title="The longest labels still leave the beam, the pyramid and the column clear",
              tower=[("Independent\ngroomers", "27%", 27), ("Department\nstores", "21%", 21), ("Unregistered\nlocal area\nshops", "37%", 37)], lit=("Registered\nnational chains^^(1)^^", "15%"),
              shares=[("Operator A Northern", 22), ("Operator B Southern", 13), ("Operator C Eastern", 11), ("Operator D Western", 8), ("All smaller registered regional chains", 46)])
NOTES = "Tower: 1 to 3 parts, sized by their share. Pyramid: 2 or 3 tiers, each a list of rows of names (up to 4 or 5 in the lowest rows). Share column: 3 to 8 parts that add up to 100, the last one is the rest and stays grey."

APEX, FL, FR, Y0, Y1 = (803, 138), 449, 1158, 138, 726          # pyramid: apex, foot left, foot right, top, foot
left = lambda y: APEX[0] + (FL - APEX[0]) * (y - Y0) / (Y1 - Y0)
right = lambda y: APEX[0] + (FR - APEX[0]) * (y - Y0) / (Y1 - Y0)


def lighthouse(s, parts):
    """Roof, lamp room, rail, collar and a striped tower cut into the shares of the market from the top down."""
    cx, ty, by = 296, 387, 726
    lx, rx = (lambda y: 268 - 22 * (y - ty) / (by - ty)), (lambda y: 324 + 21 * (y - ty) / (by - ty))
    box(s, 265, 314, 326, 344, fill=[(0, "6FA0D6"), (100, "A9C8EA")], ang=90, name="Lamp room")
    pol(s, [(284, 344), (284, 340)] + arc(296, 340, 12, 180, 360, 12) + [(308, 344)], fill="FFFFFF", name="Lamp")
    pol(s, [(249, 316.5), (296, 270), (343, 316.5)], fill="2A3038", name="Roof")
    box(s, 257, 343, 335, 359, fill="FFFFFF", name="Rail back")
    for i in range(9):
        if i % 2 == 0:
            box(s, 257 + i * 8.67, 343, 257 + (i + 1) * 8.67, 359, fill="A3A8AE", name="Rail panel")
    for i in range(1, 9):
        ln(s, 257 + i * 8.67, 343, 257 + i * 8.67, 359, "2A3038", 1.25, name="Rail post")
    box(s, 257, 343, 335, 359, line="2A3038", lw=2, name="Rail")
    pol(s, [(258, 360), (335, 360), (323, 378), (270, 378)], fill="8D9197", name="Gallery")
    box(s, 261, 377, 331, 387, fill="5A6068", name="Collar")
    tot, y = sum(p[2] for p in parts), ty
    tones = [("7F848A", "B7BABE"), ("565B62", "A6AAAF"), ("3A4048", "989CA2")] if len(parts) > 1 else [("74797F", "CDD0D3")]
    if len(parts) == 2:
        tones = [tones[0], ("4B5058", "A6AAAF")]
    cuts = []
    for (_, _, v), (dark, lite) in zip(parts, tones):
        y1 = y + (by - ty) * v / tot
        # the part is laid in slanted courses, dark and light in turn, so no colour lies under another at the edges
        cut = [y - 60]
        for k in range(5):
            cut += [ty + 22 + k * 51.5, ty + 22 + k * 51.5 + 28]
        cut.append(y1 + 60)
        for i, (p, q) in enumerate(zip(cut[:-1], cut[1:])):
            us = [j / 10 - 1 for j in range(21)]
            top = [(u, max(y, min(y1, p - 12.5 * u))) for u in us]
            low = [(u, max(y, min(y1, q - 12.5 * u + .4))) for u in us]
            if max(b_[1] - a_[1] for a_, b_ in zip(top, low)) < 1.5:
                continue
            run = top + low[::-1]
            pol(s, [((lx(v) + rx(v)) / 2 + u * (rx(v) - lx(v)) / 2, v) for u, v in run],
                fill=lite if i % 2 else [(0, shade(dark, .10)), (45, dark), (100, tint(dark, .08))], ang=0, name="Tower stripe" if i % 2 else "Tower part")
        cuts.append((y, y1))
        y = y1
    pol(s, [(281, by), (281, 682)] + arc(295.5, 682, 14.5, 180, 360, 14) + [(310, by)], fill="FFFFFF", name="Door")
    return cuts


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"], note=c["note"])
    open_panel(s, 139 * U, 138 * U, 1199 * U, 589 * U, color="BFC2C6", lw=2.25, r=36 * U)
    # right side: a grey field that deepens toward the share column, with the shade of the pyramid on it
    pol(s, [APEX, (1264, Y0), (1264, Y1), (FR, Y1)], fill=[(0, "FFFFFF"), (30, "FAFAFB"), (100, "DFE2E6")], ang=0, name="Share field")
    edge_shade(s, APEX, (FR, Y1), 30, "1E2A38", 24, side=1, name="Pyramid shade")
    # beam: pale at the lamp, deep where it meets the pyramid, faded square to that edge
    b = [(326, 333), APEX, (FL, Y1), (335, 362)]
    dx, dy = Y1 - Y0, APEX[0] - FL
    d = math.hypot(dx, dy)
    nx, ny = dx / d, dy / d
    xs, ys = [p[0] for p in b], [p[1] for p in b]
    cs = [x * nx + y * ny for x in (min(xs), max(xs)) for y in (min(ys), max(ys))]
    lo, hi = min(cs), max(cs)
    e = 100 * (APEX[0] * nx + APEX[1] * ny - lo) / (hi - lo)
    pol(s, b, fill=[(0, "DCE9F7"), (e * .60, "D9E7F6"), (e * .78, "BCD4EE"), (e * .91, "92B7E1"), (e, "5088CB"), (100, "5088CB")], ang=math.degrees(math.atan2(ny, nx)), name="Beam")
    cuts = lighthouse(s, c["tower"])
    for (y0, y1), (name, val, _) in zip(cuts, c["tower"]):
        lone = len(c["tower"]) == 1
        y0 = 341 if y0 < 400 else y0
        ln(s, 151, y0, 245, y0, "9A9EA4", 1, name="Tower cut")
        k = name.count("\n") + 1
        z = 500 if lone else y0 + 8
        rich(s, 141, z, 245, z + 17.5 * k, name, 12, "3A4048", True, "r", gap=.84, name="Tower part name")
        rich(s, 141, z + 17.5 * k + 2, 245, z + 17.5 * k + 28, val, 16.5, "3A4048", True, "r", "m", name="Tower part share")
    k = c["lit"][0].count("\n") + 1
    rich(s, 354, 337, 500, 337 + 18 * k, c["lit"][0], 12, MID, True, gap=.95, name="Lit part name")
    rich(s, 354, 338 + 18.5 * k, 500, 338 + 18.5 * k + 28, c["lit"][1], 17, MID, True, anchor="m", name="Lit part share")
    for (head, val), cx, f in ((c["left"], 295, "2A3038"), (c["right"], 1039, MID)):
        k = head.count("\n") + 1
        w = max(width(t, 13.5, True) for t in head.split("\n") + [val]) * 105 / 2 + 13
        y1 = 154 + 13 + 18 * k
        box(s, cx - w, 154, cx + w, y1, fill=f, name="Market head")
        rich(s, cx - w, 154, cx + w, y1, head, 13.5, WHITE, True, "c", "m", gap=.95, name="Market head text")
        rich(s, cx - w, y1 + 2, cx + w, y1 + 23, val, 12, "14171B", True, "c", "m", name="Market size")
        ln(s, cx - w, y1 + 25, cx + w, y1 + 25, "A9AEB4", .9, dash="sysDot", name="Market size rule")
    # tiers, from the top down
    tot, y = sum(t[1] for t in c["tiers"]), Y0
    n = 0
    for i, (band_, sz, names) in enumerate(c["tiers"]):
        first = i == 0
        share = (Y1 - Y0) * (sz + (1.3 if first else 0)) / (tot + 1.3)
        y1 = y + share
        if i:
            ln(s, left(y), y, right(y), y, "8D9197", .9, name="Tier rule")
        a = y + (share * .52 if first else 12)
        step = (y1 - 10 - a) / len(names)
        ym = y + share * (.66 if first else .40 if i == 1 else .28)
        if len(c["tiers"]) == 2:
            ym = 306 if first else 528
        w = width(band_, 14, True) * 105 + 6
        beam_l = lambda v: 335 + 114 * (v - 362) / 364 if v > 362 else 326 + 477 * (333 - v) / 195 if v < 333 else 326  # noqa: E731
        while left(ym) - 27 - w < max(beam_l(ym - 13), beam_l(ym + 13)) + 12 and ym > y + 16:      # stay on the beam: move up until it fits
            ym -= 3
        rich(s, left(ym) - 27 - w, ym - 13, left(ym) - 27, ym + 13, band_, 14, "0D1116", True, "r", "m", name="Tier band")
        for j, row in enumerate(names):
            m = a + step * (j + .5)
            x0, x1 = left(m - 15) + 8, right(m - 15) - 8
            big = len(c["tiers"]) == 2
            pt, g = (14, 34) if big and len(row) < 3 else (13, 30) if big or len(row) < 4 else (12, 26)
            if len(row) == 1:
                xs_ = [(x0 + x1) / 2]
            else:
                ws = [width(q, pt, True) * 105 + g + 8 for q in row]
                gap = min(46, (x1 - x0 - sum(ws)) / (len(row) + 1))
                while gap < 13 and pt > 11:                 # smaller plates only when the tier is too narrow
                    pt, g = pt - 1, g - 4
                    ws = [width(q, pt, True) * 105 + g + 8 for q in row]
                    gap = min(46, (x1 - x0 - sum(ws)) / (len(row) + 1))
                run, xs_ = (x0 + x1) / 2 - (sum(ws) + gap * (len(row) - 1)) / 2, []
                for w_ in ws:
                    xs_.append(run + w_ / 2)
                    run += w_ + gap
            for x, q in zip(xs_, row):
                tall = step > 74 and len(row) > 1
                mark(s, x, m, q, n, 48 if tall and n % 2 else g, pt, stack=tall and n % 2 == 1)
                n += 1
        y = y1
    # share column
    y, tot, n = Y0, sum(v for _, v in c["shares"]), len(c["shares"])
    for i, (name, v) in enumerate(c["shares"]):
        y1 = y + (Y1 - Y0) * v / tot
        col = "9DA2A8" if i == n - 1 else mix("2563A6", "8AB0DB", i / max(1, n - 2))
        pts = corner(1264, y, 1338, y1, 15, "tr") if i == 0 else [(1264, y), (1338, y), (1338, y1), (1264, y1)]
        pol(s, pts, fill=col, name="Share part")
        if i < n - 1:
            z = min(16, (y1 - y) * .45)
            box(s, 1264, y1 - z, 1338, y1, fill=[(0, "061A30", 0), (60, "061A30", 12), (100, "061A30", 38)], ang=90, name="Share part shade")
            ln(s, 1167, y1, 1264, y1, "6C7178", .85, name="Share rule")
        rich(s, 1264, y, 1338, y1, f"{v}%", 13, WHITE, True, "c", "m", name="Share value")
        rich(s, 1167, y, 1260, y1, name, 12, INK, anchor="m", gap=.95, name="Share name")
        y = y1


make("beam_market_pyramid", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
