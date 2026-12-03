"""Blank design template: flows between two columns of regions. Regions where the flow starts stand as navy bars on the
left and regions where it lands on the right, each as tall as its total. Ribbons as thick as each flow run between them
in one pale tone, see through with a thin white edge so crossings stay traceable, and the one route the story is about
is lit, with its value on a tag. Each ribbon's value sits where it leaves its region, or where it lands when the start is
crowded. On the right, the lit route's share as the display figure, the share of the largest routes, and three points.
Every number on the page comes from the flow sizes: region totals, flow values, the tag and both shares.
All words live in CONTENT; draw() holds layout only. Takes 2 to 5 regions a side and up to 12 flows.
Uses qkit.py from the skill's tool/kits folder. All editable PowerPoint, no pictures."""
import re

from qkit import (INK, L, MID, MIDDLE, NAVY, PALE, PP_ALIGN, R_, RED, WHITE, bold_leads, box, make, named, plain, poly,
                  rule, tidy_footer, write)
from kit import MSO_SHAPE, Pt, _width, lines_needed, rgb  # noqa: E402  qkit puts the tool folder on the path
from pptx.oxml.ns import qn  # noqa: E402

# ---------------------------------------------------------------- words
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "money": "Rs {} Cr",                          # how an amount prints; every number comes from a size
    "heads": ["Where it starts", "Where it lands"],
    "left": [{"name": "Region one"}, {"name": "Region two"}, {"name": "Region three"}, {"name": "Region four"}],
    "right": [{"name": "Region A"}, {"name": "Region B"}, {"name": "Region C"}, {"name": "Region D"}],
    "flows": [                                    # from and to count from 1, top down; size in the money unit
        {"from": 1, "to": 1, "size": 220}, {"from": 1, "to": 2, "size": 140, "lit": True},
        {"from": 1, "to": 4, "size": 60}, {"from": 2, "to": 2, "size": 90},
        {"from": 2, "to": 3, "size": 120}, {"from": 3, "to": 1, "size": 70},
        {"from": 3, "to": 3, "size": 50}, {"from": 3, "to": 4, "size": 80},
        {"from": 4, "to": 2, "size": 60}, {"from": 4, "to": 4, "size": 110},
    ],
    "unit": "Rs Cr a year, each ribbon as wide as its flow",
    "unlabelled": "{} thin flows too small to carry a figure",
    "hero": {"line": "of all the money moved runs on the lit route",
             "top": 3, "top_line": "{}% runs on the {} largest of {} routes"},
    "points": ["First point | short line on the route that carries the most and why",
               "Second point | short line on the region that gives more than it gets",
               "Third point | short line on the flow that grew fastest and what drives it"],
    "close": "What it means | one sentence on where the flows run, with XX% and Rs XX Cr as the key numbers.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    left=[{"name": "Region one"}, {"name": "Region two"}],
    right=[{"name": "Region A"}, {"name": "Region B"}, {"name": "Region C"}],
    flows=[{"from": 1, "to": 1, "size": 200}, {"from": 1, "to": 2, "size": 160, "lit": True},
           {"from": 1, "to": 3, "size": 80}, {"from": 2, "to": 1, "size": 60},
           {"from": 2, "to": 3, "size": 140}],
)
ALT2 = dict(
    CONTENT,
    left=CONTENT["left"] + [{"name": "Region five"}],
    right=CONTENT["right"] + [{"name": "Region E"}],
    flows=CONTENT["flows"] + [{"from": 5, "to": 5, "size": 60}, {"from": 5, "to": 1, "size": 40}],
)

STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
    heads=["Where it all starts", "Where it all lands"],
    left=[{"name": "Region one, long"}, {"name": "Region two, long"}, {"name": "Region three, XX"}, {"name": "Region four, long"}],
    right=[{"name": "Region A, longer"}, {"name": "Region B, longer"}, {"name": "Region C, longer"}, {"name": "Region D, longer"}],
    flows=[dict(f, size=f["size"] * 10 + 5) for f in CONTENT["flows"]] + [{"from": 2, "to": 4, "size": 150},
                                                                          {"from": 4, "to": 3, "size": 120}],
    unit="Rs Cr a year, average of the last three years",
    hero={"line": "of all the money moved runs on the lit route, a longer line",
          "top": 3, "top_line": "{}% of the money runs on the {} largest of all {} routes"},
    points=["First point | a longer line on the route that carries the most and why",
            "Second point | a longer line on the region that gives more than it gets",
            "Third point | a longer line on the flow that grew fastest and its driver"],
    close="What it means | one longer sentence on where the flows run, with XX.X% and Rs X,XXX Cr as the key numbers.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Column head 24. Region name 18; its total prints under it. Unit line 50.
Unlabelled note 50 with {} for the count. Display line 70; top line 60 with {} for the share, the count and all routes.
Each point 80 over three lines. Closing line 120.
Counts. Regions 2 to 5 a side, top down. Flows up to 12; from and to count the regions from 1 at the top.
Numbers. Type only each flow's size, as a plain number in the unit set by money (for example "Rs {} Cr"). The page works
out the rest: each region's total (the sum of its flows), every flow's value, the tag on the lit route, the lit route's
share of all flows and the share of the largest routes. A typed region "value", flow "value" or hero "figure" with
digits is checked and prints a FIT line when it differs.
A flow's value prints where it leaves its region, or where it lands when the start is crowded. A flow too thin for its
figure at both ends prints none, and a line under the ribbons says how many.
Light one flow with "lit": true; its value goes on the tag. It is the only accent on the page.
Order the regions so the biggest flows run across, not over each other: the page then reads cleanly.
Start from the alt file for other counts: slide 2 has 2 and 3 regions, slide 3 has 5 and 5."""

# ---------------------------------------------------------------- grid, inches
HEAD_PT, NAME_PT, HERO_PT, BODY_PT = 14, 14, 48, 12
LX, LW = L, 2.10                         # left names, right aligned
LN, NODE_W = LX + LW + 0.20, 0.22        # left bars
RN = 7.62                                # right bars
RX = RN + NODE_W + 0.20                  # right names
RW = 2.06
PX = 10.46                               # right column
PW = R_ - PX
Y0, Y1 = 1.82, 5.88
GAP = 0.16
ALPHA = 60                               # ribbons are see through, so crossings stay traceable
LAB_H, LAB_MIN = 0.27, 0.16              # a flow value's line height, and the thinnest ribbon that carries one
CLOSE_RULE, CLOSE_Y, CLOSE_H = 6.22, 6.27, 0.32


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
        warn(f"{label} is typed as {text} but the flows give {fmt(round(value, 1))}")

def prepare(c):
    """Every number from the flow sizes: region totals, flow values, the tag and both shares."""
    c = dict(c)
    money = lambda v: c["money"].format(fmt(v)).replace("Rs ", "Rs\u00a0").replace(" Cr", "\u00a0Cr")
    fl = c["flows"]
    nl, nr = len(c["left"]), len(c["right"])
    for f in fl:
        if not (1 <= f["from"] <= nl and 1 <= f["to"] <= nr):
            warn(f"the flow {f['from']} to {f['to']} names a region that is not there")
        typed(f"the flow {f['from']} to {f['to']}", f.get("value"), f["size"])
    c["flows"] = [dict(f, value=fmt(f["size"])) for f in fl]
    for side, key, n in (("left", "from", nl), ("right", "to", nr)):
        regs = []
        for i, r in enumerate(c[side]):
            tot = sum(f["size"] for f in fl if f[key] == i + 1)
            typed(f"the region '{r['name']}'", r.get("value"), tot)
            regs.append(dict(r, value=money(tot)))
        c[side] = regs
    total = sum(f["size"] for f in fl)
    lit = [f for f in fl if f.get("lit")]
    if len(lit) != 1:
        warn("light exactly one flow")
    h = dict(c["hero"])
    if lit and total > 0:
        share = 100 * lit[0]["size"] / total
        typed("the display figure", h.get("figure"), share, 0.05)
        typed("the tag", c.get("tag"), lit[0]["size"])
        h["figure"] = fmt(round(share, 1)) + "%"
        c["tag"] = money(lit[0]["size"])
    n = min(h.get("top", 3), len(fl))
    top = sum(sorted((f["size"] for f in fl), reverse=True)[:n])
    if "{}" not in h["top_line"] and total:
        typed("the top line", h["top_line"], 100 * top / total, 0.05)
    h["top_line"] = h["top_line"].format(fmt(round(100 * top / total, 1)) if total else "0", n, len(fl))
    c["hero"] = h
    return c


def th(rows, w):
    return 0.05 + sum(lines_needed(t, pt, b, w) * pt * 1.2 / 72 + 0.03 for t, pt, b in rows)


def see_through(sh, pct):
    """Let the shapes under a ribbon show through it."""
    clr = sh._element.spPr.find(qn("a:solidFill")).find(qn("a:srgbClr"))
    a = clr.makeelement(qn("a:alpha"), {"val": str(pct * 1000)})
    clr.append(a)
    return sh


def band(s, x0, a0, a1, x1, b0, b1, name, fill, line=None, lw=1.0):
    """A ribbon from (x0, a0 to a1) to (x1, b0 to b1): flat where it leaves and lands, an S between."""
    n = 30
    top, bot = [], []
    for i in range(n + 1):
        t = i / n
        k = t * t * (3 - 2 * t)
        x = x0 + (x1 - x0) * t
        top.append((x, a0 + (b0 - a0) * k))
        bot.append((x, a1 + (b1 - a1) * k))
    return poly(s, top + bot[::-1], fill, name, line=line, lw=lw)


def scale(*sides):
    """One scale for both sides: the side with more regions (more gaps) sets it."""
    return min((Y1 - Y0 - GAP * (len(v) - 1)) / sum(v) for v in sides)


def nodes(sizes, k):
    """Bars down one side, each as tall as its total; the gaps share out what is left, so both sides fill the height."""
    n = len(sizes)
    gap = (Y1 - Y0 - sum(sizes) * k) / (n - 1) if n > 1 else 0
    y, out = Y0, []
    for v in sizes:
        out.append((y, v * k))
        y += v * k + gap
    return out


def place(bars, hs):
    gap = 0.06
    ys = []
    for (y, h), lh in zip(bars, hs):
        want = max(y + h / 2 - lh / 2, Y0 - 0.06)
        if ys:
            want = max(want, ys[-1][0] + ys[-1][1] + gap)
        ys.append([want, lh])
    over = ys[-1][0] + ys[-1][1] - (Y1 + 0.06)
    if over > 0:
        ys[-1][0] -= over
        for i in range(len(ys) - 2, -1, -1):
            ys[i][0] = min(ys[i][0], ys[i + 1][0] - gap - ys[i][1])
    if ys[0][0] < Y0 - 0.12:
        warn("the region names need more height than the bars have")
    return [y for y, _ in ys]


def side_names(s, regions, bars, left):
    x, w = (LX, LW) if left else (RX, RW)
    rows = [[(r["name"], NAME_PT, True), (r["value"], NAME_PT, False)] for r in regions]
    hs = [th(r, w) for r in rows]
    ys = place(bars, hs)
    for i, (r, (by, bh), y, h) in enumerate(zip(regions, bars, ys, hs)):
        nm = f"{'Start' if left else 'End'} region {i + 1}"
        write(s, x, y, w, h, [(r["name"], 1, True, NAVY), (r["value"], 1, False, NAVY)], nm + " name", pt=NAME_PT, color=NAVY,
              align=PP_ALIGN.RIGHT if left else PP_ALIGN.LEFT)
        cy, ly = by + bh / 2, y + h / 2
        if abs(cy - ly) > 0.06:                    # the name had to step away from its bar: a short leader finds it
            xa, xb = (LN - 0.03, x + w + 0.03) if left else (RN + NODE_W + 0.03, x - 0.03)
            rule(s, xa, cy, xb, ly, nm + " leader", color=MID, w=0.75)


def draw(slide, c):
    s = slide
    c = prepare(c)
    fl = c["flows"]
    nl, nr = len(c["left"]), len(c["right"])
    out_sz = [sum(f["size"] for f in fl if f["from"] == i + 1) for i in range(nl)]
    in_sz = [sum(f["size"] for f in fl if f["to"] == j + 1) for j in range(nr)]
    if min(out_sz + in_sz) <= 0:
        warn("every region needs at least one flow")
    k = scale(out_sz, in_sz)
    lb, rb = nodes(out_sz, k), nodes(in_sz, k)
    # each flow's place on its start bar (ordered by where it lands) and on its end bar (ordered by where it starts)
    lo = {i: lb[i][0] for i in range(nl)}
    ro = {j: rb[j][0] for j in range(nr)}
    spans = {}
    for f in sorted(fl, key=lambda f: (f["from"], f["to"])):
        t = f["size"] * k
        spans[id(f)] = [lo[f["from"] - 1], None, t]
        lo[f["from"] - 1] += t
    for f in sorted(fl, key=lambda f: (f["to"], f["from"])):
        spans[id(f)][1] = ro[f["to"] - 1]
        ro[f["to"] - 1] += f["size"] * k
    # heads and unit
    for txt, x, w, al, nm in ((c["heads"][0], LX, LW + 0.42, PP_ALIGN.RIGHT, "Start head"),
                              (c["heads"][1], RN, RW + 0.42, PP_ALIGN.LEFT, "End head")):
        write(s, x, Y0 - 0.56, w, 0.32, [(txt, 1, False)], nm, pt=HEAD_PT, color=NAVY, anchor=MIDDLE, align=al)
    write(s, LN + NODE_W + 0.12, Y0 - 0.56, RN - LN - NODE_W - 0.30, 0.32, [(c["unit"], 1, False)], "Unit line", pt=BODY_PT,
          color=MID, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    # ribbons: pale ones first, the lit one last so it lies on top
    order = sorted(fl, key=lambda f: bool(f.get("lit")))
    lit = None
    for f in order:
        a, b, t = spans[id(f)]
        nm = f"Flow {f['from']} to {f['to']}"
        sh = band(s, LN + NODE_W, a, a + t, RN, b, b + t, nm + " ribbon", RED if f.get("lit") else PALE, line=WHITE, lw=0.75)
        see_through(sh, 92 if f.get("lit") else ALPHA)
        if f.get("lit"):
            lit = (a, b, t)
    # each value where its ribbon leaves its region; if that end is crowded, where it lands; else it is counted
    taken = {"start": [], "end": []}
    for f in fl:                                     # no value may sit over the lit ribbon
        if f.get("lit"):
            a, b, t = spans[id(f)]
            taken["start"].append((a, a + t))
            taken["end"].append((b, b + t))
    bare = 0
    for f in sorted(fl, key=lambda f: -f["size"]):
        if f.get("lit"):
            continue                                 # the lit value is on the tag
        a, b, t = spans[id(f)]
        done = False
        for end, y, x, al in (("start", a, LN + NODE_W + 0.08, PP_ALIGN.LEFT), ("end", b, RN - 0.98, PP_ALIGN.RIGHT)):
            cy = y + t / 2
            lo, hi = cy - LAB_H / 2, cy + LAB_H / 2
            if t < LAB_MIN or any(lo < q1 + 0.02 and hi > q0 - 0.02 for q0, q1 in taken[end]):
                continue
            taken[end].append((lo, hi))
            write(s, x, lo, 0.9, LAB_H, [(f["value"], 1, False)], f"Flow {f['from']} to {f['to']} value", pt=BODY_PT,
                  color=NAVY, anchor=MIDDLE, align=al)
            done = True
            break
        bare += not done
    if bare:
        write(s, LN + NODE_W + 0.12, Y1 + 0.04, RN - LN - NODE_W - 0.24, 0.28, [(c["unlabelled"].format(bare), 1, False)],
              "Unlabelled flows note", pt=BODY_PT, color=MID, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    # bars over the ribbon ends
    for i, (y, h) in enumerate(lb):
        named(box(s, LN, y, NODE_W, h, fill=NAVY), f"Start region {i + 1} bar")
    for j, (y, h) in enumerate(rb):
        named(box(s, RN, y, NODE_W, h, fill=NAVY), f"End region {j + 1} bar")
    side_names(s, c["left"], lb, True)
    side_names(s, c["right"], rb, False)
    # the tag on the lit route, at its middle
    if lit:
        a, b, t = lit
        mx = (LN + NODE_W + RN) / 2
        my = (a + b) / 2 + t / 2
        tw = _width(c["tag"], NAME_PT, True) + 0.34
        named(box(s, mx - tw / 2, my - 0.18, tw, 0.36, fill=WHITE, line=RED, lw=1.5, paras=[(c["tag"], 1, True)], pt=NAME_PT,
                  color=NAVY, floor=NAME_PT, kind=MSO_SHAPE.ROUNDED_RECTANGLE, inset=0.03), "Lit route tag")
    side(s, c)
    close(s, c)
    tidy_footer(s)


def side(s, c):
    h = c["hero"]
    rule(s, PX - 0.22, Y0 - 0.56, PX - 0.22, Y1 + 0.06, "Side column rule", color=PALE, w=1.0)
    y = Y0 - 0.60
    rows = [(h["figure"], HERO_PT, True), (h["line"], NAME_PT, False)]
    hh = th(rows, PW)
    write(s, PX, y, PW, hh, [(h["figure"], HERO_PT / BODY_PT, True, NAVY), (h["line"], NAME_PT / BODY_PT, False, NAVY)],
          "Display figure", pt=BODY_PT, color=NAVY)
    y += hh + 0.06
    tl = th([(h["top_line"], BODY_PT, False)], PW)
    write(s, PX, y, PW, tl, [(h["top_line"], 1, False)], "Top routes line", pt=BODY_PT, color=MID)
    y += tl + 0.16
    rule(s, PX, y, PX + 1.0, y, "Points rule", color=NAVY, w=1.25)
    y += 0.10
    pts = c["points"]
    ph = th([(plain(p), BODY_PT, False) for p in pts], PW)
    room = Y1 + 0.06 - y
    if ph + 0.05 * len(pts) > room:
        warn("the points run past the foot of the column")
    gap = min(max((room - ph) / max(len(pts) - 1, 1), 0.07), 0.30)   # the points share the column down to the foot
    tb = write(s, PX, y, PW, room, [(plain(p), 1, False) for p in pts], "Points", pt=BODY_PT, color=INK)
    for p in tb.text_frame.paragraphs:
        p.space_after = Pt(gap * 72)
    bold_leads(tb, pts)


def close(s, c):
    rule(s, L, CLOSE_RULE, R_, CLOSE_RULE, "Closing rule", color=PALE, w=0.75)
    tb = write(s, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=NAME_PT, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])


if __name__ == "__main__":
    make("region_flows", draw, CONTENT, "region_flows.pptx", NOTES)
    make("region_flows", draw, [ALT, ALT2], "region_flows_alt.pptx", NOTES)
    make("region_flows", draw, STRESS, "region_flows_stress.pptx", NOTES)
