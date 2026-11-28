"""Blank design template: a sum of the parts build. Segment rows down the left, each with a tonal tab sized by its share of value;
each runs across grouped low and high columns (multiple, discount rate, value); the value columns sit on one pale band that runs
down through a bridge of totals into a navy hero band, so the low and high answers land under their own columns in large type.
Form taken from a professional deck SOTP page, and made bolder. All words live in CONTENT; draw() holds layout only.
Takes 2 to 5 segments and 2 to 5 bridge lines. Needs qkit.py in this folder. All editable, no pictures.
Each segment row and each bridge line is one named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MIDDLE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  box, group, make, named, rule, tidy_footer, write)
from pptx.enum.text import MSO_ANCHOR

CTR, RIGHT, BOT = PP_ALIGN.CENTER, PP_ALIGN.RIGHT, MSO_ANCHOR.BOTTOM
TONES = [NAVY, BLUE, "4F8FBF", PALE, PALEST]
LIGHT = (PALE, PALEST)


def seg(name, weight, note="Short line on the segment", share="XX%"):
    return {"name": name, "note": note, "weight": weight, "share": share, "metric": "EBITDA", "metric_value": "Rs XX Cr",
            "values": ["XX.Xx", "XX.Xx", "XX.X%", "XX.X%", "Rs XX Cr", "Rs XX Cr"]}


HEADS = [{"name": "Terminal metric", "cols": ["Metric", "Value"]}, {"name": "Exit multiple", "cols": ["Low", "High"]},
         {"name": "Discount rate", "cols": ["Low", "High"]}, {"name": "Enterprise value", "cols": ["Low", "High"]}]

BRIDGE = [{"label": "Total enterprise value", "values": ["Rs XX Cr", "Rs XX Cr"], "total": True},
          {"label": "Less: net debt and minorities", "values": ["(Rs XX Cr)", "(Rs XX Cr)"]},
          {"label": "Total equity value", "values": ["Rs XX Cr", "Rs XX Cr"], "total": True},
          {"label": "Divided by: diluted shares outstanding (Cr)", "values": ["XX.X", "XX.X"]}]

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "segment_head": "Segment",
    "heads": HEADS,
    "segments": [seg("Segment one", 3), seg("Segment two", 2), seg("Segment three", 1)],
    "bridge": BRIDGE,
    "hero": {"label": "Implied equity value per share", "note": "Short line on the basis of the range", "low": "Rs XX", "high": "Rs XX"},
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           segments=[seg("Segment one", 2), seg("Segment two", 1)], bridge=BRIDGE[:3])
ALT2 = dict(CONTENT, segments=[seg("Segment one", 3), seg("Segment two", 2), seg("Segment three", 2), seg("Segment four", 1)])
ALT3 = dict(CONTENT, segments=[seg(f"Segment {w}", k) for w, k in (("one", 3), ("two", 2), ("three", 2), ("four", 1), ("five", 1))],
            bridge=BRIDGE[:2] + BRIDGE[2:3])

STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "segment_head": "Business segment",
    "heads": [{"name": "Terminal metric and year", "cols": ["Metric", "Value"]}, {"name": "Exit multiple range", "cols": ["Low", "High"]},
              {"name": "Discount rate range", "cols": ["Low", "High"]}, {"name": "Enterprise value range", "cols": ["Low", "High"]}],
    "segments": [dict(seg("A longer segment name", w, "A longer line on the segment"), metric="Revenue", metric_value="Rs 1,250 Cr",
                      values=["125.50x", "125.50x", "12.50%", "12.50%", "Rs 1,250 Cr", "Rs 1,500 Cr"]) for w in (3, 2, 1)],
    "bridge": [dict(b, values=["(Rs 1,250 Cr)", "(Rs 1,500 Cr)"], label=b["label"] + " here") for b in BRIDGE],
    "hero": {"label": "Implied equity value per share", "note": "A longer line on the basis of the range and its date",
             "low": "Rs 1,250", "high": "Rs 1,500"},
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Column group head 24, column head 8. Segment name 24, segment line 40.
Metric 10, metric value 12, cells 12, for example Rs 1,250 Cr or 125.50x. Bridge label 50, bridge values 14.
Hero label 34, hero note 60, hero values 9 each, for example Rs 1,250; they sit under the low and high columns.
Segment tabs: set weight (1 to 3) to size each row by its share of value; the biggest segment takes the darkest tone.
To add or remove segments, start from the alt file: slide 2 has 2 segments, slide 3 has 4, slide 4 has 5. The main file has 3.
Each segment row and each bridge line is one group, so copy or delete it and close up the gap. Totals in the bridge sit on a pale band."""

TILE_W = 2.30
# column x positions (left edge, width) after the name: metric, value, then three low/high pairs. All numbers end on a column's right edge
X0, GG = 2.75, 0.30                          # four column groups on one even grid: equal widths, equal gaps
GW = (R_ - 0.22 - X0 - 3 * GG) / 4             # the last column ends inside the hero band's padding
SUB = (GW - 0.12) / 2
COLS = [c for k in range(4) for c in ((X0 + k * (GW + GG), SUB), (X0 + k * (GW + GG) + SUB + 0.12, SUB))]
BAND_X = COLS[6][0] - 0.18
HEAD_H = 0.66
HERO_H = 0.78


def clear_art(slide):
    """A white field behind the content, under every other shape, so the template's pale art stays out of the content area."""
    sh = named(box(slide, 0, 0.98, 13.33, 6.52, fill=WHITE), "Content field")
    tree = slide.shapes._spTree
    tree.remove(sh._element)
    tree.insert(2, sh._element)


def draw(slide, c):
    clear_art(slide)
    segs = c["segments"][:5]
    bridge = c["bridge"][:5]
    hero_top = BOTTOM - HERO_H
        # column heads: group name over a blue rule, then sub heads on the same right edges as the numbers
    hg = group(slide, "Column heads")
    write(hg, L, TOP + 0.34, TILE_W, HEAD_H - 0.34, [(c["segment_head"], 1, True)], "Segment head", color=NAVY, floor=BODY_PT, anchor=BOT)
    for k, h in enumerate(c["heads"]):
        (x0, _), (x1, w1) = COLS[2 * k], COLS[2 * k + 1]
        write(hg, x0, TOP, x1 + w1 - x0, 0.32, [(h["name"], 1, False)], f"Column group {k + 1} head", color=NAVY, floor=BODY_PT,
              align=RIGHT, anchor=BOT)
        rule(hg, x0 + (0.0 if k else 0.0), TOP + 0.35, x1 + w1, TOP + 0.35, f"Column group {k + 1} rule", color=BLUE, w=1.5)
        for j, name in enumerate(h["cols"]):
            x, w = COLS[2 * k + j]
            write(hg, x, TOP + 0.37, w, 0.28, [(name, 1, False)], f"Column group {k + 1} head {j + 1}", color=INK, floor=BODY_PT,
                  align=PP_ALIGN.LEFT if (k, j) == (0, 0) else RIGHT)
    rule(hg, L, TOP + HEAD_H + 0.02, R_, TOP + HEAD_H + 0.02, "Head base rule", color=NAVY, w=1.0)
    # segments
    top = TOP + HEAD_H + 0.1
    bl_h = 0.36
    seg_room = hero_top - 0.12 - len(bridge) * bl_h - 0.14 - top
    gap = 0.08
    MINH = 0.66
    free = seg_room - gap * (len(segs) - 1) - MINH * len(segs)
    unit = max(0.0, free) / max(1, sum(s["weight"] - 1 for s in segs))
    order = sorted(range(len(segs)), key=lambda i: -segs[i]["weight"])
    tone = {i: TONES[r] for r, i in enumerate(order)}
    y = top
    for i, s in enumerate(segs):
        role = f"Segment {i + 1}"
        g = group(slide, role)
        h = (seg_room - gap * (len(segs) - 1)) / len(segs)       # one row height; the tab tone and the share bar carry the weight
        named(box(g, L, y, 0.16, h, fill=tone[i]), f"{role} tab")
        write(g, L + 0.3, y + 0.04, TILE_W - 0.3, h - 0.08, [(s["name"], 1, True), (s["note"], BODY_PT / H_PT, False)], f"{role} name",
              pt=H_PT, color=NAVY, floor=H_PT, anchor=MIDDLE)
        vals = [s["metric"], s["metric_value"]] + s["values"]
        for j, v in enumerate(vals[:8]):
            x, w = COLS[j]
            big = j >= 6
            write(g, x, y, w, h, [(v, 1, False)], f"{role} cell {j + 1}", color=NAVY if big else ("5F6B73" if j == 0 else INK), floor=BODY_PT, anchor=MIDDLE,
                  align=PP_ALIGN.LEFT if j == 0 else RIGHT)
        rule(g, L, y + h + gap / 2, R_, y + h + gap / 2, f"{role} rule", color=PALE, w=0.75)
        y += h + gap
    # bridge
    y += 0.06
    y0_bridge = y
    lab_x = COLS[2][0]                 # bridge labels start on the second column group's edge
    for k, b in enumerate(bridge):
        role = f"Bridge line {k + 1}"
        g = group(slide, role)
        if k:
            rule(g, lab_x, y, R_, y, f"{role} rule", color=PALE, w=0.75)
        total = bool(b.get("total"))
        write(g, lab_x, y, BAND_X - lab_x - 0.1, bl_h, [(b["label"], 1, total)], f"{role} label", color=NAVY if total else INK,
              floor=BODY_PT, anchor=MIDDLE)
        for j, v in enumerate(b["values"][:2]):
            x, w = COLS[6 + j]
            write(g, x, y, w, bl_h, [(v, 1, False)], f"{role} value {j + 1}", color=NAVY if total else INK, floor=BODY_PT, anchor=MIDDLE,
                  align=RIGHT)
        y += bl_h
    # share of value: one bar in the segment tones, beside the bridge; figures in the bar on one baseline, names under it
    sg = group(slide, "Value share")
    sx, sw = L, lab_x - 0.45 - L
    by = y0_bridge
    write(sg, sx, by - 0.04, sw, 0.36, [(c.get("share_head", "Share of enterprise value"), 1, True)], "Value share head", pt=H_PT, color=NAVY,
          floor=H_PT)
    tot = sum(s["weight"] for s in segs)
    bar_h = BOTTOM - (by + 0.36) - 0.42               # the share bar runs down beside the bridge and the answer
    raw = [sw * s["weight"] / tot for s in segs]
    small = [max(r, 1.3) for r in raw]                     # every block keeps room for its name
    big = sum(r for r, q in zip(raw, small) if r >= 1.3)
    k = (sw - sum(q for r, q in zip(raw, small) if r < 1.3)) / big if big else 1
    widths = [q if r < 1.3 else r * k for r, q in zip(raw, small)]
    x = sx
    for i, s in enumerate(segs):
        w = widths[i]
        fill = tone[i]
        named(box(sg, x, by + 0.36, w - 0.03, bar_h, fill=fill), f"Value share {i + 1} bar")
        rank = order.index(i)
        spt = 22 if rank == 0 else H_PT               # the largest block carries the largest label
        write(sg, x, by + 0.36, w - 0.03, bar_h, [(s["share"], 1, True)], f"Value share {i + 1} figure",
              pt=spt, color=INK if fill in LIGHT else WHITE, floor=spt, anchor=MIDDLE, align=CTR).text_frame.auto_size = None
        lw, lx = w - 0.03, x
        write(sg, lx, by + 0.36 + bar_h + 0.03, lw, 0.42, [(s["name"], 1, False)], f"Value share {i + 1} name", color=INK, floor=11, align=CTR)
        x += w
    # hero band: the answers land under the low and high columns
    hg = group(slide, "Hero")
    hp = c["hero"]
    named(box(hg, lab_x - 0.2, hero_top, R_ - lab_x + 0.2, HERO_H, fill=NAVY), "Hero band")     # the answer closes the bridge column
    write(hg, lab_x, hero_top + 0.06, BAND_X - lab_x - 0.2, HERO_H - 0.12, [(hp["label"], 1, True), (hp["note"], BODY_PT / H_PT, False)],
          "Hero label", pt=H_PT, color=WHITE, floor=H_PT, anchor=MIDDLE)
    for j, v in enumerate((hp["low"], hp["high"])):
        x, w = COLS[6 + j]
        write(hg, x, hero_top, w, HERO_H, [(v, 1, j == 0)], f"Hero value {j + 1}", pt=24, color=WHITE if j == 0 else PALE, floor=24,
              anchor=MIDDLE, align=RIGHT)
    from kit import _width
    lo_end = COLS[6][0] + SUB
    hi_start = COLS[7][0] + SUB - _width(hp["high"], 24, False)
    mx = (lo_end + hi_start) / 2
    write(hg, mx - 0.2, hero_top, 0.4, HERO_H, [("to", 1, False)], "Hero range mark", pt=BODY_PT, color=PALE, floor=BODY_PT,
          anchor=MIDDLE, align=CTR)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d10p16", draw, CONTENT, "s7_d10p16.pptx", NOTES)
    make("s7_d10p16", draw, [ALT, ALT2, ALT3], "s7_d10p16_alt.pptx", NOTES)
    make("s7_d10p16", draw, STRESS, "s7_d10p16_stress.pptx", NOTES)
