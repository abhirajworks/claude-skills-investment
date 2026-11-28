"""Blank design template: angled blades stack into a funnel. Each blade carries a value, a ringed icon at one end and a
curved arrow into the next blade. Its heading and points sit on the far side, tied to the blade's angled end by a rule,
so the text alternates left and right down the page. All words live in CONTENT.
draw() takes 2 to 5 blades. Each blade is one group with its ring, arrow, value, rule and text.
Needs qkit.py in this folder (shared kit). All editable PowerPoint, no pictures."""
from qkit import (BLUE, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PP_ALIGN, R_, TOP, WHITE,
                  arc_pts, bold_leads, box, bullets, curve, group, make, mark, named, plain, poly, rule, tidy_footer, write)

MIDSIZE = 22
POINT = "Lead words | of this point go here, then the rest"


def blade(head, ic, value="XX%", k=4):
    return {"heading": head, "icon": ic, "value": value, "label": "Short label on this value", "points": [POINT] * k}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "blades": [blade("Heading one", "lightbulb", "Rs XX Cr"), blade("Heading two", "gauge"), blade("Heading three", "file-chart-line", "XXx")],
}

ALT = {
    "title": "Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    "source": "Source: add source",
    "blades": [blade("Heading one", "lightbulb", "Rs XX Cr", 3), blade("Heading two", "gauge", "XX%", 3), blade("Heading three", "file-chart-line", "XXx", 3),
               blade("Heading four", "handshake", "XX%", 3)],
}

ALT2 = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "blades": [blade("Heading one", "lightbulb", "Rs XX Cr", 3), blade("Heading two", "gauge", "XX%", 3), blade("Heading three", "file-chart-line", "XXx", 3),
               blade("Heading four", "handshake", "XX%", 3), blade("Heading five", "target", "Rs XX Cr", 3)],
}

LONG = "Lead words | of a longer point go here, then the rest of it runs across two full lines"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "blades": [{"heading": "A longer heading for this blade", "icon": i, "value": v, "label": "A longer label on this value", "points": [LONG] * 2}
               for i, v in (("lightbulb", "Rs 1,250 to 1,500 Cr"), ("gauge", "12.5% to 18.5%"), ("file-chart-line", "11.5x to 14.5x"), ("handshake", "Rs 1,250 Cr"), ("target", "XX%"))],
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Blade heading 32. Point 52 on one line, or 95 on two lines. With 3 blades: 4 one line points or 3 two line points. With 4 or 5 blades: 3 one line points or 2 two line points. Value 20, for example Rs 1,250 to 1,500 Cr. Value label 28.
The blades run top to bottom in order, and narrow like a funnel. Colour steps from deep to light with the order, so keep the order. The curved arrow round each ring points into the next blade.
Bold lead words: select the first words of each point and bold them.
To add or remove a blade, start from the alt file: slide 2 has 4 blades, slide 3 has 5, and the main file has 3. Each blade is one group with its ring, arrow, value, rule and text, so copy or delete the group, but the funnel narrows for each count, so start from the slide with the right count."""

# grid, inches
FC = (L + R_) / 2               # funnel centre line
W0, WN = 4.80, 3.50             # widest and narrowest blade
TAPER = 0.62                    # how far the angled end leans in from top to bottom
TOP_Y, BOT_Y = TOP + 0.14, BOTTOM - 0.06
COL = FC - W0 / 2 - 0.42        # text column edge on the left; the right column starts the same distance from centre
RIGHT_X = FC + W0 / 2 + 0.42


def shades(n):
    """Deep to light down the funnel, in clear steps. Direct values, so soften.py leaves them as they are."""
    full = ["083B5A", "0B5078", "135A88", "1C6593", MID]
    pick = {2: [1, 4], 3: [1, 3, 4], 4: [0, 1, 3, 4], 5: [0, 1, 2, 3, 4]}[n]
    return [full[i] for i in pick]


def size_for(values, room):
    from kit import _width
    for pt in (MIDSIZE, H_PT):
        if max(_width(v, pt, True) for v in values) <= room:
            return pt
    return H_PT


def one(s, i, b, n, col, pitch, bh, vpt):
    q = f"Blade {i + 1}"
    g = group(s, q)
    w = W0 - (W0 - WN) * i / max(n - 1, 1)
    y = TOP_Y + i * pitch + (pitch - bh) / 2
    ring_left = i % 2 == 0
    rr = min(bh * 0.60, 0.66)
    if ring_left:
        x0, x1 = FC - w / 2, FC + w / 2
        pts = [(x0, y), (x1, y), (x1 - TAPER, y + bh), (x0, y + bh)]
        rx = x0
    else:
        x0, x1 = FC - w / 2, FC + w / 2
        pts = [(x0, y), (x1, y), (x1, y + bh), (x0 + TAPER, y + bh)]
        rx = x1
    poly(g, pts, col, f"{q} shape")
    cy = y + bh / 2
    # value in the open part of the blade
    vx0 = (rx + rr + 0.16) if ring_left else (x0 + TAPER + 0.12)
    vx1 = (x1 - TAPER - 0.12) if ring_left else (rx - rr - 0.16)
    write(g, vx0, y + 0.06, vx1 - vx0, bh - 0.12, [(b["value"], vpt / 12, True), (b["label"], 1, False)], f"{q} value",
          color=WHITE, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.LEFT if ring_left else PP_ALIGN.RIGHT)
    # ringed icon over the square end
    named(box(g, rx - rr, cy - rr, 2 * rr, 2 * rr, fill=col, line=WHITE, lw=2.25, kind=MSO_SHAPE.OVAL), f"{q} ring")
    inner = rr - 0.10
    named(box(g, rx - inner, cy - inner, 2 * inner, 2 * inner, fill=WHITE, kind=MSO_SHAPE.OVAL), f"{q} disc")
    k = inner * 1.15
    mark(g, b["icon"], rx - k / 2, cy - k / 2, k, col, f"{q} icon", weight=1.75)
    # curved arrow round the outer side of the ring, into the next blade
    if i < n - 1:
        ra = rr + 0.13
        arc = arc_pts(rx, cy, ra, 262, 62, 30) if ring_left else arc_pts(rx, cy, ra, -82, 118, 30)
        curve(g, arc, f"{q} arrow", color=col, w=2.75)
    # rule from the angled end out to the text, then heading above it and points below
    ry = y + 0.24
    if ring_left:
        edge = x1 - TAPER * (ry - y) / bh
        tx, tw, al = RIGHT_X, R_ - RIGHT_X, PP_ALIGN.LEFT
        rule(g, edge + 0.06, ry, R_, ry, f"{q} rule", color=col, w=1.25)
    else:
        edge = x0 + TAPER * (ry - y) / bh
        tx, tw, al = L, COL - L, PP_ALIGN.LEFT
        rule(g, L, ry, edge - 0.06, ry, f"{q} rule", color=col, w=1.25)
    write(g, tx, ry - 0.40, tw, 0.36, [(b["heading"], 1, True)], f"{q} heading", pt=H_PT, color=col, floor=MIN_PT, anchor=MIDDLE, align=al)
    room = min(2 * pitch - 0.62, BOT_Y - ry - 0.08)
    tb = write(g, tx, ry + 0.08, tw, room, [(plain(t), 1, False) for t in b["points"]], f"{q} points", color=INK, floor=MIN_PT)
    bold_leads(tb, b["points"])
    bullets(tb, col)


def draw(slide, c):
    bl = c["blades"][:5]
    n = len(bl)
    pitch = (BOT_Y - TOP_Y) / n
    bh = pitch * (0.70 if n <= 3 else 0.74)
    cols = shades(n)
    vpt = size_for([b["value"] for b in bl], WN - TAPER - 0.28 - min(bh * 0.6, 0.66) - 0.16)
    for i, b in enumerate(bl):
        one(slide, i, b, n, cols[i], pitch, bh, vpt)
    tidy_footer(slide)


if __name__ == "__main__":
    make("funnel_blades", draw, CONTENT, "funnel_blades.pptx", NOTES)
    make("funnel_blades", draw, [ALT, ALT2], "funnel_blades_alt.pptx", NOTES)
    make("funnel_blades", draw, STRESS, "funnel_blades_stress.pptx", NOTES)
