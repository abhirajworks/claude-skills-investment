"""Market donuts and drivers.
Idea: a market page in three columns. Two rings zoom from the whole market into its main part, a growth chart sits on three
numbered drivers, and three small proofs of headroom fill the last column.
Takes 3 to 6 slices per ring, 3 or 4 columns, 2 or 3 drivers."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    icon="dumbbell", title="Sports Clubs Take Just over Half of the USD 84 Bn Fitness Market", sub="Club chains earn 71% of the USD 44 Bn that clubs take in each year",
    head1="People spent USD 84 Bn on sport\nand fitness in 2024", ring1=dict(center="USD 84 Bn\n(all fitness)", parts=[("Clubs", 52), ("Events", 8), ("Sports goods", 26), ("Online classes", 14)]),
    head2="Chains earn 71% of the money\nthat people spend in clubs", ring2=dict(center="USD 44 Bn\n(clubs)", parts=[("Club\nchains", 71), ("Single clubs", 29)], note="a year\n2024 to 28", grow=(31.2, 45.7, 4)),
    head3="Spending in clubs grows by 9% a year,\nand three things drive it", unit="USD Bn", cols=[("2019", 28), ("2024", 44), ("2028P", 61)], grow=(0, 2, 9),
    drivers=[dict(head="More hours at a desk", text="Office days and long trips by car leave little time to move, so many doctors now send people to a club near their home", icon="monitor>armchair"),
             dict(head="Low fees and long hours", text="Clubs open day and night and charge less than one meal out a month", icon="clock>wallet"),
             dict(head="Older members", text="Classes for people over 60 fill the quiet hours of the morning", icon="users>dumbbell")],
    head4="Few people have joined a club so far,\nand employers have begun to help",
    sub1="Three times fewer people join a club here", gap_label="Share of\npeople (%)", gap=[("Home", 5.1), ("World average", 15.9)], gap_word="lower",
    sub2="Club members over 60 grow the fastest", ages=dict(rows=["Over 60\n(Mn)", "Under 60\n(Mn)"], cols=[("2024", 44, 9), ("2028P", 46, 14)]),
    sub3="Employers and insurers now pay\na larger part of the fee", cover=dict(rows=["Member", "Employer", "Insurer"], cols=[(66, 18, 16), (52, 27, 21)]),
    source="Source: sample data for this template\nNote: P marks a projected year. Replace with the real source and date.", report="Regional Fitness Report  |  Month Year")
ALT = dict(CONTENT, icon="snowflake", title="Fresh Food Brings In Half of the Money in Cold Storage", sub="Shared sites hold 61% of fresh food storage",
           head1="Cold storage earned USD 48 Bn\nin 2024 across all goods", ring1=dict(center="USD 48 Bn\n(all goods)", parts=[("Fresh food", 50), ("Frozen food", 27), ("Drugs", 14), ("Flowers", 5), ("Others", 4)]),
           head2="Shared sites hold 61% of the fresh\nfood storage market", ring2=dict(center="USD 24 Bn\n(fresh food)", parts=[("Shared\nsites", 61), ("Own sites", 27), ("Small depots", 12)], note="a year\n2024 to 28", grow=(14.6, 24.1, 4)),
           head3="Cold storage grows by 13% a year,\nand two things drive it", cols=[("2015", 16), ("2019", 26), ("2024", 48), ("2028P", 79)], grow=(0, 3, 13),
           drivers=[dict(head="Food ordered by phone", text="Fresh orders in large cities need chilled sites that stand close to the customer", icon="smartphone>shopping-cart"),
                    dict(head="Food safety rules", text="Shops must now prove that each load stayed cold on the whole trip", icon="shield-check>truck")],
           head4="Most food still travels warm, so cold\nstorage has a long way to go", sub1="Each person has little cold space at home", gap_label="Litres per\nperson", gap=[("Home", 41), ("World average", 132)],
           sub2="More homes order their food by phone", ages=dict(rows=["By phone\n(Mn homes)", "In shops\n(Mn homes)"], cols=[("2024", 70, 14), ("2028P", 72, 24)]),
           sub3="Shared sites take space from\nsmall open depots", cover=dict(rows=["Shared", "Own", "Open depot"], cols=[(34, 26, 40), (46, 27, 27)]), report="Cold Storage Report  |  Month Year")
STRESS = dict(CONTENT, title="Sports Clubs Take Just over Half of the USD 84 Bn Sport and Fitness Market", ring1=dict(center="USD 84 Bn\n(all fitness)", parts=[("Clubs", 52), ("Sports goods", 16), ("Online classes", 13), ("Events", 8), ("Drinks and snacks", 6), ("Others", 5)]))
NOTES = ("Market donuts and drivers. ring parts: 2 to 6 (name, share), the first is lit and marked by the outer arc. cols: 3 or 4 (year, value). grow: from column, to column, years. The growth rates, the gap multiple and "
         "the change in the older group are worked out from the numbers. drivers: 2 or 3.")
RINGS = [NAVY, TEAL, BLUE, AMBER, "8D9197", CORAL]


def ring(s, cx, cy, q):
    vals = [v for _, v in q["parts"]]
    end = -90 + 360 * vals[0] / sum(vals)
    outer_arc(s, cx, cy, 92, 100, -90, end)
    mids = donut(s, cx, cy, 83, 51, vals, part_tones([z for z, _ in q["parts"]], [NAVY, TEAL, BLUE, AMBER, CORAL, VIOLET]) if len(vals) > 3 else [NAVY, "8DB4DF", "B4B7BB"], rim=None, name="Ring slice")
    txt(s, cx - 50, cy - 30, 100, 60, q["center"], 12.5, INK, True, align="c", anchor="m", name="Ring centre")
    ring_names(s, cx, cy, 90, vals, [t for t, _ in q["parts"]], mids, 11, 6, 109, 86, y0=cy - 114, y1=cy + 110, r_right=101, clamp=(-20, 8))


def draw(s, c):
    tabpage(s, c, c.get("icon", "briefcase-medical"), 6)
    # column 1
    side_panel(s, 139, 138, 397, 587)
    head(s, 140, 138, 387, 54, c["head1"], 13)
    ring(s, 350, 318, c["ring1"])
    head(s, 140, 433, 387, 54, c["head2"], 13)
    q = c["ring2"]
    ring(s, 350, 607, q)
    if q.get("grow"):
        a, b, n = q["grow"]
        dart(s, [(448, 540), (448, 506)], NAVY, 2, name="Growth arrow", kind="arrow")
        tb = txt(s, 460, 503, 82, 58, f"{rate(a, b, n):.0f}% {q['note']}", 11, INK, name="Growth note")
        tb.text_frame.paragraphs[0].runs[0].font.bold = True
    # column 2
    side_panel(s, 549, 138, 388, 587)
    head(s, 550, 138, 387, 54, c["head3"], 13, inset=19)
    txt(s, 569, 201, 200, 20, c["unit"], 12, INK, anchor="m", name="Unit")
    n = len(c["cols"])
    AX = 356
    top = max(v for _, v in c["cols"])
    st = 101 if n < 4 else 82
    x0 = 750 - st * n / 2 + (st - 58) / 2 + 2
    ps = []
    for i, (yr, v) in enumerate(c["cols"]):
        h = 136 * v / top
        x = x0 + st * i
        lit = i == n - 1
        shoulder(s, x, AX, 58, h, lit, r=.32, name=f"Column {yr}")
        txt(s, x, AX - h + 8, 58, 20, v, 12.5, WHITE if lit else INK, True, align="c", anchor="m", name="Column value")
        txt(s, x - 16, AX + 4, 90, 18, yr, 11.5, INK, True, align="c", anchor="m", name="Column year")
        ps.append((x, AX - h))
    seg(s, 569, AX, 931, AX, GREY, 1.0, name="Axis")
    a, b, yrs = c["grow"]
    p, q = ps[0], ps[-1]
    dart(s, [(p[0] + 14, p[1] - 5), (q[0] - 4, q[1] + 1)], NAVY, 1.75, name="Growth arrow", kind="arrow")
    tx, ty = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    txt(s, tx - 108, ty - 36, 104, 20, f"{rate(c['cols'][a][1], c['cols'][b][1], yrs):.0f}% a year", 12, INK, True, align="r", anchor="m", name="Growth rate")
    m = len(c["drivers"])
    ns = [lines_in(d["text"], 12, 248) for d in c["drivers"]]
    hs = [lh(13) + k * lh(12) for k in ns]
    gap = (716 - 388 - sum(hs)) / m
    y = 388 + gap / 2 - 4
    for i, d in enumerate(c["drivers"]):
        pin(s, 585, y - 2, i + 1)
        txt(s, 608, y, 255, lh(13), d["head"], 13, KEY, True, name="Driver head")
        txt(s, 608, y + lh(13), 252, ns[i] * lh(12), d["text"], 12, INK, name="Driver text")
        medal(s, 902, y + hs[i] / 2, 29, d["icon"])
        y += hs[i] + gap
        if i < m - 1:
            seg(s, 608, y - gap / 2, 931, y - gap / 2, FOG, 1.25, name="Driver divider")
    # column 3
    side_panel(s, 950, 138, 388, 587)
    head(s, 951, 138, 387, 54, c["head4"], 13, inset=12)
    txt(s, 952, 201, 384, 20, c["sub1"], 12.5, KEY, True, align="c", anchor="m", name="Proof head")
    (n1, v1), (n2, v2) = c["gap"]
    cy, r2 = 296, 44
    r1 = max(20, r2 * math.sqrt(v1 / v2))
    unit = "%" if "%" in c["gap_label"] else ""
    txt(s, 962, cy - 22, 82, 44, c["gap_label"], 10, INK, True, anchor="m", name="Row name", gap=.95)
    for cx, r, col, t, v, lw in ((1064, r1, NAVY, n1, v1, 4), (1272, r2, "D5E0EE", n2, v2, 6)):
        disc(s, cx, cy, r, line=col, lw=lw, name="Gap ring")
        txt(s, cx - 60, cy - r - 25, 120, 18, t, 11.5, INK, True, align="c", anchor="m", name="Gap name")
        txt(s, cx - 34, cy - 11, 68, 22, f"{v}{unit}", 12, INK, True, align="c", anchor="m", name="Gap value")
    dart(s, [(1272 - r2 - 8, cy), (1064 + r1 + 8, cy)], INK, 1.0, "dash", name="Gap arrow", kind="arrow")
    mx = (1272 - r2 + 1064 + r1) / 2
    txt(s, mx - 50, cy - 20, 100, 18, f"{int(v2 / v1)}x+", 11.5, INK, True, align="c", anchor="m", name="Gap multiple")
    txt(s, mx - 50, cy + 2, 100, 18, c["gap_word"], 11.5, INK, True, align="c", anchor="m", name="Gap word")
    seg(s, 962, 356, 1337, 356, SILVER, 1.0, name="Proof divider")
    txt(s, 952, 364, 384, 20, c["sub2"], 12.5, KEY, True, align="c", anchor="m", name="Proof head")
    A = c["ages"]
    k = 104 / max(p_ + q_ for _, p_, q_ in A["cols"])
    base, xs = 508, (1084, 1268)
    tops = []
    for x, (yr, p_, q_) in zip(xs, A["cols"]):
        box(s, x, base - p_ * k, 69, p_ * k, fill="6E8FBB", name="Younger group")
        box(s, x, base - (p_ + q_) * k, 69, q_ * k, fill=NAVY, name="Older group")
        txt(s, x, base - p_ * k, 69, p_ * k, p_, 12, WHITE, True, align="c", anchor="m", name="Younger value")
        txt(s, x, base - (p_ + q_) * k - 18, 69, 18, q_, 12, INK, True, align="c", anchor="m", name="Older value")
        txt(s, x - 10, base + 2, 89, 18, yr, 11.5, INK, True, align="c", anchor="m", name="Year")
        tops.append((base - p_ * k, base - (p_ + q_) * k))
    seg(s, 1084, base, 1337, base, GREY, 1.0, name="Axis")
    seg(s, 1153, tops[0][0], 1268, tops[1][0], NAVY, 1.0, dash="dash", name="Link")
    g = (A["cols"][1][2] / A["cols"][0][2] - 1) * 100
    txt(s, 1153, min(tops[0][0], tops[1][0]) - 21, 115, 18, f"+{g:.0f}%", 11.5, INK, True, align="c", anchor="m", name="Older group change")
    txt(s, 962, (tops[0][0] + tops[0][1]) / 2 - 12, 118, 36, A["rows"][0], 10.5, INK, True, name="Row name", gap=.92)
    txt(s, 962, base - A["cols"][0][1] * k / 2 - 6, 118, 36, A["rows"][1], 10.5, INK, True, name="Row name", gap=.92)
    seg(s, 962, 531, 1337, 531, SILVER, 1.0, name="Proof divider")
    txt(s, 952, 537, 384, 44, c["sub3"], 12.5, KEY, True, align="c", anchor="m", name="Proof head", gap=.95)
    C = c["cover"]
    base, H = 706, 118
    fills = [NAVY, "6E8FBB", "9DB9DC"]
    ys = []
    for x, col in zip(xs, C["cols"]):
        y, tot, cut = base, float(sum(col)), []
        for j in range(len(col) - 1, -1, -1):
            h = H * col[j] / tot
            y -= h
            if j == 0:
                shoulder(s, x, y + h, 69, h, fill=fills[0], r=.24, name="Cover part")
            else:
                box(s, x, y, 69, h, fill=fills[j % 3], name="Cover part")
            txt(s, x, y, 69, h, f"{col[j]}%", 12, on(fills[j % 3]), True, align="c", anchor="m", name="Cover value")
            cut.append((y, y + h / 2))
        ys.append(list(reversed(cut)))
    seg(s, 1084, base, 1337, base, GREY, 1.0, name="Axis")
    seg(s, 1156, base - H, 1268, base - H, NAVY, 1.0, dash="dash", name="Link")
    seg(s, 1156, ys[0][1][0], 1266, ys[1][1][0], NAVY, 1.0, dash="dash", name="Link")
    for t, (_, m_) in zip(C["rows"], ys[0]):
        txt(s, 962, m_ - 10, 118, 20, t, 10.5, INK, True, anchor="m", name="Row name")


make("market_donuts_drivers", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
