"""Blank design template: a dark navy page with one glowing round hero at the centre; four groups (or two) sit on translucent blue slabs
at the corners. The hero is built from tonal rings, deepest at the rim and brightest at the core, with thin light orbit lines crossing it
and a bright dot where an orbit meets the rim. Each group has one thread that sweeps in and ends on a node on the rim, so the hero
visibly reaches every group. Each group has an icon disc, a heading, a hero number with its line, and points.
Form taken from a professional deck (a lit globe with arcs ending on glowing nodes beside four glass panels), made better: no photo and no glow
effect, the depth is built from flat tonal steps that stay editable, and a number per group gives the page a second level to read.
All words live in CONTENT; draw() holds layout only. Takes 4 groups; the alt file shows 2. Needs qkit.py and dkit.py in this folder. All editable PowerPoint."""
import math

from dkit import ground
from qkit import (Pt, MID, BLUE, BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP,
                  WHITE, bold_leads, box, bullets, curve, group, make, mark, named, plain, rule, tidy_footer, write)
from kit import _width, lines_needed  # noqa: E402

PT = "Costs fall | short line on what this group gains"

# the dark page and its tonal steps. The rings run deepest at the rim to brightest at the core, so the centre reads as lit.
FIELD = "072E45"                 # the page field
RING = ("0C3C5C", "11496C", "17608E", "1C6590", "2575A2")   # rim to core
SLAB = "0E4165"                  # the four translucent panels
EDGE = "4E9CC6"                  # thin lighter top line on a panel, and the rim outline
LIGHT = "6FB4D8"                 # orbit lines, threads, bullets
NUM = "7EC4E6"                   # the hero number of a group
CAP = "9FC3D8"                   # the line that labels the number
TXT = "D8E8F2"                   # points

LEADS = ['Costs fall', 'Speed rises', 'Reach grows', 'Risk drops', 'Margins widen', 'Staff stay', 'Quality lifts', 'Cash frees up']
_k = [0]


def grp(head, ic, n=2, hero="XX%"):
    pts = []
    for _ in range(n):
        pts.append(PT.replace("Costs fall", LEADS[_k[0] % len(LEADS)]))
        _k[0] += 1
    return {"heading": head, "icon": ic, "hero": hero, "hero_line": "Short line on what the number measures and its basis", "points": pts}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "close": "So what: | short closing line on what the shared driver means for all four groups together",
    "core": {"icon": "globe", "heading": "Core heading", "text": "Short line on the shared driver of all groups"},
    "groups": [grp("Group heading one", "building-2", 2, "XX%"), grp("Group heading two", "store", 2, "Rs XX Cr"),
               grp("Group heading three", "rocket", 2, "XXx"), grp("Group heading four", "users", 2, "XX%")],
}
ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           groups=[grp("Group heading one", "building-2", 4, "XX%"), grp("Group heading two", "store", 4, "Rs XX Cr")])
ALT2 = dict(CONTENT, groups=[dict(grp(f"Group heading {w}", i, 3), hero=None) for w, i in (("one", "building-2"), ("two", "store"),
                                                                                       ("three", "rocket"), ("four", "users"))])
LONG = "Lead words | a longer line on what this group gains"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "core": {"icon": "globe", "heading": "Longer core", "text": "A longer line on the shared driver behind all four groups"},
    "groups": [{"heading": "A longer group heading", "icon": i, "hero": h, "hero_line": "A longer line on what the number measures",
                "points": [LONG, LONG, LONG]} for i, h in (("building-2", "Rs 1,250 to 1,500 Cr"), ("store", "12.5%"), ("rocket", "11.5x"), ("users", "XX%"))],
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Core heading 14, core line 60. Group heading 26. Hero number 20, for example Rs 1,250 to 1,500 Cr; it drops a size by itself. Number line 45. Points 60 each, one line: 3 a group with 4 groups, up to 4 with 2 groups, 3 if the group has no number.
The page runs on a dark navy field. The hero is one named group: five tonal discs, a pale rim, three orbit lines and their bright dots. Move or resize it as one piece; the tones give the depth, so do not recolour a single disc on its own.
Each group is one named group with its panel, icon disc, heading, thread, node, number and points; move or delete it as one piece. Leave the number out (hero None in the script, or delete it) to give the points more room.
The core is the lightest tone because every group depends on it. Each thread leaves its panel on the side that faces the centre and ends on a node on the rim. The first group leads, with a larger number.
Start from the alt file: slide 2 has 2 groups, slide 3 has 4 groups with no numbers and 3 points. The main file has 4 groups with numbers."""

CX = (L + R_) / 2
Y0, Y1 = TOP + 0.04, BOTTOM
CY = (Y0 + Y1 - 0.42) / 2 - 0.04
RIM = 2.14                       # pale rim of the hero; the threads and orbits land on it
RADII = (2.02, 1.82, 1.60, 1.38, 1.06)
PANW = CX - RIM - 0.30 - L       # width of a group panel; the two sides mirror exactly
PAD = 0.18
PAN_H = 2.40
COLW = PANW - 2 * PAD
HEAD_H = 0.56


def field(slide):
    """The dark page behind the content, with a clear strip left at the foot for the source line."""
    ground(slide)
    sh = named(box(slide, 0, 0.985, 13.3333, 5.855, fill=FIELD), "Page field (dark)")
    tree = slide.shapes._spTree
    tree.remove(sh._element)
    tree.insert(3, sh._element)
    return sh


def pt_on(r, deg):
    return (CX + r * math.cos(math.radians(deg)), CY + r * math.sin(math.radians(deg)))


def orbit(g, a0, a1, bulge, name):
    """A thin light line that crosses the hero from one point on the rim to another."""
    p0, p3 = pt_on(RIM, a0), pt_on(RIM, a1)
    dx, dy = p3[0] - p0[0], p3[1] - p0[1]
    d = math.hypot(dx, dy) or 1.0
    c = ((p0[0] + p3[0]) / 2 - dy / d * bulge, (p0[1] + p3[1]) / 2 + dx / d * bulge)
    pts = [((1 - u) ** 3 * p0[0] + 3 * (1 - u) ** 2 * u * c[0] + 3 * (1 - u) * u * u * c[0] + u ** 3 * p3[0],
            (1 - u) ** 3 * p0[1] + 3 * (1 - u) ** 2 * u * c[1] + 3 * (1 - u) * u * u * c[1] + u ** 3 * p3[1]) for u in [j / 28 for j in range(29)]]
    curve(g, pts, name, color=LIGHT, w=1.0, head=False)


def spark(g, deg, name):
    """A small bright dot where an orbit line meets the rim."""
    x, y = pt_on(RIM, deg)
    named(box(g, x - 0.115, y - 0.115, 0.23, 0.23, fill=None, line=LIGHT, lw=0.75, kind=MSO_SHAPE.OVAL), f"{name} halo")
    named(box(g, x - 0.05, y - 0.05, 0.10, 0.10, fill=WHITE, kind=MSO_SHAPE.OVAL), f"{name} dot")


def core(s, c):
    g = group(s, "Core")
    named(box(g, CX - RIM, CY - RIM, 2 * RIM, 2 * RIM, fill=None, line=EDGE, lw=1.0, kind=MSO_SHAPE.OVAL), "Core rim")
    for i, (r, col) in enumerate(zip(RADII, RING)):
        named(box(g, CX - r, CY - r, 2 * r, 2 * r, fill=col, kind=MSO_SHAPE.OVAL), f"Core tone {i + 1}")
    for i, (a0, a1, b) in enumerate(((248, 72, 0.70), (292, 108, -0.70), (138, 318, 0.30))):
        orbit(g, a0, a1, b, f"Core orbit {i + 1}")
    for i, deg in enumerate((250, 70, 316)):
        spark(g, deg, f"Core spark {i + 1}")
    k = 0.66
    mark(g, c["icon"], CX - k / 2, CY - 0.94, k, WHITE, "Core icon", 1.6)
    w = 2 * RADII[3] - 0.30
    write(g, CX - w / 2, CY - 0.22, w, 0.5, [(c["heading"], 1, True)], "Core heading", pt=22, color=WHITE, floor=H_PT, align=PP_ALIGN.CENTER, anchor=MIDDLE)
    write(g, CX - w / 2 + 0.02, CY + 0.26, w - 0.04, 0.92, [(c["text"], 1, False)], "Core line", pt=H_PT, color=WHITE, floor=MIN_PT, align=PP_ALIGN.CENTER)


def node(g, x, y, role):
    named(box(g, x - 0.14, y - 0.14, 0.28, 0.28, fill=None, line=PALE, lw=1.25, kind=MSO_SHAPE.OVAL), f"{role} ring")
    named(box(g, x - 0.065, y - 0.065, 0.13, 0.13, fill=WHITE, kind=MSO_SHAPE.OVAL), f"{role} dot")


GAP_C = 0.12                     # half the gap between the upper and lower panels, about the centre line


def one_group(s, i, gdat, left, upper):
    role = f"Block {i + 1}"
    g = group(s, role)
    px = L if left else R_ - PANW
    ph = 2 * PAN_H + 2 * GAP_C if TALL else PAN_H      # with two groups the panel runs the full height of the page
    py = CY - GAP_C - PAN_H if upper else CY + GAP_C
    block = ph - 2 * PAD                                # the text block inside the panel
    named(box(g, px, py, PANW, ph, fill=SLAB), f"{role} panel")
    rule(g, px, py, px + PANW, py, f"{role} panel top line", color=EDGE, w=1.25)
    x0, y = px + PAD, py + PAD
    k = 0.46
    named(box(g, x0, y, k, k, fill=BLUE, kind=MSO_SHAPE.OVAL), f"{role} icon disc")
    mark(g, gdat["icon"], x0 + k * 0.2, y + k * 0.2, k * 0.6, WHITE, f"{role} icon", 1.6)
    write(g, x0 + k + 0.14, y, COLW - k - 0.14, k, [(gdat["heading"], 1, True)], f"{role} heading", pt=H_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    yy = y + 0.52
    if gdat.get("hero"):
        pt = HERO_SIZE[0] if i == 0 else HERO_SIZE[1]     # the first group leads; the others step down one size
        hw = HERO_SIZE[2]                                  # one caption column for every group
        write(g, x0, yy - 0.1, hw, 0.88, [(gdat["hero"], 1, True)], f"{role} number", pt=pt, color=NUM, floor=pt, anchor=MIDDLE)
        write(g, x0 + hw, yy, min(COLW - hw, 2.95), 0.68, [(gdat["hero_line"], 1, False)], f"{role} number line", color=CAP, floor=MIN_PT, anchor=MIDDLE)
        yy += 0.70
    pts_ = gdat["points"]
    tb = write(g, x0, yy, COLW, y + block - yy, [(plain(t), 1, False) for t in pts_], f"{role} points", color=TXT, floor=MIN_PT)
    bold_leads(tb, pts_)
    bullets(tb, LIGHT)
    # one thread leaves the panel on the side that faces the centre line and ends on a node on the rim
    ry = py + PAN_H - 0.34 if upper else py + 0.34   # the thread leaves at the height of its node
    inner = px + PANW if left else px
    a = math.radians(20)                       # each node sits on the rim, 20 degrees off the centre line, on its group's side
    ex = CX + (-1 if left else 1) * RIM * math.cos(a)
    ey = CY + (-1 if upper else 1) * RIM * math.sin(a)
    cx_ = (inner + ex) / 2
    p0, p3 = (inner, ry), (ex, ey)
    pts = [((1 - u) ** 3 * p0[0] + 3 * (1 - u) ** 2 * u * cx_ + 3 * (1 - u) * u * u * cx_ + u ** 3 * p3[0],
            (1 - u) ** 3 * p0[1] + 3 * (1 - u) ** 2 * u * ry + 3 * (1 - u) * u * u * ey + u ** 3 * p3[1]) for u in [j / 20 for j in range(21)]]
    curve(g, pts, f"{role} thread", color=LIGHT, w=1.5, head=False)
    node(g, ex, ey, f"{role} node")


HERO_SIZE = (HERO_PT, 22, 1.95)
TALL = False


def draw(slide, content):
    global HERO_SIZE, TALL
    TALL = len(content["groups"]) < 4
    field(slide)
    hs = [g["hero"] for g in content["groups"] if g.get("hero")]
    if hs:
        p0 = next((z for z in (HERO_PT, 28, 22, H_PT) if _width(hs[0], z, True) <= 1.95), H_PT)
        p1 = next((z for z in (22, H_PT, BODY_PT) if max([_width(h, z, True) for h in hs[1:]] or [0]) <= 1.95), BODY_PT)
        hw = max([_width(hs[0], p0, True)] + [_width(h, p1, True) for h in hs[1:]]) + 0.24
        HERO_SIZE = (p0, p1, hw)
    core(slide, content["core"])
    gs = content["groups"]
    spots = [(True, True), (False, True), (True, False), (False, False)][:4 if len(gs) >= 4 else 2]
    for i, sp in enumerate(spots):
        one_group(slide, i, gs[i], *sp)
    if content.get("close"):
        g = group(slide, "Closing line")
        rule(g, L, BOTTOM - 0.48, R_, BOTTOM - 0.48, "Closing rule", color=EDGE, w=1.0)
        tb = write(g, L, BOTTOM - 0.32, R_ - L, 0.32, [(plain(content["close"]), 1, False)], "Closing text", color=PALE, floor=BODY_PT, anchor=MIDDLE)
        bold_leads(tb, [content["close"]])
        tb.text_frame.paragraphs[0].runs[0].font.size = Pt(H_PT)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d6p7", draw, CONTENT, "s7_d6p7.pptx", NOTES)
    make("s7_d6p7", draw, [ALT, ALT2], "s7_d6p7_alt.pptx", NOTES)
    make("s7_d6p7", draw, STRESS, "s7_d6p7_stress.pptx", NOTES)
