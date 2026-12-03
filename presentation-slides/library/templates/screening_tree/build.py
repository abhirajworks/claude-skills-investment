"""Blank design template: screening tree. A long list enters on the left as a band whose thickness is to scale of its count. At
each test the names that fail peel off the bottom of the band and turn down to a label that gives how many went out and why;
the band that goes on is thinner. Above each split, the test and the count left. The short list leaves the band on the right in
the one bright colour, with its count as the hero and its names listed under it. Every count that goes out, every share kept
and the hero are worked out from the counts left, never typed. A closing line sits under a rule at the foot. All words live in
CONTENT; draw() holds layout only. Works for 3 to 5 tests and a short list of 2 to 12 names. Needs qkit.py."""
import re
from qkit import (BODY_PT, BOTTOM, HERO_PT, INK, L, MIDDLE, NAVY, PP_ALIGN, R_, TOP,
                  bold_leads, box, group, lead_run, make, named, plain, poly, rule, tidy_footer, write, arc_pts)
from kit import RED, STATE, _width, lines_needed  # noqa: E402

GREY = "A7B4BF"
PALE = "D5DCE2"
SOFT = "56636D"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "read": "Read left to right. Each test drops the names that fail it, and the band is drawn to scale of the count left",
    "start": {"label": "Long list", "count": 400, "line": "short line on where the long list comes from"},
    "tests": [
        {"name": "Test one", "left": 220, "why": "Short reason the dropped names failed this test"},
        {"name": "Test two", "left": 120, "why": "Short reason the dropped names failed this test"},
        {"name": "Test three", "left": 45, "why": "Short reason the dropped names failed this test"},
        {"name": "Test four", "left": 8, "why": "Short reason the dropped names failed this test"},
    ],
    "words": {"out": "out", "none": "none out", "left": "left", "of": "of the long list", "hero": "on the short list",
              "zoom": "After test {k} the band is drawn {z} times thicker, from the break mark, so the later tests can be read"},
    "names": ["Name one", "Name two", "Name three", "Name four", "Name five", "Name six", "Name seven", "Name eight"],
    "close": "What it means | Closing line says which test cut the most and what the short list should be checked for next",
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           tests=CONTENT["tests"][:3], start=dict(CONTENT["start"], count=150),
           names=["Name one", "Name two", "Name three", "Name four", "Name five", "Name six", "Name seven", "Name eight", "Name nine",
                  "Name ten", "Name eleven", "Name twelve"])
ALT["tests"] = [dict(ALT["tests"][0], left=90), dict(ALT["tests"][1], left=40), dict(ALT["tests"][2], left=12)]
ALT2 = dict(CONTENT, tests=CONTENT["tests"] + [{"name": "Test five", "left": 3, "why": "Short reason the dropped names failed this test"}],
            names=["Name one", "Name two", "Name three"])

STRESS = dict(ALT2, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              read="Read left to right. Each test drops the names that fail it, and the band is drawn to scale of the count left after it",
              start={"label": "A longer long list name", "count": 2400, "line": "a longer line on where the long list comes from"},
              tests=[{"name": "A longer test name here", "left": v, "why": "A longer reason the dropped names failed this test, up to the limit"}
                     for v in (2399, 210, 64, 64, 3)],
              names=["A longer name", "A longer name", "A longer name"],
              close="What it means for the deal | A longer closing line says which test cut the most and what the short list should be checked for next")

# a real case: a buy-side screen of Indian speciality chemical makers
CASE = dict(CONTENT, title="",
            read="Indian speciality chemical makers, screened in the order the fund's mandate sets",
            start={"label": "All makers", "count": 312, "line": "from MCA filings and the trade body list"},
            tests=[{"name": "Revenue Rs 100 to 600 Cr", "left": 118, "why": "too small to carry a plant team, or too big to buy"},
                   {"name": "EBITDA margin over 15%", "left": 41, "why": "commodity grades with thin margins"},
                   {"name": "Export share over 30%", "left": 17, "why": "sell mostly in India, so no global pricing"},
                   {"name": "Founder open to a sale", "left": 6, "why": "family has said no, or a rival is already in talks"}],
            names=["Arvi Polymers", "Deccan Fine Chem", "Kesar Additives", "Nilgiri Pigments", "Sagar Intermediates", "Vardhan Coatings"],
            close="")
# the case's title and closing line are worked out from its counts, never typed
_c = [CASE["start"]["count"]] + [t["left"] for t in CASE["tests"]]
_w = max(range(len(CASE["tests"])), key=lambda i: _c[i] - _c[i + 1])
CASE["title"] = (f"The mandate tests take {_c[0]} speciality chemical makers to a short list of {_c[-1]}")
CASE["close"] = (f"What it means | The size test cut the most, {_c[_w] - _c[_w + 1]} of {_c[_w]}, so the {_c[-1]} left are mid-sized, "
                 f"high-margin exporters, and each needs a plant visit before a first offer")
assert _w == 0, "the case close names the size test"

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Reading line 120. Start label 24, start line 50. Test name 26. Reason 70. Name 22.
Closing line 150, with the lead words before the bar in bold.
start count: the size of the long list. tests: 3 to 5, in the order they are run, each with left, the count that passes it.
The count that goes out at each test, the share of the long list kept and the hero are worked out from these, never typed. Give
the short list names, as many as the last count left (a FIT line says when they differ), 2 to 12. The band is to scale, with a
thin floor so a count of 1 still shows. When one test leaves under a fifth of the long list and more tests follow, the band
breaks after that test and is drawn a whole number of times thicker from the break mark, and the zoom words say so on the
reading line. A test that removes none draws no drop and says none out. Each test is one group, the short list is one group."""

X1 = L + 1.75                      # the first test
XE = 9.35                          # where the band ends
TH = 1.0                           # band thickness for the long list
FLOOR = 0.05                       # thinnest band drawn
RAD = 0.22                         # inner radius of a drop turning down


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.02) * pt * 1.2 / 72 + 0.08


def keep_units(t):
    """a figure keeps its unit and its currency on its own line: no-break spaces join them"""
    t = re.sub(r"\b(Rs|INR|USD) (?=\d)", lambda m: m.group(1) + "\u00a0", t)
    return re.sub(r"(?<=\d) (Cr|Mn|Bn|Lakh|crore|million|billion|bn|%)(?!\w)", lambda m: "\u00a0" + m.group(1), t)


def pct(a, b):
    v = 100 * a / b
    if a < b and v >= 99.5:                    # never round a cut away to 100%
        return "99.9%"
    return f"{v:.0f}%" if v >= 1 else f"{v:.1f}%"


def draw(s, c):
    st, ts, w = c["start"], c["tests"], c["words"]
    n = len(ts)
    counts = [st["count"]] + [t["left"] for t in ts]
    for i in range(1, n + 1):
        if counts[i] > counts[i - 1]:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: test {i} leaves more names than went into it; check the counts")
    final = counts[-1]
    if len(c["names"]) != final:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the short list has {final} names by the counts but {len(c['names'])} are listed")
    true = [TH * k / counts[0] for k in counts]
    zk, z = None, 1                                             # the test after which the band zooms, and by how much
    for i in range(n - 1):
        if 0 < true[i + 1] < 0.2:
            zk, z = i, max(2, round(0.5 / true[i + 1]))
            break
    thick = [max(FLOOR, true[j] * (z if zk is not None and j > zk else 1)) for j in range(n + 1)]
    read = c["read"] + (". " + w["zoom"].format(k=zk + 1, z=z) if zk is not None else "")
    gap = (XE - X1) / n
    xs = [X1 + gap * i for i in range(n)]                     # the splits
    gr = group(s, "Reading line")
    rh = tall(read, BODY_PT, R_ - L)
    write(gr, L, TOP, R_ - L, rh, [(read, 1, False)], "Reading line", color=SOFT)
    gf = group(s, "Closing")
    fh = tall(c["close"], BODY_PT, R_ - L)
    fy = BOTTOM - fh
    rule(gf, L, fy - 0.12, R_, fy - 0.12, "Closing rule", color=NAVY, w=1.0)
    tb = write(gf, L, fy, R_ - L, fh, [(plain(c["close"]), 1, False)], "Closing line", color=INK)
    bold_leads(tb, [c["close"]])
    lw = gap - 0.12                                             # label width over and under each split
    head = max(tall(keep_units(t["name"]), BODY_PT, lw - 0.15) for t in ts) + 0.28      # slack for a wider brand font
    head = max(head, tall(st["label"], BODY_PT, X1 - L - 0.1) + 0.28 + tall(st["line"], BODY_PT, X1 - L - 0.1))
    ty = TOP + rh + 0.3 + head                                 # top edge of the band
    # the long list: its label and count over the first stretch of band
    g0 = group(s, "Long list")
    sw = X1 - L - 0.1
    sh = tall(st["label"], BODY_PT, sw)
    sl = tall(st["line"], BODY_PT, sw)
    write(g0, L, ty - 0.06 - 0.28 - sh - sl, sw, sh, [(st["label"], 1, False)], "Long list label", color=NAVY)
    write(g0, L, ty - 0.06 - 0.28 - sl, sw, sl, [(st["line"], 1, False)], "Long list line", color=SOFT)
    write(g0, L, ty - 0.06 - 0.28, sw, 0.28, [(f"{counts[0]:,}", 1, True)], "Long list count", color=NAVY, anchor=MIDDLE)
    named(box(g0, L, ty, X1 - L, thick[0], fill=NAVY, line=None), "Long list band")
    if sh + sl > 1.1:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the long list label runs long; shorten it")
    dy = ty + max(TH, max(thick)) + RAD + 0.45                                  # where the drops end and their labels begin
    # the drops run down to fill the page: the labels end a little above the closing rule
    low = max(tall(t["why"], BODY_PT, lw - RAD - 0.1) for t in ts)
    dy = max(dy, fy - 0.45 - 0.32 - low)
    worst = max(range(n), key=lambda i: counts[i] - counts[i + 1])
    for i, t in enumerate(ts):
        g = group(s, f"Test {i + 1}")
        x = xs[i]
        a, b = thick[i], thick[i + 1]
        last = i == n - 1
        seg_end = XE if last else xs[i + 1]
        out = counts[i] - counts[i + 1]
        if i == zk:                               # the band breaks here: true scale up to the mark, zoomed after it
            b0 = max(FLOOR, true[i + 1])
            rr, cyy = RAD + (a - b0), ty + a + RAD
            hgt = cyy - (ty + b)
            xm = x + ((rr * rr - hgt * hgt) ** 0.5 if hgt < rr else 0) + 0.12
            if xm + 0.09 > seg_end - 0.3:
                STATE["warn"].append(f"FIT slide {STATE['slide']}: no room for the break after test {i + 1}; use fewer tests")
            named(box(g, x, ty, xm - x, b0, fill=NAVY, line=None), f"Test {i + 1} band on, true scale")
            named(box(g, xm + 0.09, ty, seg_end - xm - 0.09, b, fill=RED if last else NAVY, line=None), f"Test {i + 1} band on, zoomed")
            zl = f"{counts[i + 1]:,}"                 # the count again on the thick side, so the jump is not read as a rise
            zw = _width(zl, BODY_PT, True) + 0.1
            if seg_end - xm - 0.15 >= zw:
                write(g, xm + 0.13, ty + b + 0.03, zw, 0.28, [(zl, 1, True)], f"Test {i + 1} count after the break", color=NAVY,
                      anchor=MIDDLE)
            for k_, xb in enumerate((xm, xm + 0.09)):
                rule(g, xb - 0.04, ty + b + 0.07, xb + 0.04, ty - 0.07, f"Test {i + 1} break mark {k_ + 1}", color=GREY, w=1.0)
            b = b0
        else:
            named(box(g, x, ty, seg_end - x, b, fill=RED if last else NAVY, line=None), f"Test {i + 1} band on")
        # the test and the count left, over the split
        tn = keep_units(t["name"])
        nh = tall(tn, BODY_PT, lw - 0.15)
        kept = counts[i + 1]
        write(g, x + 0.06, ty - 0.06 - 0.28 - nh, lw, nh, [(tn, 1, False)], f"Test {i + 1} name", color=NAVY)
        tb = write(g, x + 0.06, ty - 0.06 - 0.28, lw, 0.28, [(f"{kept:,} {w['left']}", 1, True)], f"Test {i + 1} count left",
                   color=NAVY, anchor=MIDDLE)
        lead_run(tb, ", " + pct(kept, counts[0]), SOFT)
        rule(g, x, ty - 0.08, x, ty + max(a, 0.12), f"Test {i + 1} split mark", color=GREY, w=0.75)
        # the names that fail peel off the bottom of the band and turn down; a test that removes none draws no drop
        cx, cy = x, ty + a + RAD
        if out > 0:
            d = max(0.02, a - b)
            outer = arc_pts(cx, cy, RAD + d, 270, 360, 10)
            inner = arc_pts(cx, cy, RAD, 360, 270, 10)
            pts = [(x - 0.005, ty + b)] + outer + [(cx + RAD + d, dy)] + [(cx + RAD, dy)] + inner + [(x - 0.005, ty + a)]
            poly(g, pts, PALE if i != worst else GREY, f"Test {i + 1} drop")
        lx = cx + RAD
        ow = min(lw - RAD, seg_end - lx - 0.08) if not last else lw - RAD
        tb = write(g, lx, dy + 0.04, ow, 0.28, [(f"{out:,} {w['out']}" if out else w["none"], 1, True)], f"Test {i + 1} count out", color=NAVY, anchor=MIDDLE)
        yh = tall(t["why"], BODY_PT, ow)
        write(g, lx, dy + 0.32, ow, yh, [(t["why"], 1, False)], f"Test {i + 1} reason", color=INK)
        if dy + 0.32 + yh > fy - 0.25:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: the reason of test {i + 1} runs too long; shorten it")
        if nh > 0.62:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: the name of test {i + 1} runs past two lines; shorten it")
    if gap < 1.35:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: {n} tests are too many for the width; use 5 or fewer")
    # the short list: the hero count, the share kept and the names
    gs = group(s, "Short list")
    hx = XE + 0.22
    hv = f"{final:,}"
    hw = _width(hv, HERO_PT, True) + 0.12
    write(gs, hx, ty - 0.2, hw, 0.62, [(hv, 1, True)], "Hero number", pt=HERO_PT, color=NAVY, anchor=MIDDLE)
    tw = R_ - hx
    hl = f"{w['hero']}, {pct(final, counts[0])} {w['of']}"
    hh = tall(hl, BODY_PT, tw)
    write(gs, hx, ty + 0.44, tw, hh, [(hl, 1, False)], "Hero words", color=INK)
    ny = ty + 0.44 + hh + 0.14
    rule(gs, hx, ny - 0.07, R_, ny - 0.07, "Short list rule", color=RED, w=1.5)
    cols = 1 if len(c["names"]) <= 6 else 2
    per = -(-len(c["names"]) // cols)
    cw = tw / cols
    for k, nm in enumerate(c["names"]):
        col, row = divmod(k, per)
        write(gs, hx + col * cw, ny + row * 0.29, cw - 0.06, 0.28, [(nm, 1, False)], f"Short list name {k + 1}", color=NAVY, anchor=MIDDLE)
        if _width(nm, BODY_PT, False) > cw - 0.08:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: short list name {k + 1} is too long; shorten it")
    if ny + per * 0.29 > fy - 0.25:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the short list runs too long; list 12 names or fewer")
    tidy_footer(s)


if __name__ == "__main__":
    make("screening_tree", draw, CONTENT, "screening_tree.pptx", NOTES)
    make("screening_tree", draw, [ALT, ALT2], "screening_tree_alt.pptx", NOTES)
    make("screening_tree", draw, [STRESS, CASE], "screening_tree_stress.pptx", NOTES)
