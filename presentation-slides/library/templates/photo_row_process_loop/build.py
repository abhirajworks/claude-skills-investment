"""Photo row with process loop: numbered points on the left with a row of three pictures and a row of partner plates,
and a loop of six icon rings on the right that shows how one method works. One idea: pictures show what it is, the loop shows how it runs.
The three pictures are small drawn scenes, so the slide has no image files. Put real photos in the same frames in a live deck."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "New machines help farms grow more with less water and fuel", "sub": "A drone, a driverless tractor and a picking arm take over the work that needs the most hours", "icon": "tractor", "no": 76, "report": "Report name  |  Month Year",
    "source": "Source: Visits to 14 farms, maker data sheets", "note": "Note: (1) Taken from the top 20 cm of the field", "head": "What is new on the field this season",
    "lead": "Machines look at **each plant on its own and act only where it is needed**",
    "scenes": [("drone", "Spray drone", "One pilot covers a fruit farm of 90 acres in a single morning"), ("tractor", "Driverless tractor", "It steers by satellite, works through the night and stops for deer"),
               ("picker", "Picking arm", "It finds ripe fruit with a camera and holds it with a soft grip")],
    "points": ["The map of the soil is drawn again after each harvest, with photos from **satellites and probes that measure how wet the ground is**", "Farmers send a photo of a sick leaf and get an answer in one hour from **a phone app or a plant doctor**"],
    "partners": ("Colleges and makers that test the machines", [("College A", "Seeds A"), ("College B", "Maker A"), ("College C", "Maker B"), ("College D", "Fund A"), ("College E", "Maker C")]),
    "loop_head": "How the soil decides the dose", "loop_words": "Once a year, soil from each part of a field goes to a lab. Every row then gets only the food it needs, and none of it is wasted.",
    "loop": [("spray-can", "Spraying of\neach row"), ("map-pin", "Field"), ("shovel", "Soil\nsample^^(1)^^"), ("flask-conical", "Lab test\nof the soil"), ("calculator", "Dose for\neach row"), ("droplets", "Mixing of\nplant food")],
    "small_head": "Labs that test the soil this year", "small": ("Lab A", "Lab B")}
ALT = dict(CONTENT, title="Two pictures and fewer partners give a calmer page", sub="A drone and a driverless tractor take over the work that needs the most hours", scenes=CONTENT["scenes"][:2], points=CONTENT["points"][:1], partners=(CONTENT["partners"][0], CONTENT["partners"][1][:4]))
STRESS = dict(CONTENT, title="Longer words still keep clear of the pictures and the loop", head="What is new on the fields of the 14 farms",
              scenes=[(a, b, t + x) for (a, b, t), x in zip(CONTENT["scenes"], (", with six short flights", "", " of three fingers"))],
              loop_words="Once a year, soil from each part of a field goes to a lab. Every row then gets only the food it needs, and none of it runs into the river after rain.",
              loop=[("spray-can", "Spraying of each\nrow by drone"), ("map-pin", "Field with\nmarked rows"), ("shovel", "Soil sample^^(1)^^\nby hand"), ("flask-conical", "Lab test of the\nsoil in two days"), ("calculator", "Dose worked out\nfor each row"), ("droplets", "Mixing of plant\nfood and water")])
NOTES = "2 or 3 pictures (scene names: drone, tractor, picker, or put a real photo over the frame), 1 or 2 more points, 3 to 5 partner pairs. The loop has six stations, clockwise from the top left. Real logos are used when they are on file."


def scene(s, kind, x0, y0, w, h):
    """A small flat drawing in a round frame, all native shapes."""
    k = w / 242
    X, Y = (lambda x: x0 + x * k), (lambda y: y0 + y * h / 162)
    P = lambda pts: [(X(x), Y(y)) for x, y in pts]  # noqa: E731
    n = "Scene part"
    u = h / 162
    OX = lambda x: x0 + w / 2 + (x - 121) * u  # noqa: E731  things keep their shape when the frame is wide
    OP = lambda pts: [(OX(x), Y(y)) for x, y in pts]  # noqa: E731
    sky = {"drone": [(0, "A9CDEE"), (60, "E4F1FB"), (100, "FFFFFF")], "tractor": [(0, "F6D9A0"), (55, "FDF1DA"), (100, "FFFFFF")], "picker": [(0, "BFE3DE"), (60, "EAF6F4"), (100, "FFFFFF")]}[kind]
    rbox(s, x0, y0, x0 + w, y0 + h, 9, fill=sky, ang=90, name="Photo frame")
    if kind == "drone":
        circ(s, X(204), Y(30), 13 * k, fill="FCE3AE", name=n)
        pol(s, P([(0, 96), (40, 78), (86, 92), (138, 72), (190, 90), (242, 76), (242, 112), (0, 112)]), fill=[(0, "9FC0DE"), (100, "C7DCEE")], name=n)
        pol(s, corner(x0, Y(100), x0 + w, y0 + h, 9, "br bl"), fill=[(0, "A9CF8E"), (100, "5E9E3A")], name=n)
        for i in range(-5, 6):
            a, b = 121 + i * 14, 121 + i * 46
            lo, hi = max(2, min(240, b - 9)), max(2, min(240, b + 9))
            if hi - lo > 3 and abs(i) < 3:
                pol(s, P([(a - 1.5, 101), (a + 1.5, 101), (hi, 160.5), (lo, 160.5)]), fill="3B6B21", alpha=38, name=n)
            elif abs(i) >= 3:
                e = 121 + i * 14 + (i * 32) * .72
                e = max(3, min(239, e))
                q = 101 + 59 * (e - a) / (b - a)
                pol(s, P([(a - 1.5, 101), (a + 1.5, 101), (e + (0 if i > 0 else 5), q), (e - (5 if i > 0 else 0), q)]), fill="3B6B21", alpha=38, name=n)
        X, P, k = OX, OP, u
        for a in (83, 159):
            pol(s, P([(a - 3, 62), (a + 3, 62), (a + 24, 122), (a - 24, 122)]), fill=[(0, "FFFFFF", 85), (100, "FFFFFF", 5)], ang=90, name=n)
        for a, b in ((70, 40), (172, 40), (92, 50), (150, 50)):
            path(s, P([(121, 47), (a, b)]), "2B3A4F", 2.25 * k, name=n)
            oval(s, X(a - 21) * U, Y(b - 7) * U, 42 * k * U, 5 * k * U, fill="4A5565", alpha=70, name=n)
            box(s, X(a - 2), Y(b - 5), X(a + 2), Y(b + 4), fill="0B2A4A", name=n)
        shadow(rbox(s, X(100), Y(38), X(142), Y(56), 7, fill=[(0, "2F6FB3"), (100, "0B2A4A")], name=n), 4, 2, 90, 30)
        circ(s, X(121), Y(59), 5 * k, fill="0B2A4A", name=n)
        circ(s, X(121), Y(59), 2.2 * k, fill="8DB4DF", name=n)
        path(s, P([(104, 56), (98, 68), (92, 68)]), "2B3A4F", 1.5, name=n)
        path(s, P([(138, 56), (144, 68), (150, 68)]), "2B3A4F", 1.5, name=n)
    elif kind == "tractor":
        circ(s, X(46), Y(40), 16 * k, fill="F5CB80", name=n)
        pol(s, P([(0, 104), (60, 92), (130, 98), (200, 88), (242, 96), (242, 122), (0, 122)]), fill="C9DDBB", name=n)
        pol(s, corner(x0, Y(116), x0 + w, y0 + h, 9, "br bl"), fill=[(0, "8DBB6E"), (100, "4F8730")], name=n)
        for y in (128, 138, 149):
            ln(s, X(4), Y(y), X(238), Y(y), "3B6B21", 1.5, alpha=45, name=n)
        X, P, k = OX, OP, u
        box(s, X(92), Y(56), X(96), Y(80), fill="4A5565", name=n)
        pol(s, P([(56, 88), (62, 78), (126, 76), (126, 112), (56, 110)]), fill=[(0, "3E7DC4"), (100, "184A86")], name=n)
        for y in (86, 92, 98):
            ln(s, X(62), Y(y), X(84), Y(y), "8DB4DF", 1.25, name=n)
        pol(s, P([(124, 40), (172, 40), (180, 112), (124, 112)]), fill=[(0, "2F6FB3"), (100, "0B2A4A")], name=n)
        pol(s, P([(130, 46), (167, 46), (171, 78), (130, 78)]), fill=[(0, "E8F3FC"), (100, "A9CDEE")], ang=45, name=n)
        rbox(s, X(118), Y(33), X(180), Y(41), 3, fill="0B2A4A", name=n)
        rbox(s, X(142), Y(25), X(156), Y(34), 3, fill="E8A02C", name=n)
        for r in (10, 17, 24):
            path(s, arc(X(149), Y(27), r * k, -140, -40, 12), "D65A44", 1.75, name=n)
        for a, b, r in ((158, 114, 30), (76, 122, 19)):
            circ(s, X(a), Y(b), r * k, fill="1E2227", name=n)
            circ(s, X(a), Y(b), r * .60 * k, fill="E8A02C", name=n)
            circ(s, X(a), Y(b), r * .24 * k, fill="1E2227", name=n)
            for i in range(12 if r > 20 else 9):
                t = 2 * math.pi * i / (12 if r > 20 else 9)
                ln(s, X(a) + r * .74 * k * math.cos(t), Y(b) + r * .74 * k * math.sin(t), X(a) + r * .92 * k * math.cos(t), Y(b) + r * .92 * k * math.sin(t), "74797F", 1.5, name=n)
    else:
        for x in (30, 91, 151, 212):
            path(s, P([(x, 4), (x, 120)]), "9FD3CC", 1.5, name=n)
        for y in (18, 40):
            ln(s, X(3), Y(y), X(239), Y(y), "9FD3CC", 1.25, name=n)
        pol(s, corner(x0, Y(132), x0 + w, y0 + h, 9, "br bl"), fill=[(0, "D8DDE3"), (100, "B4B7BB")], name=n)
        X, P, k = OX, OP, u
        for a, b in ((8, 78), (170, 236)):
            box(s, X(a), Y(108), X(b), Y(116), fill="4A5565", name=n)
            box(s, X(a + 6), Y(116), X(a + 10), Y(146), fill="74797F", name=n)
            box(s, X(b - 10), Y(116), X(b - 6), Y(146), fill="74797F", name=n)
            for i in range(4):
                cx = a + 9 + i * (b - a - 18) / 3
                for dx, dy, r, f in ((0, 0, 11, "5E9E3A"), (-6, 9, 8, "4F8730"), (6, 9, 8, "7DB95A"), (0, -9, 8, "7DB95A")):
                    circ(s, X(cx + dx), Y(92 + dy), r * k, fill=f, name=n)
                for dx, dy in ((-5, 5), (5, -5), (3, 11)):
                    circ(s, X(cx + dx), Y(91 + dy), 2.8 * k, fill="D65A44", name=n)
        shadow(rbox(s, X(100), Y(130), X(144), Y(148), 4, fill=[(0, "2F6FB3"), (100, "0B2A4A")], name=n), 4, 2, 90, 30)
        path(s, P([(122, 130), (106, 84)]), "2F6FB3", 9 * k, name=n)
        path(s, P([(106, 84), (142, 54)]), "3E7DC4", 7 * k, name=n)
        path(s, P([(142, 54), (166, 68)]), "2F6FB3", 5 * k, name=n)
        for a, b, r in ((122, 130, 8), (106, 84, 8), (142, 54, 6.5)):
            circ(s, X(a), Y(b), r * k, fill="0B2A4A", name=n)
            circ(s, X(a), Y(b), r * .42 * k, fill="E8A02C", name=n)
        path(s, P([(164, 60), (172, 64), (178, 74)]), "0B2A4A", 2.25, name=n)
        path(s, P([(160, 72), (163, 80), (172, 84)]), "0B2A4A", 2.25, name=n)
        circ(s, X(173), Y(75), 5.5 * k, fill="D65A44", name=n)


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"], note=c["note"])
    lit = HUES[c.get("hue", "blue")]
    open_panel(s, 139 * U, 150 * U, 1199 * U, 577 * U, color="C6C9CD", lw=2.25, r=36 * U)
    hw = width(c["head"], 14, True) * 105 + 60
    pol(s, corner(138, 138, max(600, 138 + hw), 167, 16, "tr"), fill="2B323B", name="Section strip")
    rich(s, 160, 138, 138 + hw, 167, c["head"], 14, WHITE, True, anchor="m", name="Section strip text")
    pin(s, 170, 194, 10, 1, fill=lit[1], pt=11.5, ring=0, name="Point number")
    rich(s, 188, 182, 940, 206, c["lead"], 13, INK, anchor="m", name="Point")
    n = len(c["scenes"])
    w, ph = (242, 162) if n > 2 else (366, 184)
    gap = (750 - n * w) / (n - 1)
    for k, (kind, name, t) in enumerate(c["scenes"]):
        a = 189 + k * (w + gap)
        scene(s, kind, a, 221, w, ph)
        rich(s, a, 228 + ph, a + w - 4, 308 + ph, f"[[{name}:]] {t}", 12, INK, gap=.97, accent=lit[1], name="Picture words")
    m = len(c["points"])
    for k, t in enumerate(c["points"]):
        two = lines(t, 13, 700 * U) > 1
        y = (499, 550)[k] if m > 1 else 526
        pin(s, 170, y, 10, k + 2, fill=lit[1], pt=11.5, ring=0, name="Point number")
        rich(s, 188, y - 12, 900, y + (36 if two else 12), t, 13, INK, gap=.93, anchor="t" if two else "m", name="Point")
    pin(s, 170, 594, 10, m + 2, fill=lit[1], pt=11.5, ring=0, name="Point number")
    rich(s, 188, 582, 940, 606, c["partners"][0], 13, INK, True, anchor="m", name="Point")
    q = c["partners"][1]
    g = 14
    w = (750 - g * (len(q) - 1)) / len(q)
    for k, (u, v) in enumerate(q):
        a, b = 188 + k * (w + g), 188 + k * (w + g) + w
        path(s, [(a, 625)] + arc(b - 24, 649, 24, 270, 360, 12) + [(b, 705)], "B4B9BF", 1.0, name="Partner tab")
        ln(s, (a + b) / 2, 646, (a + b) / 2, 697, "B4B9BF", .75, name="Partner divider")
        for i, t in enumerate((u, v)):
            mark(s, a + w * (.25 + .5 * i), 668, t, k * 2 + i * 3, 26, 10 if w < 160 else 11, stack=True, room=(w / 2 - 12, 48))
    ln(s, 963.5, 166, 963.5, 719, "B4B9BF", 1.0, name="Panel divider")
    # the loop
    path(s, [(989, 166)] + arc(1314, 190, 24, 270, 360, 12) + [(1338, 585)], "B4B9BF", 1.0, name="Loop frame")
    rich(s, 988, 188, 1330, 214, c["loop_head"], 14.5, lit[1], True, anchor="m", name="Loop head")
    rich(s, 988, 216, 1323, 292, c["loop_words"], 11.5, INK, gap=.94, name="Loop words")
    C = [(1028, 337), (1151, 337), (1275, 337), (1275, 500), (1151, 500), (1028, 500)]
    line_ = lambda x0, y0, x1, y1: head_end(ln(s, x0, y0, x1, y1, lit[1], 1.75, name="Loop arrow"), "arrow", "med")  # noqa: E731
    line_(1066, 337, 1114, 337), line_(1188, 337, 1237, 337), line_(1275, 410, 1275, 462), line_(1237, 500, 1189, 500), line_(1113, 500, 1066, 500), line_(1028, 463, 1028, 417)
    for (x, y), (icn, t) in zip(C, c["loop"]):
        fade_line(circ(s, x, y, 31, fill="FFFFFF", line=lit[1], lw=3.25, name="Station ring"), [(0, lit[1]), (100, lit[2])], 100)
        ic(s, icn, x, y, 36, lit[0], 1.25)
        if t:
            rich(s, x - 62, y + 36, x + 62, y + 76, t, 11, "14171B", True, "c", gap=.90, name="Station name")
    for k, (x, y) in enumerate(((1212, 337), (1275, 430), (1151, 585), (1028, 445), (1088, 337))):
        pin(s, x, y, 10, k + 1, fill=lit[1], pt=11.5, ring=0, name="Loop number")
    path(s, [(989, 605)] + arc(1314, 629, 24, 270, 360, 12) + [(1338, 719)], "B4B9BF", 1.0, name="Names frame")
    rich(s, 988, 627, 1332, 653, c["small_head"], 14.5, lit[1], True, anchor="m", name="Names head")
    ln(s, 1151, 662, 1151, 713, "B4B9BF", .75, name="Names divider")
    for k, t in enumerate(c["small"]):
        mark(s, (1068, 1240)[k], 688, t, (4, 2)[k], 32, 16, room=(140, 46))


make("photo_row_process_loop", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
