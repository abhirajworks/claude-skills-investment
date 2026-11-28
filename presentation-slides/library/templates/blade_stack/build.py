"""Blank design template: a navy side panel frames the page; beside it a stack of blade shapes, joined by down arrows, each with
an icon tile, and each tied by a line and a bracket to its own points. Form taken from Booz Allen, page 5, and made richer.
All words live in CONTENT; draw() holds layout only. Takes 2 to 5 blades.
Needs qkit.py in this folder. All editable PowerPoint, no pictures. Each blade is one named group with its arrow, line, bracket and points."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP,
                  WHITE, bold_leads, box, bullets, group, make, mark, named, plain, poly, rule, tidy_footer, write)
from kit import _width, lines_needed  # noqa: E402

PANEL = {
    "label": "Section label",
    "heading": "Panel heading states the frame of the page in one full line of words",
    "body": "Short supporting line goes here, to say why these building blocks were chosen, how they work together and what each one needs from the others, so the panel reads in full across six lines of text",
    "hero": "XX%",
    "hero_line": "Short line on what the number measures and over which period",
    "close": "What it adds up to: | short line on the single result the blocks deliver together",
}


def blade(head, ic, n=2):
    return {"heading": head, "icon": ic, "body": "Short supporting line goes here, to say what this block does and how, set out across three lines",
            "points": ["Lead words | of this point go here, then the rest of the line runs on to the end of a second line"] * n}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "panel": PANEL,
    "blades": [blade("Blade heading one", "rocket", 3), blade("Blade heading two", "users", 3), blade("Blade heading three", "settings", 3)],
}

ALT = {
    "title": "Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    "source": "Source: add source",
    "panel": PANEL,
    "blades": [blade("Blade heading one", "rocket", 3), blade("Blade heading two", "settings", 3)],
}

ALT2 = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "panel": PANEL,
    "blades": [dict(blade(f"Blade heading {w}", i, 2), body="Short supporting line goes here, in two lines of text",
                    points=["Lead words | of this point go here, then the rest", "Lead words | of this point go here"])
               for w, i in (("one", "rocket"), ("two", "users"), ("three", "settings"), ("four", "shield-check"))],
}

ALT3 = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "panel": PANEL,
    "blades": [dict(blade(f"Blade heading {w}", i, 2), body="Short line on what this block does",
                    points=["Lead words | of this point go here, then the rest", "Lead words | of this point go here"])
               for w, i in (("one", "rocket"), ("two", "users"), ("three", "settings"), ("four", "shield-check"), ("five", "gauge"))],
}

LONG = "Lead words | of a longer point run on here, to the end of two full lines"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "panel": {"label": "A longer section label",
              "heading": "A longer panel heading states the frame of the page in two full lines of words",
              "body": "A longer supporting line goes here, to say why these building blocks were chosen, how they work together and in what order, across five lines",
              "hero": "Rs 1,250 to 1,500 Cr", "hero_line": "A longer line on what the number measures and over which period",
              "close": "What it adds up to: | a longer line on the single result the blocks deliver together"},
    "blades": [{"heading": "A longer blade heading here", "icon": i, "body": "A longer supporting line goes here, to say what this block does and why",
                "points": [LONG, LONG]} for i in ("rocket", "users", "settings", "shield-check")],
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Panel label 24. Panel heading 80. Panel text 200. Number 22, for example Rs 1,250 to 1,500 Cr; it drops a size by itself if long. Number line 70. Closing line 90.
Blade heading 28. Blade text 100 with 3 blades, 55 with 4, 35 with 5. Points: up to 3 a blade at 100 each with 3 blades; 2 a blade with 4 or 5 blades.
Bold lead words: select the first words of each point and bold them.
The blades run top to bottom in order, so the arrows point down. All blades share one blue; the side panel is navy.
To add or remove a blade, start from the alt file: slide 2 has 2 blades, slide 3 has 4, slide 4 has 5. The main file has 3. Each blade is one group with its icon tile, arrow, line, bracket and points, so copy or delete the group and close up the stack."""

# grid, inches
PANEL_W = 3.30
PAD = 0.24
G = 0.30                         # gap between the panel and the stack
BX = L + PANEL_W + G             # left edge of the stack
TILE_W = 1.50
BR = 9.05                        # right tip of each blade
SLANT = 0.55
TIE = 0.40                       # length of the line from blade to bracket
BRK = BR - SLANT / 2 + TIE       # bracket x
PX = BRK + 0.18                  # points start
ARROW_GAP = 0.34


def cubic(p0, p1, p2, p3, n=10):
    out = []
    for k in range(1, n + 1):
        t = k / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.04) * pt * 1.2 / 72 + 0.1


def side_panel(s, p):
    g = group(s, "Side panel")
    named(box(g, L, TOP, PANEL_W, BOTTOM - TOP, fill=NAVY), "Side panel fill")
    x, w = L + PAD, PANEL_W - 2 * PAD
    pt = HERO_PT
    for size in (HERO_PT, 22, H_PT):
        if _width(p["hero"], size, True) <= w - 0.04:
            pt = size
            break
    y = TOP + PAD - 0.04
    write(g, x, y, w, 0.3, [(p["label"], 1, True)], "Side panel label", color=PALE, floor=MIN_PT, anchor=MIDDLE)
    y += 0.34
    rule(g, x, y, x + 0.6, y, "Side panel label rule", color=PALE, w=2.0)
    y += 0.14
    h = tall(p["heading"], H_PT, w, True)
    write(g, x, y, w, h, [(p["heading"], 1, True)], "Side panel heading", pt=H_PT, color=WHITE, floor=MIN_PT)
    y += h + 0.06
    h = tall(p["body"], BODY_PT, w)
    write(g, x, y, w, h, [(p["body"], 1, False)], "Side panel text", color=WHITE, floor=MIN_PT)
    # the number and the closing line sit at the foot of the panel
    hc = tall(p["close"], BODY_PT, w)
    hl = tall(p["hero_line"], BODY_PT, w)
    hh = tall(p["hero"], pt, w, True)
    top_end = y + h
    y = BOTTOM - PAD + 0.06 - hc
    tb = write(g, x, y, w, hc, [(plain(p["close"]), 1, False)], "Side panel closing line", color=WHITE, floor=MIN_PT)
    bold_leads(tb, [p["close"]])
    rule(g, x, y - 0.1, x + w, y - 0.1, "Side panel closing rule", color=PALE, w=0.75)
    # the number block sits midway in the room left between the text and the closing line
    block = 0.1 + hh - 0.02 + hl
    room = (y - 0.2) - top_end
    y = top_end + max(0.1, (room - block) / 2) + 0.1
    rule(g, x, y - 0.1, x + w, y - 0.1, "Side panel number rule", color=PALE, w=0.75)
    write(g, x, y, w, hh, [(p["hero"], 1, True)], "Side panel number", pt=pt, color=WHITE, floor=pt)
    write(g, x, y + hh - 0.02, w, hl, [(p["hero_line"], 1, False)], "Side panel number line", color=WHITE, floor=MIN_PT)


def one_blade(s, i, b, y, h, last):
    role = f"Blade {i + 1}"
    g = group(s, role)
    t = named(box(g, BX, y, TILE_W + 0.4, h, fill=PALEST, kind=MSO_SHAPE.ROUNDED_RECTANGLE), f"{role} icon tile")
    t.adjustments[0] = min(0.18 / min(TILE_W, h), 0.5)
    k = min(0.62, h * 0.5)
    mark(g, b["icon"], BX + (TILE_W - 0.42 - k) / 2 + 0.12, y + (h - k) / 2, k, NAVY, f"{role} icon", 1.6)
    # the blade: a swept left edge, a flat top and a slanted right end
    x0 = BX + TILE_W - 0.55
    pts = [(x0, y + h)] + cubic((x0, y + h), (x0 + 0.42, y + h), (x0 + 0.22, y), (x0 + 0.78, y))
    pts += [(BR - SLANT, y), (BR, y + h)]
    poly(g, pts, BLUE, f"{role} shape")
    tx = x0 + 0.62
    tw = BR - SLANT - 0.05 - tx
    paras = [(b["heading"], H_PT / BODY_PT, True), (b["body"], 1, False)]
    write(g, tx, y + 0.04, tw, h - 0.08, paras, f"{role} text", color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    mx = BR - SLANT / 2
    rule(g, mx, y + h / 2, BRK, y + h / 2, f"{role} tie line", color=NAVY, w=2.25)
    bh = min(h - 0.12, 1.3)
    rule(g, BRK, y + (h - bh) / 2, BRK, y + (h + bh) / 2, f"{role} bracket", color=NAVY, w=2.25)
    tb = write(g, PX, y, R_ - PX, h, [(plain(t), 1, False) for t in b["points"]], f"{role} points", color=INK, floor=MIN_PT, anchor=MIDDLE)
    bold_leads(tb, b["points"])
    bullets(tb, BLUE)
    if not last:
        aw, ah = 0.40, ARROW_GAP - 0.06
        ax = x0 + 0.62 + 0.4
        named(box(g, ax, y + h + 0.03, aw, ah, fill=NAVY, kind=MSO_SHAPE.DOWN_ARROW), f"{role} arrow")


def draw(slide, content):
    side_panel(slide, content["panel"])
    blades = content["blades"][:5]
    n = len(blades)
    h = (BOTTOM - TOP - (n - 1) * ARROW_GAP) / n
    h = min(h, 1.9)
    top = TOP + (BOTTOM - TOP - n * h - (n - 1) * ARROW_GAP) / 2
    for i, b in enumerate(blades):
        one_blade(slide, i, b, top + i * (h + ARROW_GAP), h, i == n - 1)
    tidy_footer(slide)


if __name__ == "__main__":
    make("blade_stack", draw, CONTENT, "blade_stack.pptx", NOTES)
    make("blade_stack", draw, [ALT, ALT2, ALT3], "blade_stack_alt.pptx", NOTES)
    make("blade_stack", draw, STRESS, "blade_stack_stress.pptx", NOTES)
