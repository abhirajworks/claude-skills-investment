"""Blank design template: a system landscape. A row of counted status tiles runs under the title and doubles as the key to the fills.
A column of outside systems sits on the left, one tall central suite holds a stack of named modules, grouped boxes sit inside dashed
frames on the right, and a store shape on the far right takes what the map feeds it. Glued arrows join the shapes, with a second,
dashed arrow style for a different kind of link. A links key, a small counts table and one closing bar close the page.
Form taken from a consulting application landscape page, made better: the status fills are ranked so the heaviest tone is the first
status, the counts in the tiles are also the key, every link is a glued connector an analyst can drag, and a counts table splits the
same population two ways so the map and the arithmetic agree.
All words live in CONTENT; draw() holds layout only. Takes 3 to 6 outside systems, 6 to 9 modules, 2 to 3 linked systems and
3 or 4 boxes in the first group. Needs qkit.py in this folder. All editable PowerPoint, no pictures."""
from qkit import (BLUE, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, WHITE,
                  bold_leads, box, make, named, plain, tidy_footer, write)
from kit import Inches, MSO_ANCHOR, MSO_CONNECTOR, Pt, etree, qn, rgb, turn_vertical  # noqa: E402  qkit puts the tool folder on the path
from pptx.enum.dml import MSO_LINE  # noqa: E402

# ---------------------------------------------------------------- words
TILE_LINES = ["Short status line one goes here, with what it covers", "Short status line two goes here, with what it covers",
              "Short status line three goes here, with what it covers"]


def modules(n):
    words = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    status = [2, 0, 2, 2, 1, 2, 1, 1, 2]
    return [{"name": f"Module {words[i]}", "status": status[i]} for i in range(n)]


def outside(n, stem="Outside system"):
    words = ["one", "two", "three", "four", "five", "six"]
    status = [2, 2, 1, 1, 2, 1]
    return [{"name": f"{stem} {words[i]}", "status": status[i]} for i in range(n)]


def linked(n):
    words = ["one", "two", "three"]
    return [f"Linked system {words[i]}" for i in range(n)]


GROUP_A = {"label": "Group one", "band": "Group one lead module", "marker": "X of XX",
           "boxes": ["Group module one", "Group module two", "Hub module", "Shared module"]}
GROUP_B = {"label": "Group two", "boxes": ["Group two module one", "Group two module two"]}
KEY = ["One way", "Two way", "Other link, one way", "Other link, two way"]
TABLE = [["Where they sit", "Status 1", "Status 2", "Status 3"], ["Core suite: XX", "X", "XX", "X"], ["Outside it: XX", "XX", "X", "XX"]]
CLOSE = "Only X of the XX modules inside the core suite carry the first status; the other XX sit outside it."

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "tiles": [{"count": "XX", "line": TILE_LINES[0]}, {"count": "XX", "line": TILE_LINES[1]}, {"count": "XX", "line": TILE_LINES[2]}],
    "note_tile": "XX system not rated",
    "outside_head": "Outside systems",
    "not_rated": "Outside one, not rated",
    "outside": outside(5),
    "suite": "Core suite",
    "modules": modules(9),
    "block": {"head": "Module group", "lines": ["Module ten", "Module eleven", "Module twelve"]},
    "linked": linked(3),
    "group_a": GROUP_A,
    "group_b": GROUP_B,
    "store": "Store",
    "markers": ["X of XX", "X of XX"],
    "key_head": "Links",
    "key": KEY,
    "key_note": "Short line on how to read the map",
    "table": TABLE,
    "table_note": "Short line on what the counts table splits",
    "close": CLOSE,
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           outside=outside(3), modules=modules(6), linked=linked(2),
           group_a=dict(GROUP_A, boxes=["Group module one", "Hub module", "Shared module"]),
           block={"head": "Module group", "lines": ["Module seven", "Module eight"]})
ALT2 = dict(CONTENT, outside=outside(6), modules=modules(7),
            block={"head": "Module group", "lines": ["Module eight", "Module nine", "Module ten"]})

LONG_OUT = [{"name": "A longer outside system name", "status": s} for s in (2, 2, 1, 1)]
LONG_MOD = [{"name": f"Longer module name {i + 1}", "status": s} for i, s in enumerate((2, 0, 2, 2, 1, 2, 1, 1, 2))]
STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    tiles=[{"count": "XXX", "line": "A longer status line that says what this status covers"},
           {"count": "XXX", "line": "A longer status line that says what this status covers here"},
           {"count": "XXX", "line": "A longer status line that says what this status covers"}],
    note_tile="XXX systems not rated here",
    outside_head="Outside systems, in full",
    not_rated="Outside four, not rated",
    outside=LONG_OUT,
    suite="Core suite name",
    modules=LONG_MOD,
    block={"head": "Longer module group", "lines": ["Longer module ten", "Longer module eleven", "Longer module twelve"]},
    linked=["A longer linked system name one", "A longer linked system name two", "A longer linked system name three"],
    group_a=dict(GROUP_A, label="Group one, long", band="A longer lead module name for the first group", marker="X of XX",
                 boxes=["A longer group module name", "A longer group module name", "Hub module name", "Shared module name"]),
    group_b=dict(GROUP_B, label="Group two, long", boxes=["A longer group two module name here", "A longer group two module name here"]),
    store="Store name",
    markers=["X of XX", "X of XX"],
    key=["One way link", "Two way link", "Other link, one way", "Other link, two way"],
    key_note="A longer line on how to read the map and its links",
    table=[["Where they sit", "Status 1", "Status 2", "Status 3"], ["Core suite: XXX", "XX", "XXX", "XX"], ["Outside it: XXX", "XXX", "XX", "XXX"]],
    table_note="A longer line on what the table splits",
    close="Only XX of the XXX modules inside the core suite carry the first status; the other XXX of them sit outside it.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Status tile count 3, status tile line 70. Not rated tile 28. Count marker 7.
Outside column heading 24, not rated box 22, outside system name 22 at 5 or 6 systems and 44 at 4 or fewer.
Core suite name 15. Module name 24. Module group heading 20 with up to 3 lines of 22 under it. Linked system name 32.
Group label 16. Group lead module 46. Group module name 26, hub module 18, shared module 20. Group two module 36. Store name 12.
Key label 20, key note 38 over two lines. Table heading 15, table figure 4, table note 46. Closing line 105.
Status fills are the key: the first status is the navy fill, the second is the pale blue fill, the third is the white box with a blue outline,
and a dashed outline means not rated. The three counted tiles under the title carry the same three fills, so the tiles are the legend.
Links: every arrow is a glued connector. Drag either end on to another shape and the arrow follows it. A solid arrow is one link type, a dashed
arrow is the other; a head at both ends means the link runs both ways. The links key at the foot names all four.
To add or remove a module, copy a module box, then stretch the stack back to the group block under it. To add an outside system, copy one and
close up the column. The counts table is a real PowerPoint table: type over the figures.
Start from the alt file for other counts: slide 2 has 3 outside systems, 6 modules and 2 linked systems, slide 3 has 6 outside systems and
7 modules. The main file has 5 outside systems, 9 modules and 3 linked systems."""

# ---------------------------------------------------------------- grid, inches
HEAD_PT, NUM_PT = 16, 14
TILE_Y, TILE_H = 1.10, 0.48
MAP_Y = 1.72
COL_Y = 1.90                            # the outside column starts under its own heading
AX, AW = L, 1.74                       # outside column
AR = AX + AW
SX, SW = 2.56, 1.94                    # core suite stack
SR = SX + SW
PANEL_Y, PANEL_B = 1.68, 6.16
HEAD_H = 0.40
MOD_Y0, MOD_Y1 = MAP_Y + HEAD_H, 5.10
BLOCK_Y, BLOCK_B = 5.14, 6.10
GX, GR = 4.95, 11.35                   # dashed frames
FA_Y, FA_B = 2.74, 4.60
FB_Y, FB_B = 4.76, 6.12
LX, LW_ = 6.70, 2.90                   # linked systems, top right
LY, LB = 1.76, 2.70
STX, STW = 11.52, R_ - 11.52           # store
STY, STH = 1.76, 2.95
KEY_Y = 4.62
TB_X, TB_Y, TB_H = 9.25, 4.90, 0.32    # counts table
BAR_Y, BAR_H = 6.22, 0.46
PAD, GAPY = 0.06, 0.08

ST = {0: (NAVY, WHITE, None), 1: (PALE, INK, None), 2: (WHITE, INK, MID)}


# ---------------------------------------------------------------- small helpers
def sysbox(s, x, y, w, h, label, st, name, bold=False, dash=False, line=None, align=PP_ALIGN.CENTER, inset=0.06):
    fill, ink, edge = ST[st] if isinstance(st, int) else st
    return named(box(s, x, y, w, h, fill=fill, line=line or edge or fill, lw=0.75, dash=dash,
                     paras=[(label, 1, bold)], pt=MIN_PT, color=ink, floor=MIN_PT, inset=inset,
                     align=align, anchor=MIDDLE), name)


def arrow(s, a, b, name, ai=3, bi=1, two=False, dash=False, color=MID, lw=1.25, elbow=True):
    """A glued connector between two shapes. ai and bi: 0 top, 1 left, 2 bottom, 3 right. Shapes that line up take a straight one."""
    c = s.shapes.add_connector(MSO_CONNECTOR.ELBOW if elbow else MSO_CONNECTOR.STRAIGHT, 0, 0, 0, 0)
    c.begin_connect(a, ai)
    c.end_connect(b, bi)
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(lw)
    if dash:
        c.line.dash_style = MSO_LINE.DASH
    ln = c.line._get_or_add_ln()
    if two:
        etree.SubElement(ln, qn("a:headEnd")).set("type", "triangle")
    etree.SubElement(ln, qn("a:tailEnd")).set("type", "triangle")
    if elbow and ai in (0, 2) and bi in (0, 2):
        turn_vertical(c)
    c.shadow.inherit = False
    return named(c, name)


def sample(s, x1, y, x2, name, two=False, dash=False, color=MID, lw=1.25):
    """A free standing arrow for the key."""
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y), Inches(x2), Inches(y))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(lw)
    if dash:
        c.line.dash_style = MSO_LINE.DASH
    ln = c.line._get_or_add_ln()
    if two:
        etree.SubElement(ln, qn("a:headEnd")).set("type", "triangle")
    etree.SubElement(ln, qn("a:tailEnd")).set("type", "triangle")
    c.shadow.inherit = False
    return named(c, name)


# ---------------------------------------------------------------- parts
def tiles(s, c):
    """Three counted status tiles and one dashed note tile. The tiles are also the key to the fills."""
    span = R_ - L
    note_w = 1.78
    each = (span - note_w - 3 * PAD) / 3
    x = L
    for i, t in enumerate(c["tiles"][:3]):
        fill, ink, edge = ST[i]
        role = f"Status tile {i + 1}"
        named(box(s, x, TILE_Y, each, TILE_H, fill=fill, line=edge or fill, lw=0.75), f"{role} band")
        write(s, x + 0.10, TILE_Y, 0.52, TILE_H, [(t["count"], 1, True)], f"{role} count", pt=NUM_PT, color=ink,
              floor=NUM_PT, anchor=MIDDLE)
        write(s, x + 0.64, TILE_Y, each - 0.74, TILE_H, [(t["line"], 1, False)], f"{role} line",
              pt=MIN_PT, color=ink, floor=MIN_PT, anchor=MIDDLE)
        x += each + PAD
    sysbox(s, x, TILE_Y, note_w, TILE_H, c["note_tile"], 2, "Not rated tile", dash=True, line=MID)


def column(s, c):
    """The outside systems, down the left margin, under a light heading."""
    write(s, AX, 1.62, 1.62, 0.26, [(c["outside_head"], 1, False)], "Outside column heading", pt=MIN_PT,
          color=MID, floor=MIN_PT, anchor=MIDDLE)
    sysbox(s, AX, COL_Y, AW, 0.34, c["not_rated"], 2, "Outside not rated box", dash=True, line=MID, inset=0.04)
    items = c["outside"][:6]
    n = len(items)
    y0, y1 = 2.30, 4.56
    h = (y1 - y0 - (n - 1) * GAPY) / n
    out = []
    for i, o in enumerate(items):
        y = y0 + i * (h + GAPY)
        out.append(sysbox(s, AX, y, AW, h, o["name"], o["status"], f"Outside system {i + 1}"))
    return out


def suite(s, c):
    """The hero: one tall panel holding the suite name, a stack of modules and a named group of modules under it."""
    named(box(s, SX - 0.07, PANEL_Y, SW + 0.14, PANEL_B - PANEL_Y, fill=PALEST), "Core suite panel")
    head = named(box(s, SX, MAP_Y, SW, HEAD_H, fill=WHITE, line=NAVY, lw=1.0, paras=[(c["suite"], 1, True)],
                     pt=HEAD_PT, color=NAVY, floor=HEAD_PT, inset=0.06, anchor=MIDDLE), "Core suite name")
    mods = c["modules"][:9]
    n = len(mods)
    h = (MOD_Y1 - MOD_Y0) / n
    out = []
    for i, m in enumerate(mods):
        out.append(sysbox(s, SX, MOD_Y0 + i * h, SW, h - 0.03, m["name"], m["status"], f"Module {i + 1}"))
    blk = c["block"]
    named(box(s, SX, BLOCK_Y, SW, BLOCK_B - BLOCK_Y, fill=PALE,
              paras=[(blk["head"], 1, True)] + [(t, 1, False) for t in blk["lines"]],
              pt=MIN_PT, color=INK, floor=MIN_PT, inset=0.10, align=PP_ALIGN.LEFT, anchor=MIDDLE), "Module group block")
    return head, out


def linked_row(s, c):
    """The linked systems that sit above the first group, on the heaviest fill."""
    items = c["linked"][:3]
    n = len(items)
    h = (LB - LY - (n - 1) * 0.02) / n
    return [sysbox(s, LX, LY + i * (h + 0.02), LW_, h, t, 0, f"Linked system {i + 1}") for i, t in enumerate(items)]


def frame(s, x, y, w, h, name):
    return named(box(s, x, y, w, h, fill=None, line=MID, lw=1.0, dash=True), name)


def chip(s, x, y, label, name, w=1.56):
    """The frame's name, on a white chip that breaks the dashed line, as a label on a bracket."""
    return named(box(s, x, y, w, 0.30, fill=WHITE, paras=[(label, 1, True)], pt=MIN_PT,
                     color=NAVY, floor=MIN_PT, inset=0.06, anchor=MIDDLE), name)


def group_a(s, c):
    """The first grouped set: a lead band over a row of modules, all inside a dashed frame."""
    d = c["group_a"]
    frame(s, GX, FA_Y, GR - GX, FA_B - FA_Y, "Set one frame")
    chip(s, GX + 0.09, FA_Y - 0.16, d["label"], "Set one label")
    band = sysbox(s, GX + 0.15, 2.82, 6.10, 0.40, d["band"], 1, "Set one lead module")
    write(s, GX + 0.11, 3.88, 0.58, 0.30, [(d["marker"], 1, True)], "Set one marker", pt=MIN_PT, color=BLUE,
          floor=MIN_PT, anchor=MIDDLE)
    bx = d["boxes"]
    left, hub_name, shared = bx[:-2], bx[-2], bx[-1]
    k = len(left)
    ly0, ly1 = 3.44, 4.52
    lh = (ly1 - ly0 - (k - 1) * 0.10) / k
    lefts = [sysbox(s, 5.68, ly0 + i * (lh + 0.10), 1.60, lh, t, 0, f"Set one module {i + 1}") for i, t in enumerate(left)]
    hub = sysbox(s, 7.40, ly0, 1.50, ly1 - ly0, hub_name, 0, "Set one hub module")
    side = sysbox(s, 9.60, 3.58, 1.55, 0.80, shared, 2, "Set one shared module")
    return band, lefts, hub, side


def group_b(s, c):
    """The second grouped set: two stacked modules inside their own dashed frame."""
    d = c["group_b"]
    frame(s, GX, FB_Y, 4.10 - 0.00, FB_B - FB_Y, "Set two frame")
    chip(s, GX + 0.09, FB_Y - 0.16, d["label"], "Set two label")
    a = sysbox(s, GX + 0.13, 4.88, 3.84, 0.46, d["boxes"][0], 1, "Set two module 1")
    b = sysbox(s, GX + 0.13, 5.56, 3.84, 0.46, d["boxes"][1], 1, "Set two module 2")
    return a, b


def store(s, c):
    sh = named(box(s, STX, STY, STW, STH, fill=WHITE, line=MID, lw=1.0, kind=MSO_SHAPE.CAN,
                   paras=[(c["store"], 1, True)], pt=HEAD_PT, color=NAVY, floor=HEAD_PT, inset=0.06, anchor=MIDDLE), "Store")
    sh.adjustments[0] = 0.22
    return sh


def key(s, c):
    """The links key: four arrow samples, two styles, named."""
    write(s, L, KEY_Y, 1.40, 0.26, [(c["key_head"], 1, True)], "Links key heading", pt=MIN_PT, color=INK,
          floor=MIN_PT, anchor=MIDDLE)
    for i, label in enumerate(c["key"][:4]):
        y = KEY_Y + 0.32 + i * 0.22
        sample(s, L + 0.02, y, L + 0.44, f"Links key arrow {i + 1}", two=i in (1, 3), dash=i > 1,
               color=MID if i < 2 else NAVY)
        write(s, L + 0.52, y - 0.14, 1.50, 0.28, [(label, 1, False)], f"Links key label {i + 1}", pt=MIN_PT,
              color=INK, floor=MIN_PT, anchor=MIDDLE)
    write(s, L, KEY_Y + 1.10, 2.20, 0.48, [(c["key_note"], 1, False)], "Links key note", pt=MIN_PT, color=MID,
          floor=MIN_PT, anchor=MIDDLE)


def counts(s, c):
    """A real PowerPoint table splitting the same population two ways."""
    rows = c["table"]
    gf = s.shapes.add_table(len(rows), 4, Inches(TB_X), Inches(TB_Y), Inches(R_ - TB_X), Inches(TB_H * len(rows)))
    gf.name = "Counts table"
    t = gf.table
    pr = t._tbl.tblPr
    for k in ("firstRow", "bandRow"):
        pr.set(k, "0")
    sid = pr.find(qn("a:tableStyleId"))
    if sid is not None:
        sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    for i, wd in enumerate((1.47, 0.80, 0.80, 0.80)):
        t.columns[i].width = Inches(wd)
    for r, row in enumerate(rows):
        t.rows[r].height = Inches(TB_H)
        for col, v in enumerate(row):
            cell = t.cell(r, col)
            cell.margin_left = cell.margin_right = Inches(0.05)
            cell.margin_top = cell.margin_bottom = Inches(0.0)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            lit = (r, col) == (len(rows) - 1, 1)
            cell.fill.solid()
            cell.fill.fore_color.rgb = rgb(NAVY if lit else (PALEST if r == 0 else WHITE))
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if col == 0 else PP_ALIGN.CENTER
            run = p.add_run()
            run.text = v
            run.font.name, run.font.size = "Calibri", Pt(MIN_PT)
            run.font.bold = r == 0 or lit
            run.font.color.rgb = rgb(WHITE if lit else INK)
    write(s, TB_X, TB_Y + TB_H * len(rows) + 0.02, R_ - TB_X, 0.30, [(c["table_note"], 1, False)], "Counts table note",
          pt=MIN_PT, color=MID, floor=MIN_PT, anchor=MIDDLE)


def close(s, c):
    named(box(s, L, BAR_Y, 0.07, BAR_H, fill=NAVY), "Closing bar mark")
    tb = write(s, L + 0.20, BAR_Y, R_ - L - 0.20, BAR_H, [(plain(c["close"]), 1, True)], "Closing line", pt=NUM_PT,
               color=NAVY, floor=NUM_PT, anchor=MIDDLE)
    bold_leads(tb, [c["close"]])


def links(s, out, head, mods, lin, band, lefts, hub, side, gb, drum, markers):
    """Every link is a glued connector: drag an end on to another shape and the arrow follows."""
    n, m = len(out), len(mods)
    arrow(s, out[0], head, "Link outside 1 to suite", 3, 1)
    arrow(s, out[min(1, n - 1)], mods[min(1, m - 1)], "Link outside 2 to module", 3, 1, two=True)
    arrow(s, out[min(2, n - 1)], mods[min(3, m - 1)], "Link outside 3 to module", 3, 1)
    arrow(s, out[n - 1], mods[m - 1], "Link outside last to module", 3, 1, dash=True, color=NAVY)
    if n > 3:
        arrow(s, out[n - 2], out[n - 1], "Link outside pair", 2, 0, two=True, elbow=False)
    arrow(s, lin[0], drum, "Link linked system to store", 3, 0)
    arrow(s, lin[min(1, len(lin) - 1)], head, "Link linked system to suite", 1, 3, two=True)
    arrow(s, lin[len(lin) - 1], band, "Link linked system to set one", 2, 0, elbow=False)
    arrow(s, mods[min(4, m - 1)], band, "Link module to set one", 3, 1, two=True)
    arrow(s, band, hub, "Link set one band to hub", 2, 0, two=True, elbow=False)
    for i, sh in enumerate(lefts):
        arrow(s, sh, hub, f"Link set one module {i + 1} to hub", 3, 1, elbow=False)
    arrow(s, hub, side, "Link hub to shared module", 3, 1, two=True)
    arrow(s, side, drum, "Link shared module to store", 3, 2)
    arrow(s, band, drum, "Link set one band to store", 3, 1)
    arrow(s, hub, gb[0], "Link hub to set two", 2, 0)
    arrow(s, gb[0], gb[1], "Link set two pair", 2, 0, two=True, elbow=False)
    arrow(s, mods[m - 1], gb[0], "Link module to set two", 3, 1, dash=True, color=NAVY)
    write(s, 1.94, 1.62, 0.54, 0.26, [(markers[0], 1, True)], "Marker one", pt=MIN_PT, color=BLUE, floor=MIN_PT,
          anchor=MIDDLE, align=PP_ALIGN.RIGHT)
    write(s, LX + LW_ + 0.12, 2.34, 0.70, 0.30, [(markers[1], 1, True)], "Marker two", pt=MIN_PT, color=BLUE,
          floor=MIN_PT, anchor=MIDDLE)


def draw(slide, content):
    tiles(slide, content)
    out = column(slide, content)
    head, mods = suite(slide, content)
    lin = linked_row(slide, content)
    band, lefts, hub, side = group_a(slide, content)
    gb = group_b(slide, content)
    drum = store(slide, content)
    links(slide, out, head, mods, lin, band, lefts, hub, side, gb, drum, content["markers"])
    key(slide, content)
    counts(slide, content)
    close(slide, content)
    tidy_footer(slide)


if __name__ == "__main__":
    make("system_map", draw, CONTENT, "system_map.pptx", NOTES)
    make("system_map", draw, [ALT, ALT2], "system_map_alt.pptx", NOTES)
    make("system_map", draw, STRESS, "system_map_stress.pptx", NOTES)
