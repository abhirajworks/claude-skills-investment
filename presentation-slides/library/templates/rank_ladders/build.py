"""Template: one ranked ladder pointing into three ladders, with changes highlighted. Form studied from a professional deck.
Blank template. The overall ranking sits in a filled arrow that points at the ladders by segment. Rungs line up across the page.
An item that is not in the overall ladder is filled. A moved item shows its places gained or lost, worked out from CONTENT.
Edit CONTENT only. draw() takes any number of rungs and ladders. In a ladder, a rung is the number of an overall item, or new text."""
from rr_kit import (BLUE, BODY, CENTER, GUT, HEADING, INK, L, LEFT, MSO_SHAPE, NAVY, PAD, PALE, PALEST, R_, RIGHT, WHITE,
                    _width, box, group, icon, make, named, rr, shape, tx)

NAMES = ["Item one", "Item two", "Item three", "Item four", "Item five", "Item six", "Item seven", "Item eight"]
LINE = "Short supporting line"
CLOSE = "Short closing line goes here"


def overall(n, value="XX%"):
    return [{"name": NAMES[i], "line": LINE, "value": value} for i in range(n)]


def new(t="New item"):
    return {"name": t}


CONTENT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "question": "Question put to respondents goes here in full, in the words used, and runs to about one line of the page",
    "left": {"heading": "Heading one", "line": "Short line here"},
    "left_close": CLOSE,
    "overall": overall(6),
    "ladders": [
        {"heading": "Heading two", "line": "Short line here", "icon": "globe", "rungs": [0, 2, 1, 3, new(), new("Item seven")], "close": CLOSE},
        {"heading": "Heading two", "line": "Short line here", "icon": "users", "rungs": [0, 2, new("Item eight"), 1, 4, new("Item nine")], "close": CLOSE},
        {"heading": "Heading two", "line": "Short line here", "icon": "store", "rungs": [0, 1, 4, new("Item nine"), new("Item ten"), 2], "close": CLOSE},
    ],
    "key_new": "Not in overall top six",
    "key_move": "+X: places gained on the overall rank",
    "note": "Short supporting line for reading the ladders goes here",
}

ALT = dict(CONTENT, overall=overall(8), key_new="Not in overall top eight",
           ladders=[{"heading": "Heading two", "line": "Short line here", "icon": "globe", "rungs": [0, 2, 1, 3, new(), 5, 4, new("Item nine")], "close": CLOSE},
                    {"heading": "Heading two", "line": "Short line here", "icon": "users", "rungs": [1, 0, 2, new("Item nine"), 4, 3, 7, 6], "close": CLOSE}])

LONGN = "Longer item name goes here"
STRESS = dict(CONTENT,
              title="Action title states the finding in one full sentence and runs on to a second line, as a long title will on a real page",
              source="Source: add source, with a longer line that names the data room file, the model tab and the date of the management call",
              question="Question put to respondents goes here in full, in the words used, and runs past one line of the page to a second line, as a long survey question often will",
              left={"heading": "Longer heading one", "line": "Longer short line here"},
              overall=[{"name": f"{LONGN} {i + 1}", "line": "Longer supporting line for item", "value": "Rs 1,250 Cr"} for i in range(7)],
              ladders=[{"heading": "Longer heading two", "line": "Longer short line here", "icon": i, "close": "Longer closing line goes here, in full",
                        "rungs": [0, 2, 1, new("Longer new item name"), 3, 6, new("Longer new item name")]} for i in ("globe", "users", "store")],
              key_new="Not in overall top seven", note="Longer supporting line for reading the ladders")

LAD = lambda rungs, i: {"heading": "Heading two", "line": "Short line here", "icon": i, "rungs": rungs, "close": CLOSE}  # noqa: E731
ALT5 = dict(CONTENT, overall=overall(5), key_new="Not in overall top five",
            ladders=[LAD([0, 2, 1, new(), 3], "globe"), LAD([1, 0, 2, 4, 3], "users"), LAD([0, 1, new(), 2, 4], "store"), LAD([2, 0, 1, 3, new()], "wallet")])

NOTES = """How to fill this page.
Limits: title 90 characters. Question 150. Heading 20. Short line 26. Overall item name 26. Overall line 26. Overall value: up to 20 characters, so Rs 1,250 to 1,500 Cr fits at 12 pt. Ladder item name 22, or 40 on two lines. Closing line 34.
Ladders in CONTENT: give each rung the number of an overall item, counting from 0, or new text. A new item fills blue. A moved item shows its places gained or lost, and the file works this out. If you edit in PowerPoint, update the move by hand.
Add a rung: duplicate a rung group in each ladder, and shorten the others, or start from the alt file.
Start from: slide 2 of the alt file for 8 rungs and 2 ladders; slide 3 of the alt file for 5 rungs and 4 ladders."""

# grid, inches
TOP, Q_H, ROWS_END, KEY_Y, KEY_H = 1.12, 0.5, 6.36, 6.44, 0.32
LEFT_W, TIP = 3.9, 0.3
HEAD, FOOT, RING = 0.58, 0.4, 0.36
VAL_W = 1.42                                  # fixed slot: Rs 1,250 to 1,500 Cr fits on one line at 12 pt


def rung(s, role, rank, x, y, w, h, fill, line, ink, name_paras, ring_size):
    """A ring holds the rank. The bar runs out from behind it."""
    g = group(s, role)
    r = ring_size / 2
    named(rr(g, x + r, y, w - r, h, r=0.08, fill=fill, line=line, lw=0.75), role + " bar")
    named(box(g, x, y + h / 2 - r, ring_size, ring_size, fill=WHITE, line=NAVY, lw=1.5, kind=MSO_SHAPE.OVAL, paras=[(str(rank), 1, False)], pt=BODY, color=INK, inset=0.0, floor=BODY), role + " rank")
    return g


def draw(s, c):
    ov, lads = c["overall"], c["ladders"]
    n, m = len(ov), len(lads)
    names = [o["name"] for o in ov]

    # the question asked
    g = group(s, "Question")
    q = Q_H if len(c["question"]) < 150 else Q_H + 0.0
    named(rr(g, L, TOP, R_ - L, q, fill=PALE), "Question band")
    named(icon(g, "quote", L + PAD, TOP + q / 2 - 0.14, 0.28, color=NAVY, weight=1.75), "Question mark")
    tx(g, "Question text", L + PAD + 0.38, TOP - 0.02, R_ - L - 2 * PAD - 0.38, q + 0.04, [(c["question"], 1, False)])

    y0 = TOP + q + 0.08
    ry0 = y0 + HEAD + 0.03
    ry1 = ROWS_END - FOOT - 0.03
    pitch = (ry1 - ry0) / n
    h = pitch - 0.06
    ring = min(RING, h)

    # overall ladder inside the filled arrow
    sh = named(box(s, L, y0, LEFT_W, ROWS_END - y0, fill=NAVY, kind=MSO_SHAPE.PENTAGON), "Overall arrow")
    sh.adjustments[0] = TIP / min(LEFT_W, ROWS_END - y0)
    k = c["left"]
    g = group(s, "Overall header")
    tx(g, "Overall heading", L + PAD, y0, LEFT_W - PAD - TIP, HEAD, [(k["heading"], HEADING / BODY, True), (k["line"], 1, False)], color=WHITE)
    vw = VAL_W
    rw = LEFT_W - PAD - TIP - 0.02
    for i, o in enumerate(ov):
        y = ry0 + i * pitch
        role = f"Overall rung {i + 1}"
        g = rung(s, role, i + 1, L + PAD, y, rw, h, PALE, None, INK, None, ring)
        x = L + PAD + ring + 0.08
        tx(g, role + " text", x, y - 0.03, rw - ring - 0.16 - vw, h + 0.06, [(o["name"], 1, True), (o["line"], 1, False)])
        tx(g, role + " value", L + PAD + rw - vw - 0.08, y, vw, h, [(o["value"], 1, True)], align=RIGHT)

    # ladders by segment
    lx = L + LEFT_W + GUT
    lw = (R_ - lx - GUT * (m - 1)) / m
    for j, a in enumerate(lads):
        x = lx + j * (lw + GUT)
        role = f"Ladder {j + 1}"
        g = group(s, role + " panel and header")
        named(rr(g, x, y0, lw, ROWS_END - y0, fill=PALE), role + " panel")
        isz = 0.34
        named(icon(g, a["icon"], x + PAD, y0 + HEAD / 2 - isz / 2, isz, color=BLUE, weight=1.5), role + " icon")
        tx(g, role + " heading", x + PAD + isz + 0.08, y0, lw - 2 * PAD - isz - 0.08, HEAD, [(a["heading"], HEADING / BODY, True), (a["line"], 1, False)])
        for i, r in enumerate(a["rungs"]):
            y = ry0 + i * pitch
            rl = f"{role} rung {i + 1}"
            isnew = isinstance(r, dict)
            name = r["name"] if isnew else names[r]
            fill, line, ink = (BLUE, None, WHITE) if isnew else (WHITE, None, INK)
            g2 = rung(s, rl, i + 1, x + 0.08, y, lw - 0.16, h, fill, line, ink, None, ring)
            move = "" if isnew or r == i else f"{r - i:+d}"
            mw = 0.32 if move else 0
            tx(g2, rl + " name", x + 0.08 + ring + 0.07, y, lw - 0.16 - ring - 0.12 - mw, h, [(name, 1, False)], color=ink)
            if move:
                tx(g2, rl + " move", x + lw - 0.14 - mw, y, mw, h, [(move, 1, True)], color=BLUE, align=RIGHT)
        tx(s, role + " closing line", x + PAD, ROWS_END - FOOT, lw - 2 * PAD, FOOT, [(a["close"], 1, False)])

    # overall foot: the closing line of the arrow
    if c.get("left_close"):
        tx(s, "Overall closing line", L + PAD, ROWS_END - FOOT, LEFT_W - PAD - TIP, FOOT, [(c["left_close"], 1, False)], color=WHITE)

    # key
    w = 0.42
    g = group(s, "Key new")
    named(rr(g, L, KEY_Y + 0.05, w, KEY_H - 0.1, r=0.06, fill=BLUE), "Key new swatch")
    tw = _width(c["key_new"], BODY, False) + 0.08
    tx(g, "Key new text", L + w + 0.08, KEY_Y, tw, KEY_H, [(c["key_new"], 1, False)])
    kx = L + w + 0.08 + tw + 0.3
    tw = _width(c["key_move"], BODY, False) + 0.08
    tx(s, "Key move", kx, KEY_Y, tw, KEY_H, [(c["key_move"], 1, False)])
    kx += tw + 0.3
    tx(s, "Reading line", kx, KEY_Y, R_ - kx, KEY_H, [(c["note"], 1, False)], color=BLUE, align=RIGHT)


def build():
    make("rank_ladders", draw, [CONTENT], "rank_ladders.pptx", "Rank ladders", NOTES)
    make("rank_ladders", draw, [ALT, ALT5], "rank_ladders_alt.pptx", "Rank ladders", NOTES)
    make("rank_ladders", draw, [STRESS], "rank_ladders_stress.pptx", "Rank ladders", NOTES)
    print("built")


if __name__ == "__main__":
    build()
