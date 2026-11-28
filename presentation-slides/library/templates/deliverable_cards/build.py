"""Blank design template: icon cards in a grid, each with a blue head band, an output strip and points. One navy wedge
gathers the whole grid and points to the single statement they add up to. Form taken from a professional deck, page 13, and made richer.
All words live in CONTENT; draw() holds layout only. Takes 3 to 8 cards: 3 sit in one row, 4 to 8 in two rows.
Needs qkit.py in this folder. All editable PowerPoint, no pictures. Each card is one named group."""
import math

from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP,
                  WHITE, bold_leads, box, bullets, group, make, mark, named, plain, poly, rule, tidy_footer, write)
from kit import _width, lines_needed  # noqa: E402

POINT = "Lead words | of this point go here, then the rest of the line"
OUT = {"name": "Output name goes here", "line": "Format, length and owner"}


def card(lead, rest, ic, points=None):
    return {"lead": lead, "rest": rest, "icon": ic, "output": dict(OUT), "points": points or [POINT, POINT, "Lead words | then a short end"]}


SIX = [card("Heading", "one", "users"), card("Heading", "two", "package"), card("Heading", "three", "handshake"),
       card("Heading", "four", "route"), card("Heading", "five", "workflow"), card("Heading", "six", "server")]
for _c in SIX:
    _c["points"][2] = "Lead words | of the last point go here, then the rest"

STATEMENT = {
    "hero": "XX%",
    "hero_line": "Short line on what the number measures",
    "text": "Lead words | of the one statement the cards add up to go here, set out in full across four lines",
    "support": "Short supporting line goes here, to say how the outputs are used and by whom, across three lines",
    "next": "Next step: | short line on what happens once the outputs are signed off",
}

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "cards": SIX,
    "statement": STATEMENT,
}

ALT = {
    "title": "Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    "source": "Source: add source",
    "cards": SIX[:4],
    "statement": STATEMENT,
}

ALT2 = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "cards": [dict(c, points=c["points"] + ["Lead words | of a fourth point go here, then the rest of the line", "Lead words | of a fifth point go here, then the rest of the line", "Lead words | then a short end"]) for c in SIX[:3]],
    "statement": STATEMENT,
}

ALT3 = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "cards": [{"lead": "Heading", "rest": w, "icon": i, "output": {"name": "Output name here", "line": "Format and owner"},
               "points": ["Lead words | of this point go here, then the rest", "Lead words | of this point go here, then the rest", "Lead words | then an end"]}
              for w, i in (("1", "users"), ("2", "package"), ("3", "handshake"), ("4", "route"), ("5", "workflow"), ("6", "server"), ("7", "shield-check"), ("8", "gauge"))],
    "statement": STATEMENT,
}

LONG_POINT = "Lead words | of a longer point run on here, to the end of two full lines"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "cards": [{"lead": "Longer heading", "rest": "words", "icon": i, "output": {"name": "A longer output name here", "line": "Format, length and owner, date"},
               "points": [LONG_POINT, LONG_POINT, LONG_POINT]} for i in ("users", "package", "handshake", "route", "workflow", "server")],
    "statement": {"hero": "Rs 1,250 to 1,500 Cr", "hero_line": "A longer line on what the number measures",
                  "text": "Lead words | of the one statement the cards add up to go here, set out in full across five lines of this block",
                  "support": "A longer supporting line goes here, to say how the outputs are used, by whom and when, across four lines",
                  "next": "Next step: | a longer line on what happens once the outputs are signed off"},
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Card heading 26, as a bold lead word and a plain end, or 14 with 4 cards to a row. Output name 26, output line 34, or 18 and 18 with 4 to a row. Point 60 with 3 cards to a row, 50 with 4 to a row; up to 3 points a card, or 6 when the cards sit in one row.
Statement block: number 22, for example Rs 1,250 to 1,500 Cr; number line 45; statement 110; supporting line 100; next step 75.
Bold lead words: select the first words of each point or line and bold them.
All cards share one blue, so none looks ranked. The navy wedge gathers every card into the statement, so keep it the full height of the grid.
To add or remove a card, do not redraw. Start from the alt file: slide 2 has 4 cards, slide 3 has 3 tall cards in one row with 6 points each, slide 4 has 8. The main file has 6. Each card is one group, so copy or delete the group and space the row again."""

# grid, inches
G = 0.18                        # one gutter between cards, across and down
HEAD_H = 0.62
OUT_H = 0.62
PAD = 0.14
STATE_W = 3.05                  # statement block
WEDGE_W = 0.72
GRID_R = R_ - STATE_W - WEDGE_W - 2 * G
STATE_X = R_ - STATE_W


def one_card(s, i, cd, x, y, w, h):
    role = f"Card {i + 1}"
    g = group(s, role)
    named(box(g, x, y, w, HEAD_H, fill=BLUE), f"{role} head band")
    k = 0.40
    mark(g, cd["icon"], x + PAD, y + (HEAD_H - k) / 2, k, WHITE, f"{role} icon", 1.6)
    tb = write(g, x + PAD + k + 0.12, y, w - 2 * PAD - k - 0.12, HEAD_H, [(cd["lead"] + " " + cd["rest"], 1, False)], f"{role} heading", pt=H_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    bold_leads(tb, [cd["lead"] + " | " + cd["rest"]])
    oy = y + HEAD_H
    named(box(g, x, oy, w, OUT_H, fill=PALEST), f"{role} output strip")
    k2 = 0.34 if w > 2.6 else 0.28
    mark(g, "file-text", x + PAD + 0.03, oy + (OUT_H - k2) / 2, k2, NAVY, f"{role} output icon", 1.4)
    o = cd["output"]
    ox = PAD + k2 + 0.16
    write(g, x + ox, oy + 0.03, w - PAD - ox, OUT_H - 0.06, [(o["name"], 1, True, NAVY), (o["line"], 1, False)], f"{role} output", color=INK, floor=MIN_PT, anchor=MIDDLE)
    py = oy + OUT_H + 0.12
    tb = write(g, x + 0.02, py, w - 0.04, y + h - py, [(plain(t), 1, False) for t in cd["points"]], f"{role} points", color=INK, floor=MIN_PT)
    bold_leads(tb, cd["points"])
    bullets(tb, BLUE)
    rule(g, x, y + h, x + w, y + h, f"{role} foot rule", color=PALE, w=1.0)


def size_for(v, room):
    for pt in (HERO_PT, 22, H_PT):
        if _width(v, pt, True) <= room:
            return pt
    return H_PT


def statement(s, st, gx, top, bot):
    """The wedge and the one statement it points at."""
    g = group(s, "Wedge")
    mid = (top + bot) / 2
    poly(g, [(gx, top), (gx + WEDGE_W, mid), (gx, bot)], NAVY, "Wedge shape")
    g = group(s, "Statement")
    named(box(g, gx + WEDGE_W + 0.02, top, R_ - gx - WEDGE_W - 0.02, bot - top, fill=PALEST), "Statement field")
    x, w = STATE_X + PAD, STATE_W - 2 * PAD
    pt = size_for(st["hero"], w)

    def tall(t, size, bold=False):
        return lines_needed(plain(t), size, bold, w - 0.02) * size * 1.2 / 72 + 0.1

    blocks = [
        ("Statement number", [(st["hero"], 1, True, NAVY)], pt, tall(st["hero"], pt, True)),
        ("Statement number line", [(st["hero_line"], 1, False)], BODY_PT, tall(st["hero_line"], BODY_PT)),
        ("Statement text", [(plain(st["text"]), 1, False)], H_PT, tall(st["text"], H_PT, True)),
        ("Statement support", [(st["support"], 1, False)], BODY_PT, tall(st["support"], BODY_PT)),
        ("Statement next step", [(plain(st["next"]), 1, False)], BODY_PT, tall(st["next"], BODY_PT)),
    ]
    sp = 0.2
    total = sum(b[3] for b in blocks) + 3 * sp
    y = (top + bot) / 2 - total / 2
    for k, (name, paras, size, bh) in enumerate(blocks):
        if k in (2, 3, 4):
            rule(g, x, y + sp / 2 - 0.04, x + w, y + sp / 2 - 0.04, f"{name} rule", color=NAVY if k == 2 else MID, w=1.5 if k == 2 else 0.75)
            y += sp
        tb = write(g, x, y, w, bh, paras, name, pt=size, color=INK, floor=MIN_PT if size < H_PT else size)
        if name in ("Statement text", "Statement next step"):
            bold_leads(tb, [st["text"] if k == 2 else st["next"]])
        y += bh


def draw(slide, content):
    cards = content["cards"][:8]
    n = len(cards)
    rows = 1 if n <= 3 else 2
    cols = math.ceil(n / rows)
    w = (GRID_R - L - (cols - 1) * G) / cols
    if rows == 1:
        h = BOTTOM - TOP
        y0 = TOP
    else:
        h = (BOTTOM - TOP - G) / 2
        y0 = TOP
    for i, cd in enumerate(cards):
        r, c = divmod(i, cols)
        one_card(slide, i, cd, L + c * (w + G), y0 + r * (h + G), w, h)
    statement(slide, content["statement"], GRID_R + G, y0, y0 + rows * h + (rows - 1) * G)
    tidy_footer(slide)


if __name__ == "__main__":
    make("deliverable_cards", draw, CONTENT, "deliverable_cards.pptx", NOTES)
    make("deliverable_cards", draw, [ALT, ALT2, ALT3], "deliverable_cards_alt.pptx", NOTES)
    make("deliverable_cards", draw, STRESS, "deliverable_cards_stress.pptx", NOTES)
