"""Blank design template: band cycle. Three full-width tinted bands run down the page, each named on the left third. An
open loop of curved arrow chevrons is drawn ACROSS bands 1 and 2, so the band each chevron sits in sets its colour: deep
navy in band 1, blue in band 2. A tail of straight
chevrons runs along band 2 from the right edge into the loop, and the enablers sit inside band 3 as wide arrows.
Form taken from a professional deck and drawn cleaner. All words live in CONTENT; draw() holds layout only.
Needs qkit.py in this folder. All editable PowerPoint, no pictures. Each band, chevron and enabler is a named group."""
import math

from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PP_ALIGN, R_, TOP,
                  WHITE, arc_pts, box, group, make, mark, named, poly, tidy_footer, write)
from kit import Pt  # noqa: E402
from b7a_kit import clean_page

BANDS = [{"heading": "Band heading one", "body": "Short supporting line goes here, to say what this band covers and what a mature state looks like, in four lines of text, with one more clause on what changes as the band matures"},
         {"heading": "Band heading two", "body": "Short supporting line goes here, to say what this band covers and what a mature state looks like, in four lines of text, with one more clause on what changes as the band matures"},
         {"heading": "Band heading three", "body": "Short supporting line goes here, to say what this band covers and how it enables the loop"}]
WORDS = ["two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven"]


def arc(right, bottom, left):
    names = iter(f"Step {w}" for w in ["one"] + WORDS)
    return {"right": [next(names) for _ in range(right)], "bottom": [next(names) for _ in range(bottom)], "left": [next(names) for _ in range(left)]}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "bands": BANDS,
        "arc": arc(3, 4, 1),
    "tail": ["Tail step two", "Tail step one"],
    "out": ["Output one", "Output two"],
    "enablers": [{"icon": "landmark", "name": "Enabler name one"}, {"icon": "scale", "name": "Enabler name two"}],
    "takeaway": "Takeaway line states what the page means, in one full sentence of words",
    "hub": {"value": "XX%", "label": "Loop measure"},
}

ALT = dict(CONTENT, arc=arc(2, 4, 1), tail=["Tail step one"],
           enablers=[{"icon": "landmark", "name": "Enabler name one"}, {"icon": "scale", "name": "Enabler name two"}, {"icon": "file-check", "name": "Enabler name three"}])
ALT2 = dict(CONTENT, arc=arc(1, 3, 1), enablers=[{"icon": "landmark", "name": "Enabler name one"}])

STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "bands": [{"heading": "A longer band heading", "body": "A longer supporting line goes here, to say what this band covers and what a mature state looks like, in four lines"}] * 2
    + [{"heading": "A longer band heading", "body": "A longer supporting line goes here, to say what this band covers and how it helps"}],
    "arc": {"right": ["Longer name"] * 3, "bottom": ["Longer name"] * 4, "left": ["Longer name"]},
    "tail": ["Longer tail step", "Longer tail step"],
    "out": ["Longer output name", "Longer output name"],
    "enablers": [{"icon": "landmark", "name": "A longer enabler name"}, {"icon": "scale", "name": "A longer enabler name"}, {"icon": "file-check", "name": "A longer enabler name"}],
    "takeaway": "A longer takeaway line states what the page means, and runs on into the end of the band",
    "hub": {"value": "Rs 1,250 Cr", "label": "Longer loop measure"},
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Band heading 24. Band text 190 for the first two bands, 100 for the third. Loop step 12, one line, at 12 pt. Tail step and output 20, two lines. Enabler name 22. Takeaway 100. Hub value 11, hub label 20.
The loop is an open C drawn across bands 1 and 2. In CONTENT the loop has three lists: right (band 1, climbing to 3 o'clock), bottom (band 2, from 3 o'clock round to 9 o'clock) and left (band 1, on from 9 o'clock). Every segment is the same shape from one set of numbers: one sweep angle (set by the bottom count), one gap, one inner and outer radius and one arrow point depth, so the ring is a clean circle, and take the colour of the band they sit in: deep navy in band 1, blue in band 2; an arrow point may reach a little over a band line, as it does on a real loop. The right list starts the loop above the hub; the wider gap at the top left marks where the loop opens.
Outputs run in band 1 from the loop at 2 o'clock out to the right edge (20 characters each, may be empty). The tail runs along band 2 from the right edge into the loop at 4 o'clock. Enablers are wide mid blue arrows in band 3.
To change counts, start from the alt file: slide 2 has 2 + 4 + 1 loop steps, a tail of 1 and 3 enablers; slide 3 has 1 + 3 + 1. The main file has 3 + 4 + 1, a full ring of eight. Keep the bottom list at 4 or 3, so each segment sweeps 45 or 60 degrees and every step name fits on one line inside its own segment. Each chevron is one group with its label; the loop is drawn exactly from the code, so change the count there and rebuild rather than reshaping by hand."""

LAB_W = 3.55
G = 0.16
TAKE_H = 0.50
RO, RI = 1.95, 0.95                       # the ring is the hero of the page: one outer circle, one inner circle
ARM_H = 0.60                              # outputs and tail stay slimmer than the ring
GAP = 0.09                                # white gap between one ring arrow and the next, inches at mid radius
TIP = 0.13                                # depth of the arrow point, shallow so the ring stays a clean circle
ARM_GAP, ARM_TIP = 0.13, 0.26             # the straight arms keep their own, deeper point
LAB_R, LAB_LW, LAB_H = 1.45, 0.82, 0.46    # the step label box, set once so every label sits the same way
TINT = ["C9DCEA", "DDEAF3", "EEF5F9"]     # band fields: deep, mid and pale steps of the blue family
DOM = [NAVY, BLUE, MID]
LOOP_PT, ARM_PT = 12, 14          # ring labels sit on one line inside the segment; the straight arms keep 14 pt


def chevron(cx, cy, a0, a1):
    """ONE arc arrow, drawn from one set of numbers so every segment of the ring is the same shape: the outer edge is
    always an arc of RO and the inner edge an arc of RI, so the ring reads as a clean circle; the leading edge is a
    shallow point that reaches TIP past a1 at mid radius, and the trailing edge is the same point cut back into the
    tail, so each arrow nests into the next one round the loop."""
    rm = (RO + RI) / 2
    t = math.degrees(TIP / rm)
    return (arc_pts(cx, cy, RO, a0, a1, 20)
            + [arc_pts(cx, cy, rm, a1 + t, a1 + t, 1)[0]]
            + arc_pts(cx, cy, RI, a1, a0, 20)
            + [arc_pts(cx, cy, rm, a0 + t, a0 + t, 1)[0]])


def straight(x0, x1, yc, h, point_left, notch=True):
    """A straight chevron: pointed at one end, notched at the other."""
    d = ARM_TIP
    if point_left:
        pts = [(x0, yc), (x0 + d, yc - h / 2), (x1, yc - h / 2)] + ([(x1 - d, yc)] if notch else []) + [(x1, yc + h / 2), (x0 + d, yc + h / 2)]
    else:
        pts = [(x0, yc - h / 2), (x1 - d, yc - h / 2), (x1, yc), (x1 - d, yc + h / 2), (x0, yc + h / 2)] + ([(x0 + d, yc)] if notch else [])
    return pts


def draw(s, c):
    clean_page(s)
    take_y = BOTTOM - TAKE_H
    area = take_y - G - TOP
    hb = [area * 0.385, area * 0.385]
    hb.append(area - sum(hb))
    ys = [TOP, TOP + hb[0], TOP + hb[0] + hb[1]]
    cy = ys[1]
    cx = L + LAB_W + 0.22 + RO
    rm = (RO + RI) / 2
    w_ring = RO - RI

    for i, b in enumerate(c["bands"][:3]):
        g = group(s, f"Band {i + 1}")
        y, h = ys[i] + (0.03 if i else 0), hb[i] - (0.03 if i else 0)
        named(box(g, L, y, R_ - L, h, fill=TINT[i]), f"Band {i + 1} field")
        named(box(g, L, y, 0.10, h, fill=DOM[i]), f"Band {i + 1} colour edge")
        tb = write(g, L + 0.30, y + 0.10, LAB_W - 0.45, h - 0.20, [(b["heading"], H_PT / BODY_PT, True, DOM[i] if i < 2 else BLUE), (b["body"], 1, False)],
                   f"Band {i + 1} text", color=INK, floor=MIN_PT, anchor=MIDDLE)
        tb.text_frame.paragraphs[0].space_after = Pt(4)

    # the open loop: equal-angle arc chevrons with exact seams. The bottom arc fills band 2 from 3 to 9 o'clock; the right
    # arc climbs back from 3 o'clock and the left arc runs on from 9 o'clock, both in band 1, so no chevron crosses a band.
    arcs = c["arc"]
    span = 180 / len(arcs["bottom"])
    a_start = -span * len(arcs["right"])
    seq = [(nm, NAVY) for nm in arcs["right"]] + [(nm, BLUE) for nm in arcs["bottom"]] + [(nm, NAVY) for nm in arcs.get("left", [])]
    gap_deg = math.degrees(GAP / rm)
    t = math.degrees(TIP / rm)
    for k, (nm, fill) in enumerate(seq):
        g = group(s, f"Loop step {k + 1}")
        a0 = a_start + k * span + gap_deg / 2       # one span, one gap, one point depth for every segment
        a1 = a_start + (k + 1) * span - gap_deg / 2
        am = (a0 + a1) / 2 + 0.7 * t                # the label rides forward with the point, clear of both seams
        mx, my = cx + LAB_R * math.cos(math.radians(am)), cy + LAB_R * math.sin(math.radians(am))
        poly(g, chevron(cx, cy, a0, a1), fill, f"Loop step {k + 1} shape")
        write(g, mx - LAB_LW / 2, my - LAB_H / 2, LAB_LW, LAB_H, [(nm, LOOP_PT / BODY_PT, False)], f"Loop step {k + 1} name",
              color=WHITE, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)

    # the hub: one number in the eye of the ring, across the band line
    hub = c.get("hub")
    if hub:
        g = group(s, "Hub")
        r = RI - 0.14
        named(box(g, cx - r, cy - r, 2 * r, 2 * r, fill=WHITE, kind=MSO_SHAPE.OVAL), "Hub disc")
        hw = RI - 0.02 if len(hub["value"]) <= 5 else r - 0.10
        write(g, cx - hw, cy - 0.60, 2 * hw, 0.90, [(hub["value"], 1, True)], "Hub value", pt=48, color=NAVY, floor=H_PT,
              anchor=MIDDLE, align=PP_ALIGN.CENTER)
        write(g, cx - r + 0.10, cy + 0.24, 2 * r - 0.20, 0.30, [(hub["label"], 1, False)], "Hub label", color=INK, floor=MIN_PT,
              align=PP_ALIGN.CENTER)

    # tail: straight chevrons along band 2 from the right edge into the loop at about 4 o'clock
    tail = c.get("tail", [])
    if tail:
        a = math.radians(30)
        ty = cy + rm * math.sin(a)
        dy = ty - cy
        x_in = cx + math.sqrt(RO ** 2 - dy ** 2) + ARM_GAP
        fw = (R_ - x_in) / len(tail)
        for k, f in enumerate(tail):
            g = group(s, f"Tail step {k + 1}")
            xa = x_in + k * fw
            last = k == len(tail) - 1
            xb = R_ if last else xa + fw + ARM_TIP - ARM_GAP
            poly(g, straight(xa, xb, ty, ARM_H, True, notch=not last), BLUE, f"Tail step {k + 1} shape")
            write(g, xa + ARM_TIP + 0.06, ty - ARM_H / 2 + 0.04, fw - 2 * ARM_TIP - 0.10, ARM_H - 0.08, [(f, ARM_PT / BODY_PT, False)], f"Tail step {k + 1} name",
                  color=WHITE, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)

    # outputs: straight chevrons in band 1 that carry what the loop yields out to the right edge
    out = c.get("out", [])
    if out:
        a = math.radians(30)
        oy = cy - rm * math.sin(a)
        dy = cy - oy
        x_in = cx + math.sqrt(RO ** 2 - (dy - ARM_H / 2) ** 2) + ARM_GAP
        fw = (R_ - x_in) / len(out)
        for k, f in enumerate(out):
            g = group(s, f"Output {k + 1}")
            xa = x_in + k * fw - (ARM_TIP - ARM_GAP if k else 0)
            xb = xa + fw + (ARM_TIP - ARM_GAP if k else 0)
            poly(g, straight(xa, xb, oy, ARM_H, False, notch=k > 0), NAVY, f"Output {k + 1} shape")
            write(g, xa + ARM_TIP + 0.06, oy - ARM_H / 2 + 0.04, xb - xa - 2 * ARM_TIP - 0.12, ARM_H - 0.08, [(f, ARM_PT / BODY_PT, False)],
                  f"Output {k + 1} name", color=WHITE, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)

    # enablers: wide arrows in band 3, across the right two thirds
    en = c.get("enablers", [])
    if en:
        x0 = L + LAB_W + 0.20
        ew = (R_ - x0 - (len(en) - 1) * G) / len(en)
        eh = min(0.72, hb[2] - 0.30)
        ey = ys[2] + 0.03 + (hb[2] - 0.03 - eh) / 2
        for k, e in enumerate(en):
            g = group(s, f"Enabler {k + 1}")
            x = x0 + k * (ew + G)
            poly(g, straight(x, x + ew, ey + eh / 2, eh, False, notch=k > 0), MID, f"Enabler {k + 1} shape")
            ix = x + (ARM_TIP + 0.16 if k > 0 else 0.20)
            mark(g, e["icon"], ix, ey + (eh - 0.32) / 2, 0.32, WHITE, f"Enabler {k + 1} icon", 1.5)
            write(g, ix + 0.46, ey + 0.04, x + ew - ARM_TIP - 0.10 - (ix + 0.46), eh - 0.08, [(e["name"], H_PT / BODY_PT, True)], f"Enabler {k + 1} name",
                  color=WHITE, floor=MIN_PT, anchor=MIDDLE)

    g = group(s, "Takeaway")
    named(box(g, L, take_y, R_ - L, TAKE_H, fill=NAVY), "Takeaway fill")
    write(g, L + 0.30, take_y + 0.04, R_ - L - 0.60, TAKE_H - 0.08, [(c["takeaway"], 1, False)], "Takeaway text", pt=H_PT,
          color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d1p4", draw, CONTENT, "s7_d1p4.pptx", NOTES)
    make("s7_d1p4", draw, [ALT, ALT2], "s7_d1p4_alt.pptx", NOTES)
    make("s7_d1p4", draw, STRESS, "s7_d1p4_stress.pptx", NOTES)
