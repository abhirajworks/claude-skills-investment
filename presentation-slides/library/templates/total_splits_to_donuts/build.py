"""Total splits to donuts.
Idea: one dark disc holds the total, and pale beams open from it to a framed ring for each part, so the page reads from the
total to the part, its reason and the names behind it.
Takes 2 or 3 parts, 2 or 3 reasons each and up to 20 names each."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

LET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
CONTENT = dict(
    title="New Care Homes Are Built Mostly for People Who Need Daily Help", sub="Assisted beds make up 63% of the new homes of operators and 81% of those of funds", no=8, total="214", total_name="New care\nhomes\u00b9 in\nthree years",
    splits=[dict(big="129", name="Built by\ncare\noperators", parts=[("Independent", 37), ("Assisted", 63)], head="Why Operators Build", points=["Operators know what families ask for, so they plan the rooms and staff areas around daily care", "A new home near an old one can share nurses and a kitchen, which cuts the cost of its first year", "City councils give faster permits to groups that have a good record of care"],
                 firms_head="Operators with New Homes", firms=[f"Operator {a}" for a in LET[:18]]),
            dict(big="85", name="Built by\nproperty\nfunds", parts=[("Independent", 19), ("Assisted", 81)], head="Why Funds Build", points=["Funds look for long leases with steady rent, and a care home keeps its tenant for 15 years or more", "Land at the edge of a city costs less, and homes with assisted beds fill up there within two years", "A pension group pays a good price for a full home, so the fund can sell it early"],
                 firms_head="Funds with New Homes", firms=[f"Fund {a}" for a in LET[:16]])],
    source="Source: sample data for this template. (1) Homes that opened between 2021 and 2024. Replace with the real source and date.")
ALT = dict(CONTENT, title="New Storage Sites Are Mostly Shared by Several Clients", sub="Leased sites are shared more often than sites that the operator owns", total="96", total_name="New\nstorage\nsites\u00b9", splits=[
    dict(CONTENT["splits"][0], big="61", name="On a\nlong\nlease", parts=[("One client", 14), ("Shared", 86)], head="Why They Lease", points=["A lease frees money for cooling and shelves, which decide how much each pallet costs", "Landlords near large cities rarely sell their land"], firms_head="Main Landlords", firms=[f"Landlord {a}" for a in LET[:12]]),
    dict(CONTENT["splits"][1], big="35", name="Owned by\nthe site\noperator", parts=[("One client", 43), ("Shared", 57)], head="Why They Own", points=["Large food groups ask for a site made for their own goods, with a contract of ten years or more", "An owned site can grow later on the land beside it"], firms_head="Main Operators", firms=[f"Operator {a}" for a in LET[:8]])],
    source="Source: sample data for this template. (1) Sites opened over the last 3 years. Replace with the real source and date.")
STRESS = dict(CONTENT, total="1,252", splits=[dict(q, points=q["points"][:2], name=t, big=b) for q, t, b in zip(CONTENT["splits"], ("Built by\ncare\noperators", "By property\nfunds"), ("1,129", "85"))] + [dict(big="38", name="By city\ncouncils", parts=[("Independent", 66), ("Assisted", 34)], head="Why Councils Build", points=["Councils own land close to clinics and shops", "Low rents keep older people near their families"], firms_head="Councils with New Homes", firms=[f"Council {a}" for a in LET[:12]])])
NOTES = ("Total splits to donuts. splits: 2 or 3 (figure, name, two or three parts that add to 100, 2 or 3 reasons, names). Names go through the logo helper: a real firm on file shows its logo, others a name plate.")
HUES = ["amber", "blue", "violet"]


def draw(s, c):
    boldpage(s, c, c["no"])
    S = c["splits"]
    n = len(S)
    g = 24
    h = (583 - g * (n - 1)) / n
    CX, CY, R = 116, 440, 80
    for i, q in enumerate(S):
        y = 148 + (h + g) * i
        cy = y + h / 2
        # the beam: from the edge of the disc to the frame
        a0 = math.radians(-62 + 124 * i / n)
        a1 = math.radians(-62 + 124 * (i + 1) / n)
        pts = [(CX + (R - 6) * math.cos(a0), CY + (R - 6) * math.sin(a0)), (290, y), (290, y + h), (CX + (R - 6) * math.cos(a1), CY + (R - 6) * math.sin(a1))]
        shape(s, pts, fill=[(0, "F3F5F8"), (100, "C3CBD8")], ang=0, name="Beam")
    for i, q in enumerate(S):
        y = 148 + (h + g) * i
        cy = y + h / 2
        k = q["name"].count("\n") + 1
        ty = cy + (CY - cy) * .28 - (26 + 21 * k) / 2 if n == 2 else cy + (CY - cy) * .26 - (26 + 21 * k) / 2
        dx = 11 if n == 3 and i != 1 else 0                         # the outer beams are narrow there, so the words move to their middle
        txt(s, 192 + dx, ty, 94, 26, q["big"], 17, "2A2F36", True, align="c", anchor="m", name="Part figure")
        txt(s, 190 + dx, ty + 27, 98, 21 * k, q["name"], 11, INK, align="c", name="Part name", gap=1.08)
        # the ring in its frame
        box(s, 290, y, 628, h, fill=WHITE, line="D5D8DC", lw=.9, name="Reason panel")
        box(s, 290, y, 243, h, fill="A9B7CB", name="Ring frame")
        box(s, 295, y + 5, 233, h - 10, fill=WHITE, name="Ring panel")
        r = min(94, (h - 50) / 2 - 4)
        ry = y + 18 + r + (h - 50 - 2 * r - 8) / 2 * .6
        vals = [v for _, v in q["parts"]]
        shares_ok(vals, q["big"])
        tones = [SOFT[HUES[j]] for j in range(len(vals))]
        for v, a in zip(vals, donut(s, 411.5, ry, r, r * (.52 if r > 70 else .46), vals, tones, lw=1.25, name="Ring slice")):
            a = math.radians(a)
            txt(s, 411.5 + r * (.76 if r > 70 else .73) * math.cos(a) - 28, ry + r * .76 * math.sin(a) - 10, 56, 20, f"{v}%", 12 if r > 70 else 10, INK, align="c", anchor="m", name="Share")
        keys(s, 411.5, y + h - 21, [(t, SOFT[HUES[j]]) for j, (t, _) in enumerate(q["parts"])], 11.5, gap=24)
        # the reasons
        txt(s, 545, y + 12, 362, 26, q["head"], 14, "2A2F36", True, align="c", anchor="m", name="Reason head")
        marks_mid(s, 545, y + 42, y + h - 8, 364, q["points"], 11.5, 12 if n == 2 else 7, 1.06)
        # the names
        frame_head(s, 934, y, 428, q["firms_head"], 33, 13.5)
        thick_frame(s, 934, y + 39, 428, h - 39, 7)
        firm_grid(s, 945, y + (50 if n == 2 else 48), 406, h - (61 if n == 2 else 57), q["firms"], 4, 90, 30, 10.5, gap=8 if n == 2 else 4.5)
    disc(s, CX, CY, R, fill=LEADF, ang=90, name="Total disc")
    txt(s, CX - R, CY - 54, 2 * R, 38, c["total"], 23, WHITE, True, align="c", anchor="m", name="Total")
    ital(txt(s, CX - R + 4, CY - 12, 2 * R - 8, 64, c["total_name"], 12.5, WHITE, align="c", name="Total name"))


make("total_splits_to_donuts", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
