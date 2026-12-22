"""Box model flare: what goes into one site on the left, what comes out on the right, both opening out of a round picture of the
site like light from a lens. The one idea: every box is the end of a wedge, so inputs and outcomes visibly belong to the same
unit. Takes 2 to 4 boxes a side, one model with a column of key numbers, or two models side by side."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "What One Learning Centre Costs and Earns Once Full", "sub": "Every new centre copies the same rooms and timetable, and it earns a profit after eight months",
    "tab_icon": "school", "no": 18, "side": "r", "report": "Industry Report  |  Month Year",
    "source": "**Source:** Add source\n**Note:** (1) Before the costs of the head office. Return is one year of profit over the money put in",
    "models": [{
        "label": "Standard\nCentre Plan", "in_head": "Inputs", "out_head": "Results",
        "in": [{"head": "Capex (Rs mn)", "icon": "hand-coin", "points": ["Total: 19", "Rooms: 12", "Furniture: 7"]},
               {"head": "Space", "icon": "plan-size", "points": ["2,600 sq. ft."]},
               {"head": "Team", "icon": "team-gear", "points": ["1 centre head", "6 teachers", "2 desk staff", "1 driver and helper"]}],
        "out": [{"head": "First profit", "icon": "scale-pay", "points": ["After 8 months"]},
                {"head": "Full centre", "icon": "grow-coin", "points": ["220 pupils", "Rs 2.4 mn in fees each month"]},
                {"head": "Profit & return^(1)^", "icon": "cash-cycle", "points": ["22% margin", "33% return"]}]}],
    "side_head": "Three more facts",
    "metrics": [{"name": "Fees / centre", "icon": "cash-hand", "value": "Rs 29 mn / year"},
                {"name": "Class size", "icon": "three-people", "value": "18 pupils"},
                {"name": "Pupils who renew", "icon": "circle-check-big", "value": "8 out of 10"}]}
ALT = {
    "title": "Two Gym Formats Serve Town Centres and Suburbs", "sub": "A small gym is in profit sooner, and a large gym earns more from each member",
    "tab_icon": "dumbbell", "no": 52, "side": "l", "report": "Industry Report  |  Month Year",
    "source": "**Source:** Add source\n**Note:** (1) Before the costs of the head office. Return is one year of profit over the money put in (2) Includes trainers paid by the hour",
    "models": [{
        "label": "**Format A:**\n350 members,\nrented floor", "in_head": "Inputs", "out_head": "Results",
        "in": [{"head": "Capex\n(Rs mn)", "icon": "hand-coin", "points": ["Rented machines: 15"]},
               {"head": "Space", "icon": "plan-size", "points": ["5,500 to 6,000 sq. ft."]},
               {"head": "Team", "icon": "team-gear", "points": ["4 trainers"]}],
        "out": [{"head": "First\nprofit", "icon": "scale-pay", "points": ["After 5 months"]},
                {"head": "Full gym", "icon": "grow-coin", "points": ["Rs 1.6 mn sales / month"]},
                {"head": "Profit &\nreturn^(1)^", "icon": "cash-cycle", "points": ["19% margin", "24% return"]}]},
        {"label": "**Format B:**\n1,900 members,\nown hall", "in_head": "Inputs", "out_head": "Results", "picture": 1,
         "in": [{"head": "Capex\n(Rs mn)", "icon": "hand-coin", "points": ["Owned machines: 135"]},
                {"head": "Space", "icon": "plan-size", "points": ["31,000 to 34,000 sq. ft."]},
                {"head": "Team", "icon": "team-gear", "points": ["About 22 trainers^(2)^"]}],
         "out": [{"head": "First\nprofit", "icon": "scale-pay", "points": ["After 16 months"]},
                 {"head": "Full gym", "icon": "grow-coin", "points": ["Rs 11 mn sales / month"]},
                 {"head": "Profit &\nreturn^(1)^", "icon": "cash-cycle", "points": ["27% margin", "26% return"]}]}]}
STRESS = {
    "title": "Four Inputs and Four Results Describe One Large Swimming School", "sub": "A swimming school takes longer to build, but its lessons stay full for most of the year",
    "tab_icon": "waves", "no": 61, "side": "r", "report": "Industry Report  |  Month Year",
    "source": "**Source:** Add source\n**Note:** (1) Before the costs of the head office. Return is one year of profit over the money put in",
    "models": [{
        "label": "Large Swimming\nSchool Plan", "in_head": "Inputs", "out_head": "Results", "picture": 1,
        "in": [{"head": "Capex (Rs mn)", "icon": "hand-coin", "points": ["Total: 67", "Two pools: 43", "Rooms: 24"]},
               {"head": "Space", "icon": "plan-size", "points": ["About 17,500 sq. ft.", "One cafe, parking", "Lease of 20 years"]},
               {"head": "Team", "icon": "team-gear", "points": ["16 teachers", "5 lifeguards", "8 desk staff"]},
               {"head": "Permits", "icon": "file-check", "points": ["Four papers", "Nine months"]}],
        "out": [{"head": "First profit", "icon": "scale-pay", "points": ["After 19 months"]},
                {"head": "Full school", "icon": "grow-coin", "points": ["2,300 swimmers", "Rs 7 mn a month"]},
                {"head": "Profit & return^(1)^", "icon": "cash-cycle", "points": ["23% margin", "29% return"]},
                {"head": "Reach", "icon": "map-pin", "points": ["A 25 minute drive", "Eleven schools"]}]}],
    "side_head": "Three more facts",
    "metrics": [{"name": "Fees / school", "icon": "cash-hand", "value": "Rs 84 mn / year"},
                {"name": "Lessons given", "icon": "three-people", "value": "46,000 per year"},
                {"name": "Swimmers who stay", "icon": "circle-check-big", "value": "7 in 10 each year"}]}

NOTES = ("Boxes a side: 2 to 4 (3 is best). Points in a box: up to 4 with three rows, up to 3 with four rows, about 24 letters a line. One model takes a side "
         "column of 2 or 3 key numbers. Two models drop the side column and take shorter words. picture: 0 low site, 1 tall site.")

LEFT = dict(box="E4E6E9", head="85898F", seg="7F838A", ring="D0D3D7", far=[(0, "A6AAB1"), (28, "C3C6CB"), (62, "D3D5D9"), (100, "D3D5D9")], mark=INK)
RIGHT = dict(box="D3E1F1", head="5488C0", seg=MID, ring="C5D7EB", far=[(0, "93B7DE"), (38, "93B7DE"), (72, "7DA2CC"), (100, "5F84AF")], mark=MID)


def cut(pts, cx, cy, r, n=72):
    """Cut a shape with no hollows to the round window."""
    ring = arc(cx, cy, r, 0, 360, n)[:-1]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])  # noqa: E731,B023
        out = []
        for p, q in zip(pts, pts[1:] + pts[:1]):
            sp, sq = side(p), side(q)
            if sp >= 0:
                out.append(p)
            if sp * sq < 0:
                f = sp / (sp - sq)
                out.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
        pts = out
        if len(pts) < 3:
            return []
    return pts


def site(g, cx, cy, r, kind=0, k=MID):
    """A made-up building that fills a round window from edge to edge."""
    u = r / 103
    dk, md, lt, gl = shade(k, .42), shade(k, .12), tint(k, .34), tint(k, .82)

    def S(pts, **kw):
        q = cut([(cx + a * u, cy + b * u) for a, b in pts], cx, cy, r)
        if q:
            g.poly(q, **kw)

    def P(x, y, w, h, **kw):
        S([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], **kw)

    def ball(x, y, rx, ry, **kw):
        S([(x + rx * math.cos(a), y + ry * math.sin(a)) for a in [2 * math.pi * i / 36 for i in range(36)]], **kw)

    def glass(x, y, w, h, nx, ny):
        P(x, y, w, h, fill=[(0, "FFFFFF"), (100, gl)], ang=45, line=dk, lw=.6 * u + .15, name="Site window")
        bars = [((x + w * i / nx, y), (x + w * i / nx, y + h)) for i in range(1, nx)] + [((x, y + h * i / ny), (x + w, y + h * i / ny)) for i in range(1, ny)]
        runs = []
        for (xa, ya), (xb, yb) in bars:
            q = [(xa + (xb - xa) * i / 24, ya + (yb - ya) * i / 24) for i in range(25)]
            q = [(cx + a * u, cy + b * u) for a, b in q if math.hypot(a, b) < 102]
            if len(q) > 1:
                runs.append([q[0], q[-1]])
        if runs:
            g.multi(runs, close=False, line=lt, lw=.55 * u + .1, name="Site window bars")

    def tree(x, h, w):
        P(x - 1, 79 - h * .55, 2, h * .55, fill=dk, name="Site tree trunk")
        ball(x, 79 - h * .66, w / 2, h * .40, fill=[(0, tint(k, .18)), (100, md)], ang=90, name="Site tree")

    def bush(x, w):
        ball(x, 80, w / 2, w * .32, fill=md, name="Site bush")
    g.disc(cx, cy, r, fill=[(0, tint(k, .86)), (100, tint(k, .58))], ang=90, name="Site sky")
    for a, b, q in ((-78, -22, 19), (-58, -40, 17), (-40, -30, 16), (70, -44, 15), (84, -30, 14), (56, -34, 12)):
        ball(a, b, q, q, fill=tint(k, .72), name="Site cloud")
    if kind == 0:
        P(-78, -30, 156, 112, fill=[(0, shade(k, .10)), (100, md)], ang=0, name="Site back block")
        P(-82, -35, 164, 5.5, fill=dk, name="Site roof")
        glass(-72, -22, 24, 24, 3, 4), glass(48, -22, 24, 24, 3, 4)
        P(-101, 5, 54, 76, fill=[(0, md), (100, k)], ang=0, name="Site wing"), P(47, 5, 54, 76, fill=[(0, k), (100, md)], ang=0, name="Site wing")
        P(-103, 0, 58, 6, fill=dk, name="Site roof"), P(45, 0, 58, 6, fill=dk, name="Site roof")
        glass(-89, 17, 35, 50, 3, 8), glass(54, 17, 35, 50, 3, 8)
        glass(-47, -65, 94, 11, 7, 1)
        P(-47, -49, 94, 130, fill=[(0, lt), (100, tint(k, .12))], ang=90, name="Site main block")
        P(-49.5, -54.5, 99, 6.5, fill=dk, name="Site roof")
        P(-47, -43, 94, 18, fill=md, name="Site sign band")
        glass(-41, -18, 36, 33, 3, 5), glass(5, -18, 36, 33, 3, 5)
        P(-52, 27, 104, 6, fill=dk, name="Site porch"), P(-47, 33, 5.5, 48, fill=dk, name="Site post"), P(41.5, 33, 5.5, 48, fill=dk, name="Site post")
        glass(-30, 41, 27.5, 39, 2, 1), glass(2.5, 41, 27.5, 39, 2, 1)
        sy = -34
        tree(-93, 74, 20), tree(93, 80, 22), bush(-62, 20), bush(64, 22)
    else:
        P(-98, -12, 66, 93, fill=[(0, md), (100, k)], ang=0, name="Site wing"), P(32, -12, 66, 93, fill=[(0, k), (100, md)], ang=0, name="Site wing")
        P(-101, -17, 202, 6, fill=dk, name="Site roof")
        for y in (0, 25, 50):
            glass(-90, y, 50, 16, 6, 1), glass(40, y, 50, 16, 6, 1)
        P(-37, -68, 74, 149, fill=[(0, lt), (100, tint(k, .08))], ang=90, name="Site tower")
        P(-39.5, -73, 79, 6, fill=dk, name="Site roof"), P(-16, -84, 32, 11, fill=md, name="Site roof room")
        for y in (-41, -22, -3, 16):
            glass(-31, y, 62, 12, 7, 1)
        P(-37, 36, 74, 6, fill=dk, name="Site porch")
        glass(-24, 46, 22, 34, 2, 1), glass(2, 46, 22, 34, 2, 1)
        sy = -55
        tree(-86, 62, 20), tree(86, 66, 21), bush(-54, 20), bush(52, 20)
    g.disc(cx, cy + sy * u, 7.4 * u, fill=dk, line=WHITE, lw=.9 * u, name="Site sign")
    g.disc(cx, cy + sy * u, 3.2 * u, fill=WHITE, name="Site sign mark")
    S([(-110, 80), (110, 80), (110, 110), (-110, 110)], fill=[(0, tint(k, .34)), (100, tint(k, .20))], ang=90, name="Site ground")
    S([(-110, 79), (110, 79), (110, 84), (-110, 84)], fill=dk, name="Site ground line")


def model(g, m, x0, x1, bw, y0, y1, cy, big):
    """One model between x0 and x1. bw: the width of a box."""
    cx, u = (x0 + x1) / 2, 1.0 if big else .625
    r0, r1 = 143 * u if big else 90, 226 * u if big else 136
    pt, hp = (12.5, 13.5) if big else (12, 12)
    for side, S, heads in ((-1, LEFT, m["in"]), (1, RIGHT, m["out"])):
        n = len(heads)
        gap = 20.5 if big else 13.5
        h = (y1 - y0 - gap * (n - 1)) / n
        bx = x0 if side < 0 else x1 - bw
        edge = x0 + bw if side < 0 else x1 - bw
        for i, q in enumerate(heads):
            ya, yb = y0 + i * (h + gap), y0 + i * (h + gap) + h
            a0, a1 = (math.degrees(math.atan2(v - cy, edge - cx)) for v in (ya, yb))
            if side < 0:
                a0, a1 = a0 % 360, a1 % 360
            far = arc(cx, cy, r1 - 1, a0, a1, 16)
            g.poly([(edge, ya)] + far + [(edge, yb)], fill=S["far"], ang=0, name=f"Wedge {q['head'].split(chr(10))[0]}")
            g.poly(arc(cx, cy, r1, a0, a1, 16) + arc(cx, cy, r0, a1, a0, 12), fill=S["seg"], name="Wedge heart")
            am, z = math.radians((a0 + a1) / 2), (50 if big else 29) * (1 if n < 4 else .82)
            rm = (r0 + r1) / 2
            g.icon(q["icon"], cx + rm * math.cos(am) - z / 2, cy + rm * math.sin(am) - z / 2, z, WHITE, 1.35 if big else 1.0)
            g.rect(bx, ya, bw, h, fill=S["box"], name="Box")
            k = 13.5 if big else 8
            hh = (36.5 if big else 42) if n < 4 else 27
            g.rect(bx + k, ya + (k if n < 4 else 9), bw - 2 * k, hh, fill=S["head"], name="Box head")
            g.text(bx + k + 2, ya + (k if n < 4 else 9), bw - 2 * k - 4, hh, q["head"], hp, WHITE, True, "c", "m", gap=.84 if "\n" in q["head"] else 1, name="Box head words")
            ty = ya + (k if n < 4 else 9) + hh + (8 if n < 4 else 5)
            g.text(bx + k + 1, ty, bw - k - 5, yb - ty - 3, "\n".join("- " + p for p in q["points"]), pt if n < 4 else 11.5, INK,
                   after=2.2 if n < 4 else 0, mark_color=S["mark"], ind=12, name="Box points")
        g.text(bx, y0 - 30, bw, 22, m["in_head" if side < 0 else "out_head"], 14, DARK, True, "c", "m", name="Side heading")
    # the split ring and the round picture
    ra, rb, rc, half = (128.5, 116, 103.5, 11) if big else (80, 72, 64, 6.5)
    for sgn, col in ((-1, LEFT["ring"]), (1, RIGHT["ring"])):
        d0, d1 = math.degrees(math.asin(half / ra)), math.degrees(math.asin(half / rb))
        if sgn > 0:
            pts = arc(cx, cy, ra, -90 + d0, 90 - d0, 36) + arc(cx, cy, rb, 90 - d1, -90 + d1, 36)
        else:
            pts = arc(cx, cy, ra, 90 + d0, 270 - d0, 36) + arc(cx, cy, rb, 270 - d1, 90 + d1, 36)
        g.poly(pts, fill=col, name="Split ring")
    site(g, cx, cy, rc, m.get("picture", 0))
    lab = m["label"]
    nl = lab.count("\n") + 1
    y = cy - (165 if big else 150) - (nl - 2) * 16
    g.text(cx - 85, y - 16, 170, 16.6 * nl + 6, lab, 13, DARK, big, "c", "m", gap=.86, name="Model name")


def draw(s, c):
    g = Stage(s)
    page_tab(g, c, c["tab_icon"], c["no"], c["side"])
    M = c["models"]
    if len(M) == 1:
        panel_open(g, 139, 138, 1110, 727, r=36)
        model(g, M[0], 169, 1102, 181.5, 162, 704, 433, True)
        panel_open(g, 1126, 138, 1307, 727, r=36)
        g.text(1134, 134, 166, 22, c["side_head"], 14, DARK, True, "c", "m", name="Side column heading")
        n = len(c["metrics"])
        for i, q in enumerate(c["metrics"]):
            st = 193.3 if n == 3 else 285
            y = 163 + i * st
            f = g.poly([(1137, y), (1285, y)] + arc(1285, y + 22, 22, -90, 0, 10) + [(1307, y + 166)], close=False, line="E0E3E7", lw=1.3, name="Key number frame")
            fade_line(f, [(0, "D9DCE1", 100), (70, "DFE2E6", 100), (100, "E4E6E9", 20)], 90)
            z = 0 if n == 3 else 22
            g.text(1137, y + 16 + z, 162, 20, q["name"], 12, MID, True, "c", "m", name="Key number name")
            cx, cy = 1216.5, y + 90 + z
            shadow(g.disc(cx, cy, 46.5, fill=[(0, NAVY), (45, MID), (100, "9DBCE0")], ang=315, name="Key number ring"), 8, 6, 50, 24)
            g.disc(cx, cy, 36.5, fill=WHITE, name="Key number disc")
            iz = 52 if q["icon"] in COMBO else 50
            g.icon(q["icon"], cx - iz / 2, cy - iz / 2 + (1 if q["icon"] in COMBO else 0), iz, ["6FA0DB", "1B5AAA"], 1.5, 315)
            g.text(1132, y + 141 + z, 172, 22, q["value"], 12.5, INK, align="c", anchor="m", name="Key number")
    else:
        panel_open(g, 140, 138, 1338, 727, r=36)
        g.line(746.5, 138, 746.5, 703, SILVER, .75, dash="sysDot", name="Divider")
        for k, m in enumerate(M):
            model(g, m, 154.5 + k * 604.5, 733.5 + k * 604.5, 123.5, 158, 703, 433, False)


make("box_model_flare", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
