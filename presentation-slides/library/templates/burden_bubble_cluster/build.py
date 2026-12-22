"""Burden bubble cluster.
Idea: the size of a problem as loose circles, each one's area true to its number, beside the countries that carry it and the
causes behind it. Three icon lines under each chart say what follows. Takes 3 to 6 circles, 3 to 5 countries, 3 to 6 causes."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Homes Throw Away More Food Than Farms, Shops or Restaurants", sub="The home market is third, with 58 Mn tonnes a year", icon="trash-2", no=61,
    head1="700+ Mn tonnes of food are thrown away", unit1="Food thrown away in a year (Mn tonnes)", bubbles=[("In homes", 296), ("On farms", 218), ("In transport", 87), ("In shops", 64), ("In restaurants", 51)],
    head2="Food thrown away by country", unit2="Food thrown away in a year (Mn tonnes)", cols=[("CA", 92), ("CB", 71), ("HM", 58), ("CC", 23)], lit="HM",
    points2=[dict(icon="building-2>trash-2", text="**Homes in cities** throw away twice as much as homes in villages, where animals eat the scraps"),
             dict(icon="clipboard-list", text="**19% less** waste in homes that plan their meals for the week, and the gap has grown since 2012"),
             dict(icon="truck>thermometer", text="**Long trips** without cooling spoil one load in nine, above all meat, fish and fresh milk")],
    head3="Why shops throw food away", unit3="Main reasons in shops (%)", causes=[("Too much\nordered", 28), ("Old dates", 21), ("Others", 18), ("Broken\ncooling", 14), ("Damage", 19)],
    points3=[dict(icon="store>clock", text="**Small shops** lose the most\n(41% of the total)"), dict(icon="badge-percent", text="**A lower price** in the last two days saves **six items in ten**"),
             dict(icon="hand-heart", text="**Food banks** collect what is left each evening, so shops pay less for waste")],
    source="Source: sample data for this template\nNote: Data as of 2024. {codes}. Replace with the real source and date.", report="Regional Food Waste Report  |  Month Year")
ALT = dict(CONTENT, title="Leaks and Old Pipes Leave Many Homes without Safe Water", sub="More homes lack safe water in the home market than in Country A or Country B", icon="glass-water", head1="600+ Mn homes lack a safe supply", unit1="Homes by type of gap (Mn)", bubbles=[("No supply", 288), ("Few hours a day", 214), ("Poor quality", 131)],
           head2="Homes with no safe supply by country", unit2="Number of homes (Mn)", cols=[("HM", 94), ("CA", 71), ("CB", 33)], points2=[dict(icon="building-2>droplets", text="**Fast growing towns** add new homes years before the pipes arrive"), dict(icon="truck>droplets", text="**One home in five** buys water from a truck each week")],
           head3="Why the water does not arrive", unit3="Main causes (%)", causes=[("Leaks", 41), ("Old pipes", 33), ("Low rain", 26)], points3=[dict(icon="wrench>droplets", text="**Leaks** take more water than all new plants add"), dict(icon="gauge", text="**Meters** cut the loss by a third in the first year")], report="Regional Water Report  |  Month Year")
STRESS = dict(CONTENT, bubbles=CONTENT["bubbles"] + [("Not known", 39)], cols=[("CA", 92), ("CB", 71), ("HM", 58), ("CC", 23), ("CD", 14)], causes=[("Too much\nordered", 26), ("Old dates", 20), ("Others", 15), ("Broken\ncooling", 13), ("Wrong\nlabel", 9), ("Damage", 17)])
NOTES = ("Burden bubble cluster. bubbles: 3 to 6 (name, value), largest first, the area of each circle follows its value. cols: 3 to 5 (code, value). causes: 3 to 6 (name, share), they add to 100. points2, points3: 2 or 3 icon lines with **marked** words.")
# where the circles sit, largest first: middle x and y as shares of the panel, and which side gives way
SPOTS = {3: [(.695, .25), (.50, .765), (.205, .44)], 4: [(.70, .25), (.32, .77), (.27, .28), (.80, .70)], 5: [(.70, .23), (.32, .78), (.33, .445), (.80, .69), (.19, .15)],
         6: [(.70, .22), (.31, .79), (.33, .445), (.80, .57), (.18, .15), (.81, .82)]}
FILLS = [BLUE, "8DB4DF", NAVY, TEAL, "A9AEB5", "7C8794"]
CAUSE = [HUE["teal"][2], TEAL, "BCC2CA", "C9E7E3", "A3D7D0", "4DAA9F"]           # the causes explain the teal circle


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"])
    for x, w, t, u, i in ((139, 390, c["head1"], c["unit1"], 21), (542, 391, c["head2"], c["unit2"], 21), (949, 390, c["head3"], c["unit3"], 21)):
        side_panel(s, x, 138, w, 589)
        dhead(s, x + 1, 138, w - 1, t, inset=i)
        unit_line(s, x + 22, 168, u, 340)
    B = c["bubbles"]
    top = max(v for _, v in B)
    R = 97
    for (t, v), (fx, fy), col in zip(B, SPOTS[len(B)], FILLS):
        r = R * math.sqrt(v / top)
        cx, cy = 146 + 378 * fx, 178 + 530 * fy
        cx = min(cx, 520 - r)
        disc(s, cx, cy, r, fill=col, name=f"Circle {t}")
        txt(s, cx - r, cy - 16, 2 * r, 30, num(v), 17 if r > 45 else 14, on(col), True, align="c", anchor="m", name="Circle value")
        txt(s, cx - 80, cy + r + 2, 160, 19, t, 11.5, INK, align="c", anchor="m", name="Circle name")
    # countries
    C = c["cols"]
    n = len(C)
    AX, x0, x1 = 401, 582, 911
    w = 58
    st = (x1 - x0 - w) / (n - 1)
    k = 176 / max(v for _, v in C)
    seg(s, 559, AX, 932, AX, "8E9298", .75, name="Axis")
    for i, (t, v) in enumerate(C):
        x, h = x0 + st * i, v * k
        lit = t == c["lit"]
        shoulder(s, x, AX, w, h, fill=BLUEBAR if lit else GREYBAR, r=.36, name=f"Column {t}")
        inside = h > 34
        txt(s, x - 10, AX - h + 10 if inside else AX - h - 20, w + 20, 18, num(v), 12, WHITE if lit else SLATE, True, align="c", anchor="m", name="Column value")
        flag_disc(s, x + w / 2, AX + 26, 19, t, MID if lit else TONES_FLAG[(i + 1) % 9])
        if i and (C[i - 1][1] / v > 2.2 or (i > 1 and v < .4 * C[0][1])):
            bx = x - (st - w) / 2
            for d in (-2.5, 2.5):
                seg(s, bx + d - 3, AX + 7, bx + d + 3, AX - 7, "6A7079", .9, name="Break mark")
    P = c["points2"]
    medal_rows(s, 578, 458, 332, 716, P, 33, 12, tx=77, weight=1.0)
    # causes
    ring_lead(s, 1145, 313, 104, 61, c["causes"], CAUSE[:len(c["causes"])], 1033, 1273, "in", 11.5, y0=200, y1=426)
    medal_rows(s, 985, 440, 352, 716, c["points3"], 33, 12, tx=80, weight=1.0, hue="teal", lit=HUE["teal"][1])
    if abs(sum(v for _, v in c["causes"]) - 100) > .5:
        from avkit import WARN
        WARN.append("DATA: the causes do not add up to 100")


make("burden_bubble_cluster", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
