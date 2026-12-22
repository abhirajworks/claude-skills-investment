"""Five circle flywheel: a dark hub in a soft halo, with large fading circles that ride on the halo and arrows between them.
One idea: the arrows close the loop, so the last step feeds the first. Each step has a tag outside the wheel with its proof.
Takes 4 to 6 steps."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Every glass jar that comes back pays for the next delivery", "sub": "The loop gains pace because a washed jar costs half as much as a new one", "no": 20,
    "source": "", "hub": "Returned Jar\nFlywheel",
    "steps": [("milk", "Fill", "The plant fills clean jars with sauces, jams and local honey", "Sauces, jams, honey, oils"),
              ("truck", "Deliver", "Vans take full jars to the shops. Each van drives back with empty jars, so no trip is wasted", "Two trips a week to every shop"),
              ("scan-barcode", "Collect", "Shoppers bring their jars back and scan them at the till. Nine jars in ten return within six weeks", "The deposit is paid back at the till"),
              ("droplets", "Wash", "Jars are washed near the shops in one night and tested for cracks", "One jar can be used forty times"),
              ("hand-coins", "Share", "Half of the saving goes to the shops, and they put our jars on a better shelf", "Shops earn four cents on each jar")]}
ALT = dict(CONTENT, title="Four steps are enough to keep the jars moving", steps=CONTENT["steps"][:4])
STRESS = dict(CONTENT, title="Six steps with the longest words still sit clear inside their circles",
              steps=[(i, h, b, t) for (i, h, _, t), b in zip(CONTENT["steps"], (
                  "The plant fills clean jars with sauces, jams and local honey", "Vans take full jars to the shops and drive back with empty ones", "Shoppers scan their jars at the till and get the deposit back",
                  "Jars are washed near the shops in one night and tested for cracks", "Half of the saving goes to the shops, which give more shelf space"))]
              + [("shield-check", "Strengthen", "Jars that crack are drawn again with a thicker foot and rim", "One jar in two hundred cracks each year")])
NOTES = "4 to 6 steps, clockwise from the top. Heads up to 12 letters, words up to 115 letters (70 when there are six steps), tags up to 50 letters. Lit and dark steps take turns."


def broad(t):
    """A tag split in two lines at its best place: the width of the wider line, then the words with the break in them."""
    ws = t.split()
    cuts = [(" ".join(ws[:i]), " ".join(ws[i:])) for i in range(1, len(ws))]
    return min((max(width(a, 12, True), width(b, 12, True)) * 105, a + "\n" + b) for a, b in cuts)


def fit_disc(text, r):
    """The word width that keeps every line inside the circle: returns lines, lift of the whole block, width."""
    for bw in range(158, 118, -3):
        rows_, cur = [], ""
        for w in text.split():
            if cur and width(cur + " " + w, 10.5) * 105 > bw:
                rows_.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        rows_.append(cur)
        nl = len(rows_)
        up = 0 if nl <= 3 else 14 + (nl - 4) * 4
        y0 = 24 if nl <= 3 else 16 - up
        if all(width(t, 10.5) * 105 / 2 < math.sqrt(max(1, (r - 4) ** 2 - (y0 + 17 * (i + 1)) ** 2)) for i, t in enumerate(rows_) if y0 + 17 * (i + 1) < r):
            if y0 + 17 * nl < r - 6:
                return nl, up, bw + 2
    WARN.append(f"FIT circle words: {text[:50]}")
    return nl, up, bw


def draw(s, c):
    linepage(s, c, c["no"])
    n = len(c["steps"])
    CX, CY, R = 699.5, 471, 236
    r = 103.5
    if n == 4:
        CY, R = 446, 208
    if n == 6:
        CY, R, r = 448, 220, 100
    circ(s, CX, CY, {4: 156, 5: 178, 6: 204}[n], fill=[(0, "9CD9D1"), (50, "AED3E2"), (100, "BCCBF0")], ang=90, name="Halo")
    P = []
    for k in range(n):
        a = math.radians(-90 + 360 * k / n)
        rx = R * (1.18 if n == 6 else 1.12 if n == 4 else 1)
        P.append((CX + rx * math.cos(a), CY + R * math.sin(a)))
    if n == 6:                                       # the side circles stand further out and further apart
        P = [(CX, CY - R), (CX + 268, CY - 124), (CX + 268, CY + 124), (CX, CY + R), (CX - 268, CY + 124), (CX - 268, CY - 124)]
    looks = [("A0DAD3", "EFF9F8", "159083"), ("B9C9F0", "F0F4FD", "0B2A4A")]
    pick = [0, 1, 0, 1, 2] if n == 5 else [k % 2 for k in range(n)]
    looks.append(("E4F1DB", "F8FBF5", "159083"))
    circ(s, CX, CY, {4: 88, 5: 115, 6: 103}[n], fill="061A30", name="Hub")
    rich(s, CX - 92, CY - 40, CX + 92, CY + 40, c["hub"], 16.5, WHITE, True, "c", "m", name="Hub words")
    two = lambda t: width(t, 12, True) * 105 > 214                                      # noqa: E731
    wide = max([170] + [broad(t)[0] + 34 for _, _, _, t in c["steps"] if two(t)])           # one width for all two line tags
    for k, ((icn, head, body, tag), (x, y)) in enumerate(zip(c["steps"], P)):
        top, foot, edge = looks[pick[k]]
        circ(s, x, y, r, fill=[(0, top), (100, foot)], ang=90, line=edge, lw=2.0, name="Step circle")
        nl, up, bw = fit_disc(body, r)
        ring_icon(s, icn, x, y - 52 - up, 24, "12284A", lw=1.4, weight=1.4, scale=1.38)
        rich(s, x - 80, y - 17 - up, x + 80, y + 13 - up, head, 16, DARK, True, "c", "m", name="Step name")
        rich(s, x - bw / 2, y + (24 if nl <= 3 else 16 - up), x + bw / 2, y + 100, body, 10.5, INK, align="c", gap=.93, name="Step words")
        # the tag sits level with the circle, on its outer side
        f = ["12857A", "0B2A4A", "12857A"][pick[k]]
        outer = 1 if x >= CX - 5 else -1
        nt = 2 if two(tag) else 1
        w = wide if nt == 2 else max(wide * .86, width(tag, 12, True) * 105 + 32)
        ty = y - 37 if k == 0 else y + (20 if y < CY + 60 else 30)
        if n in (4, 6) and k == n // 2:
            ty = y + (45 if n == 4 else 58)
        low = n in (4, 6) and k == n // 2
        d = 9 if k == 0 or low else 16
        reach = math.sqrt(max(0, r * r - max(0, abs(ty - y) - 24) ** 2)) if k == 0 or low else r
        x0 = x + outer * (reach + d)
        a, b = (x0, x0 + w) if outer > 0 else (x0 - w, x0)
        box(s, a, ty - 14.5 * (1 if nt == 1 else 1.65), b, ty + 14.5 * (1 if nt == 1 else 1.65), fill=f, name="Step tag")
        rich(s, a + 15, ty - 25, b - 15, ty + 25, broad(tag)[1] if nt == 2 else tag, 12, WHITE, True, "c", "m", gap=.95, name="Step tag words")
        # the arrow to the next step, at the middle of the gap
        (x2, y2) = P[(k + 1) % n]
        am = math.radians(-90 + 360 * (k + .5) / n)
        rx = R * (1.18 if n == 6 else 1.12 if n == 4 else 1)
        mx, my = CX + rx * math.cos(am) * (1.0 if n == 5 else 1.04), CY + R * math.sin(am) * (1.0 if n == 5 else 1.04)
        if n == 6:
            mx, my = (x + x2) / 2, (y + y2) / 2
        gap = math.hypot(x2 - x, y2 - y) - 2 * r
        block_arrow(s, mx, my, min(46, max(20, gap + 6)) if n < 6 else min(40, gap - 16), 27, math.degrees(math.atan2(y2 - y, x2 - x)), f if k % 2 == 0 or n != 5 else "0B2A4A", neck=.5, head=.42)


make("flywheel_five_circles", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
