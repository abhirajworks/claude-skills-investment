"""Value chain with loops: a stack of layers, each with a name, what it does and who does it. Two layers are framed as the
heart, and numbered loops run from them up to the layers they feed. The one idea: the loops carry the logic, so the number on a
loop is explained by the note with the same number. Below: one worked example as a chain, then partnerships. Takes 4 to 6 layers."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

N3 = lambda *a: [(t, k) for t, k in a]  # noqa: E731
CONTENT = {
    "title": "Cold storage | The step that keeps fruit fresh for nine days", "sub": "Fruit loses a third of its price on a warm road, and a cold store on the way saves most of it",
    "no": 14, "report": "Food Logistics  |  From Field to Table", "source": "Source: (1) A weekly box that families order by phone | # From the field at the foot to the table at the top",
    "axis": "Way to the table^#^",
    "layers": [
        {"name": "Shops", "icon": "store", "text": "Sell most fruit within two days and order again at night", "who": N3(("Shop A", 1), ("Shop B", 4), ("Shop C", 11))},
        {"name": "Order software", "icon": "monitor-smartphone", "text": "__One list by nine:__ All shops order on one page", "who": N3(("Tool A", 7), ("Tool B", 10), ("Tool C", 0))},
        {"name": "Transport operators", "icon": "truck", "text": "Drive full loads at night, when the roads are cool", "who": N3(("Fleet A", 5), ("Fleet B", 3), ("Fleet C", 8))},
        {"name": "Cold stores", "icon": "warehouse", "text": "Hold the fruit at four degrees for up to nine days, and pack each order before the trucks leave at midnight", "who": N3(("Store A", 6), ("Store B", 9), ("Store C", 2))},
        {"name": "Growers", "icon": "sprout", "text": "Pick at dawn and deliver before noon. Most of them own less than five hectares of land", "who": N3(("Farm A", 8), ("Farm B", 11), ("Farm C", 4))}],
    "heart": [2, 3],
    "loops": [{"to": 1, "note": "Stores tell the software what can leave tonight"}, {"to": 0, "note": "Urgent orders go straight to the door of the shop"}],
    "chain": [{"kind": "logo", "k": 8, "logo": "Farm A", "name": "Hill farm"}, {"kind": "block", "name": "Cooling units"},
              {"kind": "pair", "k": 6, "logo": "Store A", "k2": 5, "logo2": "Fleet A", "name": "Store and fleet"}, {"kind": "tile", "icon": "chart-line", "name": "Order forecast"}, {"kind": "app", "icon": "shopping-basket", "name": "Family box^(1)^"}],
    "link_icon": "zap",
    "side": "Yearly deals\nkeep all of the\ntrucks full",
    "pairs": [{"a": ("Tool A", 7), "b": ("Store B", 9), "c": ("Plan 26", 1), "text": "One planting plan for all growers, so the store is never empty in the spring"},
              {"a": ("Fleet C", 8), "b": ("Farm C", 4), "c": ("Route 9", 5), "text": "Trucks that bring fruit to town carry seed and empty boxes back to the farms"}]}
ALT = dict(CONTENT, axis="Way to the lane^#^", title="Public pools | Six layers from the water to the swimmer", sub="The booking page and the teachers sit in the middle and decide how full every lane is", layers=[
        {"name": "Swimmers", "icon": "users-round", "text": "Pay for one visit, for ten visits or for the full year", "who": N3(("Card A", 1), ("Card B", 4), ("Card C", 11))},
        {"name": "Clubs", "icon": "trophy", "text": "Rent lanes in the evening and bring their own coach", "who": N3(("Club A", 7), ("Club B", 10), ("Club C", 0))},
        {"name": "Schools", "icon": "school", "text": "Fill the quiet mornings from Monday to Thursday", "who": N3(("Class A", 5), ("Class B", 3), ("Class C", 8))},
        {"name": "Booking page", "icon": "monitor", "text": "Shows every free lane and takes the payment", "who": N3(("Tool A", 6), ("Tool B", 9), ("Tool C", 2))},
        {"name": "Teachers", "icon": "graduation-cap", "text": "Run 160 lessons a week in four pools", "who": N3(("Staff A", 8), ("Staff B", 11), ("Staff C", 4))},
        {"name": "Water and heat", "icon": "waves", "text": "The largest cost. A cover at night saves a fifth of the gas", "who": N3(("Heat A", 6), ("Heat B", 1), ("Heat C", 5))}],
        heart=[3, 4], loops=[{"to": 2, "note": "Teachers follow the class from the school to the pool"}, {"to": 1, "note": "Clubs see free lanes one month ahead"}, {"to": 0, "note": "A lane that nobody books by noon is sold at half price"}],
        chain=[{"kind": "logo", "k": 8, "logo": "Staff A", "name": "First lesson"}, {"kind": "tile", "icon": "calendar-check", "name": "Course of ten"},
               {"kind": "pair", "k": 5, "logo": "Class A", "k2": 7, "logo2": "Club A", "name": "Class and club"}, {"kind": "app", "icon": "waves", "name": "Year card"}],
        side="Two shared deals touch several lanes", pairs=[
            {"a": ("Class A", 5), "b": ("Staff B", 11), "c": ("Lane 4", 1), "text": "Four lanes are kept for schools until noon, and the town pays for the bus"},
            {"a": ("Club B", 10), "b": ("Heat A", 6), "c": ("Night 10", 5), "text": "The clubs close the pool cover at ten and get a lower rent in return"}], report="Public Pools  |  How One Lane Gets Filled", source="Source: add source | # From the water at the foot to the swimmer at the top")
STRESS = dict(CONTENT, layers=[
        {"name": "Shops and kitchens", "icon": "store", "text": "Shops, hotels and school kitchens sell or cook most fruit within two days and order again at night", "who": N3(("Shop A", 1), ("Shop B", 4), ("Shop C", 11))},
        {"name": "Transport operators", "icon": "truck", "text": "Drive full loads at night, when the roads are cool, and note the heat inside the truck every ten minutes", "who": N3(("Fleet A", 5), ("Fleet B", 3), ("Fleet C", 8))},
        {"name": "Regional cold stores", "icon": "warehouse", "text": "Hold the fruit at four degrees for up to nine days, and pack each order before the trucks leave at midnight", "who": N3(("Store A", 6), ("Store B", 9), ("Store C", 2))},
        {"name": "Growers", "icon": "sprout", "text": "Pick at dawn and deliver before noon. Most of them own less than five hectares of land", "who": N3(("Farm A", 8), ("Farm B", 11), ("Farm C", 4))}],
        heart=[2, 2], loops=[{"to": 1, "note": "Stores tell the drivers which loads are packed and can leave tonight"}, {"to": 0, "note": "Urgent orders skip the round trip and go straight to the door of the shop"}],
        pairs=CONTENT["pairs"] + [{"a": ("Shop A", 1), "b": ("Tool A", 7), "c": ("Order 1", 2), "text": "Shops that order before six in the evening pay a tenth less for the delivery"}])

NOTES = ("Layers: 4 to 6, first is the top. heart: first and last layer of the framed pair. Loops: 1 to 3, listed from the nearest layer up. "
         "Chain nodes: 3 to 5 (kinds logo, pair, block, tile, app). Partnership rows: 2 or 3. Layer words: up to 2 lines of about 65 letters. A name with no words shows only its mark.")

FADE = [(0, "0B2A4A"), (45, "1F5490"), (100, "5F9BD9")]
EDGE = "9DB9DA"


def badge(g, cx, cy, t):
    g.disc(cx, cy, 11.5, fill=WHITE, line=TEAL, lw=1.4, name="Loop number ring")
    g.text(cx - 12, cy - 11, 24, 21, t, 12.5, TEAL, True, "c", "m", name="Loop number")


def draw(s, c):
    g = Stage(s)
    page_glow(g, c, c["no"])
    Ls = c["layers"]
    n = len(Ls)
    pitch = {4: 80, 5: 66.3, 6: 55}[n]
    h = {4: 62, 5: 53, 6: 44}[n]
    Y = [134 + i * pitch for i in range(n)]
    foot = Y[-1] + h
    # the axis
    ax = g.poly([(66, 440), (66, 147), (62.5, 147), (68, 135.5), (73.5, 147), (70, 147), (70, 440)],
                fill=[(0, "1F5490"), (35, "5F8FC9", 90), (100, "C9DAF0", 0)], ang=90, name="Axis arrow")
    g.text(43, 217, 23, 200, c["axis"], 13.5, "1F5490", align="c", anchor="m", up=True, name="Axis words")
    for i, q in enumerate(Ls):
        y = Y[i]
        g.rect(99, y, 264, h, fill=FADE, ang=12, name="Layer name block")
        z = min(34, h - 14)
        g.icon(q["icon"], 124 - z / 2, y + h / 2 - z / 2, z, WHITE, 1.2)
        g.text(152, y, 206, h - 1, q["name"], 15, WHITE, anchor="m", font=LIGHT, name="Layer name")
        g.rect(783, y, 211, h, fill=[(0, "F3F7FD"), (100, "D3E0F3")], ang=0, name="Layer names block")
        g.rect(363, y, 420, h, fill=WHITE, line=EDGE, lw=1.1, name="Layer words block")
        t = q["text"]
        tb = g.text(371, y + 2, 405, h - 4, t.replace("__", ""), 11.5, INK, anchor="m", name="Layer words")
        if "__" in t:                                # the lead words are underlined
            a = t.split("__")[1]
            r = tb.text_frame.paragraphs[0].runs[0]
            rest = r.text[len(a):]
            r.text, r.font.underline = a, True
            q2 = tb.text_frame.paragraphs[0].add_run()
            q2.text = rest
            q2.font.size, q2.font.name = r.font.size, r.font.name
            q2.font.color.rgb = r.font.color.rgb
        w3 = 205 / len(q["who"])
        for j, (nm, k) in enumerate(q["who"]):
            if nm:
                g.logo(786 + j * w3 + 1, y + 4, w3 - 2, h - 8, nm, k, pt=10, stack=True, ms=min(24, h * .46), caps=False)
            else:
                m = min(30, h * .6)
                g._mark(786 + j * w3 + (w3 - m) / 2, y + (h - m) / 2, m, k, NAVY, SKY)
    # the framed heart
    a, b = c["heart"]
    y0, y1 = Y[a] - 5.5, Y[b] + h + 5
    g.rect(92.5, y0, 907.5, y1 - y0, line=TEAL, lw=1.6, dash="sysDash", name="Heart frame")
    ym = (y0 + y1) / 2 + (0 if a != b else 0)
    m = len(c["loops"])
    for k, q in enumerate(c["loops"]):
        x = 1034 + 24 * k
        yt = Y[q["to"]] + (h * .70 if k == 0 and m > 1 else h / 2)
        g.poly([(1000, ym), (x, ym), (x, yt), (1001, yt)], close=False, line="1F5490", lw=.75, name=f"Loop {k + 1}")
        g.tri(1001, yt, 5.6, 180, "1F5490", name="Loop head")
        badge(g, x, min(yt + (24 if k == 0 else 32), ym - 20), str(k + 1))
    # the notes, top one belongs to the longest loop
    nh = 76 if m < 3 else 70
    st = 105 if m < 3 else 92
    y0 = 163 if m < 3 else 148
    for k, q in enumerate(reversed(c["loops"])):
        y = y0 + k * st
        g.pill(1110, y, 251, nh, r=15, fill=WHITE, alpha=88, line=EDGE, lw=1.35, dash="dash", name="Loop note frame")
        g.text(1122, y + 2, 227, nh - 4, q["note"], 12.5, "1F5490", align="c", anchor="m", name="Loop note")
        badge(g, 1111, y + 3, str(m - k))
    # one worked example
    g.rect(38, 487, 1323, 77, line=EDGE, lw=1.35, dash="dash", name="Example frame")
    C = c["chain"]
    k = len(C)
    xs = [108 + (1292 - 108) * i / (k - 1) for i in range(k)]

    def half_w(q):                                    # half the real width of each picture, so the links leave equal gaps
        if q["kind"] == "logo":
            return g.plate_w(q["logo"], q["k"], 15, 34) / 2
        if q["kind"] == "pair":
            return max(g.plate_w(q["logo"], q["k"], 11.5, 22), g.plate_w(q["logo2"], q["k2"], 11.5, 22)) + 7
        return {"block": 27, "tile": 42, "app": 20.5}[q["kind"]]
    half = [half_w(q) for q in C]
    for i, (x, q) in enumerate(zip(xs, C)):
        kd = q["kind"]
        if kd == "logo":
            g.logo(x - 62, 500, 124, 38, q["logo"], q["k"], pt=15, ms=34, caps=False)
        elif kd == "pair":
            g.logo(x - 87, 504, 80, 30, q["logo"], q["k"], pt=11.5, ms=22, caps=False, align="r")
            g.line(x, 508, x, 531, SILVER, 1.0, name="Pair rule")
            g.logo(x + 7, 504, 80, 30, q["logo2"], q["k2"], pt=11.5, ms=22, caps=False, align="l")
        elif kd == "block":
            I = Iso(s, x / K, 4.935, .102, edge="6E8DAE")
            I.box(-1.6, -1.1, -.9, 3.2, 2.2, .55, "1B2C40", name="Unit")
            for j in range(5):
                I.box(-1.45 + j * .62, -1.0, -.35, .40, 2.0, .75, "30475F", name="Unit fin")
        elif kd == "tile":
            g.rect(x - 42, 497, 84, 43, fill=[(0, "071C33"), (100, "1F5490")], ang=20, name="Example tile")
            g.icon(q["icon"], x - 34, 502, 32, "BFD6F0", 1.1)
            g.multi([[(x + 6, 507 + j * 7), (x + 34 - (j % 3) * 7, 507 + j * 7)] for j in range(4)], close=False, line="7FB0E6", lw=1.5, name="Tile lines")
        else:
            g.pill(x - 20.5, 499, 41, 41, r=10, fill=[(0, "2F6FB3"), (60, "8FAED2"), (100, "DCE8F6")], ang=90, name="Example app")
            g.icon(q["icon"], x - 13, 506.5, 26, WHITE, 1.4)
        g.text(x - 80, 543, 160, 18, q["name"], 11, MID, align="c", anchor="m", name="Example name", font=FONT)
        if i < k - 1:
            xa, xb = x + half[i] + 20, xs[i + 1] - half[i + 1] - 20
            sh = g.line(xa, 519, xb - 6, 519, "2B3138", .9, dash="lgDashDot", name="Example link")
            g.tri(xb - 5, 519, 6, 0, "2B3138", name="Example link head")
            xm = (xa + xb) / 2
            g.disc(xm, 518.5, 13.5, fill="F4F8FD", line="20262D", lw=2.2, name="Link mark ring")
            g.icon(c["link_icon"], xm - 9, 509.5, 18, "20262D", 1.5)
    # partnerships
    R = c["pairs"]
    m = len(R)
    top, bot = 586, 680
    if m == 3:
        top, bot = 578, 706
    g.text(38, top, 134, bot - top, c["side"], 14, TEAL, font=FONT, gap=.94, anchor="m", name="Side words")
    g.rect(194, top, 1167, bot - top, fill=[(0, "E9F0FA"), (100, "EFF4FB")], ang=0, name="Partnership panel")
    rh = (bot - top - 11 - 5 * (m - 1)) / m
    for i, q in enumerate(R):
        y = top + 5.5 + i * (rh + 5)
        g.rect(200, y, 154, rh, fill=WHITE, name="Partner cell")
        ink = [18 + width(t, 10, k % 3 != 1) * K for t, k in (q["a"], q["b"])]     # the mark, the gap and the name as they are drawn
        gap = min(5, (154 - 12 - sum(ink) - 15) / 2)
        xa = 200 + (154 - sum(ink) - 15 - 2 * gap) / 2                             # the pair sits in the middle of its cell
        xb = xa + ink[0] + 15 + 2 * gap
        g.logo(xa, y + 2, ink[0] * 1.05 + 4, rh - 4, *q["a"], pt=10, ms=13, caps=False, align="l")
        g.icon("handshake", xa + ink[0] + gap, y + rh / 2 - 7.5, 15, "3A4654", .9)
        g.logo(xb, y + 2, ink[1] * 1.05 + 4, rh - 4, *q["b"], pt=10, ms=13, caps=False, align="l")
        g.rect(361, y, 84.5, rh, fill=WHITE, name="Product cell")
        w1 = 22 + width(q["c"][0], 10, q["c"][1] % 3 != 1) * K
        g.logo(361 + (84.5 - w1) / 2, y + 2, w1 * 1.05 + 4, rh - 4, q["c"][0], q["c"][1], pt=10, ms=17, caps=False, align="l")
        ym = y + rh / 2
        g.poly([(456, ym - 13), (462, ym - 13), (471, ym), (462, ym + 13), (456, ym + 13)], fill=[(0, "D9E5F5"), (100, "1F5490")], ang=0, name="Row pointer")
        g.rect(479, y, 876, rh, fill=WHITE, name="Partnership cell")
        g.text(490, y, 856, rh, q["text"], 12, INK, anchor="m", name="Partnership words")


make("value_chain_loops", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
