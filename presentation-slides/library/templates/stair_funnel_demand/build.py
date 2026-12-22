"""Stair funnel demand build: a funnel whose left side steps in like a stair and whose right side is one straight slant.
One idea: every step of the funnel is a row (or two) of the sum beside it, so the shape narrows as the number narrows.
Takes 5 to 8 steps with 1 or 2 rows each, two year columns, 3 to 6 side notes."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

R = lambda label, a, b, pa=None, pb=None, grow=None, bold=False: dict(label=label, a=a, b=b, pa=pa, pb=pb, grow=grow, bold=bold)
CONTENT = {
    "title": "Demand for electric vans builds up from the parcel count",
    "sub": "The market for vans and service is set to reach $212m by FY29, with 3,886 vans bought in that year",
    "tag": "Own market model", "icon": "truck", "no": 24,
    "source": "Source: Post office records, fleet survey, own research", "report": "Report name  |  Month Year",
    "cols": ["FY25", "FY29P"], "notes_head": "Reasons",
    "steps": [
        (("package", "map-pin"), [R("Parcels sent a year (m)", "3,200", "4,410", grow="8%")]),
        (("building-2", "map-pin"), [R("Parcels to town addresses (m)", "1,984", "2,822", .62, .64), R("Parcels on short routes (m)", "893", "1,411", .45, .50, bold=True)]),
        ("truck", [R("Parcels in the carrier's vans (m)", "625", "1,016", .70, .72)]),
        (("route", "clock"), [R("Vans needed on these routes", "22.3K", "36.3K"), R("Vans with a charger at the depot", "12.3K", "27.2K", .55, .75)]),
        ("refresh-cw", [R("Working life of a van (years)", "7", "7"), R("Vans bought a year", "1,757", "3,886", grow="22%", bold=True)]),
        ("hand-coins", [R("Average price of a van", "$46K", "$42K"), R("Van sales ($m)", "81", "163", bold=True)]),
        (("wrench", "star"), [R("Service on top of the price", "25%", "30%"), R("Vans and service ($m)", "101", "212", grow="20%", bold=True)])],
    "notes": [(0, 1, "Homes order **small parcels more often,** and town depots make routes **shorter**"),
              (2, 2, "Carriers take routes back from **small partner firms**"),
              (3, 3, "One van carries 28K parcels a year, and depots add **chargers for the night**"),
              (4, 5, "Vans are **replaced after seven years,** and larger factories bring the **price down**"),
              (6, 6, "**Battery checks** and software come with most vans")]}
ALT = dict(CONTENT, title="Five steps take the shop count down to the served market", sub="The served market grows to $266m by FY29", tag="Market model", icon="store", no=31, source="Source: Shop register, software survey. Sample figures.",
           steps=[("store", [R("Total shops (K)", "1,200", "1,260", grow="1%")]),
                  ("scan-barcode", [R("Shops with a card reader (K)", "480", "630", .40, .50)]),
                  ("users", [R("Shops with over 5 staff (K)", "96", "139", .20, .22), R("Shops that pay for software (K)", "48", "83", .50, .60, bold=True)]),
                  ("receipt", [R("Average yearly fee", "$3,000", "$3,200")]),
                  ("chart-no-axes-combined", [R("Software spend ($m)", "144", "266", grow="17%", bold=True)])],
           notes=[(0, 1, "Card readers now reach **half of all shops**"), (2, 2, "Larger shops need **stock and staff tools**, so more of them pay"),
                  (3, 4, "Fees rise slowly as **payroll and tax tools** are added")])
STRESS = dict(CONTENT, source="Source: Travel survey, ticket sales, own research", title="Eight steps lead from all working adults to the income of night buses", sub="Night bus income is set to reach $98m by FY29, with 39 million bus trips in that year", icon="bus", steps=[
    ("users", [R("Working adults (m)", "52.0", "54.6", grow="1%")]),
    ("map-pin", [R("Adults living in larger towns (m)", "23.4", "26.2", .45, .48), R("Adults with a long trip to work (m)", "9.4", "11.0", .40, .42, bold=True)]),
    ("clock", [R("Adults who travel after eight (m)", "1.4", "2.0", .15, .18)]),
    ("refresh-cw", [R("Night trips per adult each year", "60", "66"), R("Night trips a year (m)", "84", "131", grow="12%", bold=True)]),
    ("bus", [R("Trips by bus and not by car (m)", "21", "39", .25, .30)]),
    ("hand-coins", [R("Average fare for a night trip", "$2.40", "$2.60"), R("Fares paid ($m)", "51", "102", bold=True)]),
    ("badge-percent", [R("Fares kept by the operator ($m)", "40", "82", .80, .80)]),
    ("chart-no-axes-combined", [R("Town support on top of fares", "30%", "20%"), R("Night bus income ($m)", "53", "98", grow="17%", bold=True)])],
    notes=[(0, 0, "The number of adults grows **very slowly**"), (1, 1, "Trips take **longer** as towns spread out"), (2, 2, "Shops and clinics now **close later**"),
           (3, 4, "More night staff work **five shifts a week,** and car parks cost more"), (5, 6, "Fares rise by **twenty cents** in four years"), (7, 7, "Support falls as **buses fill up**")])
NOTES = "5 to 8 funnel steps, 1 or 2 rows each. Labels up to 34 letters, values up to 6. A share draws a small pie, a growth rate draws an arrow. 3 to 6 side notes: the first two numbers say which steps a note covers."

X0, Y0, Y1, XT, XB = 144, 179, 672, 559, 384           # left edge, top, foot, right edge at the top and at the foot
edge = lambda y: XT + (XB - XT) * (y - Y0) / (Y1 - Y0)


def ramp(t):
    a, b, c = "184B82", "4480C0", "A9C5E5"
    return mix(a, b, t * 2) if t < .5 else mix(b, c, t * 2 - 1)


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"], c["tag"])
    st, n = c["steps"], len(c["steps"])
    H = (Y1 - Y0) / n
    open_panel(s, 139 * U, 138 * U, 1199 * U, 589 * U, color="BFC2C6", lw=2.25, r=36 * U)
    cols = ((830, 982, "E4E6E9", c["cols"][0]), (1029, 1172, "DCE7F4", c["cols"][1]))
    for x0, x1, f, t in cols:
        pol(s, corner(x0, 138, x1, Y1, 27, "tl tr"), fill=f, name="Year column")
        rich(s, x0, 152, x1, 178, t, 14.5, "14171B", True, "c", "m", name="Year head")
    for k, (name, rows_) in enumerate(st):
        y, x = Y0 + k * H, X0 + k * 173.5 / (n - 1)
        pol(s, [(x, y), (edge(y), y), (edge(y + H), y + H), *arc(x + 36, y + H - 36, 36, 90, 180, 10)], fill=ramp(k / (n - 1)), name=f"Funnel step {k + 1}")
        reach = .15 * (edge(y + H / 2) - x)                  # each step carries its own shade along the slant, in its own tone
        edge_shade(s, (edge(y), y), (edge(y + H), y + H), reach, shade(ramp(k / (n - 1)), .48), 88, name="Slant shade")
        if k:
            pol(s, [(x, y), (edge(y), y), (edge(y + 15), y + 15), (x, y + 15)], fill=[(0, shade(ramp(k / (n - 1)), .55), 62), (45, shade(ramp(k / (n - 1)), .5), 22), (100, shade(ramp(k / (n - 1)), .5), 0)], ang=90, name="Step shade")
    for k, (name, rows_) in enumerate(st):
        y, h = Y0 + k * H, H / len(rows_)
        x = X0 + k * 173.5 / (n - 1)
        ln(s, 139 if k == 0 else x, y, 1172, y, "2B323B" if k else "6C7178", .85, name="Step rule")
        ring_icon(s, name, 354.5, y + H / 2, min(25, H * .40), WHITE, lw=1.5, weight=1.15)
        for j, r in enumerate(rows_):
            m = y + h * (j + .5)
            if j:
                dots(s, edge(y + j * h) + 6, y + j * h, 1172, y + j * h, "6F97C6", .75, 2.5, name="Row rule")
            rich(s, 564, m - 13, 826, m + 13, r["label"], 12, INK, r["bold"], anchor="m", name="Row label")
            for (x0, x1, _, _), v, p in zip(cols, (r["a"], r["b"]), (r["pa"], r["pb"])):
                mid = (x0 + x1) / 2
                if p is None:
                    rich(s, x0 + 4, m - 13, x1 - 4, m + 13, v, 12.5, INK, r["bold"], "c", "m", name="Value")
                else:
                    rich(s, mid - 74, m - 13, mid - 6, m + 13, v, 12.5, INK, r["bold"], "c", "m", name="Value")
                    pie(s, mid + 10, m, 11, p)
                    rich(s, mid + 27, m - 11, x1, m + 11, f"{p * 100:.1f}%".replace(".0%", "%"), 10.5, INK, italic=True, anchor="m", name="Share")
            if r["grow"]:
                head_end(ln(s, 988, m + 8, 1022, m + 8, MID, 2.25, name="Growth arrow"), "arrow")
                rich(s, 984, m - 15, 1027, m + 3, r["grow"], 11, INK, align="c", anchor="m", name="Growth")
    ln(s, X0 + 173.5 + 32, Y1, 1172, Y1, "2B323B", .85, name="Foot of the funnel")
    rich(s, 1200, 152, 1338, 176, c["notes_head"], 14.5, "14171B", True, anchor="m", name="Notes head")
    # side notes: each sits beside the steps it covers, then moves just enough to clear its neighbours
    hs = [high(t, 10.5, 131 * U, gap=.9) * 105 + 8 for _, _, t in c["notes"]]
    ys = [max(Y0 + 20, Y0 + H * (a + b + 1) / 2 - h / 2) for (a, b, _), h in zip(c["notes"], hs)]
    for i in range(1, len(ys)):
        ys[i] = max(ys[i], ys[i - 1] + hs[i - 1] + 21)
    low = 690
    for i in reversed(range(len(ys))):
        ys[i] = min(ys[i], low - hs[i])
        low = ys[i] - 21
    for i, ((a, b, t), y, h) in enumerate(zip(c["notes"], ys, hs)):
        top = 178 if i == 0 else y - 13
        path(s, [(1200, top)] + arc(1311, top + 27, 27, -90, 0, 10) + [(1338, y + h)], "C6C9CD", 1.5, name="Note bracket")
        z = min(42, h / 2 + 2)
        pol(s, [(1181, y + h / 2 - z), (1192, y + h / 2), (1181, y + h / 2 + z)], fill=MID, name="Note pointer")
        rich(s, 1201, y, 1332, y + h, t, 10.5, INK, gap=.9, anchor="m", name="Note")


make("stair_funnel_demand", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
