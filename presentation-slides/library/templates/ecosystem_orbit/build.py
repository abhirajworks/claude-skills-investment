"""Blank design template: a company and the partners round it, placed by how close the tie is and grouped by kind.
The company is a navy disc at the centre. Each tier of tie is one flat orbit round it: the closer the tie, the nearer the
orbit and the heavier its line, so distance from the company is the message and the page reads from the core outward.
Each kind of partner is one pale sector of the orbits, cut apart by thin white gaps, so a kind is an area you can see.
Four kinds take the four quarters, three kinds take three sectors of 120 degrees. Each kind's name, its partner count and
its line sit at the rim of its own sector. Every partner is a capsule on its tier's orbit inside its kind's sector,
filled by tier: navy for the core, blue for the next orbit, white for the wider one. The one partner the page is about is
filled in the accent colour. Tier names sit on their orbits on the left. A reading line and a plain closing line end it.
Form idea from consulting ecosystem maps. No words, names, numbers or logos copied.
All words live in CONTENT, and draw() holds layout only. Takes 2 or 3 tiers, 3 or 4 kinds and 6 to 14 partners.
Needs the shared kits (qkit, kit) from the tool's kits folder. All editable PowerPoint, no pictures."""
import math

from qkit import (INK, L, MID, MIDDLE, NAVY, PALEST, PP_ALIGN, R_, WHITE, bold_leads, box, curve, make, named, plain,
                  poly, rule, tidy_footer, write)
from kit import MSO_SHAPE, RED, STATE, _width, lines_needed  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
KIND_LINE = "Short line on what this kind of partner brings to the company"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "reading": "Distance from the company is the strength of the tie, and each pale sector holds one kind of partner.",
    "centre": "Company",
    "count_word": "partners",
    "tiers": [{"name": "Core", "line": "equity or an exclusive tie"},
              {"name": "Strategic", "line": "a contract over several years"},
              {"name": "Wider", "line": "open or one off work"}],
    "kinds": [
        {"name": "Kind one", "line": KIND_LINE,
         "partners": [{"name": "Partner one", "tier": 1}, {"name": "Partner two", "tier": 2},
                      {"name": "Partner three", "tier": 3}]},
        {"name": "Kind two", "line": KIND_LINE,
         "partners": [{"name": "Partner four", "tier": 1, "lit": True}, {"name": "Partner five", "tier": 2},
                      {"name": "Partner six", "tier": 3}, {"name": "Partner seven", "tier": 3}]},
        {"name": "Kind three", "line": KIND_LINE,
         "partners": [{"name": "Partner eight", "tier": 2}, {"name": "Partner nine", "tier": 2},
                      {"name": "Partner ten", "tier": 3}]},
        {"name": "Kind four", "line": KIND_LINE,
         "partners": [{"name": "Partner eleven", "tier": 1}, {"name": "Partner twelve", "tier": 3},
                      {"name": "Partner thirteen", "tier": 3}]},
    ],
    "close": "What it means | three partners hold the core ring, and the deal turns on keeping partner four inside it while the wider ring grows into kinds three and four.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    tiers=[{"name": "Core", "line": "equity or an exclusive tie"},
           {"name": "Wider", "line": "a contract or one off work"}],
    kinds=[
        {"name": "Kind one", "line": KIND_LINE,
         "partners": [{"name": "Partner one", "tier": 1}, {"name": "Partner two", "tier": 2},
                      {"name": "Partner three", "tier": 2}]},
        {"name": "Kind two", "line": KIND_LINE,
         "partners": [{"name": "Partner four", "tier": 1}, {"name": "Partner five", "tier": 2, "lit": True}]},
        {"name": "Kind three", "line": KIND_LINE,
         "partners": [{"name": "Partner six", "tier": 1}, {"name": "Partner seven", "tier": 2},
                      {"name": "Partner eight", "tier": 2}]},
    ],
    close="What it means | three partners hold the core, and partner five is the one tie worth moving inward this year.",
)

LONG_LINE = "A longer line on what this kind of partner brings to us"
STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    centre="Company name",
    tiers=[{"name": "Core ring", "line": "equity or a board seat"},
           {"name": "Strategic", "line": "a contract of several years"},
           {"name": "Wider ring", "line": "open or one off work"}],
    kinds=[
        {"name": "Kind one, longer", "line": LONG_LINE,
         "partners": [{"name": "Partner name 01", "tier": 1}, {"name": "Partner name 02", "tier": 2},
                      {"name": "Partner name 03", "tier": 3}]},
        {"name": "Kind two, longer", "line": LONG_LINE,
         "partners": [{"name": "Partner name 04", "tier": 1, "lit": True}, {"name": "Partner name 05", "tier": 2},
                      {"name": "Partner name 06", "tier": 3}]},
        {"name": "Kind three, longer", "line": LONG_LINE,
         "partners": [{"name": "Partner name 07", "tier": 2}, {"name": "Partner name 08", "tier": 3},
                      {"name": "Partner name 09", "tier": 3}]},
        {"name": "Kind four, longer", "line": LONG_LINE,
         "partners": [{"name": "Partner name 10", "tier": 1}, {"name": "Partner name 11", "tier": 2},
                      {"name": "Partner name 12", "tier": 3}]},
    ],
    close="What it means | three partners hold the core ring, and the whole deal turns on keeping partner 04 inside it while the wider ring grows.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Reading line 100 on one line. Company 14. Partner name 15. Kind name 20,
kind line 64 over two lines.
Tier name 12, tier line 30. Closing line 150 over two lines, with 'Lead words | rest' to bold the lead.
How to read it. The company is the navy disc at the centre. Each tier is one flat orbit round it: tier 1 is the nearest
and the heaviest line, and each tier is named on its own orbit on the left. Each kind is one pale sector of the orbits,
cut apart by thin white gaps: four kinds take the quarters (top left, top right, bottom left, bottom right, in that
order), three kinds take sectors of 120 degrees (upper left, right, bottom, named at the top left, top right and bottom left). Each kind's name, count and line sit at
the rim of its sector. A partner sits on its tier's orbit in its kind's sector, filled by tier. Give each partner its
'tier' (1 is the closest). 2 or 3 tiers, 3 or 4 kinds, 6 to 14 partners.
Room: at most 1 partner per kind on the inner orbit and 2 or 3 per kind on each outer orbit. A partner that would touch
another slides along its orbit to the nearest free spot, and the build prints a FIT line when there is none.
Set 'lit': true on the one partner the page is about: its capsule is filled in the accent colour, with its name
in white 14 pt bold. Light one only.
The partner counts are made from the partners: never type them."""

# ---------------------------------------------------------------- grid, inches
ACC = RED
CX, CY = 6.70, 3.58                        # the company disc at the centre of the orbits
DISC_R = 0.86
RX = [2.10, 3.45, 4.80]                    # orbit radii, nearest first (3 tiers)
RY = [1.04, 1.50, 1.94]
RING_W = [2.5, 1.5, 1.0]                   # the closer the tie, the heavier the line
CAP_H, LIT_H = 0.32, 0.38                  # a capsule; the lit one is set at 14 pt bold, white on the accent
FILLS = [(NAVY, WHITE, None), (MID, WHITE, None), (WHITE, INK, MID)]
TIER_W = 1.36                              # a tier label sits on its orbit where the orbit crosses the left axis
LABEL_W = 2.62                             # a kind label at the rim of its sector
WX, WY = 0.30, 0.14                        # the sectors reach this far past the outer orbit
GUTTER = 0.10                              # white gap between two sectors
TINT = PALEST
RULE_Y, CLOSE_Y, CLOSE_H = 6.04, 6.10, 0.62


def radii(n):
    """Orbit radii for 2 or 3 tiers: two tiers use the inner and the outer orbit."""
    idx = [0, 2] if n == 2 else [0, 1, 2]
    return [(RX[i], RY[i], RING_W[i], FILLS[i]) for i in idx]


def at(rx, ry, a):
    """Point on an orbit; a in degrees, 0 is the far right and the angle runs clockwise on the page."""
    return CX + rx * math.cos(math.radians(a)), CY + ry * math.sin(math.radians(a))


def arc_len(rx, ry, a0, a1, n=48):
    pts = [at(rx, ry, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    cum = [0.0]
    for i in range(n):
        cum.append(cum[-1] + math.dist(pts[i], pts[i + 1]))
    return pts, cum


def sectors(k):
    """(start, end, label place) per kind. Four kinds take the quarters; three take sectors of 120 degrees."""
    if k == 4:
        return [(180, 270, "tl"), (270, 360, "tr"), (90, 180, "bl"), (0, 90, "br")]
    return [(180, 300, "tl"), (300, 420, "tr"), (60, 180, "bl")]   # a gap on the left keeps the tier names on white


# ---------------------------------------------------------------- parts of the page
def on_gap(c):
    """True when the left axis is a gap between two sectors, so the tier names sit on white."""
    return any(a % 360 == 180 for a0, a1, _ in sectors(len(c["kinds"])) for a in (a0, a1))


def sector_pts(a0, a1, rx, ry):
    """One sector of the outer ellipse, with both straight edges moved in by half the gap, so every gap is parallel."""
    e0, e1 = at(1, 1, a0), at(1, 1, a1)                 # the edges run from the centre through the orbit points
    d0 = (at(rx, ry, a0)[0] - CX, at(rx, ry, a0)[1] - CY)
    d1 = (at(rx, ry, a1)[0] - CX, at(rx, ry, a1)[1] - CY)

    def side(d, q):                                     # signed distance of point q from the edge line along d
        m = math.hypot(*d)
        return ((q[0] - CX) * d[1] - (q[1] - CY) * d[0]) / m

    pts = []
    for j in range(241):
        q = at(rx, ry, a0 + (a1 - a0) * j / 240)
        if abs(side(d0, q)) >= GUTTER / 2 and abs(side(d1, q)) >= GUTTER / 2:
            pts.append(q)
    u0 = (d0[0] / math.hypot(*d0), d0[1] / math.hypot(*d0))
    u1 = (d1[0] / math.hypot(*d1), d1[1] / math.hypot(*d1))
    bis = (u0[0] + u1[0], u0[1] + u1[1])
    bm = math.hypot(*bis) or 1.0
    cross = abs(u0[0] * u1[1] - u0[1] * u1[0])
    sin_half = math.sqrt(max((1 - (u0[0] * u1[0] + u0[1] * u1[1])) / 2, 1e-6))
    off = GUTTER / 2 / sin_half if cross > 1e-6 or sin_half > 0.5 else GUTTER / 2
    apex = (CX + bis[0] / bm * off, CY + bis[1] / bm * off)
    return [apex] + pts


def orbits(s, c, rings):
    """The kinds as pale sectors cut apart by white gaps, then the orbits over them, broken where a tier is named."""
    rx, ry = rings[-1][0] + WX, rings[-1][1] + WY
    for i, (a0, a1, _) in enumerate(sectors(len(c["kinds"]))):
        poly(s, sector_pts(a0, a1, rx, ry), TINT, f"Kind {i + 1} sector")
    boxes = tier_boxes(c, rings)
    for t, (rx, ry, w, _) in enumerate(rings):
        x0, y0, x1, y1, _ = boxes[t]
        keep = [a for a in range(0, 361, 2)
                if not (x0 - 0.04 < at(rx, ry, a)[0] < x1 + 0.04 and y0 - 0.04 < at(rx, ry, a)[1] < y1 + 0.04)]
        start = next((i for i in range(len(keep)) if keep[i] > 180), 0)
        arc = keep[start:] + [a + 360 for a in keep[:start] if a + 360 <= keep[start] + 360]
        pts = [at(rx, ry, a) for a in arc]
        curve(s, pts, f"Orbit {t + 1}", color=NAVY if t == 0 else MID, w=w, head=False)


def tier_labels(s, c, rings):
    """Each tier is named on its own orbit, where the orbit crosses the left axis, so the scale reads outward."""
    for t, (tier, (rx, ry, _, _)) in enumerate(zip(c["tiers"], rings)):
        text = f"{tier['name']}: | {tier['line']}"
        h = lines_needed(plain(text), 12, False, TIER_W - 0.12) * 0.20 + 0.14
        tb = box(s, CX - rx - TIER_W / 2, CY - h / 2, TIER_W, h, fill=WHITE if on_gap(c) else None,
                 paras=[(plain(text), 1, False)], pt=12, color=INK, floor=12, inset=0.05)
        named(tb, f"Tier {t + 1} label")
        bold_leads(tb, [text])
        for para in tb.text_frame.paragraphs:
            for r in para.runs:
                if r.font.bold:
                    r.font.color.rgb = __import__("kit").rgb(NAVY)


def disc(s, c, n):
    named(box(s, CX - DISC_R, CY - DISC_R, 2 * DISC_R, 2 * DISC_R, fill=NAVY, kind=MSO_SHAPE.OVAL), "Company disc")
    write(s, CX - DISC_R + 0.06, CY - 0.38, 2 * DISC_R - 0.12, 0.36, [(c["centre"], 1, True)], "Company name", pt=16,
          color=WHITE, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    write(s, CX - DISC_R + 0.08, CY - 0.02, 2 * DISC_R - 0.16, 0.30, [(f"{n} {c['count_word']}", 1, False)],
          "Company partner count", pt=12, color=WHITE, anchor=MIDDLE, align=PP_ALIGN.CENTER)


def wrap(text, width):
    """The lines a text breaks into at 12 pt in this width, as the fit measure breaks them."""
    out, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if _width(t, 12, False) <= width:
            cur = t
        else:
            out.append(cur)
            cur = w
    return out + [cur]


def kind_label(s, c, kd, i, place, rings):
    """A kind's name, its count and its line at the rim of its own sector, aligned towards the sector."""
    n = f"Kind {i + 1}"
    k = len(kd["partners"])
    count = f"{k}"
    word = f" {c['count_word']}"
    nw, cw, ww = _width(kd["name"], 16, True) + 0.08, _width(count, 16, True) + 0.04, _width(word, 12, False) + 0.08
    rx, ry = rings[-1][0] + WX, rings[-1][1] + WY
    lh = lines_needed(kd["line"], 12, False, LABEL_W - 0.02) * 0.20 + 0.08
    h = 0.38 + lh
    left = place[1] == "l"
    mid = 225 if place == "tl" else 315 if place == "tr" else 135 if place == "bl" else 45
    ax, ay = at(rx, ry, mid)
    x1 = min(ax - 0.04, L + LABEL_W) if left else None
    x = max(L, x1 - LABEL_W) if left else min(ax + 0.04, R_ - LABEL_W)
    y = max(1.14, ay - h) if place[0] == "t" else min(ay, RULE_Y - 0.10 - h)
    align = PP_ALIGN.RIGHT if left else PP_ALIGN.LEFT
    head_w = nw + 0.10 + cw + ww
    hx = x + LABEL_W - head_w if left else x
    write(s, hx, y, nw, 0.36, [(kd["name"], 1, True)], n + " name", pt=16, color=NAVY, anchor=MIDDLE)
    write(s, hx + nw + 0.10, y, cw, 0.36, [(count, 1, True)], n + " count", pt=16, color=NAVY, anchor=MIDDLE)
    write(s, hx + nw + 0.10 + cw, y + 0.03, ww, 0.30, [(word, 1, False)], n + " count word", pt=12, color=MID,
          anchor=MIDDLE)
    write(s, x, y + 0.38, LABEL_W, lh, [(kd["line"], 1, False)], n + " line", pt=12, color=INK, align=align)
    line_w = max(_width(t, 12, False) for t in wrap(kd["line"], LABEL_W - 0.02)) + 0.06
    lx = x + LABEL_W - line_w if left else x
    return (min(lx, hx), y, max(lx + line_w, hx + head_w), y + h, kd["name"])


def hits(p, q, mx=0.06, my=0.05):
    if q[4] == "the company disc":                       # the disc is round: test the capsule against the circle
        nx, ny = min(max(CX, p[0]), p[2]), min(max(CY, p[1]), p[3])
        return math.hypot(nx - CX, ny - CY) < DISC_R + max(mx, my)
    return p[0] < q[2] + mx and q[0] < p[2] + mx and p[1] < q[3] + my and q[1] < p[3] + my


def tier_boxes(c, rings):
    out = []
    for tier, (rx, ry, _, _) in zip(c["tiers"], rings):
        h = lines_needed(plain(f"{tier['name']}: | {tier['line']}"), 12, False, TIER_W - 0.12) * 0.20 + 0.14
        out.append((CX - rx - TIER_W / 2, CY - h / 2, CX - rx + TIER_W / 2, CY + h / 2, tier["name"]))
    return out


def capsules(s, c, rings):
    """Place every partner on its orbit inside its sector. Each starts at equal steps along the arc; if that spot would
    touch a partner already placed, a corner label or a tier label, it slides along the arc to the nearest free spot."""
    secs = sectors(len(c["kinds"]))
    blocks = [kind_label(s, c, kd, i, sec[2], rings) for i, (kd, sec) in enumerate(zip(c["kinds"], secs))]
    blocks.append(reading_box(c, rings))
    blocks += tier_boxes(c, rings)
    blocks.append((CX - DISC_R, CY - DISC_R, CX + DISC_R, CY + DISC_R, "the company disc"))
    placed, todo = [], []
    for t in range(len(rings)):                        # inner orbits first: they have the least room
        for kd, (a0, a1, _) in zip(c["kinds"], secs):
            ps = [p for p in kd["partners"] if p["tier"] == t + 1]
            for j, p in enumerate(ps):
                todo.append((t, a0, a1, (j + 1) / (len(ps) + 1), p))
    spots = {}
    for t, a0, a1, f, p in todo:
        rx, ry = rings[t][0], rings[t][1]
        pts, cum = arc_len(rx, ry, a0, a1, n=96)
        lit = p.get("lit", False)
        w = _width(p["name"], 14 if lit else 12, lit) + 0.30
        ch = LIT_H if lit else CAP_H
        if p.get("tier") not in range(1, len(rings) + 1):
            STATE["warn"].append(f"FIT slide {STATE['slide']}: {p['name']} has tier {p.get('tier')}, not 1 to {len(rings)}")
        best = None
        for step in sorted(range(-20, 21), key=abs):
            g = f + step * 0.02
            if not 0.06 <= g <= 0.94:
                continue
            m = min(range(len(cum)), key=lambda q: abs(cum[q] - cum[-1] * g))
            x, y = pts[m]
            r = (x - w / 2, y - ch / 2, x + w / 2, y + ch / 2, p["name"])
            if not any(hits(r, q) for q in placed) and not any(hits(r, q, 0.08, 0.06) for q in blocks):
                best = r
                break
        if best is None:
            m = min(range(len(cum)), key=lambda q: abs(cum[q] - cum[-1] * f))
            x, y = pts[m]
            best = (x - w / 2, y - ch / 2, x + w / 2, y + ch / 2, p["name"])
            STATE["warn"].append(f"FIT slide {STATE['slide']}: no free spot for {p['name']} on its orbit "
                                 "(fewer partners there, or shorter names or kind lines)")
        placed.append(best)
        spots[id(p)] = (t, best)
    n = 0
    for kd in c["kinds"]:                              # draw in reading order, kind by kind, inner orbit first
        for t in range(len(rings)):
            for p in [p for p in kd["partners"] if p["tier"] == t + 1]:
                n += 1
                _, (x0, y0, x1, y1, _) = spots[id(p)]
                fill, ink, edge = rings[t][3]
                lit = p.get("lit", False)
                named(box(s, x0, y0, x1 - x0, y1 - y0, fill=ACC if lit else fill, line=None if lit else edge,
                          lw=1.0, kind=MSO_SHAPE.ROUNDED_RECTANGLE, paras=[(p["name"], 1, lit)],
                          pt=14 if lit else 12, color=WHITE if lit else ink, floor=14 if lit else 12, inset=0.04),
                      f"Partner {n} capsule")
    return n


def reading_box(c, rings):
    """The reading line, above the orbits."""
    ry = rings[-1][1] + WY
    w = min(_width(c["reading"], 12, False) + 0.20, R_ - L - 2 * LABEL_W - 0.40)
    y = 1.16
    return (CX - w / 2, y, CX + w / 2, y + 0.28, "the reading line")


def draw(slide, c):
    rings = radii(len(c["tiers"]))
    if len(c["kinds"]) not in (3, 4):
        STATE["warn"].append(f"FIT slide {STATE['slide']}: this form takes 3 or 4 kinds, not {len(c['kinds'])}")
        c = dict(c, kinds=c["kinds"][:4] if len(c["kinds"]) > 4 else c["kinds"])
    x0, y0, x1, _, _ = reading_box(c, rings)
    if lines_needed(c["reading"], 12, False, x1 - x0 - 0.02) > 1:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the reading line needs more than one line")
    orbits(slide, c, rings)
    write(slide, x0, y0, x1 - x0, 0.28, [(c["reading"], 1, False)], "Reading line", pt=12, color=MID,
          align=PP_ALIGN.CENTER, anchor=MIDDLE)
    n = capsules(slide, c, rings)
    tier_labels(slide, c, rings)
    disc(slide, c, n)
    rule(slide, L, RULE_Y, R_, RULE_Y, "Closing rule", color=MID, w=1.0)
    tb = write(slide, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=16, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])
    tidy_footer(slide)


if __name__ == "__main__":
    make("ecosystem_orbit", draw, CONTENT, "ecosystem_orbit.pptx", NOTES)
    make("ecosystem_orbit", draw, ALT, "ecosystem_orbit_alt.pptx", NOTES)
    make("ecosystem_orbit", draw, STRESS, "ecosystem_orbit_stress.pptx", NOTES)
