"""Drawn flow model: small drawn places joined by fat arrows show how people reach the business, and three rings show the mix of sales. The one idea:
the reader sees real places (a waiting room, a campus, a tent, a counter) in place of boxes, so the model needs no reading. Two looks: 'loops' and 'hub'."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

M_ = lambda name, share, label, a, b: dict(name=name, share=share, label=label, a=a, b=b)  # noqa: E731
CONTENT = {
    "title": "How a City Music School Finds Pupils and Earns Its Money", "sub": "Half of the pupils come through a shop, a school or an office, and the other half walk in alone", "no": 28, "icon": "music", "look": "loops", "hue": "blue",
    "report": "City Culture Report [[|]] Month Year", "source": "**Source:** Add source. Illustrative numbers",
    "heads": ["Pupils arrive on four different roads", "What the music school earns its money with"],
    "places": {"top": ("people", "Families"), "left": ("campus", "Schools and Offices"), "centre": ("shop", "Music Shop"), "right": ("tent", "Open Air\nConcerts"), "low": ("people", "Families"), "goal": ("studio", "Music School")},
    "tags": {"left": "Choirs", "centre": "Vouchers", "right": "Trial Day", "low": "Walk-ins"},
    "note": ["About **half of the pupils** are sent by a **partner**", "The **shop** gives a free lesson with each guitar, and **schools** lend us their rooms",
             "The others hear a **concert in the park** or pass the **open door**, and then book a **trial lesson**", "In small towns **the shop matters more** than the concerts"],
    "mix": [M_("Weekly\nlessons", .55, "50% to 60%", "**Piano and guitar** bring in **two of every three pupils**, who stay for about **four years**", "**Small groups** for young children fill the rooms in the early afternoon"),
            M_("Instruments\nfor rent", .30, "25% to 35%", "**Small violins** are rented by the month, because a child needs a larger one after each summer", "**Also for rent** are drums, harps, amplifiers and the two rooms in the cellar, which bands book on most evenings of the week, often until midnight"),
            M_("Concerts and\ncamps", .15, "10% to 20%", "**The summer camp** lasts five days, ends with a concert and is sold out by March. A third of the children come from other towns", "A **choir for adults** will start in the autumn")]}
ALT = dict(CONTENT, title="Six Small Dental Clinics Send Their Hard Cases to One Large One", sub="Checks and fillings stay close to home, and the costly machines stand in one place", no=103, icon="tooth", look="hub", hue="teal", care=True, report="Regional Services Report [[|]] Month Year",
           heads=["Small clinics do the checks and the large one does the rest", "What the dental group earns its money with"],
           places={"top": ("people", "Patients"), "left": ("campus", "Schools"), "centre": ("desk", "Family Dentist"), "right": ("counter", "Six Small Clinics"), "low": ("people", "Walk-in Patients"), "goal": ("dental", "Large Clinic")}, tags={},
           note=["A new patient is most often sent by a family dentist (45%) or a small clinic (30%). The rest walk in or come from a school"],
           mix=[M_("Treatment", .60, "60%", "**Implants and crowns** bring in **two thirds** of this, and all of them are made at the large clinic", "**Braces** are fitted there as well, and the small clinics do the checks that follow"),
                M_("Products", .25, "25%", "**Items sold at the desk** pay for the whole team at the front of the house", "**Best sellers** are night guards, soft brushes, whitening kits, clear aligners and the gel that a dentist suggests after a deep cleaning"),
                M_("First visits", .15, "15%", "A first visit is **cheap on purpose.** It takes half an hour and ends with **a plan and a price**", "**One in five** of these visits leads **to a treatment** in the same month")])
STRESS = dict(CONTENT, title="Four Mix Rows and Long Names Test How Much This Page Holds", sub="Phones, laptops and coffee machines reach the work bench on four different roads", icon="wrench", report="City Services Report [[|]] Month Year",
              heads=["Broken things arrive on four different roads", "What a repair chain earns its money with"],
              places={"top": ("people", "Customers"), "left": ("campus", "Office Parks"), "centre": ("counter", "Partner Shop"), "right": ("tent", "Weekend\nMarkets"), "low": ("people", "Customers"), "goal": ("bench", "Service Centre")},
              tags={"left": "Contracts", "centre": "Parcels", "right": "Vouchers", "low": "Walk-ins"},
              note=["About **40% of repairs** come through **partner shops**", "Partners are **phone shops**, office managers and small dealers",
                    "Direct customers come from **weekend markets** or a **search on the web**, and most chains now **pick up** a device at the office", "In a small town **nearly everyone** walks in"],
              mix=[M_("Phones and\ntablets", .45, "45%", "**Screens and batteries** bring most of the sales in this group", "**Other repairs** include ports, cameras and water damage"), M_("Laptops", .30, "30%", "**Office contracts** give steady work through the year", "**Key parts** are drives, memory, screens and keyboards"),
                   M_("Home devices", .15, "15%", "**Vacuum and coffee machines** are the main items", "Most of this work is done **at the home** of the customer"), M_("Care plans", .10, "10%", "**Yearly plans** cover one repair and one check", "The number of plans should **double** in three years")])

NOTES = ("look: 'loops' (seven arrows, dark tags on the routes) or 'hub' (a ringed centre). places: top, left, centre, right, low, goal, each (scene, label). Scenes: people, campus, exam, tent, room, desk, counter, ward. "
         "tags: words on the routes, optional. note: 1 to 5 short paragraphs. mix: 2 to 4 rows with share (0 to 1), label and two texts. hue: blue or teal.")

SKIN, HAIR = ("EDBE9C", "C98F68", "F3CBAE", "A9714B"), ("2B3138", "4A3328", "1E2227", "6B4A33")


# ---- drawing: a clip for round windows, limbs, figures, and a small isometric stage ------------------------
def clipc(pts, cx, cy, r):
    """The part of a polygon inside a circle."""
    ring_ = arc(cx, cy, r, 0, 360, 72)[:-1]
    for i, a in enumerate(ring_):
        b = ring_[(i + 1) % 72]
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])  # noqa: E731,B023
        out = []
        for j, p in enumerate(pts):
            q = pts[j - 1]
            if (side(p) >= 0) != (side(q) >= 0):
                t = side(q) / (side(q) - side(p))
                out.append((q[0] + (p[0] - q[0]) * t, q[1] + (p[1] - q[1]) * t))
            if side(p) >= 0:
                out.append(p)
        pts = out
        if not pts:
            return []
    return pts


def limb(g, pts, w, color, name="Figure"):
    """A round ended thick line. w in page points."""
    sh = g.poly(pts, close=False, line=color, lw=w * 72 / K, name=name)
    sh._element.spPr.find(qn("a:ln")).set("cap", "rnd")
    return sh


def locks(g, x, y, r, hair):
    """Long hair: a cap behind the head and one lock down each side. Chin and neck stay in skin colour."""
    P = lambda e: [(x + e * a * r, y + b * r) for a, b in ((.2, -1.1), (.75, -.95), (1.12, -.4), (1.24, .3), (1.34, 1.15), (1.18, 1.62), (.86, 1.70), (.62, 1.45), (.66, .9), (.8, .3), (.6, -.3))]  # noqa: E731
    g.multi([P(-1), P(1)], fill=hair, name="Figure hair")


def head(g, x, y, r, skin, hair, long=False, side=1):
    if long:
        locks(g, x, y, r, hair)
    g.disc(x, y, r, fill=skin, name="Figure head")
    g.poly(arc(x, y, r * 1.12, 170 if side > 0 else 190, 350 if side > 0 else 370, 16) + [(x + side * r * .35, y - r * .42), (x - side * r * .55, y - r * .30)], fill=hair, name="Figure hair")


def seated(g, x, y, s, top, legs, skin, hair, long=False, side=1):
    """A person on a bench, seen from the front and turned a little. y: the seat."""
    P = lambda *q: [(x + a * s * side, y + b * s) for a, b in q]  # noqa: E731
    limb(g, P((-3, -2), (5, -1), (6, 13)), 5.2 * s, shade(legs, .18)); limb(g, P((2, -2), (11, 0), (12, 14)), 5.2 * s, legs)
    limb(g, P((6, 14.5), (9, 14.5)), 3 * s, "1B2430"); limb(g, P((12, 15.5), (15.5, 15.5)), 3 * s, "1B2430")
    g.poly(P((-6.5, 0), (-7.5, -14), (-5, -19), (0, -20.5), (5, -19), (7, -13), (6, 0)), fill=top, name="Figure body")
    limb(g, P((-6, -15.5), (-8, -7), (0, -3.5)), 3.6 * s, shade(top, .14)); limb(g, P((5.5, -15.5), (8.5, -8), (4, -3.5)), 3.6 * s, shade(top, .14))
    g.disc(x + 2.6 * s * side, y - 3.4 * s, 2 * s, fill=skin, name="Figure hand")
    g.rect(x - 1.7 * s, y - 24 * s, 3.4 * s, 5 * s, fill=shade(skin, .10), name="Figure neck")
    head(g, x, y - 27.5 * s, 5.1 * s, skin, hair, long, side)


def standing(g, x, y, s, coat, inner, legs, skin, hair, long=False, side=1, board=True, back=False):
    """A standing person in an open coat. y: the floor."""
    P = lambda *q: [(x + a * s * side, y + b * s) for a, b in q]  # noqa: E731
    limb(g, P((-3, -22), (-3.2, -2)), 5 * s, legs); limb(g, P((3, -22), (3.4, -2)), 5 * s, shade(legs, .12))
    limb(g, P((-3.6, -1), (-5.6, -.6)), 3 * s, "1B2430"); limb(g, P((3.4, -1), (6, -.6)), 3 * s, "1B2430")
    g.poly(P((-7, -16), (-8, -37), (-5, -42), (0, -43.5), (5, -42), (8, -37), (7.4, -16)), fill=coat, line=mix(coat, "8093A8", .45), lw=.4, name="Figure coat")
    if not back:
        g.poly(P((-1.8, -43), (1.8, -43), (2.6, -17), (-2.4, -17)), fill=inner, name="Figure shirt")
    limb(g, P((-7, -37.5), (-9.4, -28), (-3, -24.5)), 4 * s, mix(coat, "8093A8", .16)); limb(g, P((7, -37.5), (9.4, -28.5), (3.4, -25)), 4 * s, mix(coat, "8093A8", .16))
    if board:
        g.poly(P((-4, -33), (4, -34), (4.8, -24.5), (-3.2, -23.6)), fill="F7F4EC", line="8A6A45", lw=.6, name="Figure board")
        g.disc(x + 4.6 * s * side, y - 26 * s, 1.8 * s, fill=skin, name="Figure hand")
    g.rect(x - 1.7 * s, y - 47 * s, 3.4 * s, 4.6 * s, fill=shade(skin, .10), name="Figure neck")
    if back:
        g.disc(x, y - 50.5 * s, 5.2 * s, fill=hair, name="Figure hair")
    else:
        head(g, x, y - 50.5 * s, 5.1 * s, skin, hair, long, side)


class I3:
    """An isometric stage in page points. x runs down to the right, y down to the left, z up. u: points for one unit."""
    def __init__(self, g, ox, oy, u):
        self.g, self.ox, self.oy, self.u = g, ox, oy, u

    def p(self, x, y, z=0):
        return self.ox + (x - y) * .866 * self.u, self.oy + (x + y) * .5 * self.u - z * self.u

    def face(self, pts, **kw):
        return self.g.poly([self.p(*q) for q in pts], **kw)

    def box(self, x, y, z, w, d, h, top, left, right, name="Block", **kw):
        x1, y1, z1 = x + w, y + d, z + h
        self.face([(x, y1, z), (x1, y1, z), (x1, y1, z1), (x, y1, z1)], fill=left, name=name + " left", **kw)
        self.face([(x1, y1, z), (x1, y, z), (x1, y, z1), (x1, y1, z1)], fill=right, name=name + " right", **kw)
        self.face([(x, y, z1), (x1, y, z1), (x1, y1, z1), (x, y1, z1)], fill=top, name=name + " top", **kw)

    def wins(self, side, c, a0, a1, z0, z1, nx, nz, fill, gx=.34, gz=.36, name="Windows", **kw):
        """A grid of windows on the left side (y = c) or the right side (x = c)."""
        sx, sz, runs = (a1 - a0) / nx, (z1 - z0) / nz, []
        for i in range(nx):
            for j in range(nz):
                a, b, q, r = a0 + sx * (i + gx / 2), a0 + sx * (i + 1 - gx / 2), z0 + sz * (j + gz / 2), z0 + sz * (j + 1 - gz / 2)
                runs.append([self.p(u, c, v) if side == "l" else self.p(c, u, v) for u, v in ((a, q), (b, q), (b, r), (a, r))])
        self.g.multi(runs, fill=fill, name=name, **kw)

    def flat(self, x, y, z, r, name="Round field", **kw):
        X, Y = self.p(x, y, z)
        return self.g.oval(X - 1.2247 * r * self.u, Y - .7071 * r * self.u, 2.4495 * r * self.u, 1.4142 * r * self.u, name=name, **kw)

    def tree(self, x, y, h, fill, line_="2F6FB3", trunk="2F6FB3"):
        X, Y = self.p(x, y)
        u = self.u
        limb(self.g, [(X, Y), (X, Y - h * u * .6)], .16 * u, trunk, "Tree trunk")
        self.g.oval(X - h * .27 * u, Y - h * u, h * .54 * u, h * .66 * u, fill=fill, line=line_, lw=.6, name="Tree crown")

    def person(self, x, y, h, top, legs, skin, hair, z=0, sit=False, long=False, turn=1, reach=False):
        """A small figure with a clear head, hair line, body, arms and shoes. h: height in units."""
        X, Y = self.p(x, y, z)
        g, s, t = self.g, h * self.u / 40, turn
        P = lambda *q: [(X + a * s, Y + b * s) for a, b in q]  # noqa: E731
        if sit:
            limb(g, P((-2 * t, -13), (7 * t, -12), (7.6 * t, -1)), 5.6 * s, shade(legs, .16)); limb(g, P((2 * t, -12), (11 * t, -10), (11.6 * t, 1)), 5.6 * s, legs)
            limb(g, P((7.6 * t, 0), (10 * t, .3)), 3 * s, "1B2430"); limb(g, P((11.6 * t, 2), (14.2 * t, 2.3)), 3 * s, "1B2430")
            Y += 6.5 * s
        else:
            limb(g, P((-2.9, -17), (-3.1, -2)), 5.2 * s, legs); limb(g, P((2.9, -17), (3.1, -2)), 5.2 * s, shade(legs, .16))
            limb(g, P((-3.1, -.6), (-3.1 + 2.2 * t, -.4)), 3 * s, "1B2430"); limb(g, P((3.1, -.6), (3.1 + 2.2 * t, -.4)), 3 * s, "1B2430")
        cy = Y - 39 * s
        g.poly(P((-6.4, -16), (-7.3, -28), (-5, -31.6), (0, -32.8), (5, -31.6), (7.3, -28), (6.4, -16)), fill=top, name="Figure body")
        dark = shade(top, .15) if top.upper() != "FFFFFF" else "D3DCE7"
        limb(g, P((-6.3, -28.6), (-8.4, -22), (-6.4, -16)), 3.8 * s, dark)
        far = (13.5 * t, -21.5) if reach else (6.6 * t, -16)
        limb(g, P((6.2 * t, -28.6), (9.4 * t, -22.5), far), 3.8 * s, dark)
        for a, b in ((-6.3, -15), (far[0] + (1.6 * t if reach else 0), far[1] + (0 if reach else 1))):
            g.disc(X + a * s, Y + b * s, 1.9 * s, fill=skin, name="Figure hand")
        g.rect(X - 1.8 * s, Y - 35 * s, 3.6 * s, 4 * s, fill=shade(skin, .12), name="Figure neck")
        if long:
            locks(g, X, cy, 5.7 * s, hair)
        g.disc(X, cy, 5.7 * s, fill=skin, name="Figure head")
        g.poly(arc(X, cy, 6.4 * s, 186, 354, 16) + [(X + 4.6 * s * t, cy - 2.9 * s), (X - 3.2 * s * t, cy - 1.8 * s)] if t > 0 else
               arc(X, cy, 6.4 * s, 186, 354, 16) + [(X + 3.2 * s, cy - 1.8 * s), (X - 4.6 * s, cy - 2.9 * s)], fill=hair, name="Figure hair")


def tooth(g, cx, cy, h, fill, name="Tooth"):
    k = h / 14
    q = [(-5, -4), (-4, -6.4), (-1.6, -6.7), (0, -5.7), (1.6, -6.7), (4, -6.4), (5, -4), (4.6, 0), (3.5, 5.9), (2.2, 6.6), (1.4, 2.6), (0, 1.5), (-1.4, 2.6), (-2.2, 6.6), (-3.5, 5.9), (-4.6, 0)]
    return g.poly([(cx + a * k, cy + b * k) for a, b in q], fill=fill, name=name)


COMBO["tooth"] = [("runs", [[(.12, .22), (.20, .06), (.36, .03), (.50, .10), (.64, .03), (.80, .06), (.88, .22), (.86, .48), (.78, .92), (.68, .97), (.62, .68), (.50, .59), (.38, .68), (.32, .97), (.22, .92), (.14, .48), (.12, .22)], [(.34, .18), (.50, .25), (.66, .18)]])]


def guitar(g, x, y, s, tone, lean=0):
    """A small guitar that hangs from its head. s: its height."""
    R = lambda a, b: (x + (a * math.cos(lean) - b * math.sin(lean)) * s, y + (a * math.sin(lean) + b * math.cos(lean)) * s)  # noqa: E731
    limb(g, [R(0, .04), R(0, .62)], .055 * s, "4A3328", "Guitar neck"); limb(g, [R(0, .01), R(0, .08)], .095 * s, "2B3138", "Guitar head")
    for b, r in ((.62, .135), (.82, .185)):
        X, Y = R(0, b)
        g.disc(X, Y, r * s, fill=tone, name="Guitar body")
    X, Y = R(0, .66)
    g.disc(X, Y, .055 * s, fill="2B3138", name="Guitar hole"); limb(g, [R(-.06, .87), R(.06, .87)], .035 * s, "2B3138", "Guitar bridge")


def piano(q, x, y, d, h=3.2, tone=("3A5F8A", "14304E", "1F4468")):
    """An upright piano whose keys face right. x, y: its back corner; d: its length."""
    g = q.g
    q.box(x, y, 0, 1.35, d, h, *tone, "Piano", **W_)
    q.face([(x + 1.35, y + .35, h - .95), (x + 1.35, y + d - .35, h - .95), (x + 1.35, y + d - .35, h - .25), (x + 1.35, y + .35, h - .25)], fill=mix(tone[2], WHITE, .24), name="Piano panel")
    q.face([(x + 1.42, y + d * .34, h - .85), (x + 1.42, y + d * .66, h - .85), (x + 1.42, y + d * .66, h + .1), (x + 1.42, y + d * .34, h + .1)], fill=WHITE, line="B9C7D6", lw=.5, name="Sheet music")
    q.box(x + 1.35, y, 1.3, .95, d, .28, "FFFFFF", tone[1], tone[2], "Piano keys", **W_)
    n = int(d / .3)
    g.multi([[q.p(x + 1.4, y + .3 * i + .15, 1.58), q.p(x + 1.95, y + .3 * i + .15, 1.58)] for i in range(n) if i % 7 not in (2, 6)], close=False, line="1B2430", lw=1.3, name="Black keys")


W_ = dict(line="FFFFFF", lw=.4)


# ---- the scenes. Each fills a place of its own size round cx, cy; k scales it -------------------------------
def people(g, cx, cy, k=1):
    """A round window on a waiting room: two people on a bench and one member of staff."""
    r = 52 * k
    X = lambda v: cx + v * k  # noqa: E731
    Y = lambda v: cy + v * k  # noqa: E731
    C = lambda pts, f, nm: g.poly(clipc([(X(a), Y(b)) for a, b in pts], cx, cy, r), fill=f, name=nm)  # noqa: E731
    B = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]  # noqa: E731
    g.disc(cx, cy, r, fill="D3DCE6", name="Room wall")
    C(B(-60, 20, 60, 60), "20364F", "Room floor")
    C(B(-60, -8, 60, 20), "BFCBD8", "Room panel")
    C(B(-60, 18, 60, 21), "F1F4F8", "Room skirting")
    C(B(15, -44, 47, 22), "1E3550", "Door"); C(B(18.5, -40, 31, 22), "2B4869", "Door leaf")
    g.rect(X(-31), Y(-37), 25 * k, 17 * k, fill="F7F9FB", line="9FB0C3", lw=.6, name="Notice"); g.multi([[(X(-27), Y(-32 + 4 * i)), (X(-11 - 3 * (i % 2)), Y(-32 + 4 * i))] for i in range(3)], close=False, line="8FAED2", lw=.8, name="Notice lines")
    g.disc(X(4), Y(-33), 5.4 * k, fill=WHITE, line="54708F", lw=.9, name="Clock"); g.poly([(X(4), Y(-36.5)), (X(4), Y(-33)), (X(6.6), Y(-32))], close=False, line="54708F", lw=.7, name="Clock hands")
    for x0 in (-41, -20):
        g.pill(X(x0), Y(-4), 20 * k, 17 * k, r=3 * k, fill="2F6FB3", name="Bench back")
    g.pill(X(-43), Y(12), 44 * k, 6 * k, r=2 * k, fill="24588F", name="Bench seat")
    g.multi([[(X(a), Y(18)), (X(a), Y(29))] for a in (-38, -4)], close=False, line="8FA3B8", lw=1.4, name="Bench legs")
    seated(g, X(-32), Y(13), 1.1 * k, WHITE, "3E648C", SKIN[1], HAIR[0]); seated(g, X(-10), Y(13), 1.1 * k, "D65A44", "2B3A4D", SKIN[0], HAIR[1], True, -1)
    standing(g, X(26), Y(40), 1.2 * k, *(("FAFCFE", "159083") if g.care else ("E8A02C", "FDF3E1")), "2C4F73", SKIN[2], HAIR[0], True, -1)


def desk(g, cx, cy, k=1):
    """A round window on an office: a family doctor at a desk and a visitor."""
    r = 70 * k
    X = lambda v: cx + v * k  # noqa: E731
    Y = lambda v: cy + v * k  # noqa: E731
    C = lambda pts, f, nm: g.poly(clipc([(X(a), Y(b)) for a, b in pts], cx, cy, r), fill=f, name=nm)  # noqa: E731
    B = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]  # noqa: E731
    g.disc(cx, cy, r, fill="E4ECF5", name="Room wall")
    C(B(-80, 38, 80, 80), "A9BFD8", "Room floor"); C(B(-80, 35, 80, 38.5), WHITE, "Room skirting")
    C(B(-80, -50, -44, 36), "7F9FC3", "Curtain")
    for a in (-60, -52):
        C(B(a, -60, a + 2, 36), "6D8FB6", "Curtain fold")
    g.rect(X(8), Y(-52), 42 * k, 32 * k, fill=WHITE, line="B9C7D6", lw=.7, name="Wall chart")
    tooth(g, X(22), Y(-36), 22 * k, "8DB4DF", "Chart drawing")
    g.multi([[(X(36), Y(-44 + 5 * i)), (X(46 - 3 * (i % 2)), Y(-44 + 5 * i))] for i in range(4)], close=False, line="54606E", lw=.9, name="Chart lines")
    C(B(10, 8, 70, 13), WHITE, "Desk top"); C(B(14, 13, 70, 42), "5F86B2", "Desk front"); C(B(18, 17, 40, 39), "769AC2", "Desk door"); C(B(43, 17, 70, 39), "769AC2", "Desk door")
    g.poly([(X(26), Y(8)), (X(30), Y(3)), (X(38), Y(3)), (X(42), Y(8))], fill="8FA3B8", name="Screen foot")
    g.pill(X(16), Y(-17), 34 * k, 21 * k, r=2 * k, fill="22364D", name="Screen"); g.rect(X(18.4), Y(-14.6), 29.2 * k, 16 * k, fill="9CC0E8", name="Screen glass")
    g.poly([(X(20), Y(-5)), (X(26), Y(-5)), (X(28.5), Y(-11)), (X(32), Y(-1)), (X(35), Y(-6)), (X(45), Y(-6))], close=False, line=WHITE, lw=1.1, name="Screen line")
    standing(g, X(2), Y(55), 1.62 * k, "FAFCFE", "8DB4DF", "24405F", SKIN[2], HAIR[0], False, -1)
    standing(g, X(-29), Y(60), 1.66 * k, "D65A44", "D65A44", "22324A", SKIN[1], HAIR[1], board=False, back=True)


def campus(g, cx, cy, k=1):
    """A block of offices with a wing, roads, parked cars and trees, all in one blue."""
    q = I3(g, cx + 5 * k, cy - 52 * k, 7.4 * k)
    ln, pale, road, blue = "2F6FB3", "F4F8FD", "D6E3F4", "4B84C6"
    e = dict(line=ln, lw=.55)
    q.face([(-1.5, 11.2), (15.5, 11.2), (15.5, 13.6), (-1.5, 13.6)], fill=road, name="Road"); q.face([(12.2, -2.2), (14.6, -2.2), (14.6, 14.6), (12.2, 14.6)], fill=road, name="Road")
    g.multi([[q.p(a, 12.4), q.p(a + .9, 12.4)] for a in [-1 + 1.8 * i for i in range(7)]] + [[q.p(13.4, a), q.p(13.4, a + .9)] for a in [-1.6 + 1.8 * i for i in range(7)]], close=False, line=WHITE, lw=1.0, name="Road marks")
    q.face([(.2, .2), (11.6, .2), (11.6, 10.6), (.2, 10.6)], fill="E7EFF9", name="Yard")
    for a, b in ((.9, 1.0), (.8, 4.2), (.9, 7.6)):
        q.tree(a, b, 2.3, WHITE)
    q.box(2.6, 1.0, 0, 7.6, 4.2, 6.4, pale, "FFFFFF", blue, "Office block", **e)
    q.wins("l", 5.2, 2.8, 10.0, 3.6, 6.2, 6, 2, "9DC0E9", name="Office windows"); q.wins("r", 10.2, 1.2, 5.0, .5, 6.2, 3, 4, "DCE9F8", name="Office windows")
    q.box(4.2, 1.8, 6.4, 2.6, 2.2, 1.2, pale, "FFFFFF", blue, "Roof room", **e); q.box(7.6, 2.0, 6.4, 1.5, 1.4, .6, pale, "FFFFFF", blue, "Roof unit", **e)
    q.box(2.6, 5.2, 0, 4.6, 4.2, 4.0, pale, "FFFFFF", blue, "Office wing", **e)
    q.wins("l", 9.4, 2.8, 7.0, .5, 3.8, 4, 2, "4B84C6", name="Wing windows"); q.wins("r", 7.2, 5.5, 9.2, .5, 3.8, 3, 2, "DCE9F8", name="Wing windows")
    q.box(3.6, 6.2, 4.0, 1.5, 1.5, .6, pale, "FFFFFF", blue, "Roof unit", **e)
    q.face([(7.4, 5.4, 1.7), (9.8, 5.4, 1.7), (9.8, 7.4, 1.7), (7.4, 7.4, 1.7)], fill="8DB4DF", name="Porch", **e)
    g.multi([[q.p(9.6, 7.2, 0), q.p(9.6, 7.2, 1.7)], [q.p(7.6, 7.2, 0), q.p(7.6, 7.2, 1.7)]], close=False, line=ln, lw=.9, name="Porch posts")
    for a, b in ((10.9, 1.4), (10.9, 4.6), (10.9, 9.6), (8.8, 9.9)):
        q.tree(a, b, 2.4, WHITE)
    for a, b, col in ((2.0, 12.6, "FFFFFF"), (7.4, 11.5, "4B84C6"), (10.6, 12.7, "FFFFFF")):
        q.box(a, b, .15, 1.7, .8, .42, col, mix(col, "2F6FB3", .25), mix(col, "184A86", .45), "Car", line=ln, lw=.4); q.box(a + .4, b + .1, .57, .85, .6, .32, "CFE0F4", "8DB4DF", "6E9BD0", "Car cabin", line=ln, lw=.4)
    for a, b, col in ((12.5, 2.0, "4B84C6"), (13.6, 6.4, "FFFFFF")):
        q.box(a, b, .15, .8, 1.7, .42, col, mix(col, "2F6FB3", .25), mix(col, "184A86", .45), "Car", line=ln, lw=.4); q.box(a + .1, b + .4, .57, .6, .85, .32, "CFE0F4", "8DB4DF", "6E9BD0", "Car cabin", line=ln, lw=.4)
    q.flat(10.9, 16.4, 0, 1.95, fill="A9C6EA", line=ln, lw=.6, name="Garden"); q.flat(10.9, 16.4, .12, 1.6, fill="C9DCF3", name="Garden bed")
    for a, b in ((10.2, 15.6), (11.9, 16.2), (10.7, 17.4)):
        q.tree(a, b, 2.4, WHITE)


def tent(g, cx, cy, k=1):
    """A white tent on a lawn with a flag, a table and a small crowd."""
    q = I3(g, cx, cy - 44 * k, 8.2 * k)
    q.box(-.4, .6, -.35, 8.8, 7.8, .35, [(0, "B9DB9F"), (100, "8FC26E")], "5E9E3A", "4C8530", "Lawn")
    z, x0, y0, x1, y1 = 3.0, 1.4, 1.2, 6.4, 6.0
    q.box(x0, y0, 0, x1 - x0, y1 - y0, z, "E6EAEF", "F6F8FA", "D9E0E8", "Tent", line="AEB9C6", lw=.5)
    q.face([(3.1, y1, 0), (4.7, y1, 0), (3.9, y1, 2.5)], fill="7C8EA3", name="Tent door")
    apex = (3.9, 3.6, 6.2)
    q.face([(x0 - .3, y1 + .3, z), (x1 + .3, y1 + .3, z), apex], fill=[(0, "FFFFFF"), (100, "E3E8EE")], line="AEB9C6", lw=.5, name="Tent roof left")
    q.face([(x1 + .3, y1 + .3, z), (x1 + .3, y0 - .3, z), apex], fill=[(0, "E9EDF2"), (100, "C6D0DB")], line="AEB9C6", lw=.5, name="Tent roof right")
    g.multi([[q.p(a, y1 + .3, z), q.p(a + .42, y1 + .3, z - .55), q.p(a + .84, y1 + .3, z)] for a in [x0 - .3 + .84 * i for i in range(6)]], fill="2F6FB3", name="Tent edge")
    g.multi([[q.p(x1 + .3, b, z), q.p(x1 + .3, b - .42, z - .55), q.p(x1 + .3, b - .84, z)] for b in [y1 + .3 - .84 * i for i in range(6)]], fill="24588F", name="Tent edge")
    X, Y = q.p(*apex)
    limb(g, [(X, Y), (X, Y - 13 * k)], 1.2 * k, "54606E", "Flag pole"); g.poly([(X, Y - 14 * k), (X - 14 * k, Y - 13 * k), (X - 11 * k, Y - 9.5 * k), (X - 14 * k, Y - 6 * k), (X, Y - 6.5 * k)], fill="E8A02C", name="Flag")
    X, Y = q.p(x1 + .3, 3.6, 1.7)
    g.disc(X - 3 * k, Y, 6.4 * k, fill="159083", name="Tent sign"); g.icon(g.sign, X - 7.4 * k, Y - 4.4 * k, 8.8 * k, WHITE, 1.0, name="Tent sign mark")
    crowd = [(1.0, 9.7, "D65A44", "2B3A4D", 1, 0, False, 1), (3.0, 9.9, "2F6FB3", "24405F", 0, 1, True, -1), (5.9, 8.0, "E8A02C", "3E648C", 2, 0, False, 1), (8.4, 9.9, "6B5BB8", "2B3A4D", 0, 3, True, -1), (9.6, 7.8, "FFFFFF", "24405F", 3, 2, False, -1), (10.3, 5.4, "159083", "2B3A4D", 1, 2, True, -1)]
    for a, b, top, leg, sk, hr, lg, tn in crowd:
        q.person(a, b, 4.1, top, leg, SKIN[sk], HAIR[hr], long=lg, turn=tn)
        if (a, b) == (5.9, 8.0):                      # the table stands in front of the host
            g.multi([[q.p(u, v, 0), q.p(u, v, 1.1)] for u, v in ((5.2, 9.9), (7.6, 9.9), (7.6, 8.9))], close=False, line="8A6A45", lw=1.3, name="Table legs"); q.box(5.0, 8.7, 1.1, 2.8, 1.4, .24, "F4E3C4", "C9A36B", "AE8850", "Table")
            q.face([(5.5, 9.1, 1.36), (6.2, 9.1, 1.36), (6.2, 9.7, 1.36), (5.5, 9.7, 1.36)], fill=WHITE, name="Leaflets"); q.face([(6.6, 9.0, 1.36), (7.3, 9.0, 1.36), (7.3, 9.6, 1.36), (6.6, 9.6, 1.36)], fill="8DB4DF", name="Leaflets")


def exam(g, cx, cy, k=1):
    """An eye test: a chair with a visitor, an optician on a stool, a test chart, a lens cabinet and shelves."""
    g.oval(cx - 82 * k, cy - 8 * k, 164 * k, 76 * k, fill=[(0, "E9EFF6"), (100, "DCE6F1")], name="Floor")
    q = I3(g, cx, cy - 34 * k, 8.2 * k)
    q.box(.2, 6.6, 0, 1.8, 3.0, 7.8, "A9C8EC", "3E76BB", "7FA9DC", "Cabinet", **W_)
    q.wins("r", 2.0, 6.8, 9.4, 3.0, 7.5, 2, 3, "D8E7F8", .16, .2, "Cabinet glass"); q.wins("r", 2.0, 6.8, 9.4, .3, 2.7, 2, 2, "4B84C6", .16, .2, "Cabinet drawers")
    g.multi([[(q.p(2.0, b, zz + .1)), (q.p(2.0, b, zz + .8))] for zz in (3.1, 4.7, 6.2) for b in (7.1, 7.5, 7.9, 8.6, 9.0)], close=False, line="4B84C6", lw=1.2, name="Cabinet stock")
    for a, b, z in ((8.0, 1.0, 5.9), (8.9, 1.4, 2.6)):
        q.box(a, b, z, 3.0, 1.2, 1.9, "A9C8EC", "4B84C6", "2F6FB3", "Shelf", **W_); q.wins("l", b + 1.2, a + .1, a + 2.9, z + .1, z + 1.8, 2, 2, "BBD3F0", .14, .2, "Shelf drawers")
    q.face([(4.2, .6, 3.9), (6.4, .6, 3.9), (6.4, .6, 7.6), (4.2, .6, 7.6)], fill="FFFFFF", line="7FA3CB", lw=.9, name="Test chart")
    g.multi([[q.p(5.3 - w_, .6, z), q.p(5.3 + w_, .6, z)] for w_, z in ((.25, 7.0), (.45, 6.3), (.62, 5.6), (.78, 4.95), (.9, 4.4))], close=False, line="22364D", lw=1.5, name="Chart lines")
    # chair, visitor, stand, stool, optician
    q.box(5.2, 5.0, 0, 1.4, 1.4, .3, "54708F", "2B4869", "3E648C", "Chair foot"); q.box(5.6, 5.4, .3, .6, .6, 1.0, "8FA3B8", "54708F", "6E8DAE", "Chair post")
    q.box(4.6, 4.6, 1.3, 2.4, 2.2, .5, "8DB4DF", "24588F", "2F6FB3", "Chair seat", **W_); q.box(4.4, 4.5, 1.8, .55, 2.3, 2.6, "A9C8EC", "24588F", "2F6FB3", "Chair back", **W_)
    q.person(5.7, 5.7, 3.7, "E8A02C", "2B3A4D", SKIN[0], HAIR[1], z=1.5, sit=True, long=True)
    X, Y = q.p(8.0, 5.2)
    limb(g, [(X, Y), (X, Y - 37 * k), (X - 13 * k, Y - 41 * k)], 1.9 * k, "54708F", "Test arm"); g.pill(X - 20 * k, Y - 45 * k, 13 * k, 7 * k, r=2 * k, fill="22364D", name="Test lens"); g.oval(X - 9 * k, Y - 3 * k, 18 * k, 7 * k, fill="54708F", name="Test foot")
    X, Y = q.p(8.6, 7.4)
    limb(g, [(X, Y), (X, Y - 11 * k)], 2 * k, "8FA3B8", "Stool post"); g.oval(X - 8 * k, Y - 3 * k, 16 * k, 6.4 * k, fill="8FA3B8", name="Stool foot"); g.oval(X - 9 * k, Y - 15 * k, 18 * k, 8 * k, fill="24588F", name="Stool seat")
    q.person(8.6, 7.4, 4.0, "FFFFFF", "159083", SKIN[1], HAIR[0], z=1.3, sit=True, turn=-1)


def _walls(q, w, d, h, left, right, floor):
    """A room open to the front: floor, two back walls and their pale top edge."""
    t = .28
    q.box(-t, -t, -.45, w + t, d + t, .45, floor, "8E9DAE", "A9B6C4", "Floor")
    q.face([(0, 0, 0), (0, d, 0), (0, d, h), (0, 0, h)], fill=left, name="Wall left"); q.face([(0, 0, 0), (w, 0, 0), (w, 0, h), (0, 0, h)], fill=right, name="Wall right")
    q.face([(-t, -t, h), (w, -t, h), (w, 0, h), (0, 0, h), (0, d, h), (-t, d, h)], fill="F6F8FA", name="Wall edge")
    q.face([(w, -t, -.45), (w, 0, -.45), (w, 0, h), (w, -t, h)], fill="B7C2CE", name="Wall end"); q.face([(-t, d, -.45), (0, d, -.45), (0, d, h), (-t, d, h)], fill="9DABBA", name="Wall end")


def room(g, cx, cy, k=1):
    """A clinic room with two walls: a desk with a doctor and a visitor, a treatment chair, a lamp and a wall chart."""
    q = I3(g, cx, cy - 34 * k, 7.6 * k)
    _walls(q, 8.4, 8.4, 5.4, [(0, "D9DED9"), (100, "C5CDC9")], [(0, "ECEFEB"), (100, "DCE1DC")], [(0, "F3EFE6"), (100, "DDD8CB")])
    g.multi([[q.p(a, 0, 0), q.p(a, 8.4, 0)] for a in (2.1, 4.2, 6.3)] + [[q.p(0, a, 0), q.p(8.4, a, 0)] for a in (2.1, 4.2, 6.3)], close=False, line="CFC9BA", lw=.5, name="Floor lines")
    q.face([(0, 5.4, 2.3), (0, 7.4, 2.3), (0, 7.4, 4.7), (0, 5.4, 4.7)], fill=WHITE, line="9FB0C3", lw=.6, name="Wall chart")
    X, Y = q.p(0, 6.4, 3.5)
    g.disc(X, Y, 5.6 * k, fill="D65A44", name="Chart mark"); g.icon(g.sign, X - 3.8 * k, Y - 3.8 * k, 7.6 * k, WHITE, 1.0, name="Chart sign")
    q.face([(5.0, 0, 1.9), (7.4, 0, 1.9), (7.4, 0, 4.5), (5.0, 0, 4.5)], fill=[(0, "CFE3F7"), (100, "9CC0E8")], line=WHITE, lw=1.4, name="Window"); g.line(*q.p(6.2, 0, 1.9), *q.p(6.2, 0, 4.5), WHITE, 1.1, name="Window bar")
    q.box(.2, .3, 0, 2.6, 1.0, 1.7, "F6F8FA", "B9C5D2", "D5DDE6", "Cupboard", **W_); q.wins("l", 1.3, .3, 2.7, .2, 1.6, 3, 1, "E4EAF0", .14, .16, "Cupboard doors")
    q.box(.5, .45, 1.7, .7, .5, .75, "7CC7BE", "0B5F57", "159083", "Jar")
    q.box(1.0, 4.4, .55, 1.5, 3.1, .42, "A9D8D2", "0B5F57", "159083", "Treatment chair", **W_); q.box(1.2, 4.6, 0, 1.0, 2.6, .55, "8FA3B8", "54708F", "6E8DAE", "Chair foot"); q.box(1.0, 3.9, .97, 1.5, .5, 1.5, "A9D8D2", "0B5F57", "159083", "Chair back", **W_)
    X, Y = q.p(.4, 3.2)
    limb(g, [(X, Y), (X, Y - 33 * k), (X + 9 * k, Y - 38 * k)], 1.7 * k, "54708F", "Lamp arm"); g.oval(X + 5 * k, Y - 40 * k, 13 * k, 7 * k, fill="E8A02C", line=WHITE, lw=.6, name="Lamp"); g.oval(X - 5 * k, Y - 2 * k, 10 * k, 4.4 * k, fill="54708F", name="Lamp foot")
    q.person(4.6, 1.9, 3.4, "2F6FB3", "24405F", SKIN[1], HAIR[0], z=.5, sit=True, turn=-1)
    q.box(4.3, 3.1, 1.35, 3.0, 1.7, .22, "F2D9AE", "B98A4C", "CFA468", "Desk"); g.multi([[q.p(a, b, 0), q.p(a, b, 1.35)] for a, b in ((4.45, 4.65), (7.15, 4.65), (7.15, 3.25))], close=False, line="8A6A45", lw=1.2, name="Desk legs")
    q.box(5.9, 3.3, 1.57, .22, 1.0, .95, "54708F", "22364D", "9CC0E8", "Desk screen"); q.face([(4.7, 3.7, 1.58), (5.4, 3.7, 1.58), (5.4, 4.5, 1.58), (4.7, 4.5, 1.58)], fill=WHITE, name="Desk paper")
    q.box(5.9, 5.9, 0, 1.0, 1.0, .9, "8DB4DF", "24588F", "2F6FB3", "Stool"); q.person(6.2, 6.0, 3.5, "D65A44", "2B3A4D", SKIN[0], HAIR[1], z=.7, sit=True, long=True)


def shop(g, cx, cy, k=1):
    """A music shop: a tall cabinet, guitars on a wall board, a piano with someone who tries it, and a shop hand."""
    g.oval(cx - 82 * k, cy - 8 * k, 164 * k, 76 * k, fill=[(0, "E9EFF6"), (100, "DCE6F1")], name="Floor")
    q = I3(g, cx, cy - 34 * k, 8.2 * k)
    q.box(.2, 6.6, 0, 1.8, 3.0, 7.8, "A9C8EC", "3E76BB", "7FA9DC", "Cabinet", **W_)
    q.wins("r", 2.0, 6.8, 9.4, 3.0, 7.5, 2, 3, "D8E7F8", .16, .2, "Cabinet glass"); q.wins("r", 2.0, 6.8, 9.4, .3, 2.7, 2, 2, "4B84C6", .16, .2, "Cabinet drawers")
    for zz in (3.1, 4.65, 6.15):                      # small drums and boxes on the shelves
        for b, c_ in ((7.2, "E8A02C"), (7.8, "2F6FB3"), (8.7, "D65A44"), (9.1, "159083")):
            X, Y = q.p(2.0, b, zz + .35)
            g.pill(X - 2.2 * k, Y - 3 * k, 4.4 * k, 6 * k, r=1 * k, fill=c_, name="Cabinet stock")
    q.face([(5.0, .6, 3.3), (10.4, .6, 3.3), (10.4, .6, 7.9), (5.0, .6, 7.9)], fill=[(0, "C4D8EF"), (100, "9DBEE3")], line=WHITE, lw=1.0, name="Wall board")
    for a, c_ in ((5.9, "E8A02C"), (7.7, "D65A44"), (9.5, "2F6FB3")):
        X, Y = q.p(a, .6, 7.4)
        guitar(g, X, Y, 33 * k, c_)
    piano(q, 3.4, 3.6, 4.6, 3.5)
    q.person(9.2, 3.9, 5.2, "159083", "24405F", SKIN[2], HAIR[0], turn=-1)
    X, Y = q.p(7.6, 6.3)
    limb(g, [(X, Y), (X, Y - 11 * k)], 2.4 * k, "54606E", "Stool post"); g.oval(X - 8 * k, Y - 3 * k, 16 * k, 6.4 * k, fill="8FA3B8", name="Stool foot"); g.oval(X - 9 * k, Y - 15 * k, 18 * k, 8 * k, fill="24405F", name="Stool seat")
    q.person(7.6, 6.3, 5.2, "D65A44", "2B3A4D", SKIN[0], HAIR[1], z=.35, sit=True, long=True, turn=-1, reach=True)


def dental(g, cx, cy, k=1):
    """A large dental chair with a patient, a dentist behind it, a lamp, a tray and a screen."""
    X = lambda v: cx + v * k  # noqa: E731
    Y = lambda v: cy + v * k  # noqa: E731
    L = lambda pts, w, c_, nm: limb(g, [(X(a), Y(b)) for a, b in pts], w * k, c_, nm)  # noqa: E731
    g.oval(X(-76), Y(44), 152 * k, 26 * k, fill="DDE8E6", name="Floor")
    g.pill(X(-74), Y(-62), 36 * k, 42 * k, r=3 * k, fill="EAF3F2", line="A9C9C5", lw=.8, name="Window")
    g.multi([[(X(-56), Y(-61)), (X(-56), Y(-21))], [(X(-73), Y(-41)), (X(-39), Y(-41))]], close=False, line="A9C9C5", lw=1.0, name="Window bars")
    g.pill(X(20), Y(-60), 40 * k, 29 * k, r=3 * k, fill="22364D", name="Screen"); g.rect(X(22.5), Y(-57.5), 35 * k, 24 * k, fill="CFE3F7", name="Screen glass"); tooth(g, X(40), Y(-45.5), 18 * k, WHITE, "Screen tooth")
    L([(68, 58), (68, -20), (52, -20)], 2.6, "8FA3B8", "Tray arm"); g.oval(X(58), Y(55), 20 * k, 6 * k, fill="54606E", name="Tray foot")
    standing(g, X(-14), Y(58), 1.62 * k, "FAFCFE", "159083", "24405F", SKIN[1], HAIR[0], False, -1, board=False)
    # chair and patient
    L([(4, 40), (4, 56)], 8, "8FA3B8", "Chair post"); g.pill(X(-16), Y(54), 42 * k, 7 * k, r=3 * k, fill="54606E", name="Chair foot")
    L([(-53, -4), (-14, 32), (22, 34), (52, 48)], 13, "0F766C", "Dental chair"); L([(-61, -11), (-57, -7)], 11, "0B5F57", "Head rest")
    L([(-38, 1), (-12, 23)], 14, "8DB4DF", "Patient body"); L([(-8, 24), (20, 24), (48, 38)], 9, "2B3A4D", "Patient legs"); L([(51, 39), (53, 33)], 5, "1B2430", "Patient shoe")
    L([(-32, 5), (-16, 20), (-2, 18)], 5, "6E9BD0", "Patient arm"); g.disc(X(0), Y(18), 3 * k, fill=SKIN[0], name="Patient hand")
    g.disc(X(-48), Y(-12), 8.6 * k, fill=SKIN[0], name="Patient head"); g.poly(arc(X(-48), Y(-12), 9.5 * k, 120, 290, 16) + [(X(-49), Y(-14))], fill=HAIR[1], name="Patient hair")
    L([(-27, -3), (-30, -14), (-40, -12)], 6.4, "E3E9F0", "Dentist arm"); g.disc(X(-41), Y(-11.5), 3 * k, fill="7CC7BE", name="Dentist glove")
    g.pill(X(32), Y(-23), 40 * k, 5 * k, r=2 * k, fill="54606E", name="Tray"); g.multi([[(X(36 + 6 * i), Y(-24)), (X(39 + 6 * i), Y(-31))] for i in range(4)], close=False, line="8FA3B8", lw=1.4, name="Tools")
    L([(-14, -66), (-26, -60)], 2.4, "8FA3B8", "Lamp arm"); g.oval(X(-46), Y(-63), 26 * k, 11 * k, fill="E8A02C", line=WHITE, lw=.8, name="Lamp"); L([(-14, -66), (10, -66)], 2.4, "8FA3B8", "Lamp arm")


def studio(g, cx, cy, k=1):
    """A lesson room with two walls: a piano with a pupil and a teacher, and a second pupil with a guitar."""
    q = I3(g, cx, cy - 34 * k, 7.6 * k)
    _walls(q, 8.4, 8.4, 5.4, [(0, "D5DEEA"), (100, "BCCADB")], [(0, "ECF1F7"), (100, "D8E2EE")], [(0, "F1E9DC"), (100, "DCD0BC")])
    g.multi([[q.p(0, a, 0), q.p(8.4, a, 0)] for a in (1.4, 2.8, 4.2, 5.6, 7.0)], close=False, line="CDBFA8", lw=.6, name="Floor boards")
    q.face([(4.9, 0, 1.9), (7.5, 0, 1.9), (7.5, 0, 4.6), (4.9, 0, 4.6)], fill=[(0, "CFE3F7"), (100, "9CC0E8")], line=WHITE, lw=1.4, name="Window"); g.line(*q.p(6.2, 0, 1.9), *q.p(6.2, 0, 4.6), WHITE, 1.1, name="Window bar")
    q.face([(1.3, 0, 2.6), (3.4, 0, 2.6), (3.4, 0, 4.8), (1.3, 0, 4.8)], fill="24588F", name="Poster")
    X, Y = q.p(2.35, 0, 3.7)
    g.icon(g.sign, X - 5.6 * k, Y - 5.6 * k, 11.2 * k, WHITE, 1.2, name="Poster sign")
    piano(q, .15, 3.4, 4.2, 3.0)
    q.person(3.7, 2.2, 4.3, "E8A02C", "24405F", SKIN[2], HAIR[0], turn=-1, reach=True)
    X, Y = q.p(3.9, 5.4)
    g.oval(X - 7 * k, Y - 2.6 * k, 14 * k, 5.6 * k, fill="8FA3B8", name="Stool foot"); limb(g, [(X, Y), (X, Y - 9 * k)], 2.2 * k, "54606E", "Stool post"); g.oval(X - 7.6 * k, Y - 12 * k, 15.2 * k, 6.6 * k, fill="24405F", name="Stool seat")
    q.person(3.9, 5.4, 4.2, "D65A44", "2B3A4D", SKIN[0], HAIR[1], z=.2, sit=True, long=True, turn=-1, reach=True)
    q.box(6.1, 4.7, 0, 1.2, 1.2, 1.0, "8DB4DF", "24588F", "2F6FB3", "Seat", **W_)
    q.person(6.7, 5.3, 4.2, "159083", "24405F", SKIN[3], HAIR[2], z=.55, sit=True)
    X, Y = q.p(6.7, 5.3, .55)
    guitar(g, X + 15 * k, Y - 25 * k, 24 * k, "E8A02C", lean=1.05)


def bench(g, cx, cy, k=1):
    """A workshop with two walls: a tool board, a shelf with parts, a work bench with an open laptop, and two people."""
    q = I3(g, cx, cy - 34 * k, 7.6 * k)
    _walls(q, 8.4, 8.4, 5.4, [(0, "D5DEEA"), (100, "BCCADB")], [(0, "ECF1F7"), (100, "D8E2EE")], [(0, "E9EBEE"), (100, "D3D8DE")])
    q.face([(3.4, 0, 2.4), (7.8, 0, 2.4), (7.8, 0, 4.9), (3.4, 0, 4.9)], fill="24405F", name="Tool board")
    for a, ic in ((4.35, "wrench"), (5.65, "hammer"), (6.95, "screwdriver" if False else "scissors")):
        X, Y = q.p(a, 0, 3.6)
        g.icon(ic, X - 6 * k, Y - 6 * k, 12 * k, "F5CB80", 1.5, name="Tool")
    for z in (1.0, 2.4, 3.8):                         # shelf on the left wall
        q.box(.05, 3.2, z, 1.0, 4.6, .16, "F6F8FA", "9DABBA", "C6D0DB", "Shelf")
        for b, c_ in ((3.5, "2F6FB3"), (4.7, "E8A02C"), (5.9, "8DB4DF"), (6.9, "D65A44")):
            q.box(.15, b, z + .16, .75, .8, .75, mix(c_, WHITE, .4), shade(c_, .25), c_, "Parts box")
    q.person(4.6, 2.3, 4.5, "159083", "24405F", SKIN[1], HAIR[0], turn=1, reach=True)
    g.multi([[q.p(a, b, 0), q.p(a, b, 1.75)] for a, b in ((3.2, 5.0), (7.6, 5.0), (7.6, 3.5))], close=False, line="8A6A45", lw=1.8, name="Bench legs")
    q.box(3.0, 3.4, 1.75, 4.8, 1.8, .26, "F2D9AE", "B98A4C", "CFA468", "Work bench")
    q.box(4.2, 3.8, 2.01, 1.5, 1.0, .1, "8FA3B8", "54606E", "6E7D8E", "Laptop"); q.face([(4.2, 3.75, 2.1), (5.7, 3.75, 2.1), (5.7, 3.55, 3.1), (4.2, 3.55, 3.1)], fill="22364D", line="8FA3B8", lw=.7, name="Laptop screen")
    q.box(6.3, 4.0, 2.01, .5, .9, .1, "4B84C6", "24405F", "2F6FB3", "Phone"); X, Y = q.p(7.4, 3.7, 2.0)
    limb(g, [(X, Y), (X - 1 * k, Y - 15 * k), (X + 6 * k, Y - 20 * k)], 1.8 * k, "54606E", "Lamp arm"); g.oval(X + 2 * k, Y - 23 * k, 11 * k, 6 * k, fill="E8A02C", line=WHITE, lw=.6, name="Lamp")
    q.person(5.5, 7.2, 4.4, "D65A44", "2B3A4D", SKIN[0], HAIR[1], long=True, turn=1); X, Y = q.p(5.5, 7.2)
    q.box(6.5, 6.7, 0, 1.3, 1.1, 1.0, "E3C28F", "A97C43", "C4965A", "Parcel")


def counter(g, cx, cy, k=1):
    """A front hall with two walls: a glass door, a counter with staff, a sign and rows of seats."""
    q = I3(g, cx - 6 * k, cy - 34 * k, 7.6 * k)
    _walls(q, 11.4, 9.0, 5.2, [(0, "BFE0DC"), (100, "9CCBC5")], [(0, "E4F1F5"), (100, "CFE2EA")], [(0, "F1E9DC"), (100, "DCD0BC")])
    g.multi([[q.p(a, 0, 0), q.p(a, 9, 0)] for a in (2.3, 4.6, 6.9, 9.2)] + [[q.p(0, a, 0), q.p(11.4, a, 0)] for a in (2.25, 4.5, 6.75)], close=False, line="CDBFA8", lw=.5, name="Floor lines")
    q.face([(0, 3.2, 0), (0, 7.6, 0), (0, 7.6, 4.3), (0, 3.2, 4.3)], fill=[(0, "E8F6F6"), (100, "BFE3E3")], alpha=None, line="5E9A97", lw=1.1, name="Glass door"); g.line(*q.p(0, 5.4, 0), *q.p(0, 5.4, 4.3), "5E9A97", 1.1, name="Door bar")
    q.person(.9, 5.9, 3.6, "D65A44", "24405F", SKIN[1], HAIR[0], long=True)
    q.face([(3.4, 0, 3.0), (8.0, 0, 3.0), (8.0, 0, 4.4), (3.4, 0, 4.4)], fill="159083", name="Hall sign"); g.multi([[q.p(3.9, 0, 3.75), q.p(7.5, 0, 3.75)], [q.p(3.9, 0, 3.35), q.p(6.3, 0, 3.35)]], close=False, line=WHITE, lw=1.4, name="Sign lines")
    q.box(9.1, .1, 0, 1.7, .7, 3.7, "F6F8FA", "7CC7BE", "0B5F57", "Hall shelf", **W_); q.wins("l", .8, 9.2, 10.7, .2, 3.6, 2, 4, "DFF2EF", .16, .2, "Shelf stock")
    q.person(4.9, 1.5, 3.6, "FFFFFF", "24405F", SKIN[2], HAIR[1], long=True); q.person(7.2, 1.5, 3.6, "159083", "24405F", SKIN[0], HAIR[0], turn=-1)
    q.box(3.6, 2.5, 0, 5.0, 1.1, 1.75, "FFFFFF", [(0, "2FA79A"), (100, "159083")], "0B5F57", "Counter", **W_); q.box(5.6, 2.7, 1.75, .9, .3, .7, "54708F", "22364D", "3E648C", "Counter screen")
    q.wins("l", 3.6, 3.9, 8.3, .3, 1.4, 3, 1, "57BDB2", .16, .1, "Counter panels")
    for r_, b in enumerate((5.4, 7.4)):
        for i in range(4):
            a = 3.0 + i * 1.7
            q.box(a, b + .9, .55, 1.25, .22, 1.25, "F5CB80", "E8A02C", "C98620", "Seat back", **W_) if False else None
            q.box(a, b, .55, 1.25, 1.1, .22, "F5CB80", "C98620", "E8A02C", "Seat", **W_); q.box(a, b - .1, .77, 1.25, .2, 1.05, "FBE3B4", "F0B451", "E8A02C", "Seat back", **W_)
        g.multi([[q.p(3.0 + i * 1.7 + .6, b + 1.0, 0), q.p(3.0 + i * 1.7 + .6, b + 1.0, .55)] for i in range(4)], close=False, line="7D8896", lw=1.1, name="Seat legs")
    q.person(8.7, 7.9, 3.3, "6B5BB8", "2B3A4D", SKIN[3], HAIR[0], z=.5, sit=True)


def ward(g, cx, cy, k=1):
    """A bed by a window with a visitor in it, a drip stand, a cabinet and a plant. Its foot stands on the frame."""
    X = lambda v: cx + v * k  # noqa: E731
    Y = lambda v: cy + v * k  # noqa: E731
    R = lambda x0, y0, x1, y1, f, nm, r=0, **kw: g.pill(X(x0), Y(y0), (x1 - x0) * k, (y1 - y0) * k, r=r * k, fill=f, name=nm, **kw) if r else g.rect(X(x0), Y(y0), (x1 - x0) * k, (y1 - y0) * k, fill=f, name=nm, **kw)  # noqa: E731
    R(-4, -70, 70, -6, "E3E8EE", "Window frame"); R(0, -66, 31, -10, [(0, "CFE0F2"), (100, "EDF4FB")], "Window pane"); R(35, -66, 66, -10, [(0, "CFE0F2"), (100, "EDF4FB")], "Window pane")
    g.multi([[(X(a), Y(-63 + 6 * i)), (X(a + 31), Y(-63 + 6 * i))] for a in (0, 35) for i in range(5)], close=False, line="BCC9D7", lw=1.2, name="Blind")
    limb(g, [(X(-34), Y(68)), (X(-34), Y(-64))], 2 * k, "9AA9B9", "Drip pole"); limb(g, [(X(-44), Y(-64)), (X(-24), Y(-64))], 1.8 * k, "9AA9B9", "Drip hook")
    R(-47, -61, -38, -42, "A9D8D2", "Drip bag", 2); R(-30, -61, -21, -42, "F5CB80", "Drip bag", 2); g.poly([(X(-42), Y(-42)), (X(-42), Y(-22)), (X(-28), Y(-10)), (X(-18), Y(2))], close=False, line="159083", lw=1.0, name="Drip line")
    # bed
    R(-60, 50, 58, 55, "8FA3B8", "Bed rail", 1.5); g.multi([[(X(-46), Y(55)), (X(-36), Y(66)), (X(-46), Y(66))], [(X(46), Y(55)), (X(36), Y(66)), (X(46), Y(66))]], close=False, line="8FA3B8", lw=2.2, name="Bed legs")
    for a in (-46, 46):
        g.disc(X(a), Y(67), 3.6 * k, fill="54606E", name="Bed wheel")
    R(-62, 40, 60, 51, "E6ECF3", "Mattress", 3); R(-66, 2, -61, 54, "54708F", "Bed head", 2); R(60, 14, 65, 54, "54708F", "Bed end", 2)
    g.poly([(X(-60), Y(41)), (X(-57), Y(17)), (X(-46), Y(11)), (X(-26), Y(27)), (X(-24), Y(41))], fill="FFFFFF", line="B9C7D6", lw=.6, name="Pillow")
    g.poly([(X(-37), Y(20)), (X(-24), Y(21)), (X(-6), Y(31)), (X(-4), Y(41)), (X(-34), Y(41))], fill="8DB4DF", name="Sleeper"); g.disc(X(-41), Y(13), 8 * k, fill=SKIN[0], name="Figure head"); g.poly(arc(X(-41), Y(13), 8.8 * k, 130, 315, 16) + [(X(-43), Y(8))], fill="8D9197", name="Figure hair")
    g.poly([(X(-14), Y(43)), (X(-12), Y(27)), (X(4), Y(22)), (X(22), Y(20)), (X(36), Y(26)), (X(58), Y(29)), (X(60), Y(43))], fill=[(0, "2B5E7E"), (100, "17405C")], name="Blanket"); g.poly([(X(-14), Y(43)), (X(-12), Y(27)), (X(-4), Y(24)), (X(-5), Y(43))], fill="DCE7F2", name="Blanket fold")
    limb(g, [(X(-28), Y(26)), (X(-16), Y(33)), (X(-4), Y(29))], 5 * k, "7CA6D6", "Figure arm"); g.disc(X(-2), Y(28), 2.8 * k, fill=SKIN[0], name="Figure hand")
    R(-88, 22, -70, 68, "24405F", "Cabinet", 1.5); g.multi([[(X(-86), Y(37)), (X(-72), Y(37))], [(X(-86), Y(52)), (X(-72), Y(52))]], close=False, line="6E8DAE", lw=1.0, name="Cabinet drawers"); R(-84, 12, -77, 22, "D65A44", "Vase", 2)
    g.poly([(X(74), Y(52)), (X(88), Y(52)), (X(86), Y(68)), (X(76), Y(68))], fill="C96A3E", name="Plant pot")
    for a, b in ((-9, -20), (-4, -29), (3, -32), (9, -24), (12, -14)):
        g.poly([(X(81), Y(52)), (X(81 + a - 3), Y(52 + b * .55)), (X(81 + a), Y(52 + b)), (X(81 + a + 3), Y(52 + b * .55))], fill="3E8E63" if a % 2 else "2F7350", name="Plant leaf")


SCENES = dict(shop=shop, studio=studio, bench=bench, dental=dental, people=people, desk=desk, campus=campus, tent=tent, exam=exam, room=room, counter=counter, ward=ward)
SIZE = dict(shop=164, studio=122, bench=122, dental=152, people=104, desk=140, campus=200, tent=150, exam=164, room=122, counter=156, ward=150)          # natural width of each scene


def scene(g, kind, cx, cy, w):
    """Draw a scene w wide and put its shapes in one group, so it can be moved as one."""
    tree = g.s.shapes._spTree
    n = len(tree)
    SCENES[kind](g, cx, cy, w / SIZE[kind])
    els = list(tree)[n:]
    bx = []
    for e in els:
        x = e.find(".//" + qn("a:xfrm"))
        o, z = x.find(qn("a:off")), x.find(qn("a:ext"))
        bx.append((int(o.get("x")), int(o.get("y")), int(o.get("x")) + int(z.get("cx")), int(o.get("y")) + int(z.get("cy"))))
    grp = g.s.shapes.add_group_shape()
    grp.name = f"Scene {kind}"
    for e in els:
        grp._element.append(e)
    x0, y0, x1, y1 = min(b[0] for b in bx), min(b[1] for b in bx), max(b[2] for b in bx), max(b[3] for b in bx)
    f = grp._element.grpSpPr.get_or_add_xfrm()
    for tag, a, b, u, v in (("a:off", "x", "y", x0, y0), ("a:ext", "cx", "cy", x1 - x0, y1 - y0), ("a:chOff", "x", "y", x0, y0), ("a:chExt", "cx", "cy", x1 - x0, y1 - y0)):
        e = f.find(qn(tag))
        e = e if e is not None else etree.SubElement(f, qn(tag))
        e.set(a, str(u)); e.set(b, str(v))


# ---- the page ------------------------------------------------------------------------------------------------
def route(g, pts, color, w=5.0, r=11, hd=9.5, name="Route"):
    """A fat line with round corners and an open head."""
    out = [pts[0]]
    for a, b, c in zip(pts[:-2], pts[1:-1], pts[2:]):
        ua, uc = ((a[0] - b[0]), (a[1] - b[1])), ((c[0] - b[0]), (c[1] - b[1]))
        la, lc = math.hypot(*ua), math.hypot(*uc)
        p, q = (b[0] + ua[0] / la * r, b[1] + ua[1] / la * r), (b[0] + uc[0] / lc * r, b[1] + uc[1] / lc * r)
        out += [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * b[0] + t * t * q[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * b[1] + t * t * q[1]) for t in [i / 8 for i in range(9)]]
    out.append(pts[-1])
    (x0, y0), (x1, y1) = pts[-2:]
    t = math.atan2(y1 - y0, x1 - x0)
    V = [(x1 - hd * 1.32 * math.cos(t + s), y1 - hd * 1.32 * math.sin(t + s)) for s in (.76, -.76)]
    sh = g.multi([out, [V[0], (x1, y1), V[1]]], close=False, line=color, lw=w * 72 / K, name=name)
    sh._element.spPr.find(qn("a:ln")).set("cap", "rnd")


def tag(g, cx, cy, text):
    w = width(text, 11.5, True) * K + 22
    shadow(g.pill(cx - w / 2, cy - 12.5, w, 25, r=7, fill="2B3442", line=WHITE, lw=2.0, name="Route tag"), 4, 1.5, 60, 38)
    g.text(cx - w / 2, cy - 12, w, 24, text, 11.5, WHITE, True, "c", "m", name="Route tag words")


def draw(s, c):
    g = Stage(s)
    hub, g.sign, g.care = c["look"] == "hub", c["icon"], c.get("care", False)
    lit = HUE[c["hue"]][1]
    page_tab(g, c, c["icon"], c["no"], "r" if hub else "l", sub_color=lit)
    y0, ya, xa, xb = (126, 160, 819, 838) if hub else (138, 171, 798, 818)
    for x, x1, t in ((139, xa, c["heads"][0]), (xb, 1338, c["heads"][1])):
        panel_open(g, x, y0 + 4, x1, 727)
        g.frame(x - 1, y0, x1 - x + 1, ya - y0, r=17, corners="tr", fill="22303F", name="Panel head")
        g.text(x + 16, y0, x1 - x - 40, ya - y0, t, 14, WHITE, anchor="m", name="Panel head words")
    L_ = lambda x, y, t, al="c": g.text(x - 100, y, 200, 32, t, 11.5, "14181D", True, al, "t", gap=.95, name="Place name", check=False)  # noqa: E731
    P, T = c["places"], c["tags"]
    if hub:
        R = [[(432, 309), (432, 347)], [(284, 437), (336, 437)], [(597, 437), (526, 437)], [(244, 461), (244, 547), (390, 547), (390, 579)], [(620, 482), (620, 547), (474, 547), (474, 579)], [(432, 543), (432, 579)], [(284, 628), (348, 628)]]
        scene(g, P["left"][0], 240, 356, 196); scene(g, P["top"][0], 432, 235, 104); scene(g, P["low"][0], 220, 628, 104)
        shadow(g.disc(432, 437, 79, fill=[(0, tint(lit, .32)), (100, tint(lit, .62))], ang=45, name="Centre ring"), 5, 1.5, 90, 18)
        g.disc(432, 437, 70.5, fill=WHITE, name="Centre ground")
        scene(g, P["centre"][0], 432, 437, 139 if P["centre"][0] in ("desk", "people") else 122); scene(g, P["right"][0], 698, 446, 172)
        for r in R:
            route(g, r, lit, 4.4, hd=8.5)
        scene(g, P["goal"][0], 434, 656, 150)
        L_(432, 288, P["top"][1]); L_(244, 419, P["left"][1]); L_(432, 517, P["centre"][1]); L_(752, 494 if "\n" in P["right"][1] else 507, P["right"][1], "l"); L_(220, 683, P["low"][1]); L_(622, 652, P["goal"][1], "l")
        nx, ny, nw = 635, 568, 174
        g.frame(nx, ny, nw, 158, r=20, corners="tl tr", fill=HUE[c["hue"]][3], name="Note box")
        g.text(nx + 17, ny + 6, nw - 30, 148, "\n".join(c["note"]), 11, "1B1F24", anchor="m", after=3, name="Note words")
    else:
        scene(g, P["left"][0], 231, 388, 184); scene(g, P["top"][0], 444, 235, 104); scene(g, P["centre"][0], *((448, 410, 146) if P["centre"][0] == "counter" else (448, 402, 164))); scene(g, P["right"][0], 712, 346, 172); scene(g, P["low"][0], 223, 566, 104); scene(g, P["goal"][0], 440, 644, 134)
        for r in ([(382, 223), (227, 223), (227, 303)], [(506, 223), (729, 223), (729, 255)], [(444, 309), (444, 335)], [(300, 317), (341, 317), (341, 619), (368, 619)], [(632, 371), (563, 371), (563, 631), (512, 631)], [(444, 500), (444, 557)], [(223, 641), (223, 684), (379, 684)]):
            route(g, r, lit)
        L_(444, 288, P["top"][1]); L_(232, 450, P["left"][1]); L_(444, 481, P["centre"][1]); L_(711, 404, P["right"][1]); L_(223, 621, P["low"][1]); L_(440, 698, P["goal"][1])
        for k, (x, y) in dict(left=(341, 489), centre=(444, 525), right=(563, 447), low=(300, 684)).items():
            if T.get(k):
                tag(g, x, y, T[k])
        # the note: paragraphs parted by dotted rules
        nx, ny, nw, nh = 580, 476, 218, 250
        g.frame(nx, ny, nw, nh, r=26, corners="tl tr", fill=HUE[c["hue"]][3], name="Note box")
        hs = [g.height(t, 10.5, nw - 30, .96) for t in c["note"]]
        gap = min(18, (nh - 24 - sum(hs)) / max(1, len(hs) - 1))
        y = ny + 14 + (nh - 24 - sum(hs) - gap * (len(hs) - 1)) / 2 - 2
        for i, (t, h) in enumerate(zip(c["note"], hs)):
            if i:
                g.line(nx + 16, y - gap / 2, nx + nw, y - gap / 2, mix(lit, WHITE, .35), .8, dash="sysDot", name="Note rule")
            g.text(nx + 16, y, nw - 26, h, t, 10.5, "1B1F24", gap=.96, name="Note words")
            y += h + gap
    # the mix rows
    n = len(c["mix"])
    cuts = [ya + 10] + ([352, 555 if hub else 545] if n == 3 else [ya + 10 + (727 - ya - 10) * (i + 1) / n for i in range(n - 1)]) + [727]
    dx, ux, vx = (914, 985, 1154) if hub else (893, 965, 1146)
    for i, m in enumerate(c["mix"]):
        a, b = cuts[i], cuts[i + 1]
        if i:
            g.line(836 if not hub else 856, a, 1338, a, "BFC4CA", .9, name="Row rule")
        r = 39 if n <= 3 else 33
        lh = g.height(m["name"], 11.5, 126, bold=True)
        tot = lh + 5 + 2 * r + 4 + 19
        t0 = (a + b) / 2 - tot / 2
        g.text(dx - 66, t0, 132, lh, m["name"], 11.5, "14181D", True, "c", "t", name="Mix name")
        donut(g, dx, t0 + lh + 5 + r, r, m["share"], lit, "C9CDD2", .42)
        g.text(dx - 66, t0 + lh + 7 + 2 * r, 132, 19, m["label"], 12, lit, True, "c", "m", name="Mix share")
        w1, w2 = vx - ux - 26, 1338 - vx - 14
        pt = 11.5 if n <= 3 else 11
        h = max(g.height(m["a"], pt, w1), g.height(m["b"], pt, w2))
        ht = min(max(h, 2 * r + 4), b - a - 12)
        yy = min(max(t0 + lh + 2, a + 6), b - 8 - ht) if h <= 2 * r + 12 else (a + b) / 2 - ht / 2
        for x, w, t in ((ux, w1, m["a"]), (vx, w2, m["b"])):
            g.line(x, yy, x, yy + ht, lit, 1.1, name="Text rule")
            g.text(x + 14, yy, w, ht, t, pt, "1B1F24", name="Mix words")


make("care_flow_model", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
