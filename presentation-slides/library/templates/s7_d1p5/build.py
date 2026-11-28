"""Blank design template: metric chains. Each domain is a lane on a white page, named in large type on a tinted tab, with
a chain of step arrows that fills the lane. Tracked steps are solid blue with bold type, a numbered badge and a metric line;
untracked steps are pale with lighter type. One step is the hero leverage point: twice the height, deep navy, large type.
A feedback bracket can run back over a chain with its label on the line, and a navy band states what it means.
Form taken from a professional deck and made richer. All words live in CONTENT; draw() holds layout only.
Needs qkit.py in this folder. All editable PowerPoint, no pictures. Each step is one named group with its badge and metric."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP,
                  WHITE, bold_leads, box, curve, group, make, named, plain, poly, tidy_footer, write)
from kit import _width, lines_needed  # noqa: E402
from b7a_kit import clean_page
from qkit import rule

M = "Track | the metric for this step"
MS = M
NM = "No metric here yet"


def st(name, metric=True, lever=False, m=M, note=NM):
    """A step. metric True means it is tracked: solid fill, numbered badge, a bold lead on its note.
    Every step carries a note under it either way, so no step stands on an empty line."""
    return {"name": name, "metric": m if metric else note, "tracked": bool(metric), "lever": lever}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "key": {"metric": "Tracked step with its metric", "plain": "Step that is not tracked", "lever": "The leverage point"},
    "lanes": [
        {"heading": "Lane one", "body": "Short line on what this lane covers and why", "chain": True,
         "steps": [st("Step name one"), st("Step name two"), st("Step name three"), st("Step name four", False)]},
        {"heading": "Lane two", "body": "Short line on what this lane covers and why", "chain": True,
         "loop": {"from": 2, "to": 0, "label": "Feedback label"},
         "steps": [st("Step one", m=MS), st("Step two", False), st("Lever", True, True, MS), st("Step four", False),
                   st("Step five", False), st("Step six", m=MS)]},
        {"heading": "Lane three", "body": "Short line on what this lane covers and why", "chain": False,
         "steps": [st("Step name one"), st("Step name two"), st("Step name three")]},
    ],
    "takeaway": "Takeaway line states what the page means, in one full sentence of words",
}

ALT = dict(CONTENT, lanes=[
    {"heading": "Lane one", "body": "Short line on what this lane covers and why", "chain": True,
     "steps": [st("Step name one"), st("Step name two", False), st("Lever", True, True), st("Step name four", False), st("Step name five")]},
    {"heading": "Lane two", "body": "Short line on what this lane covers and why", "chain": False,
     "steps": [st("Step name one"), st("Step name two"), st("Step name three")]}])

ALT2 = dict(CONTENT, lanes=[{k: v for k, v in ln.items() if k != "loop"} for ln in CONTENT["lanes"]] + [
    {"heading": "Lane four", "body": "Short line on what this lane covers and why", "chain": True,
     "steps": [st("Step name one"), st("Step name two"), st("Step name three", False)]}])
ALT2["lanes"][1] = dict(ALT2["lanes"][1], steps=[st("Step one"), st("Step two", False), st("Lever", True, True), st("Step four")])
for _ln in ALT2["lanes"]:
    _ln["steps"] = [dict(x, name=x["name"].replace("name ", ""), metric="Track | the metric" if x["tracked"] else "Not tracked") for x in _ln["steps"]]

LM = "Longer lead | on the metric for it"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "key": {"metric": "A longer key for tracked", "plain": "A longer key for plain", "lever": "A longer lever key"},
    "lanes": [dict(ln, heading="Longer lane", body="A longer line on the lane",
                   steps=[dict(x, name="Lever name" if x["lever"] else "Longer step name", metric=LM if x["tracked"] else "A longer line on why not") for x in ln["steps"]])
              for ln in CONTENT["lanes"]],
    "takeaway": "A longer takeaway line states what the page means, and runs on into the end of the band",
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Lane name 12, set large; lane line 30. Step name 22, two lines, 16 pt. Lever name 10, set at 22 pt. Metric line 32, one or two lines; with 4 lanes, 25 in one line. Feedback label 22. Key labels 28. Takeaway 100.
The steps of a lane share its full width; the lever step takes a wider share and twice the height. Every step carries a note under it, over a short marker rule, so no step stands on empty white. A tracked step has a solid blue fill, bold type, a numbered badge and a note with bold lead words; numbers run in reading order by themselves. An untracked step turns pale, with lighter type and a lighter note. Set lever to true on the one leverage point: it is the largest step, marked by a strong navy outline on a pale field, never by a heavy dark fill.
A lane with chain true draws joined arrows; chain false draws stand-alone arrows, each in the middle of its share of the lane. A lane may carry one feedback bracket, from one step back to an earlier one, with its label on the line.
To add or remove a lane, start from the alt file: slide 2 has 2 lanes, slide 3 has 4 lanes. The main file has 3. Each step is one group."""

LAB_W = 1.95
G = 0.12           # gap between lanes
CAP_W = 3.55       # a stand-alone arrow stops at this width, so short items leave clean white
TAKE_H = 0.46
CH = 0.68          # step height
HERO = 1.02        # lever height
NB = 0.30          # depth of the arrow point: deep enough to read as a chevron, not a soft box
LEV_LW = 3.25      # the lever is marked by a strong outline, never by a heavy dark fill
BADGE = 0.34
KEY_H = 0.30
TINT = ["D3E4EE", "DDEAF3", "E6F1F7", "EEF5F9"]
DOM = [NAVY, BLUE, MID, MID]


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.04) * pt * 1.2 / 72 + 0.07


def step_pts(x, y, w, h, first, last_open):
    pts = [(x, y), (x + w - NB, y), (x + w, y + h / 2), (x + w - NB, y + h), (x, y + h)]
    if not first:
        pts.append((x + NB, y + h / 2))
    return pts


def draw(s, c):
    global CH, HERO
    clean_page(s)
    lanes = c["lanes"][:4]
    CH, HERO = (0.60, 0.80) if len(lanes) < 4 else (0.50, 0.66)
    x0 = L + LAB_W + 0.10
    take_y = BOTTOM - TAKE_H

    # key, top right
    k = c["key"]
    g = group(s, "Key")
    kx = R_ - 7.62
    named(box(g, kx, TOP + 0.06, 0.40, 0.20, fill=BLUE), "Key tracked sample")
    write(g, kx + 0.48, TOP, 2.4, KEY_H, [(k["metric"], 1, False)], "Key tracked text", color=INK, floor=MIN_PT, anchor=MIDDLE)
    named(box(g, kx + 2.95, TOP + 0.06, 0.40, 0.20, fill=PALE), "Key plain sample")
    write(g, kx + 3.43, TOP, 2.0, KEY_H, [(k["plain"], 1, False)], "Key plain text", color=INK, floor=MIN_PT, anchor=MIDDLE)
    named(box(g, kx + 5.5, TOP + 0.05, 0.40, 0.22, fill=PALEST, line=NAVY, lw=2.0), "Key lever sample")
    write(g, kx + 5.98, TOP, R_ - kx - 5.98, KEY_H, [(k["lever"], 1, False)], "Key lever text", color=INK, floor=MIN_PT, anchor=MIDDLE)

    top = TOP + KEY_H + 0.04
    area = take_y - 0.12 - top
    need, widths = [], []
    for ln in lanes:
        n = len(ln["steps"])
        wts = [1.40 if d.get("lever") else 1.0 for d in ln["steps"]]
        unit = (R_ - x0 - (0 if ln.get("chain", True) else (n - 1) * 0.24)) / sum(wts)
        ws = [u * unit for u in wts] if ln.get("chain", True) else [min(u * unit, CAP_W) for u in wts]
        widths.append(ws)
        mh = max([tall(d["metric"], BODY_PT, w - 0.14 - NB) for d, w in zip(ln["steps"], ws) if d["metric"]] or [0])
        hero = any(d.get("lever") for d in ln["steps"])
        over = (HERO - CH) / 2 if hero else 0
        need.append(0.06 + max(BADGE / 2, over) + CH + over + 0.04 + mh + (0.30 if ln.get("loop") else 0))
    # lanes share one height where the room allows; a taller lane keeps only what it needs
    room = area - (len(lanes) - 1) * G
    hs = [room / len(lanes)] * len(lanes)
    big = [i for i, h in enumerate(need) if h > room / len(lanes)]
    if big and len(big) < len(lanes):
        rest = (room - sum(need[i] for i in big)) / (len(lanes) - len(big))
        hs = [need[i] if i in big else rest for i in range(len(lanes))]
    elif big:                                   # every lane wants more than its share: share in proportion to need
        hs = [room * n_ / sum(need) for n_ in need]

    num = 0
    y = top
    for li, ln in enumerate(lanes):
        h = hs[li]
        g = group(s, f"Lane {li + 1} band")
        named(box(g, L, y, LAB_W, h, fill=TINT[li]), f"Lane {li + 1} tab")
        named(box(g, L, y, 0.10, h, fill=DOM[li]), f"Lane {li + 1} edge")
        if li < len(lanes) - 1:
            rule(g, x0, y + h + G / 2, R_, y + h + G / 2, f"Lane {li + 1} rule", color=PALE, w=1.0, dots=True)
        write(g, L + 0.26, y + 0.1, LAB_W - 0.30, h - 0.2, [(ln["heading"], 22 / BODY_PT, True), (ln["body"], 1, False, INK)],
              f"Lane {li + 1} name", color=NAVY, floor=MIN_PT, anchor=MIDDLE)
        hero = any(d.get("lever") for d in ln["steps"])
        over = (HERO - CH) / 2 if hero else 0
        sy = y + 0.06 + max(BADGE / 2, over) + (0.30 if ln.get("loop") else 0)
        chain = ln.get("chain", True)
        steps = ln["steps"]
        cells = {}
        x = x0
        for si, (d, w) in enumerate(zip(steps, widths[li])):
            gg = group(s, f"Lane {li + 1} step {si + 1}")
            if not chain:                     # each stand-alone arrow sits in the middle of its share of the lane
                x = x0 + (si + 0.5) * (R_ - x0) / len(steps) - w / 2
            lever = d.get("lever", False)
            tracked = d.get("tracked", True)
            fill = PALEST if lever else (BLUE if tracked else PALE)
            first = si == 0 or not chain
            ww = w + (NB - 0.04 if chain and si < len(steps) - 1 else 0)
            yy, hh = (sy - over, HERO) if lever else (sy, CH)
            if chain:
                pts = step_pts(x, yy, ww, hh, first, False)
            else:
                pts = [(x, yy), (x + ww - NB, yy), (x + ww, yy + hh / 2), (x + ww - NB, yy + hh), (x, yy + hh)]
            if lever:
                pts = [(x, yy), (x + ww - NB * 1.6, yy), (x + ww, yy + hh / 2), (x + ww - NB * 1.6, yy + hh), (x, yy + hh), (x + NB * 1.6, yy + hh / 2)]
            poly(gg, pts, fill, f"Lane {li + 1} step {si + 1} shape", line=NAVY if lever else None, lw=LEV_LW)
            tx = x + (NB + 0.03 if not first else 0.10)
            tw = (x + ww - NB - 0.02) - tx
            if lever:
                tx = x + NB * 1.6 + 0.04
                tw = x + ww - NB * 1.6 - tx
            para = [(d["name"], 22 / BODY_PT, True)] if lever else [(d["name"], H_PT / BODY_PT, tracked)]
            write(gg, tx, yy + 0.03, tw, hh - 0.06, para, f"Lane {li + 1} step {si + 1} name",
                  color=INK if fill in (PALE, PALEST) else WHITE, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)
            cells[si] = (x, ww, yy)
            if tracked:
                num += 1
                bx = x + (NB * 1.6 if lever else (NB if not first else 0.04))
                named(box(gg, bx, yy - BADGE / 2 - 0.02, BADGE, BADGE, fill=NAVY, line=WHITE, lw=1.5,
                          kind=MSO_SHAPE.OVAL, paras=[(str(num), 1, False)], pt=BODY_PT, color=WHITE, inset=0.0), f"Lane {li + 1} step {si + 1} badge")
            if d["metric"]:                     # every step carries a note, tracked or not
                my = sy + CH + over + 0.04      # all notes of a lane share one baseline
                nx = x + (NB if not first else 0.06)
                tb = write(gg, nx, my, w - 0.12 - (NB if not first else 0), y + h - my + 0.02, [(plain(d["metric"]), 1, False)],
                           f"Lane {li + 1} step {si + 1} metric", color=INK if tracked else MID, floor=MIN_PT)
                bold_leads(tb, [d["metric"]])
            x += w
        lp = ln.get("loop")
        if lp:
            gg = group(s, f"Lane {li + 1} feedback")
            a, b = cells[lp["from"]], cells[lp["to"]]
            xa, xb = a[0] + a[1] / 2, b[0] + b[1] / 2
            ly = y + 0.18
            curve(gg, [(xa, a[2] - 0.02), (xa, ly), (xb, ly), (xb, b[2] - 0.02)], f"Lane {li + 1} feedback bracket", color=NAVY, w=1.75)
            lw = min(_width(lp["label"], BODY_PT, False) + 0.4, abs(xa - xb) - 0.6)
            lab = named(box(gg, (xa + xb) / 2 - lw / 2, ly - 0.16, lw, 0.32, fill=PALEST, paras=[(lp["label"], 1, False)],
                            pt=BODY_PT, color=INK, inset=0.04), f"Lane {li + 1} feedback label")
        y += h + G

    g = group(s, "Takeaway")
    named(box(g, L, take_y, R_ - L, TAKE_H, fill=NAVY), "Takeaway fill")
    write(g, L + 0.30, take_y + 0.04, R_ - L - 0.60, TAKE_H - 0.08, [(c["takeaway"], 1, False)], "Takeaway text", pt=H_PT,
          color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d1p5", draw, CONTENT, "s7_d1p5.pptx", NOTES)
    make("s7_d1p5", draw, [ALT, ALT2], "s7_d1p5_alt.pptx", NOTES)
    make("s7_d1p5", draw, STRESS, "s7_d1p5_stress.pptx", NOTES)
