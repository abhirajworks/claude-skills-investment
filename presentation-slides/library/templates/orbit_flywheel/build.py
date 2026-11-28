"""Blank design template: a flywheel. A navy ring of named segments turns round a centre badge, with a circular arrow inside it.
Each segment has a satellite disc on the pale orbit, tied by a line to its callout: a value and a supporting line.
A statement column on the left says what the wheel adds up to. All words live in CONTENT.
draw() takes 4 to 6 segments. Each segment is one group with its ring piece, label, satellite, line and callout.
Needs qkit.py in this folder (shared kit). All editable PowerPoint, no pictures."""
import math

from qkit import (BLUE, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  arc_pts, box, curve, group, make, mark, named, poly, rule, tidy_footer, write)

MIDSIZE, HERO = 22, 32
CALL = "Short supporting line goes here, to say what this part adds to the whole wheel"


def seg(name, ic, value="XX%"):
    return {"name": name, "icon": ic, "value": value, "text": CALL}


LEFT = {
    "heading": "Section heading",
    "statement": "One statement of what the whole wheel adds up to goes here",
    "text": "Short supporting line goes here, to say how each part feeds the next and why the wheel gathers speed as it turns",
    "facts": [{"value": "XX%", "text": "Short line on this number, over two lines"}, {"value": "Rs XX Cr", "text": "Short line on this number, over two lines"}],
}

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "left": LEFT,
    "hub": {"name": "Centre badge name", "icon": "layers"},
    "segments": [seg("Segment one", "target", "Rs XX Cr"), seg("Segment two", "users"), seg("Segment three", "factory", "XXx"),
                 seg("Segment four", "globe"), seg("Segment five", "shield-check", "Rs XX Cr"), seg("Segment six", "lightbulb")],
}

ALT = {
    "title": "Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    "source": "Source: add source",
    "left": LEFT,
    "hub": {"name": "Centre badge name", "icon": "layers"},
    "segments": [seg("Segment one", "target", "Rs XX Cr"), seg("Segment two", "users"), seg("Segment three", "factory", "XXx"), seg("Segment four", "globe")],
}

ALT2 = dict(ALT, title="Action title states the finding in one full sentence",
            segments=[seg("Segment one", "target", "Rs XX Cr"), seg("Segment two", "users"), seg("Segment three", "factory", "XXx"),
                      seg("Segment four", "globe"), seg("Segment five", "shield-check")])

LONG_CALL = "Longest supporting line runs to three full lines, to say what this part adds here"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "left": {"heading": "A longer section heading",
             "statement": "One longer statement of what the whole wheel adds up to goes here",
             "text": "Longest supporting line runs to four full lines here, to say how each part feeds the next, why the wheel gathers speed and what it needs",
             "facts": [{"value": "Rs 1,250 to 1,500 Cr", "text": "A longer line on this number goes here"}, {"value": "12.5% to 18.5%", "text": "A longer line on this number goes here"}]},
    "hub": {"name": "A longer centre name", "icon": "layers"},
    "segments": [{"name": "Longer segment", "icon": i, "value": v, "text": LONG_CALL}
                 for i, v in (("target", "Rs 1,250 to 1,500 Cr"), ("users", "12.5%"), ("factory", "11.5x to 14.5x"), ("globe", "Rs 1,250 Cr"), ("shield-check", "12.5% to 18.5%"), ("lightbulb", "XX%"))],
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Section heading 26. Statement 70. Supporting line 140. Fact value 20, for example Rs 1,250 to 1,500 Cr. Fact line 42, one line. Centre name 22. Segment name 14, it sits on the ring. Callout value 20. Callout line 80, three lines.
The ring turns clockwise from the top right, in the order of CONTENT. Each satellite sits level with its own ring segment, and its callout says what that part adds. Values share one size.
To add or remove a segment, start from the alt file: slide 2 has 4 segments, slide 3 has 5, and the main file has 6. Each segment is one group with its ring piece, label, satellite, line and callout, but the ring is cut for each count, so start from the slide with the right count rather than redraw the ring."""

# grid, inches
CX, CY = 8.25, (TOP + BOTTOM) / 2
ORBIT = 2.25            # satellites sit on the edge of the pale disc
R_OUT, R_IN = 1.78, 1.22  # navy ring
R_ARROW = 1.06          # circular arrow track
R_HUB = 0.86
SAT = 0.44              # satellite radius
GAP = 2.2               # degrees of white between ring segments
COL_R = 3.22            # statement column right edge
SPLIT = 3.40            # thin rule between the statement column and the left callouts
CALL_W = 1.92
CALL_L = 3.56           # left callouts
CALL_RX = R_ - CALL_W   # right callouts


def angles(n):
    start = -90 + 180 / n
    return [start + i * 360 / n for i in range(n)]


def size_for(values, room, sizes=(MIDSIZE, H_PT)):
    from kit import _width
    for pt in sizes:
        if max(_width(v, pt, True) for v in values) <= room:
            return pt
    return sizes[-1]


def statement(s, c):
    g = group(s, "Statement column")
    y = TOP + 0.06
    write(g, L, y, COL_R - L, 0.36, [(c["heading"], 1, True)], "Section heading", pt=H_PT, color=BLUE, floor=MIN_PT, anchor=MIDDLE)
    rule(g, L, y + 0.40, COL_R, y + 0.40, "Section rule", color=BLUE, w=1.5)
    write(g, L, y + 0.50, COL_R - L, 1.26, [(c["statement"], 1, False)], "Statement", pt=MIDSIZE, color=NAVY, floor=H_PT)
    write(g, L, y + 1.76, COL_R - L, 0.92, [(c["text"], 1, False)], "Supporting line", color=INK, floor=MIN_PT)
    facts = c["facts"][:2]
    fpt = size_for([f["value"] for f in facts], COL_R - L, (HERO, MIDSIZE, H_PT))
    fy = y + 2.74
    fh = (BOTTOM - 0.06 - fy) / max(len(facts), 1)
    for i, f in enumerate(facts):
        yy = fy + i * fh
        rule(g, L, yy, COL_R, yy, f"Fact {i + 1} rule", color=PALE, w=1)
        write(g, L, yy + 0.08, COL_R - L, fh - 0.12, [(f["value"], fpt / 12, True, BLUE), (f["text"], 1, False)], f"Fact {i + 1}", color=INK, floor=MIN_PT)
    rule(s, SPLIT, TOP + 0.06, SPLIT, BOTTOM - 0.06, "Column rule", color=PALE, w=1)


def hub(s, h):
    g = group(s, "Centre badge")
    named(box(g, CX - R_HUB, CY - R_HUB, 2 * R_HUB, 2 * R_HUB, fill=BLUE, kind=MSO_SHAPE.OVAL), "Centre badge disc")
    k = 0.46
    mark(g, h["icon"], CX - k / 2, CY - 0.58, k, WHITE, "Centre badge icon")
    write(g, CX - 0.74, CY - 0.10, 1.48, 0.70, [(h["name"], 1, True)], "Centre badge name", pt=H_PT, color=WHITE, floor=MIN_PT, align=PP_ALIGN.CENTER)


def ring_label(g, name, a, role):
    """Segment name set along the ring: rotated to the tangent, upright on the lower half."""
    r = (R_OUT + R_IN) / 2
    x, y = CX + r * math.cos(math.radians(a)), CY + r * math.sin(math.radians(a))
    w, h = 1.6, 0.36
    tb = write(g, x - w / 2, y - h / 2, w, h, [(name, 1, True)], role, color=WHITE, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    rot = a + 90 if math.sin(math.radians(a)) <= 0.001 else a - 90
    tb.rotation = rot % 360


def segment(s, i, sg, a, step, vpt):
    q = f"Segment {i + 1}"
    g = group(s, q)
    a0, a1 = a - step / 2 + GAP / 2, a + step / 2 - GAP / 2
    poly(g, arc_pts(CX, CY, R_OUT, a0, a1) + arc_pts(CX, CY, R_IN, a1, a0), NAVY, f"{q} ring piece")
    ring_label(g, sg["name"], a, f"{q} name")
    # arrow on the inner track, from this segment toward the next
    curve(g, arc_pts(CX, CY, R_ARROW, a - step / 2 + 9, a + step / 2 - 9, 16), f"{q} arrow", color=BLUE, w=2.0)
    x, y = CX + ORBIT * math.cos(math.radians(a)), CY + ORBIT * math.sin(math.radians(a))
    right = math.cos(math.radians(a)) >= -0.01
    cy = min(max(y, TOP + 0.55), BOTTOM - 0.55)
    if right:
        cx0 = CALL_RX
        rule(g, x + SAT, cy, cx0 - 0.12, cy, f"{q} line", color=BLUE, w=1)
        rule(g, cx0 - 0.12, cy - 0.55, cx0 - 0.12, cy + 0.55, f"{q} bracket", color=BLUE, w=1)
        align = PP_ALIGN.LEFT
    else:
        cx0 = CALL_L
        rule(g, cx0 + CALL_W + 0.12, cy, x - SAT, cy, f"{q} line", color=BLUE, w=1)
        rule(g, cx0 + CALL_W + 0.12, cy - 0.55, cx0 + CALL_W + 0.12, cy + 0.55, f"{q} bracket", color=BLUE, w=1)
        align = PP_ALIGN.RIGHT
    if abs(cy - y) > 0.01:
        rule(g, x, y, x, cy, f"{q} drop", color=BLUE, w=1)
    named(box(g, x - SAT, y - SAT, 2 * SAT, 2 * SAT, fill=BLUE, line=WHITE, lw=2.25, kind=MSO_SHAPE.OVAL), f"{q} satellite")
    k = SAT * 1.1
    mark(g, sg["icon"], x - k / 2, y - k / 2, k, WHITE, f"{q} icon")
    write(g, cx0, cy - 0.66, CALL_W, 1.32, [(sg["value"], vpt / 12, True, BLUE), (sg["text"], 1, False)], f"{q} callout",
          color=INK, floor=MIN_PT, anchor=MIDDLE, align=align)


def draw(slide, c):
    segs = c["segments"][:6]
    n = len(segs)
    statement(slide, c["left"])
    g = group(slide, "Orbit")
    named(box(g, CX - ORBIT, CY - ORBIT, 2 * ORBIT, 2 * ORBIT, fill=PALEST, kind=MSO_SHAPE.OVAL), "Orbit field")
    named(box(g, CX - ORBIT, CY - ORBIT, 2 * ORBIT, 2 * ORBIT, line=BLUE, lw=1, dash=True, kind=MSO_SHAPE.OVAL), "Orbit path")
    hub(slide, c["hub"])
    vpt = size_for([sg["value"] for sg in segs], CALL_W)
    for i, (sg, a) in enumerate(zip(segs, angles(n))):
        segment(slide, i, sg, a, 360 / n, vpt)
    tidy_footer(slide)


if __name__ == "__main__":
    make("orbit_flywheel", draw, CONTENT, "orbit_flywheel.pptx", NOTES)
    make("orbit_flywheel", draw, [ALT, ALT2], "orbit_flywheel_alt.pptx", NOTES)
    make("orbit_flywheel", draw, STRESS, "orbit_flywheel_stress.pptx", NOTES)
