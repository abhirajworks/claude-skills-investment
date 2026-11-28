"""Blank design template: who holds each activity, and at which level. Activity rows run down the left in labelled groups.
Three owner blocks run across, each split into the same three level sub columns, so the same question is asked three times.
A coloured cell marks the level that holds the activity; a pale grey cell marks work placed outside. A short word sits in the
empty middle cell where an owner holds one option or the other. The first owner block is the hero: it carries a light ground,
a navy frame and its own dot column, where a dot marks a row that matches neither peer. A right hand panel reads the field back
as three observations, each a small bar row counting the marks for every owner. A totals row closes the foot of the grid and a
key names the four cell tones. Form taken from a consulting accountability matrix, made better: the row rules are thin, the
group labels are quiet blocks instead of a heavy left column, the hero block is framed rather than filled, and every count in
the panel and the totals row is read off the field, so the page stays true when the marks change.
All words live in CONTENT; draw() holds layout only. Takes 12 to 20 activity rows in 4 to 7 groups, and always three owners
with three levels each. Needs qkit.py in this folder. All editable PowerPoint, no pictures."""
from qkit import (BODY_PT, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  box, group, make, named, rule, tidy_footer, write)
from kit import GREY, LGREY  # noqa: E402  qkit puts the tool folder on the path

CENTRE, RIGHT = PP_ALIGN.CENTER, PP_ALIGN.RIGHT

# ---------------------------------------------------------------- words
WORDS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
         "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]

# one row: the three owner patterns, then the word that sits in owner B's and owner C's empty middle cell.
# a pattern is three characters, one per level: "1", "2", "3" for a level that holds it, "o" for work placed outside, "-" for none.
PATS = [
    ("1--", "1--", "1--", "", ""),
    ("12-", "1--", "1--", "", ""),
    ("1--", "1--", "1-3", "", ""),
    ("1--", "1--", "1--", "", ""),
    ("--3", "o-3", "--3", "OR", ""),
    ("123", "12-", "12-", "", ""),
    ("-23", "1--", "1-3", "", ""),
    ("123", "--3", "1-3", "", ""),
    ("12-", "1--", "1-o", "", "OR"),
    ("12-", "1--", "1--", "", ""),
    ("1--", "1--", "1-3", "", ""),
    ("-23", "o-o", "--3", "", "AND"),
    ("12-", "1--", "--3", "", ""),
    ("1--", "o-3", "1-3", "OR", ""),
    ("12-", "--3", "--3", "", ""),
    ("--3", "o-3", "o-3", "", "OR"),
    ("1-3", "1--", "1-3", "OR", ""),
    ("o-3", "oo3", "--3", "", ""),
    ("12-", "1--", "--3", "", ""),
    ("1-3", "1-3", "o-3", "", "OR"),
]


def field(sizes, activity="Activity {}", gname="Group {}"):
    """Build the groups and their rows from a list of group sizes."""
    out, k = [], 0
    for gi, size in enumerate(sizes):
        rows = []
        for _ in range(size):
            p = PATS[k % len(PATS)]
            rows.append({"activity": activity.format(WORDS[k % len(WORDS)]), "marks": list(p[:3]), "notes": ["", p[3], p[4]]})
            k += 1
        out.append({"name": gname.format(WORDS[gi]), "rows": rows})
    return out


OWNERS = ["Owner A", "Owner B", "Owner C"]
LEVELS = ["Level 1", "Level 2", "Level 3"]
OBS = [
    {"head": "Held at one level only", "metric": "Marked at level 1 and nowhere else", "test": "only1", "tone": NAVY},
    {"head": "Shared across two levels", "metric": "Marked inside on two levels or more", "test": "shared", "tone": MID},
    {"head": "Placed outside the owner", "metric": "Any cell held outside the owner", "test": "outside", "tone": LGREY},
]

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "activity_head": "Activity",
    "owners": OWNERS,
    "levels": LEVELS,
    "groups": field([3, 3, 3, 3, 3, 3]),
    "panel_head": "Key observations",
    "observations": OBS,
    "dot_note": "Dot marks a row matching neither peer",
    "key": ["Level 1", "Level 2", "Level 3", "Outside"],
    "takeaway": "Closing line on what the marks ask of the owner.",
}

ALT = dict(CONTENT, groups=field([3, 2, 3, 2, 2]),
           title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit")
ALT2 = dict(CONTENT, groups=field([3, 3, 3, 3, 3]))

STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "activity_head": "Activity held",
    "owners": ["Owner A today", "Owner B peer", "Owner C peer"],
    "levels": ["Level 10", "Level 20", "Level 30"],
    "groups": field([3, 3, 3, 3, 3, 3], "Longer activity {}", "A longer group {}"),
    "panel_head": "Key observations here",
    "observations": [{"head": "Held at one level only here", "metric": "Marked at level 1 and nowhere else today", "test": "only1", "tone": NAVY},
                     {"head": "Shared across two levels or more", "metric": "Marked inside on two levels or more now", "test": "shared", "tone": MID},
                     {"head": "Placed outside the owner today", "metric": "Any cell held outside the owner here", "test": "outside", "tone": LGREY}],
    "dot_note": "Dot marks a row matching no peer here",
    "key": ["Level 10", "Level 20", "Level 30", "Outside"],
    "takeaway": "A longer closing line on what the marks ask here.",
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Activity name 24 at 18 rows, 28 at 14. Group name 22 over two lines. Owner name 17, level name 9. Observation heading 30, observation line 40. Key label 9. Dot note 38. Closing line 50.
The field. Each activity row is one group: its name, its cells across the three owners, and its dot. A cell is a plain rectangle in the level tone, so to move an activity from one level to another, drag the cell or recolour it. The word in an empty middle cell reads as either or. Grey means the work sits outside the owner.
Counts. The totals row and the three bar rows in the panel are drawn from the cells by the file, so rebuild the page after changing the marks rather than typing a new number over one.
The first owner block is the hero: it carries the light ground, the navy frame and the dot column. To make a different owner the hero, move the frame, the ground and the dot column to that block.
Start from the alt file for other counts: slide 2 has 12 rows in 5 groups, slide 3 has 15. The main file has 18. Keep to 12 to 18 rows in 4 to 7 groups."""

# ---------------------------------------------------------------- grid, inches
GX, GW = L, 1.12                       # group label block
AX, AW = 1.47, 2.05                    # activity names
CW = 0.58                              # one level sub column
OWX = [3.64, 5.92, 7.88]               # the three owner blocks
DOTX = 5.40                            # dot column, inside the hero frame
DOTW = 0.30
PX = 9.84                              # right hand panel
HY, HH = TOP, 0.28                     # owner header band
SY, SH = 1.39, 0.26                    # level sub heads
RY = 1.68                              # first activity row
FH = 0.32                              # totals row
FIELD_BOT = 6.64
RH_MIN, RH_MAX = 0.2533, 0.36          # 11 pt needs 0.2533 of row
PAD = 0.07
TONE = {"1": NAVY, "2": MID, "3": PALE, "o": LGREY}
KEY_TONE = [NAVY, MID, PALE, LGREY]
BLOCK_TOP, BLOCK_STEP, BLOCK_HEAD = 1.44, 1.2767, 0.49   # the three observation blocks
BAR_H = 0.256
KEY_Y = 5.33
TAKE_Y = 5.92                          # the closing block starts on a fixed line


def owner_w():
    return 3 * CW


def hero_box():
    return OWX[0] - 0.06, OWX[0] + owner_w() + DOTW + 0.06


def rows_of(groups):
    return [r for g in groups for r in g["rows"]]


def in_house(p):
    return sum(1 for c in p if c in "123")


def counts(groups, test):
    """One count per owner, read off the field."""
    out = []
    for oi in range(3):
        n = 0
        for r in rows_of(groups):
            p, note = r["marks"][oi], r["notes"][oi]
            if test == "only1":
                n += p == "1--"
            elif test == "shared":
                n += in_house(p) >= 2 and not note
            else:
                n += "o" in p
        out.append(n)
    return out


def level_totals(groups):
    rs = rows_of(groups)
    return [[sum(1 for r in rs if k in r["marks"][oi]) for k in "123"] for oi in range(3)]


def odd_rows(groups):
    return [r for r in rows_of(groups) if r["marks"][0] != r["marks"][1] and r["marks"][0] != r["marks"][2]]


# ---------------------------------------------------------------- parts
def heads(s, c, bottom):
    """The owner header band, the hero ground and the three level sub heads under each owner."""
    g = group(s, "Column heads")
    hx0, hx1 = hero_box()
    named(box(g, hx0, SY, hx1 - hx0, bottom - SY, fill=PALEST), "Hero block ground")
    named(box(g, AX, HY, AW, HH, fill=PALE), "Activity head band")
    write(g, AX + PAD, HY, AW - 2 * PAD, HH, [(c["activity_head"], 1, True)], "Activity head", pt=BODY_PT, color=INK,
          floor=BODY_PT, anchor=MIDDLE)
    for oi, name in enumerate(c["owners"][:3]):
        lit = oi == 0
        x0 = hx0 if lit else OWX[oi]
        w = (hx1 - hx0) if lit else owner_w()
        named(box(g, x0, HY, w, HH, fill=NAVY if lit else PALE), f"Owner {oi + 1} head band")
        write(g, x0 + PAD, HY, w - 2 * PAD, HH, [(name, 1, True)], f"Owner {oi + 1} head", pt=BODY_PT,
              color=WHITE if lit else INK, floor=BODY_PT, anchor=MIDDLE, align=CENTRE)
        for li, lv in enumerate(c["levels"][:3]):
            write(g, OWX[oi] + li * CW, SY, CW, SH, [(lv, 1, False)], f"Owner {oi + 1} {lv} head", pt=MIN_PT, color=INK,
                  floor=MIN_PT, anchor=MIDDLE, align=CENTRE)


def group_block(s, gi, name, y, h):
    g = group(s, f"Activity group {gi + 1} label")
    named(box(g, GX, y + 0.02, GW, h - 0.04, fill=PALEST), f"Activity group {gi + 1} block")
    write(g, GX + PAD, y, GW - 2 * PAD, h, [(name, 1, False)], f"Activity group {gi + 1} name", pt=MIN_PT, color=INK,
          floor=MIN_PT, anchor=MIDDLE, align=CENTRE)


def one_row(s, i, r, y, rh):
    """One activity: its name, its cells across the three owners, and its dot if it matches neither peer."""
    role = f"Row {i + 1}"
    g = group(s, role)
    write(g, AX + PAD, y, AW - 2 * PAD, rh, [(r["activity"], 1, False)], f"{role} name", pt=MIN_PT, color=INK,
          floor=MIN_PT, anchor=MIDDLE)
    for oi in range(3):
        for li, ch in enumerate(r["marks"][oi]):
            if ch in TONE:
                named(box(g, OWX[oi] + li * CW + 0.02, y + 0.025, CW - 0.04, rh - 0.05, fill=TONE[ch]),
                      f"{role} owner {oi + 1} level {li + 1} cell")
        if r["notes"][oi]:
            write(g, OWX[oi] + CW, y, CW, rh, [(r["notes"][oi], 1, False)], f"{role} owner {oi + 1} word", pt=MIN_PT,
                  color=GREY, floor=MIN_PT, anchor=MIDDLE, align=CENTRE)
    if r["marks"][0] != r["marks"][1] and r["marks"][0] != r["marks"][2]:
        d = 0.10
        named(box(g, DOTX + (DOTW - d) / 2, y + (rh - d) / 2, d, d, fill=NAVY, kind=MSO_SHAPE.OVAL), f"{role} odd dot")


def grid_rules(s, groups, rh, bottom):
    """Thin rules between rows, a firmer one at each group break."""
    g = group(s, "Row rules")
    right = OWX[2] + owner_w()
    y, k = RY, 0
    rule(g, GX, RY, right, RY, "Field top rule", color=MID, w=0.75)
    for gi, grp in enumerate(groups):
        for j in range(len(grp["rows"])):
            k += 1
            yy = RY + k * rh
            last = j == len(grp["rows"]) - 1
            rule(g, GX if last else AX, yy, right, yy, f"Rule {k}", color=MID if last else PALE, w=0.75 if last else 0.5)
    rule(g, GX, bottom, right, bottom, "Field foot rule", color=MID, w=0.75)


def totals(s, groups, fy, n):
    g = group(s, "Totals row")
    write(g, GX, fy, AX + AW - GX - 0.08, FH, [(f"Marked at each level, of {n}", 1, False)], "Totals label", pt=MIN_PT,
          color=INK, floor=MIN_PT, anchor=MIDDLE, align=RIGHT)
    lt = level_totals(groups)
    for oi in range(3):
        for li in range(3):
            k = "123"[li]
            named(box(g, OWX[oi] + li * CW + 0.02, fy + 0.01, CW - 0.04, FH - 0.02, fill=TONE[k],
                      paras=[(str(lt[oi][li]), 1, True)], pt=MIN_PT, color=WHITE if k in "12" else INK, inset=0.0,
                      floor=MIN_PT), f"Owner {oi + 1} level {li + 1} total")
    write(g, DOTX, fy, DOTW, FH, [(str(len(odd_rows(groups))), 1, True)], "Odd rows total", pt=MIN_PT, color=NAVY,
          floor=MIN_PT, anchor=MIDDLE, align=CENTRE)


def bar_row(g, role, label, value, x, y, tone, pitch, lead):
    write(g, PX, y, 1.02, BAR_H, [(label, 1, False)], f"{role} name", pt=MIN_PT, color=NAVY if lead else INK,
          floor=MIN_PT, anchor=MIDDLE)
    for i in range(value):
        named(box(g, x + i * pitch, y + (BAR_H - 0.145) / 2, pitch - 0.028, 0.145, fill=tone), f"{role} tile {i + 1}")
    write(g, x + value * pitch + 0.04, y, 0.34, BAR_H, [(str(value), 1, False)], f"{role} count", pt=MIN_PT,
          color=NAVY if lead else INK, floor=MIN_PT, anchor=MIDDLE)


def panel(s, c, groups, bottom):
    """The right hand read back: a heading band, three observation blocks, the key and the closing block."""
    g = group(s, "Observations panel")
    pw = R_ - PX
    named(box(g, PX, HY, pw, HH, fill=PALE), "Panel head band")
    write(g, PX + PAD, HY, pw - 2 * PAD, HH, [(c["panel_head"], 1, True)], "Panel head", pt=BODY_PT, color=INK,
          floor=BODY_PT, anchor=MIDDLE, align=CENTRE)

    obs = c["observations"][:3]
    vals = [counts(groups, o["test"]) for o in obs]
    bx = PX + 1.06
    pitch = min(0.16, (R_ - 0.40 - bx) / max(max(max(v) for v in vals), 1))
    for bi, o in enumerate(obs):
        y = BLOCK_TOP + bi * BLOCK_STEP
        gb = group(s, f"Observation {bi + 1}")
        write(gb, PX, y, pw, BLOCK_HEAD, [(o["head"], 1, True), (o["metric"], MIN_PT / BODY_PT, False, GREY)],
              f"Observation {bi + 1} words", pt=BODY_PT, color=INK, floor=BODY_PT, anchor=MIDDLE)
        for oi, owner in enumerate(c["owners"][:3]):
            bar_row(gb, f"Observation {bi + 1} owner {oi + 1}", owner, vals[bi][oi], bx,
                    y + BLOCK_HEAD + 0.01 + oi * BAR_H, o["tone"], pitch, oi == 0)

    gk = group(s, "Key")
    d = 0.10
    named(box(gk, PX + 0.03, KEY_Y + 0.08, d, d, fill=NAVY, kind=MSO_SHAPE.OVAL), "Key dot")
    write(gk, PX + 0.21, KEY_Y, pw - 0.21, 0.26, [(c["dot_note"], 1, False)], "Key dot note", pt=MIN_PT, color=INK,
          floor=MIN_PT, anchor=MIDDLE)
    x, sw = PX, (pw - 0.04) / 4
    for i, label in enumerate(c["key"][:4]):
        named(box(gk, x, KEY_Y + 0.34, 0.16, 0.14, fill=KEY_TONE[i]), f"Key {i + 1} swatch")
        write(gk, x + 0.20, KEY_Y + 0.28, sw - 0.22, 0.26, [(label, 1, False)], f"Key {i + 1} label", pt=MIN_PT,
              color=INK, floor=MIN_PT, anchor=MIDDLE)
        x += sw

    gc = group(s, "Closing block")
    h = max(bottom - TAKE_Y, 0.64)
    named(box(gc, PX, TAKE_Y, pw, h, fill=NAVY), "Closing block fill")
    write(gc, PX + 0.16, TAKE_Y, pw - 0.32, h, [(c["takeaway"], 1, False)], "Closing line", pt=H_PT, color=WHITE,
          floor=H_PT, anchor=MIDDLE)


def draw(slide, content):
    groups = content["groups"][:7]
    rs = rows_of(groups)
    n = len(rs)
    rh = min(RH_MAX, max(RH_MIN, (FIELD_BOT - RY - FH - 0.04) / n))
    bottom = RY + n * rh
    fy = bottom + 0.04

    heads(slide, content, bottom)
    y = RY
    for gi, grp in enumerate(groups):
        h = len(grp["rows"]) * rh
        group_block(slide, gi, grp["name"], y, h)
        y += h
    grid_rules(slide, groups, rh, bottom)
    for i, r in enumerate(rs):
        one_row(slide, i, r, RY + i * rh, rh)
    totals(slide, groups, fy, n)
    panel(slide, content, groups, fy + FH)

    hx0, hx1 = hero_box()
    named(box(slide, hx0, HY, hx1 - hx0, fy + FH - HY, line=NAVY, lw=1.75), "Hero block frame")
    tidy_footer(slide)


if __name__ == "__main__":
    make("responsibility_matrix", draw, CONTENT, "responsibility_matrix.pptx", NOTES)
    make("responsibility_matrix", draw, [ALT, ALT2], "responsibility_matrix_alt.pptx", NOTES)
    make("responsibility_matrix", draw, STRESS, "responsibility_matrix_stress.pptx", NOTES)
