"""Blank design template: outlook verdicts. Each row is a subject with a ringed icon. Two evidence columns list its signals, each
marked good, bad or open by one symbol, and a full-height panel at the right turns them into one verdict arrow per row. The
angle of the arrow is the answer, so the eye can run down the panel and read the whole page.
Form taken from a professional deck and made richer. All words live in CONTENT; draw() holds layout only.
Needs qkit.py and b7a_kit.py in this folder. All editable PowerPoint, no pictures. Each row is a named group."""
import math

from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP,
                  WHITE, box, group, make, mark, named, poly, rule, tidy_footer, write)
from b7a_kit import clean_page

P, N, O = "+", "-", "?"
from qkit import bold_leads, plain
POOL = [(P, "Demand | rising in the core market"), (P, "Costs | easing across the main inputs"), (O, "Rules | unclear on how the change applies"),
        (O, "Pricing | open while new entrants test it"), (N, "Talent | short in the roles that matter"), (N, "Margins | thin as volumes shift away"),
        (P, "Base | steady with loyal repeat buyers"), (N, "Space | tight as sites reach capacity"), (N, "Model | shifting toward lower price points"),
        (P, "Funding | easy with more capital on offer"), (P, "Access | wider through new online routes"), (N, "Skills | gap in engineering and data"),
        (P, "Reach | growing in the newer regions"), (O, "Partners | still weighing their options"), (P, "Exits | strong as buyers return")]
A, B, C, D = POOL[0:3], POOL[3:6], POOL[6:9], POOL[9:12]
E_ = POOL[12:15]


def row(name, icon, left, right, verdict, word, hero=False):
    return {"name": name, "icon": icon, "left": left, "right": right, "verdict": verdict, "word": word, "hero": hero}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "heads": ["Segment", "Local signals", "Sector signals", "Outlook"],
    "rows": [row("Core retail", "film", A, B, 45, "Rising"), row("Wholesale", "tv", C, POOL[1:2] + POOL[13:14] + POOL[5:6], 0, "Flat"), row("Publishing", "book-open", POOL[9:10] + POOL[2:3] + POOL[8:9], POOL[6:7] + POOL[4:5] + POOL[11:12], None, "Open"),
             row("Advertising", "message-square", POOL[12:13] + POOL[3:4] + POOL[7:8], POOL[0:1] + POOL[10:11] + POOL[5:6], 45, "Rising"), row("New ventures", "rocket", D, E_, 90, "Strong", True)],
    "key": {"+": "Good signal", "-": "Bad signal", "?": "Open question"},
}
ALT = dict(CONTENT, rows=CONTENT["rows"][:4])
ALT2 = dict(CONTENT, rows=[dict(r, left=r["left"] + [(P, "Reach | growing in the newer regions")], right=r["right"] + [(N, "Key | phrase one more signal")]) for r in CONTENT["rows"][:3]])
LS = "Longer key phrase | then a longer signal"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              heads=["A longer row heading", "A longer column heading", "A longer column heading", "A longer verdict"],
              rows=[dict(r, name="A longer subject name", left=[(k, LS) for k, _ in r["left"]], right=[(k, LS) for k, _ in r["right"]], word="Longer word") for r in CONTENT["rows"]],
              key={"+": "A longer good signal", "-": "A longer bad signal", "?": "A longer open question"})

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Heading 26. Subject name 22, two lines. Signal 42, with bold lead words before the bar, up to 3 a cell with 5 rows, 4 with 3 rows. Verdict word 10. Key 24.
Each signal has a mark: + good, - bad, ? open. The mark is the only coding, so no colour is needed on the words.
Set hero to true on the one row whose verdict matters most: its band is solid navy with a larger arrow. verdict is the arrow angle in degrees: 90 straight up, 45 rising, 0 flat, -45 falling, -90 straight down. None shows a question mark. To change one by hand, rotate the arrow.
To change counts, start from the alt file: slide 2 has 4 rows; slide 3 has 3 rows with 4 signals each. The main file has 5 rows. Each row is one group."""

HEAD_H = 0.44
KEY_H = 0.42
LAB_W = 2.62
RING = 0.72
PANEL_W = 1.62
G = 0.22
MARK = {"+": ("check", BLUE), "-": ("x", INK), "?": ("help-circle", MID)}


def arrow(cx, cy, size, deg):
    """A broad block arrow around a centre, pointing up the page by deg degrees from level."""
    s = size / 2
    base = [(-s, -0.14 * size), (0.12 * size, -0.14 * size), (0.12 * size, -0.36 * size), (s, 0), (0.12 * size, 0.36 * size), (0.12 * size, 0.14 * size), (-s, 0.14 * size)]
    a = math.radians(-deg)
    return [(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)) for x, y in base]


def draw(s, c):
    clean_page(s)
    rows = c["rows"][:5]
    n = len(rows)
    px = R_ - PANEL_W
    top = TOP + HEAD_H + 0.08
    bot = BOTTOM - KEY_H
    rh = (bot - top) / n
    x1 = L + LAB_W + 0.20
    cw = (px - G - x1 - G) / 2
    x2 = x1 + cw + G

    # the verdict panel: one full-height shape holds the answer of every row
    g = group(s, "Verdict panel")
    write(g, px, TOP, PANEL_W, HEAD_H - 0.04, [(c["heads"][3], 1, True)], "Verdict heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    rule(g, px, TOP + HEAD_H, R_, TOP + HEAD_H, "Verdict rule", color=NAVY, w=2.0)

    g = group(s, "Column heads")
    for i, (x, w) in enumerate(((L, LAB_W), (x1, cw), (x2, cw))):
        write(g, x, TOP, w, HEAD_H - 0.04, [(c["heads"][i], 1, True)], f"Column {i + 1} heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
        rule(g, x, TOP + HEAD_H, x + w, TOP + HEAD_H, f"Column {i + 1} rule", color=NAVY, w=2.0)

    for j, r in enumerate(rows):
        y = top + j * rh
        mid = y + rh / 2
        g = group(s, f"Row {j + 1}")
        # the subject: its ringed icon and its name, no box
        named(box(g, L, mid - RING / 2, RING, RING, fill=BLUE, kind=MSO_SHAPE.OVAL), f"Row {j + 1} ring")
        mark(g, r["icon"], L + 0.17, mid - RING / 2 + 0.17, RING - 0.34, WHITE, f"Row {j + 1} icon", 1.5)
        write(g, L + RING + 0.14, mid - 0.40, LAB_W - RING - 0.16, 0.80, [(r["name"], 1, True)], f"Row {j + 1} name", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
        if j:
            rule(g, x1, y, px - G, y, f"Row {j + 1} rule", color=PALE, w=1.0)
        for side, x in (("left", x1), ("right", x2)):
            items = r[side][:4]
            lh = 0.235
            yy = mid - len(items) * lh / 2
            for k, (m, t) in enumerate(items):
                ic, col = MARK[m]
                mark(g, ic, x, yy + k * lh + 0.03, 0.18, col, f"Row {j + 1} {side} mark {k + 1}", 2.0)
                tb = write(g, x + 0.25, yy + k * lh, cw - 0.25, lh, [(plain(t), 1, False)], f"Row {j + 1} {side} signal {k + 1}", color=INK, floor=BODY_PT, anchor=MIDDLE)
                bold_leads(tb, [t])

        # the verdict: navy arrows on a pale column; the strongest row is the hero, solid navy with a larger white arrow
        g = group(s, f"Row {j + 1} verdict")
        hero = r.get("hero")
        if hero:
            named(box(g, px, y + 0.02, PANEL_W, rh - 0.04, fill=NAVY), f"Row {j + 1} verdict hero")
        elif j:
            rule(g, px + 0.14, y, R_ - 0.14, y, f"Row {j + 1} verdict rule", color=PALE, w=0.75)
        ax = px + 0.52
        col = WHITE if hero else NAVY
        size = min(rh - 0.24, 0.62) * (0.95 if hero else 0.60)
        if r["verdict"] is None:
            write(g, ax - 0.4, mid - 0.36, 0.8, 0.72, [("?", 1, True)], f"Row {j + 1} verdict mark", pt=H_PT * 2, color=col, floor=H_PT * 2, anchor=MIDDLE, align=PP_ALIGN.CENTER)
        else:
            poly(g, arrow(ax, mid, size, r["verdict"]), col, f"Row {j + 1} verdict arrow")
        write(g, px + 1.00, mid - 0.30, PANEL_W - 1.04, 0.60, [(r["word"], 1, hero)], f"Row {j + 1} verdict word", color=col, floor=BODY_PT, anchor=MIDDLE)

    g = group(s, "Key")
    xs_key = [L, L + 1.75, L + 3.50]
    for k, sym in enumerate(("+", "-", "?")):
        x = xs_key[k]
        ic, col = MARK[sym]
        mark(g, ic, x, bot + 0.12, 0.18, col, f"Key mark {k + 1}", 2.0)
        write(g, x + 0.25, bot + 0.08, 1.45, 0.26, [(c["key"][sym], 1, False)], f"Key text {k + 1}", color=INK, floor=BODY_PT, anchor=MIDDLE)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d2p29", draw, CONTENT, "s7_d2p29.pptx", NOTES)
    make("s7_d2p29", draw, [ALT, ALT2], "s7_d2p29_alt.pptx", NOTES)
    make("s7_d2p29", draw, STRESS, "s7_d2p29_stress.pptx", NOTES)
