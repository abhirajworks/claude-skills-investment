"""Team page in three layouts. "look": "teams" (two or three teams side by side: team name, a round portrait with name and role, then
contributors on fine rules, with a small skyline in the corner), "cards" (people as wide cards: square portrait, an accent upright, a
fading accent rule, role, mail and phone) or "covers" (people in a list at the left, two tilted copies of the report at the right).
Portraits are neutral outlines: replace one with a photo by filling the shape with a picture."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames import *
from fx_kit import arc, bez, mix, multi, poly, shade, soft, tint
from av_frames_case import Case

N = "Name Surname"
CONTENT = {"look": "teams", "title": "Who Wrote This", "firm": "Firm Name", "no": 61, "sub": "Also on the Team", "teams": [
    {"name": "Ports, Rail and\nWarehouse Coverage", "lead": (N, "Partner"), "people": [(N, "Director"), (N, "Director"), (N, "Vice President"), (N, "Senior Associate"), (N, "Analyst")]},
    {"name": "Family Firms and\nOwner Advice", "lead": (N, "Partner"), "people": [(N, "Vice President"), (N, "Associate"), (N, "Analyst")]}]}
ALT = {"look": "cards", "title": "The Team Behind This Report", "firm": "Firm Name", "no": 27, "people": [
    (N, "Partner, Head of Health and Home Care", "name.surname@example.com", "+00 00000 00000"),
    (N, "Senior Associate", "name.surname@example.com", "+00 00000 00000"),
    (N, "Associate", "name.surname@example.com", "+00 00000 00000"),
    (N, "Associate", "name.surname@example.com", "+00 00000 00000"),
    (N, "Analyst", "name.surname@example.com", "+00 00000 00000")]}
STRESS = {"look": "teams", "title": "The People Behind This Report", "firm": "Longer Firm Name", "no": 118, "sub": "Also on the Team", "teams": [
    {"name": "Ports, Rail and\nWarehouse Coverage", "lead": ("Longer Name Surname", "Managing Director and Head of Coverage"), "people": [(N, "Director"), (N, "Senior Associate"), (N, "Vice President"), (N, "Senior Associate"), (N, "Associate"), (N, "Analyst")]},
    {"name": "Family Firms and\nOwner Advice", "lead": (N, "Managing Director and Co-Head"), "people": [(N, "Vice President"), (N, "Associate"), (N, "Associate"), (N, "Analyst")]},
    {"name": "Research, Data and\nSector Knowledge", "lead": (N, "Head of Research"), "people": [(N, "Senior Research Associate"), (N, "Research Associate"), (N, "Research Associate"), (N, "Analyst"), (N, "Analyst")]}]}
COVERS = {"look": "covers", "title": "Who Wrote This", "firm": "Firm Name", "no": 29, "report": "Spare Parts\u00a0|\u00a0How the Right Bolt Finds You", "team": "Ports, Rail and\nWarehouse Coverage",
          "cover": ("Spare Parts", "How the Right Bolt Finds You", "Month Year"), "people": [
    (N, "Director", "name.surname@example.com", "+00 00000 00000"), (N, "Vice President", "name.surname@example.com", "+00 00000 00000"), (N, "Associate", "name.surname@example.com", "+00 00000 00000")]}
NOTES = "Team page. look: teams (2 or 3 teams, up to 6 people each), cards (2 to 6 people) or covers (2 to 4 people and the report's cover words). Use real names and roles from the user only. Portraits: select the shape, Shape Fill, Picture."


def portrait(s, x, y, w, h, k=0, round_=True, name="Portrait"):
    """a neutral head and shoulders in a round or square field"""
    A, B = (("5B7699", "223C5E"), ("7F92AB", "44597A"), ("8E99A8", "56637A"))[k % 3]
    cx, m = x + w / 2, min(w, h)
    kw = dict(fill=[(0, A), (100, B)], ang=60)
    if round_:
        oval(s, x, y, w, h, name=name + " field", **kw)
    else:
        rect(s, x, y, w, h, name=name + " field", **kw)
    glow = oval(s, cx - m * .40, y + h * .10, m * .80, m * .80, fill="FFFFFF", alpha=16, name=name + " light")
    soft(glow, 8)
    base = y + h
    hw, top = m * .385, y + h * .66                          # shoulders, cut by the field's edge
    if round_:
        r = w / 2
        t0 = math.degrees(math.acos(hw / r))
        rim = [(cx + r * math.cos(math.radians(t)), y + r + r * math.sin(math.radians(t))) for t in [t0 + (180 - 2 * t0) * i / 24 for i in range(25)]]
        body = rim + bez((cx - hw, rim[-1][1]), (cx - hw, top + m * .04), (cx - hw * .52, top + m * .01), (cx - m * .085, top - m * .02), 14) + \
            bez((cx + m * .085, top - m * .02), (cx + hw * .52, top + m * .01), (cx + hw, top + m * .04), (cx + hw, rim[0][1]), 14)
    else:
        body = [(cx - hw * 1.12, base)] + bez((cx - hw * 1.12, base - m * .05), (cx - hw * 1.1, top + m * .05), (cx - hw * .55, top + m * .01), (cx - m * .085, top - m * .02), 14) + \
            bez((cx + m * .085, top - m * .02), (cx + hw * .55, top + m * .01), (cx + hw * 1.1, top + m * .05), (cx + hw * 1.12, base - m * .05), 14) + [(cx + hw * 1.12, base)]
    poly(s, body, fill=[(0, "F5F8FB"), (100, "BFCBDA")], ang=90, name=name + " shoulders")
    ym = top - m * .02
    poly(s, [(cx - m * .078, ym - m * .17), (cx + m * .078, ym - m * .17), (cx + m * .085, ym + .01), (cx, ym + m * .085), (cx - m * .085, ym + .01)], fill=[(0, "AEBBCB"), (60, "D3DCE7"), (100, "DDE5EE")], ang=90, name=name + " neck")
    poly(s, [(cx - m * .088, ym), (cx, ym + m * .10), (cx - m * .055, ym + m * .17)], fill="FFFFFF", name=name + " collar")
    poly(s, [(cx + m * .088, ym), (cx, ym + m * .10), (cx + m * .055, ym + m * .17)], fill="FFFFFF", name=name + " collar")
    oval(s, cx - m * .158, y + h * .205, m * .316, m * .395, fill=[(0, "FFFFFF"), (100, "DCE4EE")], ang=70, name=name + " head")
    if round_:
        oval(s, x - .035, y - .035, w + .07, h + .07, line="C6D2E0", lw=1.0, name=name + " ring")


def skyline(s, no, accent=AMBER):
    """a small city and a bridge on a grey foot line that rises to a tab for the page number"""
    soft(oval(s, 10.3, 6.35, 3.6, 1.9, fill="E6ECF3", alpha=52, name="Pale sky"), 40)
    oval(s, 12.78, 6.50, .22, .22, fill=[(0, tint(accent, .25)), (100, accent)], ang=90, name="Sun")
    multi(s, [[(12.79, 6.56 + .045 * i), (12.99, 6.56 + .045 * i)] for i in range(4)], close=False, line=WHITE, lw=.6, line_alpha=70, name="Sun lines")
    y = 7.40
    # bridge
    for x in (11.19, 11.235):
        rect(s, x, 7.10, .028, y - 7.10, fill="5D6B7D", name="Bridge mast")
    multi(s, [[(11.22, 7.11 + .012 * i), (11.22 + sg * (.10 + .068 * i), y - .02)] for i in range(6) for sg in (1, -1)], close=False, line="9AA5B2", lw=.4, name="Bridge cables")
    line(s, 10.76, y - .02, 11.68, y - .02, "8A95A3", .8, name="Bridge deck")
    B = ((11.92, .12, .12, "8D9AAA"), (12.06, .10, .18, MID), (12.17, .12, .28, "3E4C5E"), (12.38, .12, .38, "B9C3CF"), (12.52, .10, .52, "3E4C5E"), (12.63, .10, .40, "A9B4C2"), (12.745, .15, .79, "6D7B8D"), (12.915, .14, .46, "C3CCD7"))
    for x, w, h, col in B:
        rect(s, x, y - h, w, h, fill=[(0, tint(col, .12)), (100, col)], ang=90, name="Building")
        n = max(2, int(h / .055))
        multi(s, [[(x + .02 + (w - .03) * i / 3, y - h + .03 + (h - .05) * j / n), (x + .02 + (w - .03) * i / 3 + w * .16, y - h + .03 + (h - .05) * j / n), (x + .02 + (w - .03) * i / 3 + w * .16, y - h + .05 + (h - .05) * j / n), (x + .02 + (w - .03) * i / 3, y - h + .05 + (h - .05) * j / n)] for i in range(3) for j in range(n)], fill=WHITE, alpha=75, name="Building windows")
    run = [(0, y), (12.60, y)] + bez((12.60, y), (12.74, y), (12.74, 7.30), (12.84, 7.20), 8)[1:] + bez((12.84, 7.20), (12.92, 7.10), (12.95, 7.09), (13.05, 7.09), 8)[1:] + [(13.34, 7.09)]
    poly(s, run + [(13.34, 7.51), (0, 7.51)], fill=WHITE, name="Foot strip")
    poly(s, run, close=False, line="9AA1AA", lw=1.6, name="Foot line")
    put(s, 12.86, 7.18, .44, .24, str(no), 11.5, SLATE, name="Page number", align="c", anchor="m")


def teams(s, c):
    n = mark(s)
    skyline(s, c["no"])
    grouped(s, n, "City foot")
    title(s, c["title"], .53, .34, 11.0, .56, 27, "2B3645", False, FONT)
    put(s, 10.3, .10, 2.86, .24, c["firm"], 14.5, INK, True, name="Firm name", align="r", anchor="m")
    line(s, .39, 1.11, 13.333, 1.11, MID, 1.1, name="Title rule")
    T = c["teams"]
    k = len(T)
    X = [2.285, 7.825] if k == 2 else [.80, 5.02, 9.24]
    W = 4.29 if k == 2 else 3.80
    d = 1.25 if k == 2 else 1.08
    for i, (t, x) in enumerate(zip(T, X)):
        put(s, x, 1.58, W + .1, .66, t["name"], 20 if k == 2 else 18, SLATE, name="Team name", gap=.95)
        y = 2.34
        portrait(s, x - .02, y, d, d, i)
        nm, role = t["lead"]
        lx, lw_ = x + d + .22, W - d - .2
        r = rows(role, 13, lw_)
        put(s, lx, y + d / 2 - .19 - .11 * r, lw_, .28, nm, 16, MID, True, name="Lead name", anchor="m")
        put(s, lx, y + d / 2 + .10 - .11 * r, lw_, .22 * r + .02, role, 13, INK, name="Lead role")
        if i == 0:
            put(s, x, 4.13, W, .3, c.get("sub", "Key Contributors"), 15, SLATE, True, name="Contributors head", anchor="m")
        line(s, x, 4.50, x + W, 4.50, "2B3645", .9, name="Contributors rule")
        P = t["people"]
        cw = [2.17, 1.77] if k == 2 else [1.80, 1.80]
        cx = [x, x + W - cw[1]]
        for j, (nm, role) in enumerate(P):
            q, r = divmod(j, 3)
            a, y = cx[q], 4.68 + r * .648
            put(s, a, y, cw[q], .25, nm, 13, MID, True, name="Name")
            put(s, a, y + .225, cw[q] + .05, .21, role, 11, INK, name="Role")
            line(s, a, y + .52, a + cw[q], y + .52, "4A5565", .75, name="Entry rule")


def cards(s, c):
    title(s, c["title"], L, .22, 11.8, .56, 27, "262B31", True, FONT)
    line(s, L, 1.20, R, 1.20, "6D747C", .9, name="Title rule")
    P = c["people"]
    m = (len(P) + 1) // 2
    pitch = 2.53 if m < 3 else 1.92
    y0 = 1.55 if m > 1 else 2.6
    for i, (nm, role, mail, tel) in enumerate(P):
        q, r = i % 2, i // 2
        x, y = (L, 6.96)[q], y0 + r * pitch
        w = 5.96
        portrait(s, x, y, 1.14, 1.235, i, False)
        rect(s, x + 1.265, y, .035, 1.24, fill=MID, name="Accent upright")
        rect(s, x + 1.265, y + .325, w - 1.265, .03, fill=[(0, MID), (45, tint(MID, .35)), (100, tint(MID, .88))], ang=0, name="Fading rule")
        put(s, x + 1.44, y - .02, w - 1.44, .32, nm, 17, MID, True, name="Name", anchor="m")
        put(s, x + 1.44, y + .42, w - 1.44, .25, role, 13, "30363D", True, name="Role", anchor="m")
        for j, (ic, t) in enumerate((("mail", mail), ("phone", tel))):
            yy = y + .73 + j * .30
            icon(s, ic, x + 1.45, yy - .005, .21, color=MID, weight=1.4)
            put(s, x + 1.77, yy - .01, w - 1.8, .23, t, 12, INK, name="Mail" if j == 0 else "Phone", anchor="m")
    put(s, .16, 7.15, .22, .2, str(c["no"]), 9.5, GREY, name="Page number", anchor="m")
    rect(s, .36, 7.14, .018, .20, fill=MID, name="Page mark")
    put(s, 10.4, 7.12, 2.6, .28, c["firm"], 14.5, INK, True, name="Firm name", align="r", anchor="m")


def glass_tower(s, x, y, k, turn, name="Glass tower"):
    """the clear case with drawers from the glass cover, small, and turned with the page it stands on"""
    n = mark(s)
    I = Case(s, x, y, k)
    b = (-.735, -.735, 0, 1.47, 1.47, 2.95)
    I.shell_back(*b)
    g = (2.95 - .36) / 5
    for i in range(5):
        I.drawer(b[0], b[1], .20 + i * g, 1.47, 1.47, g, level=i)
    I.shell_front(*b)
    I.screen(.735, .30, -.34, 1.62, .56)
    for sh in list(s.shapes._spTree)[n:]:                    # lines and blurs do not scale with the case, so they are made finer here
        for ln in sh.iter(qn("a:ln")):
            if ln.get("w"):
                ln.set("w", str(max(3175, int(int(ln.get("w")) * .42))))
        for e in sh.iter(qn("a:softEdge")):
            e.set("rad", str(int(int(e.get("rad")) * k)))
    grouped(s, n, name).find(qn("p:grpSpPr")).find(qn("a:xfrm")).set("rot", str(int(turn * 60000) % 21600000))


def booklet(s, P, cover, firm, turn, pages=4, name="Report copy", tower=True):
    """a report that lies on the page. P: its corners top left, top right, bottom right, bottom left. The cover art follows the corners."""
    def M(u, v):
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = P
        bow = -.05 * math.sin(math.pi * u) * (1 - v)          # the upper edge bends a little, as paper does
        return ((1 - u) * (1 - v) * ax + u * (1 - v) * bx + u * v * cx + (1 - u) * v * dx, (1 - u) * (1 - v) * ay + u * (1 - v) * by + u * v * cy + (1 - u) * v * dy + bow)
    E = lambda v, a=0, b=1, n=14: [M(a + (b - a) * i / n, v) for i in range(n + 1)]  # noqa: E731
    low = [M(0, 1), M(1, 1)]
    soft(poly(s, [(P[0][0] + .02, P[0][1] + .30), (P[1][0] + .10, P[1][1] + .40), (P[2][0] + .14, P[2][1] + .36), (P[3][0] + .06, P[3][1] + .42)], fill="16222F", alpha=80, name=name + " shadow"), 11)
    for k in range(pages, 0, -1):
        o = .032 * k
        poly(s, [(low[0][0], low[0][1]), (low[1][0], low[1][1]), (low[1][0] - .01, low[1][1] + o), (low[0][0] + .02, low[0][1] + o)], fill=[(0, "4B4F55"), (60, "3A3E44"), (100, "5C6067")], ang=0, line="8B9097" if k > 1 else None, lw=.4, line_alpha=70, name=name + " pages")
    line(s, low[0][0], low[0][1] + .008, low[1][0], low[1][1] + .008, "FFFFFF", 1.6, name=name + " cover edge")
    poly(s, E(0) + E(1)[::-1], fill=[(0, "A9A5EA"), (30, "BDB8F0"), (62, "BCD2F1"), (100, "A3C6EB")], ang=25, line="DDE3F5", lw=.75, name=name + " cover")
    r = random.Random(4)
    G = []
    for i in range(9):
        v = .10 + .10 * i
        u = .46 + r.uniform(-.05, .05)
        if i < 5:
            G.append([M(u + .16, .62 - .03 * i), M(u + .02, .42 - .055 * i), M(u - .02, .30 - .06 * i), M(u - .16, max(.02, .12 - .05 * i))])
        G.append([M(.95, v * .8), M(.84, v * .8 + .12), M(.80, v * .8 + .15), M(.72, .60)])
        G.append([M(.03 + .05 * i, .90), M(.18 + .04 * i, .80), M(.40 + .02 * i, .80 - .012 * i), M(.56, .70)])
    multi(s, G, close=False, line="FFFFFF", lw=.5, line_alpha=62, name=name + " light lines")
    # round plinth and glass block, drawn through the same corners
    disc = lambda cu, cv, a, b: [M(cu + a * math.cos(math.radians(t)), cv + b * math.sin(math.radians(t))) for t in range(0, 360, 10)]  # noqa: E731
    for k, (a, col) in enumerate(((.150, "8FA8DE"), (.126, "B9C9F0"), (.102, "9DB6E6"), (.078, "D5DFF8"))):
        poly(s, disc(.66, .735 - .022 * k, a, a * 1.02 * .60), fill=[(0, tint(col, .35)), (100, col)], ang=30, line="F2F5FE", lw=.5, name=name + " plinth")
    if tower:
        x, y = M(.66, .655)
        glass_tower(s, x, y, .30, math.degrees(math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0])))
    poly(s, [M(0, .965), M(.86, .965), M(.885, .915), M(1, .915), M(1, 1), M(0, 1)], fill="FFFFFF", name=name + " foot strip")
    poly(s, [M(0, 0), M(.012, 0), M(.012, 1), M(0, 1)], fill="FFFFFF", alpha=45, name=name + " fold light")
    ang = math.degrees(math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0])) + turn
    big, small, date = cover
    wide = math.dist(P[0], P[1])
    for u, v, t, pt, col, b in ((.085, .20, firm, 12.5, "10141A", True), (.085, .36, big, 21, "2A3646", True), (.085, .485, small, 12, "3B4A60", False), (.100, .63, date, 9.5, "3A4657", False)):
        w = width(t, pt, b) + .3
        h = pt * 1.3 / 72
        cx, cy = M(u, v)
        a = math.radians(ang)
        tb = put(s, cx, cy, w, h, t, pt, col, b, name="Cover word", anchor="m")
        X, Y = cx + w / 2 * math.cos(a), cy + w / 2 * math.sin(a)
        tb.left, tb.top, tb.rotation = Inches(X - w / 2), Inches(Y - h / 2), ang
    a, b = M(.086, .60), M(.090, .66)
    line(s, a[0], a[1], b[0], b[1], MID, 1.6, name=name + " date bar")


def covers(s, c):
    page(s, {"title": "", "source": "", "report": c["report"]}, "glow", no=c["no"])
    soft_dots(s)
    for sh in list(s.shapes):
        if sh.name == "Title rule":
            sh._element.getparent().remove(sh._element)
    n = mark(s)
    booklet(s, [(5.05, 3.78), (10.30, 2.06), (11.72, 4.30), (6.66, 6.20)], c["cover"], c["firm"], -2.0, tower=False)
    booklet(s, [(6.14, 2.45), (11.04, 1.82), (12.24, 4.02), (6.79, 4.78)], c["cover"], c["firm"], -1.0)
    grouped(s, n, "Report copies")
    big_title(s, 1.12, .24, 7.5, .82, c["title"], 46, SLATE, False, anchor="m", gap=1.0)
    poly(s, [(1.13, 1.55), (1.21, 1.42), (1.29, 1.55), (1.235, 1.55), (1.21, 1.505), (1.185, 1.55)], fill=MID, name="Team mark")
    put(s, 1.12, 1.60, 4.6, .66, c["team"], 20, SLATE, name="Team name", gap=.95)
    P = c["people"]
    pitch = 1.36 if len(P) < 4 else 1.12
    y0 = 2.58 if len(P) < 4 else 2.46
    for i, (nm, role, mail, tel) in enumerate(P):
        y = y0 + i * pitch
        if i:
            line(s, 1.12, y - (pitch - .84) / 2, 3.41, y - (pitch - .84) / 2, "AEB6C0", .9, name="Entry rule")
        put(s, 1.12, y, 3.9, .26, nm, 15, MID, True, name="Name")
        put(s, 1.12, y + .235, 3.9, .62, role + "\n" + mail + "\n" + tel, 12, INK, name="Role, mail and phone")


def draw(s, c):
    {"teams": teams, "cards": cards, "covers": covers}[c["look"]](s, c)


make("team_page", draw, [CONTENT, ALT, STRESS, COVERS], os.path.dirname(os.path.abspath(__file__)), NOTES)
