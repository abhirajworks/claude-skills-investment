"""Blank design template: voices into players. A column of quotes on the left states the need. One full-height arrow carries
that need across the page into a map of the players who answer it: rows grouped by category, each with an icon, its name and
its points. The one row that breaks the pattern stands out as a solid block with a flag.
Form taken from a professional deck and made richer. All words live in CONTENT; draw() holds layout only.
Needs qkit.py and b7a_kit.py in this folder. All editable PowerPoint, no pictures. Each quote and each player row is a named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP,
                  WHITE, box, bullets, group, make, mark, named, poly, rule, tidy_footer, write)
from b7a_kit import clean_page, rich
from qkit import MSO_ANCHOR
from kit import lines_needed, Inches  # noqa: E402

Q = "Short quote goes here in the speaker's words, with the *key phrase set in bold* and one clause more"
PT = ["Short supporting point goes here, to say what this player does", "Short point on how it works and what makes it differ from others"]


def player(name, icon, outlier=False):
    return {"name": name, "icon": icon, "points": PT, "outlier": outlier}


def voices(n):
    return [{"text": Q, "who": "Speaker role"} for _ in range(n)]


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "quotes_head": "What people say",
    "need": "The need in a line",
    "groups": [{"name": "Group one", "players": [player("Player one", "building")]},
               {"name": "Group two", "players": [player("Player two", "layers"), player("Player three", "rocket"), player("Player four", "compass", True)]}],
    "flag": "Short flag on why this one differs",
    "voices": voices(4),
    "takeaway": "Takeaway line states what *the page means*, in one full sentence of words",
}
ALT = dict(CONTENT, voices=voices(3), groups=[{"name": "Group one", "players": [player("Player one", "building"), player("Player two", "layers")]},
                                              {"name": "Group two", "players": [player("Player three", "compass", True)]}])
ALT2 = dict(CONTENT, voices=voices(4), groups=[{"name": "Group one", "players": [player("Player one", "building"), player("Player two", "layers")]},
                                               {"name": "Group two", "players": [player("Player three", "rocket"), player("Player four", "target")]},
                                               {"name": "Group three", "players": [player("Player five", "compass", True)]}])
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              need="The longer need in one line",
              flag="A longer flag on why this one differs from the rest",
              quotes_head="A longer quotes heading",
              voices=[{"text": "A longer quote goes here in the speaker's words, with the *longer key phrase in bold* and one clause more", "who": "A longer speaker role"}] * 4,
              groups=[{"name": "Longer group", "players": [dict(p, name="Longer player", points=["A longer supporting point goes here, to say what this player does and for whom it works", "A longer point on how it works and what makes it differ from others"]) for p in g["players"]]} for g in CONTENT["groups"]],
              takeaway="*A longer takeaway line* states what the page means, and runs on to the end of the band")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Quotes heading 24. Quote 100, 3 or 4 of them. Speaker role 24. Need 24, three lines. Group name 14. Player name 16. Point 75, 2 a row. Flag 44. Takeaway 100.
Put a star on each side of quote words to bold them, for example *key phrase*, then rebuild. By hand, select the words and press bold.
Set outlier to true on the one player that breaks the pattern: it becomes the solid block, and its flag sits on it.
The arrow holds the need the quotes add up to. Keep it to one short line. Icons stand in for logos: delete the icon and place the logo in the same circle.
To change counts, start from the alt file: slide 2 has 3 quotes and 3 players; slide 3 has 3 groups and 5 players. The main file has 4 quotes and 4 players. Each quote and each row is one group."""

Q_W = 3.48
WEDGE_TOP = 0.26   # the scale starts thin
WEDGE_BOT = 1.00   # and grows to this width at the foot
TAKE_H = 0.50
G = 0.16
TILE = 0.60


def turn(sh):
    """Stand a text box on end, reading up the page. The box is laid out flat, then the shape itself is turned."""
    sh.rotation = 270
    return sh


def draw(s, c):
    clean_page(s)
    take_y = BOTTOM - TAKE_H
    bot = take_y - G
    # quotes: no box. A quote mark, a thin left rule, the words, and the speaker under a short rule
    g = group(s, "Quotes heading")
    write(g, L, TOP, Q_W, 0.34, [(c["quotes_head"], 1, True)], "Quotes heading text", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    rule(g, L, TOP + 0.36, L + Q_W, TOP + 0.36, "Quotes heading rule", color=NAVY, w=2.0)
    vs = c["voices"][:4]
    qy = TOP + 0.46
    qh = (bot - qy - (len(vs) - 1) * 0.12) / len(vs)
    qx = L + 0.40
    for i, v in enumerate(vs):
        y = qy + i * (qh + 0.12)
        g = group(s, f"Quote {i + 1}")
        th = lines_needed(v["text"].replace("*", ""), BODY_PT, False, Q_W - qx + L - 0.08) * BODY_PT * 1.22 / 72 + 0.14
        top_ = y + (qh - th - 0.34) / 2
        rule(g, qx - 0.14, top_, qx - 0.14, top_ + th + 0.34, f"Quote {i + 1} rule", color=MID, w=2.25)
        write(g, L + 0.01, top_ - 0.12, 0.40, 0.60, [("“", 1, True)], f"Quote {i + 1} mark", pt=30, color=MID, floor=30, anchor=MSO_ANCHOR.TOP)
        ty = top_ + 0.05
        tb = write(g, qx, ty, L + Q_W - qx, th, [(v["text"].replace("*", ""), 1, False)], f"Quote {i + 1} text", color=INK, floor=MIN_PT, anchor=MSO_ANCHOR.BOTTOM)
        rich(tb, 0, v["text"])
        write(g, qx, ty + th + 0.02, L + Q_W - qx, 0.28, [(v["who"], 1, False)], f"Quote {i + 1} speaker", color=BLUE, floor=MIN_PT, anchor=MIDDLE)

    # the scale: a pale wedge that grows from thin to wide, with the need turned along it
    ax = L + Q_W + 0.20
    g = group(s, "Need scale")
    poly(g, [(ax, TOP), (ax + WEDGE_TOP, TOP), (ax + WEDGE_BOT, bot), (ax, bot)], PALE, "Need scale shape")
    rule(g, ax + WEDGE_TOP, TOP, ax + WEDGE_BOT, bot, "Need scale edge", color=MID, w=1.5)
    hh, tw = 0.44, bot - TOP - 0.40
    cx, cy = ax + 0.30, (TOP + bot) / 2
    turn(write(g, cx - tw / 2, cy - hh / 2, tw, hh, [(c["need"], 1, True)], "Need text", pt=H_PT, color=NAVY,
               floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER))

    # the map: rows grouped by a thin colour tab and a group name over them
    px = ax + WEDGE_BOT + 0.28
    gs = c["groups"]
    n = sum(len(x["players"]) for x in gs)
    HEAD = 0.36
    room = bot - TOP - len(gs) * HEAD - (len(gs) - 1) * 0.0
    rh = room / n
    y = TOP
    for gi, gr in enumerate(gs):
        h = HEAD + len(gr["players"]) * rh
        g = group(s, f"Category {gi + 1}")
        write(g, px, y, R_ - px, HEAD - 0.02, [(gr["name"], 1, True)], f"Category {gi + 1} name", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
        rule(g, px, y + HEAD, R_, y + HEAD, f"Category {gi + 1} rule", color=NAVY, w=2.0)
        yy = y + HEAD
        for pi, p in enumerate(gr["players"]):
            hero = p.get("outlier")
            gg = group(s, f"{p['name']} row")
            x0 = px
            if hero:        # the odd one out: a pale field and a flag line, not a heavy block
                named(box(gg, x0, yy + 0.02, R_ - x0, rh - 0.04, fill=PALEST), "Outlier field")
                named(box(gg, x0, yy + 0.02, 0.06, rh - 0.04, fill=MID), "Outlier edge")
            if pi:
                rule(gg, x0, yy, R_, yy, f"{p['name']} rule", color=PALE, w=1.0)
            cy = yy + rh / 2
            dx = x0 + 0.16
            named(box(gg, dx, cy - TILE / 2, TILE, TILE, fill=WHITE if hero else PALEST, line=PALE if hero else None,
                      lw=1.25, kind=MSO_SHAPE.ROUNDED_RECTANGLE), f"{p['name']} tile")
            mark(gg, p["icon"], dx + 0.13, cy - TILE / 2 + 0.13, TILE - 0.26, NAVY, f"{p['name']} icon", 1.5)
            nx = dx + TILE + 0.14
            nw = 1.34
            write(gg, nx, yy + 0.06, nw, rh - 0.08, [(p["name"], 1, True)], f"{p['name']} name", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
            bx = nx + nw + 0.10
            paras = ([(c["flag"], 1, True, NAVY)] if hero else []) + [(x, 1, False) for x in p["points"]]
            tb = write(gg, bx, yy + 0.05, R_ - bx - 0.14, rh - 0.10, paras, f"{p['name']} points", color=INK, floor=MIN_PT, anchor=MIDDLE)
            bullets(tb, MID if hero else BLUE, skip=1 if hero else 0)
            if hero:           # the flag starts on the same edge as the bullet text
                tb.text_frame.paragraphs[0]._p.get_or_add_pPr().set("marL", str(Inches(0.14)))
            yy += rh
        y += h

    g = group(s, "Takeaway")
    named(box(g, L, take_y, R_ - L, TAKE_H, fill=NAVY), "Takeaway fill")
    tb = write(g, L + 0.30, take_y + 0.04, R_ - L - 0.60, TAKE_H - 0.08, [(c["takeaway"].replace("*", ""), 1, False)], "Takeaway text", pt=H_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    rich(tb, 0, c["takeaway"], italic=False)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d1p23", draw, CONTENT, "s7_d1p23.pptx", NOTES)
    make("s7_d1p23", draw, [ALT, ALT2], "s7_d1p23_alt.pptx", NOTES)
    make("s7_d1p23", draw, STRESS, "s7_d1p23_stress.pptx", NOTES)
