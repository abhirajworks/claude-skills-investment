"""Blank design template: density columns. Each column is one team or unit, topped by a dot field whose density rises from
left to right (scale, intensity or headcount), then a heading, a role line, a description and two labelled lists. A navy
foot band gives each column its mode, a share number and a meter. Form taken from a professional deck (team of teams), made cleaner:
dot fields grow on one grid, lists get real labels and the shares get a meter. All words live in CONTENT; draw() holds
layout only. Takes 3 to 5 columns. Needs qkit.py in this folder. All editable PowerPoint, no pictures."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, bullets, group, make, named, plain, rule, tidy_footer, write)
from kit import _width, lines_needed  # noqa: E402

DESC = "Short supporting line goes here, to say what this team does and what it hands on"


def col(n, dots, share, value, mode="Mode of work heading", owns=2, inputs=2):
    return {"heading": f"Column heading {n}", "role": "Short role line for the team goes here", "text": DESC, "dots": dots,
            "lists": [{"label": "List label one", "items": ["Short item goes here"] * owns},
                      {"label": "List label two", "items": ["Short item goes here"] * inputs}],
            "mode": mode, "value": value, "value_line": "of the total goes here", "share": share}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "columns": [
        dict(col("one", 3, 0.05, "XX%", inputs=1), heading="Research team", role="Scans options and tests ideas",
             text="Keeps two or three scenarios live and hands one planning case to the other teams",
             lists=[{"label": "Owns", "items": ["Scenario models", "Market scans"]}, {"label": "Feeds", "items": ["Design team"]}]),
        dict(col("two", 4, 0.05, "XX%", inputs=1), heading="Design team", role="Turns options into a plan of moves",
             text="Uses the planning case to build a set of moves, each with a trigger and an owner",
             lists=[{"label": "Owns", "items": ["Move portfolio", "Trigger list"]}, {"label": "Feeds", "items": ["Decision team"]}]),
        dict(col("three", 7, 0.10, "XX%", inputs=1), heading="Decision team", role="Sets the pace and signs off moves",
             text="Runs the weekly rhythm, keeps the risk view current and tracks every move to done",
             lists=[{"label": "Owns", "items": ["Weekly rhythm", "Risk view"]}, {"label": "Feeds", "items": ["All four teams"]}]),
        dict(col("four", 12, 0.80, "XX%", inputs=1), heading="Delivery team", role="Carries out the moves on the ground",
             text="Builds the cross-functional crews that land each move and report the results back",
             lists=[{"label": "Owns", "items": ["Delivery crews", "Results report"]}, {"label": "Feeds", "items": ["Decision team"]}]),
    ]
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           columns=[col("one", 3, 0.15, "XX%"), col("two", 6, 0.35, "XX%"), col("three", 10, 0.50, "XX%")])
ALT2 = dict(CONTENT, columns=[dict(col(w, d, s, "XX%", owns=1, inputs=1), text="Short supporting line goes here, over two lines")
                              for w, d, s in (("one", 3, 0.05), ("two", 4, 0.10), ("three", 6, 0.15), ("four", 8, 0.25), ("five", 10, 0.45))])

LONG = "A longer item goes here in full"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              columns=[dict(c, heading="A longer column heading", role="A longer role line goes here now",
                            text="A longer supporting line goes here, to say what this team does and hands on",
                            lists=[{"label": "A longer list label", "items": [LONG, LONG]}, {"label": "A longer list label", "items": [LONG]}][:1 if i % 2 else 2],
                            mode="A longer mode of work heading", value="12.5% to 18.5%", value_line="of the total goes here")
                       for i, c in enumerate(CONTENT["columns"])])

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Column heading 26, role line 34, description 110 with 4 columns, 60 with 5.
List label 20, list items 32 each, up to 3 items over the two lists in each column (4 with 3 columns). Mode heading 30.
Number 14, for example 12.5% to 18.5%; it drops a size by itself if long. Number line 26.
dots sets how dense the dot field is: the number of dots on each side, 3 to 10. share sets the meter fill, 0 to 1.
To add or remove a column, start from the alt file: slide 2 has 3 columns, slide 3 has 5. The main file has 4.
Each column is one group with its dot field, text and foot, so copy or delete it and space the columns evenly."""

GUT = 0.30
BAND_H = 1.12
DOT_TOP, DOT_H = TOP + 0.08, 1.12


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.04) * pt * 1.2 / 72 + 0.08


def dot_field(g, role, cx, n, fill):
    side = min(DOT_H, 0.30 * (n - 1))
    sp = side / (n - 1)
    d = 0.085                              # one dot size: density shows in count and spacing only
    stag = n >= 6
    y0 = DOT_TOP + DOT_H - side            # all fields sit on one baseline
    k = 0
    for r in range(n):
        off = sp / 2 if stag and r % 2 else 0
        for c in range(n - (1 if off else 0)):
            k += 1
            x = cx - side / 2 + off + c * sp
            named(box(g, x - d / 2, y0 + r * sp - d / 2, d, d, fill=fill, kind=MSO_SHAPE.OVAL), f"{role} dot {k}")


def column(s, i, c, x, w, by, grid, hero):
    role = f"Column {i + 1}"
    g = group(s, role)
    nd = max(3, min(12, c["dots"]))
    dot_field(g, role, x + 0.1 + min(DOT_H, 0.30 * (nd - 1)) / 2, nd, NAVY if hero else BLUE)
    y = DOT_TOP + DOT_H + 0.16
    h = tall(c["heading"], H_PT, w, True)
    write(g, x, y, w, h, [(c["heading"], 1, True)], f"{role} heading", pt=H_PT, color=NAVY if hero else BLUE, floor=MIN_PT)
    y += h - 0.04
    h = tall(c["role"], BODY_PT, w)
    write(g, x, y, w, h, [(c["role"], 1, False)], f"{role} role line", color=INK, floor=MIN_PT)
    y += h + 0.06
    rule(g, x, y, x + 0.6, y, f"{role} heading rule", color=BLUE, w=2.0)
    y += 0.12
    h = tall(c["text"], BODY_PT, w)
    write(g, x, y, w, h, [(c["text"], 1, False)], f"{role} description", color=INK, floor=MIN_PT)
    for j, ls in enumerate(c["lists"]):
        y = grid[j]
        if not ls["items"]:
            continue
        write(g, x, y, w, 0.28, [(ls["label"], 1, True)], f"{role} list {j + 1} label", color=NAVY, floor=MIN_PT, anchor=MIDDLE)
        rule(g, x, y + 0.29, x + w, y + 0.29, f"{role} list {j + 1} rule", color=PALE, w=0.75)
        y += 0.33
        h = sum(tall(t, BODY_PT, w - 0.14) for t in ls["items"]) + 0.04
        tb = write(g, x, y, w, h, [(plain(t), 1, False) for t in ls["items"]], f"{role} list {j + 1} items", color=INK, floor=MIN_PT)
        bullets(tb, BLUE)
    # foot band part: mode and number on one line, a slim meter, then the number line
    pad = 0.18
    fy = by + 0.08
    mw = w - 2 * pad
    pt = next((z for z in ((HERO_PT, 22, H_PT) if hero else (22, H_PT)) if _width(c["value"], z, True) <= mw * 0.5), H_PT)
    vw = _width(c["value"], pt, True) + 0.12
    write(g, x + pad, fy, mw - vw - 0.08, 0.5, [(c["mode"], 1, True)], f"{role} mode", color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    write(g, x + pad + mw - vw, fy - 0.08, vw, 0.66, [(c["value"], 1, True)], f"{role} number", pt=pt, color=WHITE, floor=pt, anchor=MIDDLE,
          align=PP_ALIGN.RIGHT)
    my, mh = fy + 0.56, 0.16
    named(box(g, x, my, w, mh, fill=BLUE), f"{role} meter track")
    named(box(g, x, my, max(0.06, w * c["share"]), mh, fill="7FD3F5"), f"{role} meter fill")
    write(g, x + pad, my + mh + 0.02, mw, 0.3, [(c["value_line"], 1, False)], f"{role} number line", color=WHITE, floor=MIN_PT, anchor=MIDDLE)


def draw(slide, content):
    cols = content["columns"][:5]
    n = len(cols)
    w = (R_ - L - (n - 1) * GUT) / n
    by = BOTTOM - BAND_H
    named(box(slide, 0, TOP - 0.02, 13.333, by - TOP + 0.02, fill=WHITE), "Content backdrop")
    named(box(slide, L, by, R_ - L, BAND_H, fill=NAVY), "Foot band")
    # one row grid for the lists, so labels line up across columns
    top = 0
    for c in cols:
        hh = tall(c["heading"], H_PT, w, True) - 0.04 + tall(c["role"], BODY_PT, w) + 0.18 + tall(c["text"], BODY_PT, w) + 0.08
        top = max(top, hh)
    h1 = max((sum(tall(t, BODY_PT, w - 0.14) for t in c["lists"][0]["items"]) + 0.04) if c["lists"][0]["items"] else 0 for c in cols)
    h2 = max((sum(tall(t, BODY_PT, w - 0.14) for t in c["lists"][1]["items"]) + 0.04) if len(c["lists"]) > 1 and c["lists"][1]["items"] else 0
             for c in cols)
    base = DOT_TOP + DOT_H + top                       # the text block ends here
    need = 0.33 + h1 + 0.08 + 0.33 + h2                # both lists, labels and rules
    g1 = base + max(0.12, min(0.36, by - 0.14 - need - base))     # the lists never run under the foot band
    grid = [g1, g1 + 0.33 + h1 + 0.08]
    best = max(c["share"] for c in cols)
    for i in range(1, n):
        x = L + i * (w + GUT) - GUT / 2
        rule(slide, x, by + 0.16, x, BOTTOM - 0.16, f"Foot divider {i}", color=BLUE, w=0.75)
    for i, c in enumerate(cols):
        column(slide, i, c, L + i * (w + GUT), w, by, grid, c["share"] == best)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d4p44", draw, CONTENT, "s7_d4p44.pptx", NOTES)
    make("s7_d4p44", draw, [ALT, ALT2], "s7_d4p44_alt.pptx", NOTES)
    make("s7_d4p44", draw, STRESS, "s7_d4p44_stress.pptx", NOTES)
