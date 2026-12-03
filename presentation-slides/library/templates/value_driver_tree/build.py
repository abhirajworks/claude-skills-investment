"""Blank design template: one number split into the drivers that make it, and the levers that move each driver.
A horizontal tree grows out of one large navy disc that holds the number. The tree splits twice: into drivers, then into
sub drivers. The maths sits on the joins: a small disc on each spine says how the parts beside it make the part above
(times, plus or minus), so the page reads as a sum, not as a list. Every node carries its value and its change on last
year with an up or down mark. The sub drivers end on a pale lever column, where each one turns into the action that moves
it, level with its row and led by the size of its effect. One path, from the number to the sub driver that moves it most and on to its lever, is lit in the
one accent colour, so the eye runs the whole chain in one look. A plain closing line with a thin rule above ends the page.
Form idea from consulting value driver trees; no words, numbers or art copied.
All words live in CONTENT; draw() holds layout only. Takes 2 or 3 drivers, 1 to 3 sub drivers each, 3 to 6 sub drivers in
all. Needs the shared kits (qkit, kit) from the tool's kits folder. All editable PowerPoint, no pictures."""
import re

from qkit import (BLUE, INK, L, MID, MIDDLE, NAVY, PALE, PALEST, PP_ALIGN, R_, WHITE, bold_leads, box, make, named,
                  plain, rule, tidy_footer, write)
from kit import MSO_SHAPE, RED, STATE, _width, lines_needed  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
LEVER = "Lever name | short line on the action, who owns it and by when"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "key": "The disc on each join says how the parts make the one before them: times, plus or minus.",
    "root": {"name": "The number this tree explains", "value": "Rs XX Cr", "change": "+XX% on last year", "dir": "up"},
    "join": "×",
    "drivers": [
        {"name": "Driver one", "value": "XX,XXX", "change": "+XX% on last year", "dir": "up", "join": "×",
         "parts": [{"name": "Sub driver one", "value": "XXX", "change": "+X%", "dir": "up", "effect": "+Rs XX Cr", "lever": LEVER},
                   {"name": "Sub driver two", "value": "XX%", "change": "+X pts", "dir": "up", "effect": "+Rs XX Cr", "lever": LEVER,
                    "lit": True}]},
        {"name": "Driver two", "value": "Rs XX,XXX", "change": "-X% on last year", "dir": "down", "join": "×",
         "parts": [{"name": "Sub driver three", "value": "Rs XXX", "change": "-X%", "dir": "down", "effect": "+Rs XX Cr", "lever": LEVER},
                   {"name": "Sub driver four", "value": "XX", "change": "+X%", "dir": "up", "effect": "+Rs XX Cr", "lever": LEVER},
                   {"name": "Sub driver five", "value": "X.X", "change": "-X%", "dir": "down", "effect": "+Rs XX Cr", "lever": LEVER}]},
    ],
    "lever_head": "Levers that move each driver",
    "close": "What it means | the lit path moves the number most: lifting sub driver two by X pts adds Rs XX Cr, more than the other four levers put together.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    root={"name": "The number this tree explains", "value": "Rs XX Cr", "change": "-X% on last year", "dir": "down"},
    join="−",
    drivers=[
        {"name": "Driver one", "value": "Rs XX Cr", "change": "+X% on last year", "dir": "up", "join": "+",
         "parts": [{"name": "Sub driver one", "value": "Rs XX Cr", "change": "+X%", "dir": "up", "effect": "+Rs XX Cr", "lever": LEVER}]},
        {"name": "Driver two", "value": "Rs XX Cr", "change": "+XX% on last year", "dir": "up", "join": "+",
         "parts": [{"name": "Sub driver two", "value": "Rs XX Cr", "change": "+XX%", "dir": "up", "effect": "+Rs XX Cr", "lever": LEVER,
                    "lit": True},
                   {"name": "Sub driver three", "value": "Rs XX Cr", "change": "+X%", "dir": "up", "effect": "+Rs XX Cr", "lever": LEVER}]},
        {"name": "Driver three", "value": "Rs XX Cr", "change": "-X% on last year", "dir": "down", "join": "+",
         "parts": [{"name": "Sub driver four", "value": "Rs XX Cr", "change": "-X%", "dir": "down", "effect": "+Rs XX Cr", "lever": LEVER},
                   {"name": "Sub driver five", "value": "Rs XX Cr", "change": "+X%", "dir": "up", "effect": "+Rs XX Cr", "lever": LEVER}]},
    ],
    close="What it means | the number fell because driver two grew slower than costs, and sub driver two is the one lever that closes the gap.",
)

LL = "Longer lever name | a longer line on the action, its owner and its date"
STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    key="The disc on each join says how the parts beside it make the one before them: times, plus or minus, in that order.",
    root={"name": "The longer number this tree explains", "value": "Rs X,XXX Cr", "change": "+XX.X% on last year",
          "dir": "up"},
    join="×",
    drivers=[
        {"name": "Driver one, longer name", "value": "XXX,XXX", "change": "+XX.X% on last year", "dir": "up",
         "join": "×",
         "parts": [{"name": "Sub driver one, longer", "value": "X,XXX", "change": "+XX.X%", "dir": "up", "effect": "+Rs XXX Cr", "lever": LL},
                   {"name": "Sub driver two, longer", "value": "XX.X%", "change": "+X.X pts", "dir": "up", "effect": "+Rs XXX Cr", "lever": LL,
                    "lit": True}]},
        {"name": "Driver two, longer name", "value": "Rs XX,XXX", "change": "-XX.X% on last year", "dir": "down",
         "join": "×",
         "parts": [{"name": "Sub driver three, longer", "value": "Rs X,XXX", "change": "-XX.X%", "dir": "down", "effect": "+Rs XXX Cr", "lever": LL},
                   {"name": "Sub driver four, longer", "value": "XXX", "change": "+XX.X%", "dir": "up", "effect": "+Rs XXX Cr", "lever": LL}]},
        {"name": "Driver three, longer name", "value": "XX.X", "change": "+XX.X% on last year", "dir": "up",
         "join": "+",
         "parts": [{"name": "Sub driver five, longer", "value": "XX.X", "change": "-XX.X%", "dir": "down", "effect": "+Rs XXX Cr", "lever": LL},
                   {"name": "Sub driver six, longer", "value": "XX.X", "change": "+XX.X%", "dir": "up", "effect": "+Rs XXX Cr", "lever": LL}]},
    ],
    lever_head="Levers that move each of the drivers",
    close="What it means | the lit path moves the number most: lifting sub driver two by X.X pts adds Rs XXX Cr, more than the other five levers put together.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Key line 120. Number name 32, number 11, its change 22.
Driver name 40 (takes two lines past about 22), value 11, change 22. Sub driver name 26, value 9, change 9.
Lever effect 10 (the size of what the lever adds, set bold, for example +Rs 40 Cr). Lever 70 with an effect, 95 without,
with 'Lever name | rest' (the lead is bold when there is no effect). Lever column head 40. Closing line 150, with 'Lead words | rest' to bold the lead.
How to read it. The number sits in the navy disc. The tree splits it into 2 or 3 drivers, and each driver into 1 to 3 sub
drivers, 3 to 6 sub drivers in all. Every sub driver row gets the same height, so 6 rows fill the page. 'join' on the page
sets the sign between the drivers, 'join' on a driver the sign between its sub drivers: use the times sign, the plus sign
or the minus sign (−). Give each value a change and 'dir' up or down for its mark.
Each sub driver ends on its lever in the pale column, level with its row, joined by a dotted leader. Give every lever an
'effect' or none of them. Set 'lit': true on the one sub driver that moves the number most: its path from the number,
its mark, its effect and its lever take the accent colour. Light one only.
Where a join is plus or minus and the values share one unit, the build checks the typed value against its parts and
prints a FIT line when they disagree. The build also prints a FIT line if a driver name needs three lines, a lever is too long for its row, or the rows would come
closer than 0.69 in. More than 6 sub drivers will not fit: split the tree over two pages."""

# ---------------------------------------------------------------- grid, inches
ACC = RED                                  # the one accent colour; rebrand turns it into the brand accent
ACC_TINT = "FCE2DE"                        # a pale accent tint that rebrand also moves to the brand accent hue
ROOT_D, ROOT_X = 2.45, L                   # the number's disc
SP1, N1X, N1W = 3.00, 3.24, 2.64           # first spine, drivers
SP2, N2X, N2W = 6.12, 6.36, 2.06           # second spine, sub drivers
LV_X0, LV_X = 8.66, 8.92                   # lever column tint, lever text
EFF_W = 1.16                               # the effect figure that leads a lever
ROW_Y0, ROW_Y1 = 1.60, 5.98                # the band the rows share
GROUP_GAP = 0.12
PITCH_MIN = 0.69                           # a sub driver row: name over value and change, with a clear gap
NAME_H, VAL1_H, CHG_H = 0.36, 0.46, 0.28   # a driver node: name line(s), value, change
DISC = 0.40                                # an operator disc
HEAD_Y = 1.16
RULE_Y, CLOSE_Y, CLOSE_H = 6.04, 6.10, 0.62
LIT_W = 3.0                                # the lit path is the heaviest line on the page
VAL1_PT, ROOT_PT = 22, 32


def warn(msg):
    STATE["warn"].append(f"FIT slide {STATE['slide']}: {msg}")


def node_h(d):
    """A driver node's height: its name may take two lines."""
    k = lines_needed(d["name"], 16, True, N1W - 0.24)
    if k > 2:
        warn(f"driver name '{d['name'][:30]}' needs {k} lines; keep it to 40 characters")
    return min(k, 2) * 0.27 + 0.09 + VAL1_H + CHG_H


def node_centres(rows, hs):
    """Driver node centres: each starts level with the middle of its rows, and two nodes that would touch slide apart
    (a node may sit off its rows: its join then runs along the spine to them). None when they cannot clear."""
    c = [(r[0] + r[-1]) / 2 for r in rows]
    lo = [ROW_Y0 - 0.04 + h / 2 for h in hs]
    hi = [ROW_Y1 - h / 2 for h in hs]
    for _ in range(80):
        moved = False
        for i in range(len(c) - 1):
            need = (hs[i] + hs[i + 1]) / 2 + 0.06 - (c[i + 1] - c[i])
            if need > 0.001:
                c[i] = max(lo[i], c[i] - need / 2)
                c[i + 1] = min(hi[i + 1], c[i + 1] + need / 2)
                moved = True
        if not moved:
            return c
    return None


def leaf_rows(drivers):
    """Centre y of each sub driver row, grouped by driver, and the centre of each driver node. Every row gets the same
    pitch. Driver nodes that would touch slide apart first, and a group grows only when that is not enough."""
    counts = [len(d["parts"]) for d in drivers]
    hs = [node_h(d) for d in drivers]
    room = ROW_Y1 - ROW_Y0 - GROUP_GAP * (len(drivers) - 1)
    pitch = room / sum(counts)
    out, y = [], ROW_Y0
    for k in counts:
        out.append([y + pitch * (j + 0.5) for j in range(k)])
        y += k * pitch + GROUP_GAP
    cs = node_centres(out, hs)
    if cs is not None:
        if pitch < PITCH_MIN - 0.005:
            warn(f"sub driver rows are {pitch:.2f} in apart, under {PITCH_MIN}: fewer sub drivers")
        if max(counts) > 3 or not 3 <= sum(counts) <= 6:
            warn("the tree takes 1 to 3 sub drivers a driver and 3 to 6 in all")
        return out, pitch, cs
    extra = [0.0] * len(drivers)
    for _ in range(30):
        pitch = (room - sum(extra)) / sum(counts)
        h = [k * pitch + e for k, e in zip(counts, extra)]
        moved = False
        for i in range(len(h) - 1):
            need = (hs[i] + hs[i + 1]) / 2 + 0.06 - GROUP_GAP - (h[i] + h[i + 1]) / 2
            if need > 0.005:
                j = i if h[i] < h[i + 1] else i + 1
                extra[j] += need * 2
                moved = True
        if not moved:
            break
    if pitch < PITCH_MIN - 0.005:
        warn(f"sub driver rows are {pitch:.2f} in apart, under {PITCH_MIN}: fewer sub drivers or shorter driver names")
    if max(counts) > 3 or not 3 <= sum(counts) <= 6:
        warn("the tree takes 1 to 3 sub drivers a driver and 3 to 6 in all")
    out, y = [], ROW_Y0
    for k, hh in zip(counts, h):
        top = y + (hh - k * pitch) / 2
        out.append([top + pitch * (j + 0.5) for j in range(k)])
        y += hh + GROUP_GAP
    return out, pitch, [(r[0] + r[-1]) / 2 for r in out]


def tri(s, x, y, up, color, name):
    """A small up or down mark for a change."""
    t = named(box(s, x, y, 0.15, 0.12, fill=color, kind=MSO_SHAPE.ISOSCELES_TRIANGLE), name)
    if not up:
        t.rotation = 180
    return t


def op_disc(s, cx, cy, sign, lit, name):
    return named(box(s, cx - DISC / 2, cy - DISC / 2, DISC, DISC, fill=ACC if lit else MID, kind=MSO_SHAPE.OVAL,
                     paras=[(sign, 1, True)], pt=16, color=WHITE, floor=16, inset=0.0), name)


def line(s, x1, y1, x2, y2, lit, name):
    return rule(s, x1, y1, x2, y2, name, color=ACC if lit else MID, w=LIT_W if lit else 1.0)


def change(s, x, y, w, text, up, color, name):
    """Change mark and its words on one line."""
    tri(s, x, y + 0.07, up, color, name + " mark")
    write(s, x + 0.22, y, w - 0.22, 0.28, [(text, 1, False)], name, pt=12, color=INK, anchor=MIDDLE)


# ---------------------------------------------------------------- parts of the page
def root(s, c, cy):
    r = c["root"]
    x, y = ROOT_X, cy - ROOT_D / 2
    named(box(s, x, y, ROOT_D, ROOT_D, fill=NAVY, kind=MSO_SHAPE.OVAL), "Number disc")
    write(s, x + 0.30, cy - 0.84, ROOT_D - 0.60, 0.50, [(r["name"], 1, False)], "Number name", pt=12, color=WHITE,
          anchor=MIDDLE, align=PP_ALIGN.CENTER)
    write(s, x + 0.10, cy - 0.32, ROOT_D - 0.20, 0.64, [(r["value"], 1, True)], "Number value", pt=ROOT_PT,
          color=WHITE, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    up = r.get("dir", "up") == "up"
    w = 0.22 + 0.02 + __import__("kit")._width(r["change"], 12, False)
    x0 = x + (ROOT_D - w) / 2
    tri(s, x0, cy + 0.47, up, PALE, "Number change mark")
    write(s, x0 + 0.22, cy + 0.39, ROOT_D - 0.5, 0.30, [(r["change"], 1, False)], "Number change", pt=12, color=WHITE,
          anchor=MIDDLE)


def driver_node(s, d, i, cy, lit):
    """Name, value and change. Returns where its words end, so the join to the next spine starts there."""
    h = node_h(d)
    y = cy - h / 2
    n = f"Driver {i + 1}"
    nh = h - VAL1_H - CHG_H
    named(box(s, N1X, y, 0.07, h, fill=ACC if lit else BLUE), n + " bar")
    write(s, N1X + 0.20, y, N1W - 0.20, nh, [(d["name"], 1, True)], n + " name", pt=16, color=NAVY, anchor=MIDDLE)
    write(s, N1X + 0.20, y + nh, N1W - 0.20, VAL1_H, [(d["value"], 1, True)], n + " value", pt=VAL1_PT, color=NAVY,
          anchor=MIDDLE)
    change(s, N1X + 0.20, y + nh + VAL1_H, N1W - 0.20, d["change"], d.get("dir", "up") == "up", MID, n + " change")
    name_w = max(_width(t, 16, True) for t in wrap_lines(d["name"], 16, True, N1W - 0.24))
    return N1X + 0.20 + max(name_w, _width(d["value"], VAL1_PT, True), 0.22 + _width(d["change"], 12, False)) + 0.08


def wrap_lines(t, pt, bold, width):
    out, cur = [], ""
    for w in str(t).split(" "):
        x = (cur + " " + w).strip()
        if _width(x, pt, bold) <= width or not cur:
            cur = x
        else:
            out.append(cur)
            cur = w
    return out + [cur]


def bold_number(tb):
    """Only the number of a figure in bold; any unit words around it stay regular, so the page keeps its bold light."""
    p = tb.text_frame.paragraphs[0]
    r = p.runs[0]
    t = r.text
    m = re.search(r"(?<![\d,.])[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:\s?%)?(?![\d,.])", t)
    if not m or (m.start() == 0 and m.end() == len(t)):
        return tb
    font = __import__("kit").FONT
    size, color = r.font.size, r.font.color.rgb
    parts = [(t[:m.start()], False), (m.group(0), True), (t[m.end():], False)]
    parts = [q for q in parts if q[0]]
    r.text, r.font.bold = parts[0]
    for txt, b in parts[1:]:
        r2 = p.add_run()
        r2.text = txt
        r2.font.name, r2.font.size, r2.font.bold = font, size, b
        r2.font.color.rgb = color
    return tb


def leaf(s, p, i, cy, lit):
    n = f"Sub driver {i + 1}"
    y = cy - 0.31
    named(box(s, N2X, y + 0.02, 0.06 if lit else 0.05, 0.58, fill=ACC if lit else MID), n + " bar")
    write(s, N2X + 0.16, y, N2W - 0.16, 0.28, [(p["name"], 1, False)], n + " name", pt=12, color=INK, anchor=MIDDLE)
    vw = __import__("kit")._width(p["value"], 16, True) + 0.10
    tb = write(s, N2X + 0.16, y + 0.27, vw, 0.36, [(p["value"], 1, True)], n + " value", pt=16,
               color=ACC if lit else NAVY, anchor=MIDDLE)
    if not lit:  # the lit value stays all bold: accent text needs bold at 16 pt to pass contrast
        bold_number(tb)
    change(s, N2X + 0.16 + vw + 0.06, y + 0.31, N2W - 0.16 - vw - 0.06, p["change"], p.get("dir", "up") == "up",
           ACC if lit else MID, n + " change")
    if _width(p["name"], 12, False) > N2W - 0.16:
        warn(f"sub driver name '{p['name'][:30]}' is wider than its row; keep it to 26 characters")
    return N2X + 0.16 + max(_width(p["name"], 12, False), vw + 0.06 + 0.22 + _width(p["change"], 12, False)) + 0.10


def lever(s, p, i, cy, pitch, lit, x_from):
    """The lever level with its sub driver: the size of its effect in bold, then the action. The leader runs from the
    end of the sub driver's words to the lever, so the row reads as one line."""
    n = f"Lever {i + 1}"
    h = min(pitch - 0.06, 0.80)
    if lit:
        named(box(s, LV_X0, cy - pitch / 2 + 0.03, R_ - LV_X0, pitch - 0.06, fill=ACC_TINT), n + " lit tint")
    rule(s, x_from, cy, LV_X - 0.10, cy, n + " leader", color=ACC if lit else MID, w=LIT_W if lit else 0.75,
         dots=not lit)
    x = LV_X
    if p.get("effect"):
        tb = write(s, x, cy - 0.18, EFF_W, 0.36, [(p["effect"], 1, True)], n + " effect", pt=16,
                   color=ACC if lit else NAVY, anchor=MIDDLE)
        if not lit:
            bold_number(tb)
        if _width(p["effect"], 16, True) > EFF_W - 0.08:
            warn(f"lever effect '{p['effect']}' is wider than its slot; keep it to 9 characters")
        x += EFF_W
    w = R_ - x - 0.12
    if lines_needed(plain(p["lever"]), 12, False, w) * 0.20 + 0.07 > h:
        warn(f"lever {i + 1} is too long for its row; keep it to {70 if p.get('effect') else 95} characters")
    tb = write(s, x, cy - h / 2, w, h, [(plain(p["lever"]), 1, False)], n, pt=12, color=INK, anchor=MIDDLE)
    if not p.get("effect"):                          # with an effect, the effect is the bold lead
        bold_leads(tb, [p["lever"]])


def tree(s, c):
    drivers = c["drivers"]
    rows, pitch, d_cy = leaf_rows(drivers)
    root_cy = sum(d_cy) / len(d_cy)
    lit_d = next((i for i, d in enumerate(drivers) if any(p.get("lit") for p in d["parts"])), None)

    named(box(s, LV_X0, 1.10, R_ - LV_X0, ROW_Y1 - 1.10 + 0.04, fill=PALEST), "Lever column tint")
    write(s, LV_X, HEAD_Y, R_ - LV_X - 0.12, 0.36, [(c["lever_head"], 1, False)], "Lever column head", pt=16,
          color=NAVY, anchor=MIDDLE)
    rule(s, LV_X, HEAD_Y + 0.40, R_ - 0.12, HEAD_Y + 0.40, "Lever column head rule", color=MID, w=1.0)

    # first split: the number to its drivers
    line(s, ROOT_X + ROOT_D, root_cy, SP1, root_cy, lit_d is not None, "Join number to spine")
    line(s, SP1, d_cy[0], SP1, d_cy[-1], False, "Driver spine")
    if lit_d is not None:
        line(s, SP1, root_cy, SP1, d_cy[lit_d], True, "Driver spine lit")
    for i, cy in enumerate(d_cy):
        line(s, SP1, cy, N1X, cy, i == lit_d, f"Join spine to driver {i + 1}")
    for i in range(1, len(d_cy)):
        op_disc(s, SP1, (d_cy[i - 1] + d_cy[i]) / 2, c["join"], False, f"Sign between drivers {i} and {i + 1}")

    # second split: from the end of each driver's words to its spine, then to each sub driver
    k = 0
    for i, (d, r) in enumerate(zip(drivers, rows)):
        lit_p = next((j for j, p in enumerate(d["parts"]) if p.get("lit")), None)
        x_end = driver_node(s, d, i, d_cy[i], i == lit_d)
        line(s, min(x_end, SP2 - 0.12), d_cy[i], SP2, d_cy[i], lit_p is not None, f"Join driver {i + 1} to spine")
        if max(r[-1], d_cy[i]) - min(r[0], d_cy[i]) > 0.01:
            line(s, SP2, min(r[0], d_cy[i]), SP2, max(r[-1], d_cy[i]), False, f"Driver {i + 1} spine")
            if lit_p is not None:
                line(s, SP2, d_cy[i], SP2, r[lit_p], True, f"Driver {i + 1} spine lit")
        for j, cy in enumerate(r):
            line(s, SP2, cy, N2X, cy, j == lit_p, f"Join spine to sub driver {k + j + 1}")
        for j in range(1, len(r)):
            op_disc(s, SP2, (r[j - 1] + r[j]) / 2, d["join"], False, f"Sign between sub drivers {k + j} and {k + j + 1}")
        for p, cy in zip(d["parts"], r):
            x_from = leaf(s, p, k, cy, p.get("lit", False))
            lever(s, p, k, cy, pitch, p.get("lit", False), x_from)
            k += 1
    root(s, c, root_cy)


def amount(v):
    """The one number parser for typed values: (unit before, number, unit after), commas only in groups of three.
    None when the value is not a plain amount (XX placeholders, ranges, words)."""
    m = re.fullmatch(r"\s*([^\d\-+]*?)\s*([-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)(?![\d,.])\s*(.*?)\s*", str(v))
    if not m:
        return None
    return m.group(1), float(m.group(2).replace(",", "")), m.group(3)


def check_sum(top, parts, join, what):
    """A typed value that should be the sum or difference of its parts: FIT when it is not (to its last shown digit).
    Times joins mix units (price times volume), so they are not checked."""
    if join not in ("+", "−", "-") or len(parts) < 2:
        return
    a, ps = amount(top), [amount(p) for p in parts]
    if a is None or any(p is None for p in ps) or any((p[0], p[2]) != (a[0], a[2]) for p in ps):
        return
    want = ps[0][1] + sum(p[1] if join == "+" else -p[1] for p in ps[1:])
    dec = len(str(top).split(".")[1].rstrip(a[2]).strip()) if "." in str(top) else 0
    if abs(want - a[1]) > 0.5 * 10 ** -dec + 1e-9:
        warn(f"{what} '{top}' does not match its parts, which make {want:,.{dec}f}")


def draw(slide, c):
    check_sum(c["root"]["value"], [d["value"] for d in c["drivers"]], c.get("join"), "the number")
    for d in c["drivers"]:
        check_sum(d["value"], [p["value"] for p in d["parts"]], d.get("join"), d["name"])
    write(slide, L, HEAD_Y, LV_X0 - L - 0.40, 0.36, [(c["key"], 1, False)], "Key line", pt=12, color=BLUE,
          anchor=MIDDLE)
    tree(slide, c)
    rule(slide, L, RULE_Y, R_, RULE_Y, "Closing rule", color=MID, w=1.0)
    tb = write(slide, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=16, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])
    tidy_footer(slide)


if __name__ == "__main__":
    make("value_driver_tree", draw, CONTENT, "value_driver_tree.pptx", NOTES)
    make("value_driver_tree", draw, ALT, "value_driver_tree_alt.pptx", NOTES)
    make("value_driver_tree", draw, STRESS, "value_driver_tree_stress.pptx", NOTES)
