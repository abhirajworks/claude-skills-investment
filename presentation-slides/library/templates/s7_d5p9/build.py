"""Blank design template: haves and have-mores. Two figures stand side by side, each holding a data stack; the second stack is far taller
and the figure larger. A row of benefit tiles sends one block arrow up into the second figure, so the benefits are seen to flow
to that figure only. Form taken from a professional deck (digital haves and have-mores),
made stronger: drawn figures, one hero, a text block for each figure, tiles of one family. All words live in CONTENT; draw() holds
layout only. Takes 3 to 5 tiles. Needs qkit.py in this folder. All editable PowerPoint, no pictures."""
from qkit import (BLUE, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, R_, TOP, WHITE,
                  bold_leads, box, bullets, group, make, mark, named, plain, poly, rule, tidy_footer, write)
from kit import lines_needed  # noqa: E402


TT = "Short supporting line goes here, to say how this benefit shows up"


def tile(text, ic):
    return {"text": text, "icon": ic, "line": TT}


PT1 = "Output doubles | when the first point goes here, then the rest runs on"
PT2 = "Short second point goes here in one line"
PT3 = "Short third point goes here in one line"
PT4 = "Short fourth point goes here in one line"
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "left": {"heading": "Figure heading one", "value": "XX%", "value_line": "Short line on the number", "points": ["Some tools | in use, mostly for basic tasks", "Data held in separate systems that do not talk", "Few staff trained to use it well day to day", "Gains so far are small and hard to see"]},
    "right": {"heading": "Figure heading two", "value": "XXx", "value_line": "Short line on the number", "points": ["Tools built in | to every core process", "One shared data platform across the whole group", "Most staff use it each day in their own work", "Gains grow year on year as the base widens"]},
    "tiles": [dict(tile("Faster growth", "trending-up"), line="Revenue climbs faster as new channels open"), dict(tile("XXx margin gain", "coins"), line="Lower unit cost lifts profit on every sale"), dict(tile("Higher output", "lightbulb"), line="More is made per hour, and new ideas reach market sooner"),
              dict(tile("XXx pay growth", "line-chart"), line="Skilled staff earn more as their work grows in value")],
    "more": "+ more",
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           tiles=CONTENT["tiles"][:3])
ALT2 = dict(CONTENT, tiles=CONTENT["tiles"] + [tile("Benefit heading", "users")], more="")

LP = "Lead words | of a longer point go here, then the rest runs on to the end of the line"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              left={"heading": "A longer figure heading", "value": "Rs 1,250 Cr", "value_line": "A longer line on the number", "points": [LP, LP]},
              right={"heading": "A longer figure heading", "value": "Rs 1,250 Cr", "value_line": "A longer line on the number", "points": [LP, LP]},
              tiles=[dict(t, text="A longer benefit heading goes here in full", line="A longer supporting line goes here, to say how it shows up, for whom and by when") for t in CONTENT["tiles"]])

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Figure heading 26. Number 12, for example Rs 1,250 Cr. Number line 30. Points: 4 at 45 or 2 at 80.
Tile heading 42, tile line 85. The more label 8; leave it empty to drop it.
The second figure's stack stands for what it holds: drag its top edge to set the height against the first.
To change the tiles, start from the alt file: slide 2 has 3 tiles, slide 3 has 5. The main file has 4.
Each figure is one group, each text block is one group, each tile is one group. The arrow is one shape: drag its points to move it."""

# grid, inches
TXT_W = 3.3
FX_A, FX_B = 4.42, 8.4       # the two figures, centre lines
GROUND = 4.34                # where the feet stand
FRAME_Y = BOTTOM - 1.44   # tiles start here
ARROW_W = 1.6                # head width
SHAFT_W = 0.78
ARROW_TOP = 4.4              # the tip lifts into the second figure


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.04) * pt * 1.2 / 72 + 0.08


def figure(s, role, cx, h, fill, rows, stack_fill, over):
    """A drawn figure: head, shoulders, legs, holding a data stack. over lifts the stack above the shoulders."""
    g = group(s, role)
    top = GROUND - h
    head = h * 0.2
    named(box(g, cx - head / 2, top, head, head, fill=fill, kind=MSO_SHAPE.OVAL), f"{role} head")
    bw = h * 0.36
    by = top + head + h * 0.03
    bh = h * 0.42
    sh = named(box(g, cx - bw / 2, by, bw, bh, fill=fill, kind=MSO_SHAPE.ROUNDED_RECTANGLE), f"{role} body")
    sh.adjustments[0] = 0.26
    lw = bw * 0.38
    ly = by + bh - 0.06
    for k, x in enumerate((cx - lw - 0.02, cx + 0.02)):
        named(box(g, x, ly, lw, GROUND - ly, fill=fill), f"{role} leg {k + 1}")
    # the data stack is held at the chest: rows of short bars on a solid block
    sw = bw * 0.86
    sy1 = by + bh * 0.82
    pitch = 0.105
    sy0 = sy1 - rows * pitch - 0.1 - over
    named(box(g, cx - sw / 2, sy0, sw, sy1 - sy0, fill=stack_fill, line=WHITE, lw=1.0), f"{role} data stack")
    n = int((sy1 - sy0 - 0.1) / pitch)
    for r in range(n):
        y = sy0 + 0.1 + r * pitch
        w = sw - 0.2 - (0.16 if r % 3 == 1 else 0.3 if r % 3 == 2 else 0)
        named(box(g, cx - sw / 2 + 0.1, y, w, 0.045, fill=WHITE), f"{role} data row {r + 1}")


def block(s, role, b, x, w, ink):
    g = group(s, role)
    y = TOP + 0.04
    write(g, x, y, w, 0.34, [(b["heading"], 1, True)], f"{role} heading", pt=H_PT, color=ink, floor=MIN_PT, anchor=MIDDLE)
    rule(g, x, y + 0.38, x + w, y + 0.38, f"{role} rule", color=ink, w=1.5)
    y += 0.44
    write(g, x, y - 0.04, 1.2 if len(b["value"]) < 7 else w, 0.66, [(b["value"], 1, True)], f"{role} number", pt=32 if len(b["value"]) < 7 else 22, color=ink,
          floor=H_PT, anchor=MIDDLE)
    if len(b["value"]) < 7:
        write(g, x + 1.24, y, w - 1.24, 0.58, [(b["value_line"], 1, False)], f"{role} number line", color=INK, floor=MIN_PT, anchor=MIDDLE)
    else:
        y += 0.28
        write(g, x, y + 0.28, w, 0.26, [(b["value_line"], 1, False)], f"{role} number line", color=INK, floor=MIN_PT, anchor=MIDDLE)
    y += 0.62
    tb = write(g, x, y, w, FRAME_Y - 0.1 - y, [(plain(t), 1, False) for t in b["points"]], f"{role} points", color=INK, floor=MIN_PT)
    bold_leads(tb, b["points"])
    bullets(tb, BLUE)
    for p in tb.text_frame.paragraphs:
        p.space_after = __import__("pptx").util.Pt(5)


def frame(s):
    """A block arrow rises from the tile row into the second figure."""
    a, b = FX_B - SHAFT_W / 2, FX_B + SHAFT_W / 2
    h0, h1 = FX_B - ARROW_W / 2, FX_B + ARROW_W / 2
    hy = ARROW_TOP + 0.44
    base = FRAME_Y
    pts = [(a, base), (a, hy), (h0, hy), (FX_B, ARROW_TOP), (h1, hy), (b, hy), (b, base)]
    return poly(s, pts, PALE, "Benefit arrow")


def tiles(s, ts, more):
    mw = 0.98 if more else 0
    n = len(ts)
    gut = 0.16
    w = (R_ - mw - L - (n - 1) * gut) / n
    y, h = FRAME_Y, BOTTOM - FRAME_Y
    hero = min(range(n), key=lambda k: abs(L + k * (w + gut) + w / 2 - FX_B))   # the tile under the arrow is the hero
    for i, t in enumerate(ts):
        role = f"Tile {i + 1}"
        g = group(s, role)
        x = L + i * (w + gut)
        on = i == hero
        named(box(g, x, y, w, h, fill=NAVY if on else PALEST), f"{role} fill")
        ink, sub = (WHITE, WHITE) if on else (NAVY, INK)
        ic = 0.46
        mark(g, t["icon"], x + 0.14, y + 0.12, ic, WHITE if on else BLUE, f"{role} icon", 1.9)
        write(g, x + 0.14 + ic + 0.1, y + 0.08, w - ic - 0.34, 0.54, [(t["text"], 1, True)], f"{role} heading", pt=H_PT, color=ink, floor=MIN_PT, anchor=MIDDLE)
        rule(g, x + 0.14, y + 0.68, x + w - 0.14, y + 0.68, f"{role} rule", color=PALE if on else BLUE, w=0.75)
        write(g, x + 0.14, y + 0.76, w - 0.28, h - 0.8, [(t["line"], 1, False)], f"{role} line", color=sub, floor=MIN_PT)
    if more:
        write(s, R_ - mw + 0.1, y + 0.08, mw - 0.1, 0.54, [(more, 1, False)], "More label", color=INK, floor=MIN_PT, anchor=MIDDLE)


def draw(slide, content):
    named(box(slide, 0, TOP - 0.02, 13.333, BOTTOM - TOP + 0.06, fill=WHITE), "Content backdrop")
    block(slide, "Left block", content["left"], L, TXT_W, BLUE)
    block(slide, "Right block", content["right"], R_ - TXT_W, TXT_W, NAVY)
    rule(slide, FX_A - 0.47, GROUND, FX_B + 0.57, GROUND, "Ground line", color=PALE, w=1.5)
    figure(slide, "Figure one", FX_A, 2.5, "8FC1DC", 3, BLUE, 0)
    frame(slide)
    figure(slide, "Figure two", FX_B, 3.08, BLUE, 9, NAVY, 0)
    # thin leaders tie each text block to its figure
    for k, (x0, x1, y) in enumerate(((L + TXT_W + 0.04, FX_A - 2.5 * 0.18 - 0.02, GROUND - 2.5 * 0.56), (FX_B + 3.08 * 0.18 + 0.02, R_ - TXT_W - 0.04, GROUND - 3.08 * 0.56))):
        pass
    tiles(slide, content["tiles"][:5], content.get("more"))
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d5p9", draw, CONTENT, "s7_d5p9.pptx", NOTES)
    make("s7_d5p9", draw, [ALT, ALT2], "s7_d5p9_alt.pptx", NOTES)
    make("s7_d5p9", draw, STRESS, "s7_d5p9_stress.pptx", NOTES)
