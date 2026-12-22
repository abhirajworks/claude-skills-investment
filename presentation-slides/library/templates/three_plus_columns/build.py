"""Three joined columns with plus discs over one evidence panel: what is changing, told in columns that add up, and under it the proof in numbers.
The one idea: the plus discs sit in the gaps and cut into the frames, so the columns read as one sum. Two looks for the panel below: 'facts' and 'ring'."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "New Road Surfaces can Cut Street Noise and Last Through More Winters", "sub": "A surface with small holes is 5 to 7 dB quieter after two winters, and one of slabs 2 to 3 dB", "no": 65, "icon": "road", "look": "facts", "hue": "teal",
    "report": "City Streets Report [[|]] Month Year", "source": "**Source:** Add source\n**Note:** (1) Washing costs about Rs 40,000 a kilometre each time (2) The people in 212 homes answered a short list of questions",
    "head": "Three surfaces that were tried on busy streets",
    "cols": [("A surface with small holes", ["Air goes down into the holes, so a tyre makes less noise", "Rain runs off through the surface, and less of it sprays up", "Dust fills the holes, so the street has to be washed out each spring and autumn^(1)^"]),
             ("Old tyres in the mix", ["Softer under the wheel, and less cracked by frost", "One kilometre takes up about 1,900 old tyres that would have been burned", "The mix has to be laid hot, so the season is two months shorter"]),
             ("Slabs made in a plant", ["The slabs arrive on a truck and are laid at night", "A broken slab is changed in four hours, while the rest of the street stays open", "Cables and pipes sit in a channel under the slabs, so nobody has to cut the road open to reach them"])],
    "panel": "Quiet surfaces: Results after two winters", "left": "What people hear", "facts": [("5 to 7 dB", "Less noise beside a street\nwith a surface of small holes"), ("2 to 3 dB", "Less noise beside a\nstreet with slabs")], "rise": ("3.5x", "More quiet\nstreets"),
    "steps": [("Trial on four streets, 2023", "The city laid a new surface on four streets and measured the noise by day and by night, with help from the people who live there^(2)^"), ("Rule for all busy streets, 2025", "A street with more than eight thousand cars a day gets a quiet surface when its old one is worn out, and not before, which spreads the cost over fifteen years")],
    "right": "A quiet street is still a rare thing in most parts of the city", "big": ("6%", "Share of streets with a quiet surface"), "box": ("Why it takes so long to change\nthe other streets:", ["A road lasts for fifteen years", "Only one local plant makes slabs"]),
    "side": ("What other cities did\nfirst", ["They began beside schools and hospitals, where people notice a quiet street the most", "They told each street what the work would cost, and let the people choose a surface"])}
ALT = dict(CONTENT, title="Three New Skills Bring More Work to Village Repair Shops", sub="Most of the money still comes from tractors, but the new work is steadier through the winter", no=101, icon="wrench", look="ring", hue="blue", report="Village Business Report [[|]] Month Year",
           source="**Source:** Add source\n**Note:** (1) For farms within 40 kilometres of the shop", head="New skills in the repair shop",
           cols=[("Reading the machine", ["A small plug reads the fault in two minutes, where a mechanic used to search for half a day", "The same plug shows when a belt or a filter will fail, so parts can be ordered before the harvest"]),
                 ("Printing small parts", ["Gears, clips and covers for machines older than twenty years are printed in the shop at night", "A printed part costs a quarter of the old price and is often the stronger one"]),
                 ("Repair in the field", ["A van with a crane, a welder and two hundred common parts drives out to the farm^(1)^", "The farmer loses an hour and not a day, because the machine does not have to be moved"])],
           panel="Tractors keep the lights on in most of the shops", left="Where the money comes from", tag="Rs 86 Bn to 92 Bn", tagtext="All farm repair work in the region,\nand it grows by about **4% a year**", ring=(.58, "Share of\ntractors in\nall sales"),
           shares=[("37%", "Engines, gears and brakes of tractors in daily use"), ("21%", "Yearly checks\nand tyres")], right="What the shops repair most", icons=[("tractor", "Tractors"), ("droplets", "Pumps"), ("zap", "Fences and\nLamps"), ("truck", "Trailers")],
           close="A shop that checks tractors in winter has work for the quiet months, and it is the first one that farmers call when the harvest begins")
STRESS = dict(ALT, sub="Water tools sell best to farms with less than five acres of land", title="Four Columns and Five Marks Test How Much This Page Can Hold", hue="teal", icon="tractor", source="**Source:** Add source",
              cols=[("Drip lines", ["Water goes to the root in small amounts, so little is lost to sun", "Sensors open and close each line"]), ("Solar pumps", ["Lower running cost and no wait for power", "Pumps on wheels that two farms can share"]),
                    ("Soil maps", ["Maps show which part of the field needs water", "The maps are free in most regions"]), ("Better seed", ["Seed that needs less water and gives a steady crop", "New types arrive each year"])],
              head="New tools for water on small farms", panel="Small farms buy most of the new tools", left="Sales of water tools", tag="USD 310 Mn to 340 Mn", tagtext="Sales of water tools to all farms,\nand they grow by **16% a year**", ring=(.71, "Share of small\nfarms in all sales"),
              shares=[("44%", "Drip lines, filters and other parts for fields under five acres"), ("27%", "Pumps and\npanels")], right="What small farms buy", icons=[("droplets", "Drip Lines"), ("sun", "Solar\nPanels"), ("map", "Soil Maps"), ("sprout", "Better Seed"), ("tractor", "Shared\nTractors")],
              close="Small farms feel a dry year first and decide on their own, so a new water tool should be shown to them before anyone else")

NOTES = ("cols: 3 or 4, each (head, points). look 'facts': facts (2), rise, steps (1 or 2), big, box, side. look 'ring': tag, tagtext, ring (share 0 to 1, words), shares (2), icons (3 to 5, each icon and name), close. hue: teal, blue or green.")


def strip_head(g, x, y, w, text):
    g.frame(x, y, w, 33.5, r=18, corners="tr", fill="22303F", name="Panel head")
    g.text(x + 17 + (8 if x > 138 else 0), y, w - 40, 33.5, text, 14, WHITE, anchor="m", name="Panel head words")


def columns(g, cols, y0, y1, lit):
    n, x0, x1, gap = len(cols), 139.5, 1336.5, 9
    cuts = [517.5, 921] if n == 3 else [x0 + (x1 - x0) * i / n for i in range(1, n)]
    xs = [x0] + cuts + [x1]
    for i in range(n):
        a, b = xs[i] + (gap / 2 if i else 0), xs[i + 1] - (gap / 2 if i < n - 1 else 0)
        g.frame(a, y0, b - a, y1 - y0, r=38, corners=" ".join((["tl", "bl"] if i == 0 else []) + (["tr", "br"] if i == n - 1 else [])), line="D6D9DD", lw=2.0, name="Column frame")
    cy = (y0 + y1) / 2
    for x in cuts:
        g.disc(x, cy, 43, fill=WHITE, name="Plus gap"); g.disc(x, cy, 36.5, fill=WHITE, line="D6D9DD", lw=2.0, name="Plus rim"); g.disc(x, cy, 27.8, fill=[(0, "C3C6CB"), (100, "ACB0B6")], name="Plus disc")
        q, t = 14, 4.2
        g.poly([(x - t, cy - q), (x + t, cy - q), (x + t, cy - t), (x + q, cy - t), (x + q, cy + t), (x + t, cy + t), (x + t, cy + q), (x - t, cy + q), (x - t, cy + t), (x - q, cy + t), (x - q, cy - t), (x - t, cy - t)], fill=WHITE, name="Plus mark")
    pt, k = (12, 1) if n == 3 else (11, .8)
    room = lambda i: (xs[i] + (32.5 if i == 0 else 54 * k), xs[i + 1] - xs[i] - (32.5 if i == 0 else 54 * k) - (54 * k if i < n - 1 else 18))  # noqa: E731
    hh = max(g.height("\n".join("- " + p for p in pts), pt, room(i)[1], after=5, ind=18) for i, (h, pts) in enumerate(cols))
    y = max(y0 + 14, cy - (hh + 26) / 2 - 2)                       # the heads stand on one line
    for i, (h, pts) in enumerate(cols):
        a, w = room(i)
        t = "\n".join("- " + p for p in pts)
        g.text(a, y, w + 30, 22, h, 13.5, lit, True, anchor="m", name="Column head")
        g.text(a, y + 26, w, y1 - y - 30, t, pt, "1B1F24", after=5, ind=18, mark_color="1B1F24", name="Column points")


def draw(s, c):
    g = Stage(s)
    H = HUE[c["hue"]]
    lit, facts = H[1], c["look"] == "facts"
    page_tab(g, c, c["icon"], c["no"], "r", sub_color=lit)
    T = lambda x, y, w, h, t, pt=12, col="1B1F24", b=False, al="l", an="t", nm="Words", **kw: g.text(x, y, w, h, t, pt, col, b, al, an, name=nm, **kw)  # noqa: E731
    if facts:
        strip_head(g, 138, 126, 486, c["head"]); columns(g, c["cols"], 171.5, 394, lit)
        panel_open(g, 139, 420, 1338, 727, r=38); strip_head(g, 140, 416, 485, c["panel"])
        T(161, 456, 560, 20, c["left"], 12.5, "14181D", True, an="m", nm="Block head")
        for k, (a, b) in enumerate(c["facts"]):
            x, w = (161, 228) if k == 0 else (409, 211)
            g.rect(x, 484, w, 80, fill="E5E7EA", name="Fact box"); T(x, 492, w, 24, a, 15, lit, True, "c", "m", "Fact number"); T(x + 6, 517, w - 12, 42, b, 12, al="c", nm="Fact words")
        g.disc(668, 525, 19.5, fill=lit, name="Rise disc"); g.icon("arrow-up", 654, 511, 28, WHITE, 3.0)
        T(690, 492, 96, 24, c["rise"][0], 15, lit, True, "c", "m", "Rise number"); T(690, 517, 96, 42, c["rise"][1], 12, al="c", nm="Rise words")
        for k, (a, b) in enumerate(c["steps"]):
            y = 584 + 65 * k
            g.disc(176, y + 30, 14.8, fill=lit, name="Step disc"); T(161, y + 15, 30, 30, str(k + 1), 13, WHITE, True, "c", "m", "Step number")
            T(196, y, 610, 21, a, 13, lit, True, an="m", nm="Step head"); T(196, y + 21, 608, 40, b, 11, gap=.96, nm="Step words")
        g.line(816, 460, 816, 705, "C9CDD2", 1.0, name="Middle rule")
        T(833, 456, 505, 20, c["right"], 12.5, "14181D", True, an="m", nm="Block head")
        g.rect(833, 484, 295, 80, fill="E5E7EA", name="Fact box"); T(833, 499, 295, 24, c["big"][0], 15, lit, True, "c", "m", "Fact number"); T(838, 523, 285, 22, c["big"][1], 12, al="c", nm="Fact words")
        g.rect(833, 572, 295, 133, fill="E5E7EA", name="Reason box"); T(855, 584, 262, 40, c["box"][0], 12, "14181D", True, nm="Reason head", gap=.95)
        T(855, 632, 262, 66, "\n".join("- " + p for p in c["box"][1]), 12, after=6, ind=21, mark_color=lit, nm="Reason points")
        T(1149, 482, 189, 40, c["side"][0], 12.5, lit, True, gap=.92, nm="Side head"); T(1149, 524, 190, 184, "\n".join("- " + p for p in c["side"][1]), 11.5, after=5, ind=18, mark_color=lit, nm="Side points")
        return
    strip_head(g, 138, 138, 486, c["head"]); columns(g, c["cols"], 188, 399, lit)
    panel_open(g, 139, 437, 1338, 727, r=38); strip_head(g, 140, 433.5, 484, c["panel"])
    T(162, 477, 500, 20, c["left"], 12.5, lit, True, an="m", nm="Block head")
    w = max(208, width(c["tag"], 14.5, True) * K + 44)
    shadow(g.pill(163, 509, w, 45, r=11, fill=WHITE, line=lit, lw=2.2, name="Number tag"), 5, 3, 50, 28); T(163, 509, w, 45, c["tag"], 14.5, "4A5058", True, "c", "m", "Tag number")
    T(163 + w + 34, 509, 300, 45, c["tagtext"], 12, an="m", nm="Tag words")
    g.line(162, 580.5, 707, 580.5, lit, 1.0, name="Lit rule")
    donut(g, 212, 656, 50, c["ring"][0], lit, "CBCED2", .38); T(172, 641, 80, 30, f"{c['ring'][0]:.0%}", 15, lit, True, "c", "m", "Ring number"); T(273, 616, 114, 80, c["ring"][1], 12, an="m", nm="Ring words")
    for k, (a, b) in enumerate(c["shares"]):
        x, w = (406, 196) if k == 0 else (635, 90)
        g.line(x - (14 if k == 0 else 22), 614, x - (14 if k == 0 else 22), 687, lit, .9, name="Share rule")
        T(x, 609, w, 26, a, 15, lit, True, an="m", nm="Share number"); T(x, 635, w, 58, b, 12, nm="Share words", gap=.97)
    g.line(731, 475, 731, 705, "C9CDD2", 1.0, name="Middle rule")
    T(747, 477, 560, 20, c["right"], 12.5, lit, True, an="m", nm="Block head")
    n = len(c["icons"])
    for k, (ic, t) in enumerate(c["icons"]):
        x = 1038.5 + (k - (n - 1) / 2) * (140.5 if n <= 4 else 120)
        ring_icon(g, x, 554, 39.5, ic, lit, H[2], lw=4.2, size=1.24, ilw=1.3)
        T(x - 66, 600, 132, 40, t, 12, "14181D", al="c", nm="Icon name", gap=.95)
    g.rect(747, 654, 591, 51, fill=H[3], name="Closing band"); T(767, 654, 556, 51, c["close"], 12, "14181D", an="m", nm="Closing words", gap=.97)


make("three_plus_columns", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
