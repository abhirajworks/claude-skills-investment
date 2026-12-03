"""Blank design template: risk map with fixes. Each risk is a disc placed where its likelihood meets its impact, on a field cut into
three diagonal zones that darken towards the top right, and its short name sits beside it on the map. A dotted arrow carries each risk
to a hollow disc where its fix leaves it, so the length of the arrow is the worth of the fix. The worst risk is lit. When two risks sit
close, the later mark moves out by a disc width and a fine leader ties it to its true spot, so no risk hides another. On the right,
only the fixes that matter are spelt out: the lit risk and each risk its fix moves to a lower zone, with the zone change worked from
the data. A closing line under a thin rule ends the page.
All words live in CONTENT; draw() holds layout only. Works for 3 to 7 risks. Needs qkit.py (tool/kits)."""
import math

from qkit import (BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MSO_SHAPE, NAVY, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, curve, group, make, named, plain, poly, rule, tidy_footer, write)
from kit import RED, STATE, _width, lines_needed  # noqa: E402
from pptx.enum.dml import MSO_LINE  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

ZONES = ["F1F5F8", "DCE7EF", "BCD2E2"]      # low, medium, high: one hue, darker is worse
CUT = (0.8, 1.3)                           # likelihood plus impact, where the zones change
GREY = "8A99A6"                            # leaders to a true spot


def risk(x, y, x2, y2, name="Risk name"):
    return {"name": name, "x": x, "y": y, "after_x": x2, "after_y": y2,
            "fix": "Short line on the fix, who owns it, what it costs and by when it lands in the plan"}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "key": {"now": "Risk today", "after": "Where the fix leaves it", "move": "What the fix moves"},
    "x_axis": {"title": "Likelihood", "low": "Low", "high": "High"},
    "y_axis": {"title": "Impact on the deal", "low": "Low", "high": "High"},
    "zones": ["Watch", "Manage", "Act now"],
    "risks": [
        risk(0.88, 0.86, 0.66, 0.56, "Risk name one"),
        risk(0.56, 0.74, 0.34, 0.46, "Risk name two"),
        risk(0.22, 0.9, 0.12, 0.64, "Risk name three"),
        risk(0.88, 0.4, 0.74, 0.12, "Risk name four"),
        risk(0.5, 0.28, 0.3, 0.12, "Risk name five"),
        risk(0.14, 0.36, 0.08, 0.14, "Risk name six"),
    ],
    "lit": 0,
    "callout_head": "What the fixes change",
    "close": "What it means | Closing line says which risk decides the deal, whether its fix is enough and what to ask for in the terms",
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           risks=[dict(r, fix="Short line on the fix, who owns it, what it costs, by when it lands in the plan and what it leaves behind")
                  for r in CONTENT["risks"][:3]])
ALT2 = dict(CONTENT, risks=[dict(r) for r in CONTENT["risks"]] + [risk(0.64, 0.2, 0.5, 0.06, "Risk name seven")], lit=1)

STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              key={"now": "The risk as it is today", "after": "Where the fix will leave it", "move": "What the fix moves"},
              x_axis={"title": "Likelihood over the plan", "low": "Lower", "high": "Higher"},
              y_axis={"title": "Impact on the value of the deal", "low": "Lower", "high": "Higher"},
              zones=["Watch it", "Manage it", "Act on it now"],
              callout_head="What the fixes change for the deal",
              risks=[dict(r, name="A longer risk name here", fix="A longer line on the fix, who owns it, what it costs, by when it lands in the plan and what it leaves")
                     for r in ALT2["risks"]],
              close="What it means for the deal | A longer closing line says which risk decides the deal, whether its fix is enough, what it costs and what to ask for in the terms")

# the critic's round 2 case cut to the limit: four risks packed in the act now corner whose fixes cross
CRIT2 = dict(CONTENT, title="Four risks crowd the act now corner and each fix moves a different way",
             risks=[
                 {"name": "Import duty on inputs", "x": 0.86, "y": 0.88, "after_x": 0.6, "after_y": 0.6, "fix": "Two domestic suppliers for half the volume by FY2026"},
                 {"name": "Founder exit after close", "x": 0.8, "y": 0.84, "after_x": 0.7, "after_y": 0.46, "fix": "Two year earn out and a named second line"},
                 {"name": "Intermediate price spike", "x": 0.88, "y": 0.8, "after_x": 0.5, "after_y": 0.68, "fix": "Index linked prices in the top mill contracts"},
                 {"name": "Effluent permit renewal", "x": 0.83, "y": 0.76, "after_x": 0.76, "after_y": 0.4, "fix": "Renewal filed six months early"},
                 {"name": "Freight costs rise", "x": 0.4, "y": 0.22, "after_x": 0.28, "after_y": 0.1, "fix": "Freight pass through clause"},
             ], lit=0)

# the critic's round 1 case: 7 real risks, two close pairs as real registers have them, one risk with no fix
CRIT = dict(CONTENT, title="Two input risks decide the deal and both fixes need terms before signing",
            risks=[
                {"name": "Import duty on inputs", "x": 0.84, "y": 0.86, "after_x": 0.62, "after_y": 0.58,
                 "fix": "Two named domestic suppliers for half the volume by FY2026, owned by the buying head, at Rs 4 Cr a year more cost"},
                {"name": "Mill contracts lapse", "x": 0.79, "y": 0.8, "after_x": 0.55, "after_y": 0.5,
                 "fix": "Three year terms with the top five mills before close, with price review clauses tied to the dye index"},
                {"name": "Founder exit", "x": 0.3, "y": 0.86, "after_x": 0.2, "after_y": 0.6,
                 "fix": "Two year earn out and a named second line in sales and plant, agreed in the share purchase terms"},
                {"name": "Permit renewal", "x": 0.58, "y": 0.38, "after_x": 0.45, "after_y": 0.19,
                 "fix": "Renewal filed six months early with the consultant who holds the last two approvals"},
                {"name": "Effluent plant cost", "x": 0.61, "y": 0.35, "after_x": 0.74, "after_y": 0.16,
                 "fix": "Fixed price contract for the plant upgrade, capped at Rs 9 Cr, paid from the escrow"},
                {"name": "Freight costs rise", "x": 0.44, "y": 0.2, "after_x": 0.3, "after_y": 0.1,
                 "fix": "Freight pass through clause in every new mill contract"},
                {"name": "Key customer loss", "x": 0.2, "y": 0.3, "after_x": None, "after_y": None, "fix": ""},
            ], lit=0)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Key labels 26. Axis titles 32, ends 8. Zone names 14. Callout heading 40.
Risk name 24 (it sits beside its disc on the map). Fix 100. Closing line 150, the lead words before the bar in bold.
Risks: 3 to 7. x is likelihood and y is impact, both 0 to 1 from the low corner; after_x and after_y are where the fix leaves the
risk (leave them None for a risk with no fix yet). Zones are fixed diagonal cuts: low where likelihood plus impact is under 0.8,
high from 1.3. The right side spells out the fix of the lit risk and of each risk the fix moves to a lower zone, up to 4; the zone
change is worked from the positions, never typed. Two risks may sit as close as you like: the later mark moves out by a disc width
and a fine grey leader ties it to its true spot. The lit risk never moves. When a name cannot sit clear beside its disc today it
sits beside the hollow disc its fix leads to, and only when neither is clear do names form a short list beside the cluster, top to
bottom as the discs, each tied by a fine leader. Where 3 or 4 risks sit inside one 1.5 in circle (about a fifth of each axis), their
discs carry numbers and their names form one numbered list beside the cluster. At most 4 may sit in such a circle: past that the
first 4 (the lit risk first) are drawn and a CHECK line names the ones left off. A FIT line says when even the list has no room. lit is the risk to light (0 is the first), most often the worst.
Each risk is one group: disc, name, arrow and hollow disc."""

FX0, FX1 = L + 0.62, 8.55          # the field
RX = 9.05                          # the fixes
D = 0.3                            # disc
SPACE = 1.3 * D                    # the least distance between two marks, so hollows never touch


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.02) * pt * 1.2 / 72 + 0.08


def zone(u, v):
    s = u + v
    return 0 if s < CUT[0] else (1 if s < CUT[1] else 2)


def disc(g, cx, cy, fill, name, hollow=False):
    if hollow:
        sh = named(box(g, cx - D / 2, cy - D / 2, D, D, fill=WHITE, line=NAVY, lw=1.25, kind=MSO_SHAPE.OVAL), name)
        sh.line.dash_style = MSO_LINE.ROUND_DOT
        return sh
    return named(box(g, cx - D / 2, cy - D / 2, D, D, fill=fill, line=WHITE, lw=1.0, kind=MSO_SHAPE.OVAL), name)


def place_marks(spots, lo, hi):
    """Each mark goes to its true spot, or to the nearest free spot a little way out, so no two marks touch."""
    out = []
    rings = [(0.0, 0.0)] + [(r * 0.06 * math.cos(math.radians(a)), r * 0.06 * math.sin(math.radians(a)))
                            for r in range(1, 30) for a in range(0, 360, 15)]
    rings.sort(key=lambda p: p[0] ** 2 + p[1] ** 2)
    for (px, py) in spots:
        best = None
        for dx, dy in rings:
            x, y = px + dx, py + dy
            if not (lo[0] + D / 2 + 0.02 <= x <= hi[0] - D / 2 and lo[1] + D / 2 <= y <= hi[1] - D / 2 - 0.02):
                continue
            if all((x - qx) ** 2 + (y - qy) ** 2 >= SPACE ** 2 for qx, qy in out):
                best = (x, y)
                break
        out.append(best or (px, py))
    return out


def spread(want, h, lo, hi, gap):
    """Tops for boxes of height h, kept in order, as near their wish as the room allows."""
    y = list(want)
    for i in range(len(y)):
        y[i] = max(y[i], lo if i == 0 else y[i - 1] + h + gap)
    if y and y[-1] + h > hi:
        y[-1] = hi - h
        for i in range(len(y) - 2, -1, -1):
            y[i] = min(y[i], y[i + 1] - h - gap)
    return y


def overlap(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def seg_hits(rect, segs):
    return sum(1 for sg in segs for (x, y) in sg if rect[0] - 0.02 <= x <= rect[2] + 0.02 and rect[1] - 0.02 <= y <= rect[3] + 0.02)


def draw(s, c):
    rs = c["risks"]
    n = len(rs)
    lit_i = c["lit"]
    # key over the field
    gk = group(s, "Key")
    k = c["key"]
    x, y = FX0, TOP
    for i, (kind, t) in enumerate([("now", k["now"]), ("after", k["after"]), ("move", k["move"])]):
        if kind == "now":
            named(box(gk, x, y + 0.06, 0.22, 0.22, fill=NAVY, kind=MSO_SHAPE.OVAL), "Key disc today")
            x += 0.3
        elif kind == "after":
            sh = named(box(gk, x, y + 0.06, 0.22, 0.22, fill=WHITE, line=NAVY, lw=1.25, kind=MSO_SHAPE.OVAL), "Key disc after")
            sh.line.dash_style = MSO_LINE.ROUND_DOT
            x += 0.3
        else:
            curve(gk, [(x, y + 0.17), (x + 0.4, y + 0.17)], "Key arrow", color=NAVY, w=1.25).line.dash_style = MSO_LINE.ROUND_DOT
            x += 0.48
        tw = _width(t, BODY_PT, False) + 0.1
        write(gk, x, y, tw, 0.34, [(t, 1, False)], f"Key label {i + 1}", color=INK, anchor=MIDDLE)
        x += tw + 0.24
    fy0, fy1 = TOP + 0.5, BOTTOM - 0.62
    fw, fh = FX1 - FX0, fy1 - fy0

    def at(u, v):
        return FX0 + u * fw, fy1 - v * fh
    a, b = CUT
    zone_pts = [
        [(0, 0), (a, 0), (0, a)],
        [(a, 0), (1, 0), (1, b - 1), (b - 1, 1), (0, 1), (0, a)],
        [(1, b - 1), (1, 1), (b - 1, 1)],
    ]
    gz = group(s, "Risk field")
    for i, (pts, nm) in enumerate(zip(zone_pts, ["low", "medium", "high"])):
        poly(gz, [at(u, v) for u, v in pts], ZONES[i], f"Zone {nm}")
    zn = c["zones"]
    zw = [_width(t, BODY_PT, False) + 0.1 for t in zn]
    zrects = [(FX0 + 0.12, fy1 - 0.42, FX0 + 0.12 + zw[0], fy1 - 0.12),
              (FX1 - 0.12 - zw[1], fy1 - 0.42, FX1 - 0.12, fy1 - 0.12),
              (FX1 - 0.12 - zw[2], fy0 + 0.12, FX1 - 0.12, fy0 + 0.42)]
    for i, (r_, nm) in enumerate(zip(zrects, ["low", "medium", "high"])):
        write(gz, r_[0], r_[1], r_[2] - r_[0], 0.3, [(zn[i], 1, False)], f"Zone name {nm}", color=NAVY, anchor=MIDDLE,
              align=PP_ALIGN.LEFT if i == 0 else PP_ALIGN.RIGHT)
    # axes
    ga = group(s, "Axes")
    rule(ga, FX0, fy1, FX1, fy1, "Axis likelihood", color=NAVY, w=1.25)
    rule(ga, FX0, fy0, FX0, fy1, "Axis impact", color=NAVY, w=1.25)
    xa, ya = c["x_axis"], c["y_axis"]
    write(ga, FX0, fy1 + 0.06, 1.0, 0.28, [(xa["low"], 1, False)], "Likelihood low end", color=INK, anchor=MIDDLE)
    write(ga, FX1 - 1.0, fy1 + 0.06, 1.0, 0.28, [(xa["high"], 1, False)], "Likelihood high end", color=INK, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
    tw = _width(xa["title"], BODY_PT, False) + 0.1
    write(ga, (FX0 + FX1) / 2 - tw / 2, fy1 + 0.06, tw, 0.28, [(xa["title"], 1, False)], "Likelihood title", color=NAVY, anchor=MIDDLE)
    curve(ga, [((FX0 + FX1) / 2 + tw / 2 + 0.08, fy1 + 0.2), ((FX0 + FX1) / 2 + tw / 2 + 0.5, fy1 + 0.2)], "Likelihood arrow", color=NAVY, w=1.0)
    for j, (t, yy) in enumerate([(ya["high"], fy0), (ya["low"], fy1 - 0.3)]):
        write(ga, L - 0.06, yy, FX0 - L - 0.04, 0.3, [(t, 1, False)], f"Impact {'high' if j == 0 else 'low'} end", color=INK, anchor=MIDDLE,
              align=PP_ALIGN.RIGHT)
    th = _width(ya["title"], BODY_PT, False) + 0.1
    tb = write(ga, L, (fy0 + fy1) / 2 - th / 2, 0.32, th, [(ya["title"], 1, False)], "Impact title", color=NAVY, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    tb.text_frame._txBody.find(qn("a:bodyPr")).set("vert", "vert270")
    tb.text_frame.auto_size = None
    # the honest limit: at most 4 risks today inside any 1.5 in circle; past it the first 4 are drawn and the rest are named in
    # a CHECK line, never drawn into a tangle
    tw_ = [at(r["x"], r["y"]) for r in rs]
    near = [[j for j in range(n) if math.dist(tw_[i], tw_[j]) <= 0.75] for i in range(n)]
    worst_i = max(range(n), key=lambda i: len(near[i]))
    if len(near[worst_i]) > 4:
        keep = sorted(near[worst_i], key=lambda j: (j != lit_i, j))[:4]
        cut = [j for j in near[worst_i] if j not in keep]
        STATE["warn"].append(f"FIT slide {STATE['slide']}: CHECK {len(near[worst_i])} risks sit inside one 1.5 in circle and the limit is 4; "
                             f"left off this page: {', '.join(rs[j]['name'] for j in cut)}. Put them on a second page or merge risks")
        lit_name = id(rs[lit_i])
        rs = [r for j, r in enumerate(rs) if j not in cut]
        n = len(rs)
        lit_i = next(j for j, r in enumerate(rs) if id(r) == lit_name)
        tw_ = [at(r["x"], r["y"]) for r in rs]
    # a cluster: 3 or more discs today inside one 1.5 in circle. Its discs carry numbers and its names form one numbered list
    numbered = {i for i in range(n) if sum(1 for q in tw_ if math.dist(tw_[i], q) <= 0.75) >= 3}
    # marks: the lit risk first, then the others today, then where the fixes leave them; none may touch another
    order = [lit_i] + [i for i in range(n) if i != lit_i]
    want, keys = [], []
    for i in order:
        want.append(at(rs[i]["x"], rs[i]["y"]))
        keys.append((i, "today"))
    for i in order:
        if rs[i].get("after_x") is not None:
            want.append(at(rs[i]["after_x"], rs[i]["after_y"]))
            keys.append((i, "after"))
    got = place_marks(want, (FX0, fy0), (FX1, fy1))
    pos = {kk: (w_, g_) for kk, w_, g_ in zip(keys, want, got)}
    segs, rects = [], []
    for kk, (w_, g_) in pos.items():
        rects.append((g_[0] - D / 2 - 0.03, g_[1] - D / 2 - 0.03, g_[0] + D / 2 + 0.03, g_[1] + D / 2 + 0.03))
        if (w_[0] - g_[0]) ** 2 + (w_[1] - g_[1]) ** 2 > 0.03 ** 2:
            segs.append([(w_[0] + (g_[0] - w_[0]) * k / 10, w_[1] + (g_[1] - w_[1]) * k / 10) for k in range(11)])
            rects.append((w_[0] - 0.05, w_[1] - 0.05, w_[0] + 0.05, w_[1] + 0.05))
    arrows = {}
    marks = [g_ for (_, g_) in pos.values()]

    def route(i, boxes, others):
        """straight if it is clear, else a bow round the marks, the other arrows and the names"""
        (x1, y1), (x2, y2) = pos[(i, "today")][1], pos[(i, "after")][1]
        dist = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / dist, (y2 - y1) / dist
        best, score = None, None
        for off in (0.0, 0.25, -0.25, 0.4, -0.4, 0.55, -0.55, 0.75, -0.75, 0.95, -0.95):
            cx_, cy_ = (x1 + x2) / 2 - uy * off * 2, (y1 + y2) / 2 + ux * off * 2
            pts = [((1 - t) ** 2 * x1 + 2 * (1 - t) * t * cx_ + t * t * x2, (1 - t) ** 2 * y1 + 2 * (1 - t) * t * cy_ + t * t * y2)
                   for t in [k / 60 for k in range(61)]]
            pts = [p for p in pts if math.hypot(p[0] - x1, p[1] - y1) > D / 2 + 0.04 and math.hypot(p[0] - x2, p[1] - y2) > D / 2 + 0.06]
            if len(pts) < 2:
                continue
            sc = 10 * sum(seg_hits(bx_, [pts]) for bx_ in boxes)
            for (px, py) in pts:
                sc += 10 * sum(1 for (mx, my) in marks if (mx, my) not in ((x1, y1), (x2, y2)) and math.hypot(px - mx, py - my) < D / 2 + 0.05)
                sc += sum(1 for sg in others for (qx, qy) in sg if math.hypot(px - qx, py - qy) < 0.1)
                if not (FX0 + 0.05 < px < FX1 - 0.05 and fy0 + 0.05 < py < fy1 - 0.05):
                    sc += 10
            sc += abs(off)            # the straightest clear line wins
            if score is None or sc < score:
                best, score = pts, sc
        return best

    movers = [i for i in order if (i, "after") in pos and math.dist(pos[(i, "today")][1], pos[(i, "after")][1]) > D * 1.3]
    straight = [[(a_[0] + (b_[0] - a_[0]) * k / 20, a_[1] + (b_[1] - a_[1]) * k / 20) for k in range(3, 18)]
                for a_, b_ in ((pos[(i, "today")][1], pos[(i, "after")][1]) for i in movers)]
    # names beside the discs today: the first clear spot, right, left, above, below
    obst = list(rects) + list(zrects)
    labels, crowded = {}, []
    numtag = {}

    def name_of(i):
        return f"{numtag[i]}  {rs[i]['name']}" if i in numtag else rs[i]["name"]
    def search(i, cx, cy):
        lw = _width(rs[i]["name"], BODY_PT, True) + 0.1
        h = 0.28
        cands = [(cx + D / 2 + 0.05, cy - h / 2), (cx - D / 2 - 0.05 - lw, cy - h / 2),
                 (cx - lw / 2, cy - D / 2 - 0.03 - h), (cx - lw / 2, cy + D / 2 + 0.03),
                 (cx + D / 2 - 0.04, cy - D / 2 - h + 0.02), (cx + D / 2 - 0.04, cy + D / 2 - 0.02),
                 (cx - D / 2 + 0.04 - lw, cy - D / 2 - h + 0.02), (cx - D / 2 + 0.04 - lw, cy + D / 2 - 0.02),
                 (cx - lw / 2, cy - D / 2 - 0.12 - h), (cx - lw / 2, cy + D / 2 + 0.12)]
        best, score, worst, cross = None, None, 0, 0
        for (lx, ly) in cands:
            r_ = (lx, ly, lx + lw, ly + h)
            hard = sum(overlap(r_, o) for o in obst) + seg_hits(r_, segs)
            hits = seg_hits(r_, straight)
            sc = hard * 100 + hits * 0.5
            if lx < FX0 + 0.05 or lx + lw > FX1 - 0.02 or ly < fy0 + 0.02 or ly + h > fy1 - 0.02:
                sc += 1000
            if score is None or sc < score:
                best, score, worst, cross = r_, sc, hard, hits
            if sc == 0:
                break
        return best, score, worst, cross

    # a name sits beside its disc today; where that spot is taken or lies on an arrow, it sits beside the hollow disc its fix
    # leads to (the arrow ties the two), and only where neither is clear does it join the cluster's list
    at_after = set()
    for i in order:
        if i in numbered:              # a cluster's names go to its numbered list, so no name sits by a hollow it is not tied to
            crowded.append(i)
            continue
        best, score, worst, cross = search(i, *pos[(i, "today")][1])
        if (worst > 0.012 or cross) and i in movers:
            b2, s2, w2, c2 = search(i, *pos[(i, "after")][1])
            if w2 <= 0.012 and s2 < score:
                best, score, worst = b2, s2, w2
                at_after.add(i)
        if worst > 0.012:              # a box corner over a round disc is not a clash: the name goes to the cluster's list
            crowded.append(i)
            continue
        labels[i] = best
        obst.append(best)
    # names with no clear spot beside their disc: a short list beside the cluster, in the discs' order top to bottom,
    # each name tied to its disc by a fine leader, on the side of the cluster with the most room
    ties = {}
    if crowded:
        crowded.sort(key=lambda i: pos[(i, "today")][1][1])
        numtag = {i: k + 1 for k, i in enumerate(x for x in crowded if x in numbered)}
        h = 0.28
        lwm = max(_width(name_of(i), BODY_PT, True) + 0.1 for i in crowded)
        xs_ = [pos[(i, "today")][1][0] for i in crowded]
        want_y = [pos[(i, "today")][1][1] - h / 2 for i in crowded]
        tops = spread(want_y, h, fy0 + 0.04, fy1 - 0.04, 0.05)
        best_side, best_sc = None, None
        for side in ("left", "right"):
            x0 = min(xs_) - D / 2 - 0.45 - lwm if side == "left" else max(xs_) + D / 2 + 0.45
            if x0 < FX0 + 0.05 or x0 + lwm > FX1 - 0.02:
                continue
            sc = sum(overlap((x0, t, x0 + lwm, t + h), o) for t in tops for o in obst)
            if best_sc is None or sc < best_sc:
                best_side, best_sc = (side, x0), sc
        if best_side is None:
            best_side, best_sc = ("left", max(FX0 + 0.05, min(xs_) - D / 2 - 0.45 - lwm)), 1.0
        side, x0 = best_side
        if all(i in numbered for i in crowded) and best_sc > 0.02:
            # numbers tie the names, so the list may stand in the clearest part of the field, nearest the cluster
            hh_ = len(crowded) * (h + 0.05)
            ccx = sum(xs_) / len(xs_)
            ccy = sum(pos[(i, "today")][1][1] for i in crowded) / len(crowded)
            cand = None
            yy_ = fy0 + 0.05
            while yy_ + hh_ < fy1 - 0.05:
                xx_ = FX0 + 0.1
                while xx_ + lwm < FX1 - 0.05:
                    box_ = (xx_, yy_, xx_ + lwm, yy_ + hh_)
                    sc = sum(overlap(box_, o) for o in obst) * 100 + seg_hits(box_, straight) * 5 + seg_hits(box_, segs) * 5
                    tie = 0.01 * math.hypot(xx_ + lwm / 2 - ccx, yy_ + hh_ / 2 - ccy)
                    if cand is None or sc + tie < cand[0] + cand[3]:
                        cand = (sc, xx_, yy_, tie)
                    xx_ += 0.1
                yy_ += 0.1
            if cand is not None and cand[0] < 1:
                side, x0, best_sc = "right", cand[1], cand[0]
                tops = [cand[2] + k * (h + 0.05) for k in range(len(crowded))]
        if best_sc > 0.02:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: {len(crowded)} risks sit too close to name them all; spread them apart")
        for i, t in zip(crowded, tops):
            lw = _width(name_of(i), BODY_PT, True) + 0.1
            lx = x0 + lwm - lw if side == "left" else x0
            labels[i] = (lx, t, lx + lw, t + h)
            obst.append(labels[i])
            if i in numbered:                      # the number on the disc ties the name, so no leader
                continue
            cx, cy = pos[(i, "today")][1]
            ex = lx + lw + 0.03 if side == "left" else lx - 0.03
            d_ = math.hypot(cx - ex, cy - (t + h / 2))
            ties[i] = [(ex, t + h / 2), (cx - (cx - ex) / d_ * (D / 2 + 0.01), cy - (cy - t - h / 2) / d_ * (D / 2 + 0.01))]
            segs.append([(ex + (ties[i][1][0] - ex) * k / 10, t + h / 2 + (ties[i][1][1] - t - h / 2) * k / 10) for k in range(11)])
    # the arrows last, bowed round the marks, the names and each other when a straight line is not clear
    words = [(a_[0] + 0.02, a_[1] + 0.05, a_[2] - 0.08, a_[3] - 0.05) for a_ in labels.values()]     # the letters, not the box
    for i in movers:
        arrows[i] = route(i, words + zrects, segs + list(arrows.values()))
        if any(seg_hits(lr, [arrows[i]]) for lr in words):
            STATE["warn"].append(f"FIT slide {STATE['slide']}: the arrow of {rs[i]['name']} crosses a risk name; move a risk")
    # an arrow may pass under another disc's edge, never through its middle
    for i, pts in arrows.items():
        for kk, (_, p) in pos.items():
            if kk[0] != i and min(math.hypot(p[0] - qx, p[1] - qy) for qx, qy in pts) < D * 0.3:
                STATE["warn"].append(f"FIT slide {STATE['slide']}: the arrow of {rs[i]['name']} runs through the middle of "
                                     f"{rs[kk[0]]['name']} ({kk[1]}); move one of them")
    # each risk: leader to its true spot, the arrow, the hollow disc, the disc today and its name
    for i in range(n):
        g = group(s, f"Risk {i + 1}")
        lit = i == lit_i
        for kind in ("after", "today"):
            if (i, kind) not in pos:
                continue
            (wx, wy), (gx, gy) = pos[(i, kind)]
            if (wx - gx) ** 2 + (wy - gy) ** 2 > 0.03 ** 2:
                d_ = math.hypot(gx - wx, gy - wy)
                rule(g, wx, wy, gx - (gx - wx) / d_ * D / 2, gy - (gy - wy) / d_ * D / 2, f"Risk {i + 1} {kind} leader", color=GREY, w=0.75)
                named(box(g, wx - 0.035, wy - 0.035, 0.07, 0.07, fill=GREY, kind=MSO_SHAPE.OVAL), f"Risk {i + 1} {kind} true spot")
        if i in arrows:
            arr = curve(g, arrows[i], f"Risk {i + 1} fix arrow", color=RED if lit else NAVY, w=1.5)
            arr.line.dash_style = MSO_LINE.ROUND_DOT
        if (i, "after") in pos:
            disc(g, *pos[(i, "after")][1], None, f"Risk {i + 1} after the fix", hollow=True)
        disc(g, *pos[(i, "today")][1], RED if lit else NAVY, f"Risk {i + 1} today")
        if i in numtag:
            dx_, dy_ = pos[(i, "today")][1]
            write(g, dx_ - D / 2, dy_ - D / 2, D, D, [(str(numtag[i]), 1, True)], f"Risk {i + 1} number", color=NAVY if lit else WHITE,
                  anchor=MIDDLE, align=PP_ALIGN.CENTER)
        if i in ties:
            rule(g, *ties[i][0], *ties[i][1], f"Risk {i + 1} name leader", color=GREY, w=0.75)
        lr = labels[i]
        write(g, lr[0], lr[1], lr[2] - lr[0], lr[3] - lr[1], [(name_of(i), 1, True)], f"Risk {i + 1} name", color=NAVY, anchor=MIDDLE)
    # the fixes that matter: the lit risk, then each risk its fix moves down a zone
    show = [lit_i] + [i for i in range(n) if i != lit_i and rs[i].get("after_x") is not None and rs[i]["fix"]
                      and zone(rs[i]["after_x"], rs[i]["after_y"]) < zone(rs[i]["x"], rs[i]["y"])]
    show = show[:4]
    w = R_ - RX
    gh = group(s, "Fixes heading")
    hh = tall(c["callout_head"], H_PT, w, True)
    write(gh, RX, TOP - 0.02, w, hh, [(c["callout_head"], 1, True)], "Fixes heading", pt=H_PT, color=NAVY)
    ch = tall(c["close"], BODY_PT, w)
    cy = BOTTOM - ch
    y0 = TOP + hh + 0.12
    items = []
    for i in show:
        r = rs[i]
        if r.get("after_x") is None or not r["fix"]:
            move = "no fix yet"
        else:
            z1, z2 = zone(r["x"], r["y"]), zone(r["after_x"], r["after_y"])
            move = f"from {zn[z1]} to {zn[z2]}" if z1 != z2 else f"stays in {zn[z1]}"
        nm_ = name_of(i)                          # a numbered risk keeps its number here too
        lead = f"{nm_}, | {move}"
        one = _width(nm_ + ", ", BODY_PT, True) + _width(move, BODY_PT, False) <= w - 0.2
        lh = BODY_PT * 1.2 / 72 + 0.08 if one else tall(plain(lead), BODY_PT, w - 0.16, True)
        items.append((i, lead, r["fix"] or "No fix agreed yet", lh, tall(r["fix"] or "No fix agreed yet", BODY_PT, w - 0.16)))
    need = sum(a_ + b_ for _, _, _, a_, b_ in items)
    room = cy - 0.24 - y0
    gap = max(min((room - need) / max(len(items), 1), 0.36), 0.1)
    if need + gap * (len(items) - 1) > room:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the fixes need {need + gap * (len(items) - 1):.2f} in and have {room:.2f}; shorten them")
    yy = y0
    for i, lead, fix, lh, fh in items:
        g = group(s, f"Fix {i + 1}")
        lit = i == lit_i
        rule(g, RX, yy + 0.04, RX, yy + lh + fh - 0.06, f"Fix {i + 1} mark", color=RED if lit else NAVY, w=2.25)
        tb = write(g, RX + 0.16, yy, w - 0.16, lh, [(plain(lead), 1, False)], f"Fix {i + 1} lead", color=NAVY)
        bold_leads(tb, [lead])
        write(g, RX + 0.16, yy + lh - 0.02, w - 0.16, fh, [(fix, 1, False)], f"Fix {i + 1} text", color=INK)
        yy += lh + fh - 0.02 + gap
    gc = group(s, "Closing")
    rule(gc, RX, cy - 0.12, R_, cy - 0.12, "Closing rule", color=NAVY, w=1.0)
    tb = write(gc, RX, cy, w, ch, [(plain(c["close"]), 1, False)], "Closing line", color=INK)
    bold_leads(tb, [c["close"]])
    tidy_footer(s)


if __name__ == "__main__":
    make("risk_map_fixes", draw, CONTENT, "risk_map_fixes.pptx", NOTES)
    make("risk_map_fixes", draw, [ALT, ALT2], "risk_map_fixes_alt.pptx", NOTES)
    make("risk_map_fixes", draw, [STRESS, CRIT, CRIT2], "risk_map_fixes_stress.pptx", NOTES)
