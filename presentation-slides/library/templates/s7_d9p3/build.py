"""Blank design template: items climbing a rising line. One thin line rises across the page on a slim wedge that thickens as it climbs and
turns from pale to blue at the phase change. Icon discs sit on the line and grow as it rises; each item's text starts just below
its disc, so the words climb with the line. The last disc is the hero, in red, tied to the red heading of the closing note. A closing note uses
the white under the high end.
Form taken from a professional deck (dots on a rising line, loose icons above and staggered text below), made better: the icons are held in discs on
the line, phase is shown by tone, the end point is marked, and the empty corner carries what it means.
All words live in CONTENT; draw() holds layout only. Takes 6 to 10 items. Needs qkit.py and dkit.py in this folder. All editable PowerPoint."""
from dkit import ground
from kit import RED  # noqa: E402
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, curve, group, make, mark, named, plain, poly, rgb, rule, tidy_footer, write)

ICONS = ["store", "factory", "package", "truck", "banknote", "trending-down", "bar-chart-3", "cloud", "globe", "shield-check"]
WORDS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


TX = ["Markets close to trade and assets", "Raw goods run short for makers", "Food prices climb across regions", "Supply chains break at key points", "Prices and rates rise together", "Markets swing hard and often", "Growth slows in the real economy", "New tech reshapes how work is done", "Trade blocs realign around power", "Rules tighten on trade and data"]


def items(n, t=None, h="Item {}"):
    return [{"heading": h.format(WORDS[i]), "text": t or TX[i], "icon": ICONS[i]} for i in range(n)]


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "phases": [{"heading": "Phase heading one", "text": "Short line on what is already under way across the items at the low end of the line"},
               {"heading": "Phase heading two", "text": "Short line on what may come later and when it could land"}],
    "split": 5,
    "key": "Band width grows with the size of the impact",
    "close": {"heading": "What the red end point means", "text": "The later items may hit hardest, so plans must cover them now, not when they land"},
    "items": items(9),
}
ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit", items=items(6), split=3)
ALT2 = dict(CONTENT, items=items(10, "Short line on what happens"), split=6)
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              phases=[{"heading": "A longer phase heading one", "text": "A longer line on what is already under way, to the end of two lines"},
                      {"heading": "A longer phase two", "text": "A longer line on what may come"}],
              items=items(9, "A longer line on what is happening", "Longer item {}"))

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Phase heading 26, phase line 70. Item heading 16, item text 40 with 9 items, 28 with 10. Closing heading 24, closing line 90, one line. Band key 50.
Each item is one group: disc, icon and text. Items rise along the line by position, so keep the order. Set 'split' to the number of items in the first phase: those discs are white, the rest navy.
The last disc is the largest and red because the line ends there. Change an icon by picking another from the icon library.
Start from the alt file: slide 2 has 6 items, slide 3 has 10. The main file has 9."""

YL, YR = 4.30, 2.50        # the line at the left and right margins
D0, D1 = 0.56, 0.96        # disc size at the two ends


def top_at(x):
    return YL + (YR - YL) * (x - L) / (R_ - L)


def wedge(s, x0, x1, col, name):
    """A slim wedge under the line that thickens as it climbs."""
    th = lambda x: 0.03 + 0.30 * (x - L) / (R_ - L)
    poly(s, [(x0, top_at(x0)), (x1, top_at(x1)), (x1, top_at(x1) + th(x1)), (x0, top_at(x0) + th(x0))], col, name)


def draw(slide, content):
    ground(slide)
    its = content["items"][:10]
    n = len(its)
    split = min(content.get("split", n // 2), n - 1)
    cw = (R_ - L) / n
    dsp = D0 + (D1 - D0) * split / (n - 1)
    xs = L + split * cw + cw / 2 - dsp / 2         # the tone changes at the edge of the first disc of phase two
    g = group(slide, "Rising line")
    wedge(g, L, xs, PALE, "Phase one wedge")
    wedge(g, xs, R_, BLUE, "Phase two wedge")
    curve(g, [(L, top_at(L)), (R_, top_at(R_))], "Rising axis", color=NAVY, w=1.5, head=False)
    write(g, L + 0.05, top_at(L + cw / 2) + D0 / 2 + 0.12 + 0.86, 2.6, 0.5, [(content["key"], 1, False)], "Band key", color="5E6E7A", floor=MIN_PT)
    for i, it in enumerate(its):
        role = f"Item {i + 1}"
        g = group(slide, role)
        x = L + i * cw
        cx = x + cw / 2
        y = top_at(cx)
        d = D0 + (D1 - D0) * i / (n - 1)
        last = i == n - 1
        first = i < split
        col = RED if last else WHITE if first else NAVY
        named(box(g, cx - d / 2, y - d / 2, d, d, fill=col, line=RED if last else NAVY, lw=1.75, kind=MSO_SHAPE.OVAL), f"{role} disc")
        mark(g, it["icon"], cx - d * 0.3, y - d * 0.3, d * 0.6, NAVY if first else WHITE, f"{role} icon", 1.6)
        ty = y + d / 2 + 0.12                     # one gap below the base of every disc
        tb = write(g, x + 0.05, ty, cw - 0.09, 0.98, [(it["heading"], 1, True), (plain(it["text"]), 1, False)], f"{role} text", color=INK, floor=MIN_PT)
        tb.fill.solid()
        tb.fill.fore_color.rgb = rgb(WHITE)
    # phase names: first phase in the white above the low end, second above the high end
    p = content["phases"]
    g = group(slide, "Phase one")
    write(g, L, TOP + 0.04, 6.4, 1.0, [(p[0]["heading"], 22 / BODY_PT, True), (p[0]["text"], 1, False)], "Phase one text", color=NAVY, floor=BODY_PT)
    g = group(slide, "Phase two")
    write(g, R_ - 5.6, TOP + 0.04, 5.6, 0.72, [(p[1]["heading"], 22 / BODY_PT, True), (p[1]["text"], 1, False)], "Phase two text", color=NAVY, floor=BODY_PT, align=PP_ALIGN.RIGHT).text_frame.paragraphs[1].runs[0].font.color.rgb = rgb(INK)
    # what it means, in the white under the high end
    c = content["close"]
    g = group(slide, "Closing note")
    nx = L
    ny = BOTTOM - 0.92
    rule(g, nx, ny, R_, ny, "Closing rule", color=RED, w=1.5)
    tb = write(g, nx, ny + 0.06, R_ - nx, 0.8, [(c["heading"], H_PT / BODY_PT, True), (c["text"], 1, False)], "Closing text", color=RED, floor=BODY_PT)
    tb.text_frame.paragraphs[1].runs[0].font.color.rgb = rgb(INK)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d9p3", draw, CONTENT, "s7_d9p3.pptx", NOTES)
    make("s7_d9p3", draw, [ALT, ALT2], "s7_d9p3_alt.pptx", NOTES)
    make("s7_d9p3", draw, STRESS, "s7_d9p3_stress.pptx", NOTES)
