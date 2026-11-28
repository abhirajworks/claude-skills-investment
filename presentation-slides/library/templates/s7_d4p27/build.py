"""Blank design template: topics as rows, from concern to ideas. Each row is one topic: its icon, name in blue and an urgency meter, then the
concern, which leads to the list of ideas. A row is as tall as its ideas, so the height of a row shows where the work is. The hero
row is the fullest, on a navy band, with its ideas set in two columns. A row may split its ideas under sub-heads. A small section tag and two
ruled column heads sit on top. Form taken from a professional deck, and made richer. All words live in CONTENT; draw() holds
layout only. Takes 3 to 5 rows. Needs qkit.py in this folder. All editable PowerPoint, no pictures. Each row is one named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, INK, L, MIDDLE, MIN_PT, NAVY, PALE, PALEST, R_, TOP, WHITE,
                  bold_leads, box, bullets, group, make, mark, named, plain, poly, rule, tidy_footer, write)
from kit import Pt  # noqa: E402

H1, H2 = 20, 14
LEADS = ["Smaller teams", "Clear decision rights", "Shared tools", "Weekly reviews", "Backup suppliers", "Buffer stock", "Scenario plans", "Direct channels",
         "Priority accounts", "Open updates", "Cash forecast", "Spend controls", "Site pods", "Remote sign-off", "Safety kit", "IT backup",
         "Demand signals", "Supplier calls", "Local sourcing", "Stock alerts"]
REST = "short line on what this idea does and for whom"
HREST = "short line on what it does now"
IDEAS = [f"{l} | {REST}" for l in LEADS]
HIDEAS = [f"{l} | {HREST}" for l in LEADS]
IDEA = MIDI = SHORTI = IDEAS[0]
SHORT = HSHORT = HIDEAS[0]
CONCERN = "Short supporting line goes here, to say what the concern is, what is driving it and what is at risk"
ICONS = ["users", "truck", "handshake", "wallet", "factory"]
WORDS = ["one", "two", "three", "four", "five"]


def row(k, ideas, hero=False, split=None):
    return {"name": f"Topic {WORDS[k]}", "icon": ICONS[k], "concern": CONCERN, "ideas": ideas, "hero": hero, "split": split, "level": 5 if hero else (3, 4, 2, 3, 1)[k]}


def page(rows, **kw):
    d = {"title": "Action title states the finding in one full sentence", "source": "Source: add source",
         "tag": ("Topic and urgency", "flag"), "heads": ["Concern", "Ideas that leading groups are trying now"], "rows": rows}
    d.update(kw)
    return d


SPLIT = [("Sub-head one states the aim of this set", HIDEAS[8:10]), ("Sub-head two states the aim of this set", HIDEAS[10:12])]
CONTENT = page([row(0, HIDEAS[12:16]), row(1, HIDEAS[0:8], True), row(2, [], split=SPLIT), row(3, HIDEAS[16:20])])
ALT = [page([row(0, [IDEA] * 4), row(1, [HSHORT] * 8, True), row(2, [IDEA] * 4)]),
       page([row(0, [IDEA] * 3), row(1, [HSHORT] * 8, True), row(2, [], split=SPLIT), row(3, [IDEA] * 2), row(4, [IDEA] * 2)])]
LI = "Longer lead words | a longer supporting line goes here, to say what this idea does and for whom it works best in full"
LS = "Longer lead words | a longer line on what this idea does"
STRESS = page([row(0, [LI] * 4), row(1, [LS] * 10, True), row(2, [], split=[("A longer sub-head states the aim of this set", [LS, LS]), ("A longer sub-head states the aim of this set", [LS, LS])]), row(3, [LI] * 3)],
              title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot")
for r_ in STRESS["rows"]:
    r_["name"] = "A longer topic name"

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Section tag 26. Urgency meter: set level 1 to 5, or recolour the five marks. Column heads 44. Topic name 22. Concern 110. Ideas 115 each in a full row, 60 each in the two columns of the hero row or a split row. Sub-heads 44. Bold lead words: write 'Lead words | the rest'.
A row is as tall as its ideas. Mark one row hero: the fullest one. It takes the navy band and sets its ideas in two columns. A split row sets two sub-heads side by side, each with its ideas.
Start from the alt file for other counts: slide 2 has 3 rows, slide 3 has 5. The main file has 4. Each row is one group with its tab, concern and ideas."""

LABEL_W = 2.02
TIP = 0.20
CX = L + LABEL_W + TIP + 0.12      # concern column
CW = 2.32
IX = CX + CW + 0.26                # ideas column
HEAD_Y = TOP + 0.02
HEAD_H = 0.36
BODY_Y = HEAD_Y + HEAD_H + 0.1
GAP = 0.08
PAD = 0.10


def ground(s):
    """A white page ground under the content, so the template's corner art stays out of the text."""
    named(box(s, 0, TOP - 0.02, 13.333, 7.2 - TOP, fill=WHITE), "Page ground")


def rows_hero(k):
    return k in HERO_ROWS


HERO_ROWS = set()


def lines(q):
    if q["split"]:
        return 1 + max(len(i) for _, i in q["split"])
    return (len(q["ideas"]) + 1) // 2


def idea_box(g, role, its, x, y, w, h, color, lead=None):
    paras = ([(lead, 1, True, BLUE)] if lead else []) + [(plain(t), 1, False) for t in its]
    tb = write(g, x, y + 0.12, w, h - 0.12, paras, role, color=color, floor=MIN_PT)
    bullets(tb, color, skip=1 if lead else 0)
    ps = tb.text_frame.paragraphs[1 if lead else 0:]
    bold_leads(type("T", (), {"text_frame": type("F", (), {"paragraphs": ps})()})(), its)
    for p in tb.text_frame.paragraphs:
        p.space_after = Pt(3)


def one_row(s, k, q, y, h):
    role = f"Row {k + 1}"
    g = group(s, role)
    hero = q["hero"]
    hero = q["hero"]
    if hero:
        named(box(g, L, y + 0.10, R_ - L, h - 0.20, fill=NAVY), f"{role} band")
    lx = L + (0.14 if hero else 0)
    isz = 0.42
    mark(g, q["icon"], lx, y + (h - isz) / 2, isz, WHITE if hero else BLUE, f"{role} icon", 1.6)
    write(g, lx + isz + 0.1, y + h / 2 - 0.2, LABEL_W - isz - 0.24, 0.33, [(q["name"], 1, True)], f"{role} name", pt=H2, color=WHITE if hero else BLUE, floor=MIN_PT, anchor=MIDDLE)
    if k:
        rule(g, L, y - GAP / 2, R_, y - GAP / 2, f"{role} top rule", color=PALE, w=0.75)
    # urgency meter under the name: five marks, filled to the level
    mx, my = lx + isz + 0.1, y + h / 2 + 0.17
    for j in range(5):
        named(box(g, mx + j * 0.2, my, 0.17, 0.08, fill=(WHITE if hero else BLUE) if j < q["level"] else ("4A8FBB" if hero else PALE)), f"{role} meter {j + 1}")
    if hero:
        pass
    ink = WHITE if hero else INK
    write(g, CX, y + 0.12 + (0.10 if hero else 0), CW, h - 0.2, [(q["concern"], 1, False)], f"{role} concern", color=ink, floor=MIN_PT)
    W = R_ - IX - 0.1
    if q["split"]:
        half = (W - 0.24) / 2
        for j, (lead, its) in enumerate(q["split"]):
            idea_box(g, f"{role} set {j + 1}", its, IX + j * (half + 0.24), y + 0.02, half, h - 0.04, ink, lead)
    elif True:
        half = (W - 0.24) / 2
        m = (len(q["ideas"]) + 1) // 2
        idea_box(g, f"{role} ideas left", q["ideas"][:m], IX, y + 0.02 + (0.10 if hero else 0), half, h - 0.04, ink)
        idea_box(g, f"{role} ideas right", q["ideas"][m:], IX + half + 0.24, y + 0.02 + (0.10 if hero else 0), half, h - 0.04, ink)
    else:
        idea_box(g, f"{role} ideas", q["ideas"], IX, y + 0.02, W, h - 0.04, ink)


def draw(s, c):
    ground(s)
    g = group(s, "Heads")
    lab, ic = c["tag"]
    write(g, L, HEAD_Y, LABEL_W - 0.32, HEAD_H - 0.04, [(lab, 1, True)], "Section tag", pt=H2, color=BLUE, floor=MIN_PT, anchor=MIDDLE)
    rule(g, L, HEAD_Y + HEAD_H, L + LABEL_W, HEAD_Y + HEAD_H, "Section tag rule", color=BLUE, w=1.5)
    write(g, L, HEAD_Y + HEAD_H + 0.02, LABEL_W, 0.24, [("Meter: low to high", 1, False)], "Meter key", color="4F6272", floor=MIN_PT, anchor=MIDDLE)
    for j, (x, w, t) in enumerate(((CX, CW, c["heads"][0]), (IX, R_ - IX, c["heads"][1]))):
        write(g, x, HEAD_Y, w, HEAD_H - 0.04, [(t, 1, True)], f"Column head {j + 1}", pt=H2, color=BLUE, floor=MIN_PT, anchor=MIDDLE)
        rule(g, x, HEAD_Y + HEAD_H, x + w, HEAD_Y + HEAD_H, f"Column head {j + 1} rule", color=BLUE, w=1.5)
    rows = c["rows"][:5]
    n = len(rows)
    HERO_ROWS.clear()
    for k, q in enumerate(rows):
        if q["hero"]:
            HERO_ROWS.update((k, k + 1))
    tot = sum(lines(q) for q in rows)
    avail = BOTTOM - BODY_Y - (n - 1) * GAP - n * 2 * PAD - 0.20
    lh = avail / tot
    y = BODY_Y
    for k, q in enumerate(rows):
        h = lines(q) * lh + 2 * PAD + (0.20 if q["hero"] else 0)
        one_row(s, k, q, y, h)
        y += h + GAP
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d4p27", draw, CONTENT, "s7_d4p27.pptx", NOTES)
    make("s7_d4p27", draw, ALT, "s7_d4p27_alt.pptx", NOTES)
    make("s7_d4p27", draw, STRESS, "s7_d4p27_stress.pptx", NOTES)
