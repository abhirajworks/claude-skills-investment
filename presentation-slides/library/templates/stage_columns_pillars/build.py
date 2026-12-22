"""Stage columns beside pillars.
Idea: the left half shows how far companies have come, one fading column for each stage, with the stages that count framed
and summed. The right half gives the programme behind it: fact plates, then three pillars with a result box each.
Takes 3 to 5 stages, 1 or 2 fact plates, 2 or 3 pillars."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Farms save water in four stages (2/2)", sub="Most farms have made a start, and a new fund helps the others to buy pipes and build ponds",
    head="How far farms in the region have come", unit="Share of farms (%)", arrow="Stage of water saving",
    stages=[("No plan yet for the dry years", 21), ("Plan is written, but nothing is bought", 38), ("First fields run on new drip pipes", 27), ("Every field runs on drip pipes", 14)], framed=[2, 3],
    frame_note="{}% of farms already water at least some fields with drip pipes",
    callout="44% of farms want to build a pond of their own to store the rain of the winter months",
    head2="Water for each valley: what the new water fund pays for",
    facts=[("Region has 2,350 farms", "910 farms have joined the fund"), ("Only 64 ponds are in use", "3 in 4 new ponds serve two farms or more")],
    launch_plate="Water fund", launch="Open since autumn 2022, with USD 48 Mn to spend by 2029",
    pillars=[dict(head="Part one:\ndrip pipes", text="Pays a third of the price of drip pipes. Farms have asked for **1,900 km of new pipe** so far, far above the first plan",
                  big="72% paid out", sub="The rest is kept for farms below ten hectares"),
             dict(head="Part two:\nfield data", text="Gives farms **soil and rain data for each field**. Advisers use it to plan the week with the farmer",
                  big="640 sensors,\n85 stations and\n12 valleys"),
             dict(head="Part three:\nshared ponds", text="Helps neighbours to build ponds together. **So far 130 groups have sent a plan, and 41 of them can start**",
                  big="First four ponds", plates=["Valley A", "Valley B", "Valley C", "Valley D"])],
    source="Source: sample data for this template. Names are placeholders. Replace with the real source and date.", report="Water in Farming  |  Sample report")
ALT = dict(CONTENT, title="Stores count their stock by scanner in three steps", sub="Most chains have made a start, and a shared service helps the smaller ones", head="How far store chains have come", unit="Share of chains (%)",
           stages=[("Count by hand", 27), ("Scanners in a few stores", 41), ("Scanners in all stores", 32)], framed=[2],
           arrow="Stage of stock control", frame_note="{}% of chains scan in all stores", callout="Chains that scan each week throw away a third less fresh food than the others do",
           head2="One service for small chains: what it offers", facts=[("Region has 480 small chains", "175 use the shared service")], launch_plate="Service", launch="Open since May 2023, and paid for by a fee of USD 40 a store",
           pillars=[dict(head="Part one:\nscanners to rent", text="Stores rent a scanner by the month. The fee pays for **repairs and a new battery each year**, and a broken one is changed next day", big="2,150 scanners", sub="Nine in ten are in use each day"),
                    dict(head="Part two:\none stock list", text="All chains use **one list of goods and codes**, so a new store can start within a week and orders reach the maker without a call", big="48,000 goods,\n310 makers and\n9 languages")],
           report="Stores of the Region  |  Sample report")
STRESS = dict(CONTENT, title="Farms save water in five stages (2/2)", stages=[("No plan yet for the dry years", 21), ("Plan is written on paper", 27), ("New pipes are on order", 11), ("First fields run on drip pipes", 27), ("Every field runs on drip pipes", 14)],
              framed=[3, 4])
NOTES = ("Stage columns beside pillars. stages: 3 to 5 (words, share), they add up to 100. framed: the stages that count, in one run at the end, and their sum goes into frame_note. facts: 1 or 2 pairs. pillars: 2 or 3, "
         "each with big plus sub, or big plus up to 4 plates. Use **stars** for bold words.")


def draw(s, c):
    page(s, c, "glow", no=7)
    txt(s, 42, 130, 590, 22, c["head"], 14.5, MID, True, anchor="m", name="Section head")
    ital(txt(s, 42, 154, 590, 20, c["unit"], 11.5, INK, anchor="m", name="Unit"))
    txt(s, 53, 182, 570, 20, c["arrow"], 12.5, NAVY, True, align="c", anchor="m", name="Stage arrow words")
    dart(s, [(53, 206), (630, 206)], INK, 1.75, name="Stage arrow")
    n = len(c["stages"])
    X0, X1, AX = 53, 634, 442
    st = (X1 - X0) / n
    top = max(v for _, v in c["stages"])
    k = min(201 / top, 122 / max(c["stages"][i][1] for i in c["framed"]))
    w = min(78, st * .55)
    for i, (t, v) in enumerate(c["stages"]):
        cx = X0 + st * (i + .5)
        box(s, cx - w / 2, AX - v * k, w, v * k, fill=BAR_DOWN, ang=60, name=f"Stage column {i + 1}")
        txt(s, cx - 40, AX - v * k - 23, 80, 20, f"{v}%", 12, INK, align="c", anchor="m", name="Stage value")
        txt(s, cx - st / 2 + (6 if n < 5 else 9), AX + 7, st - (12 if n < 5 else 18), 54, t, 10.5, INK, align="c", name="Stage name")
    seg(s, X0, AX, X1, AX, INK, 1.25, name="Axis")
    f = c["framed"]
    a, b = X0 + st * f[0] + (5 if n < 5 else -1), X0 + st * (f[-1] + 1)
    ft = AX - max(c["stages"][i][1] for i in f) * k - 32
    dash_box(s, a, ft, b - a, 508 - ft, color=MID, lw=1.25, r=2, name="Stage frame")
    tot = sum(c["stages"][i][1] for i in f)
    note = c["frame_note"].format(tot)
    nw = max(270, b - a)
    nx = min(b - nw, a)
    nl = lines_in(note, 12, nw - 10)
    cx = (a + b) / 2
    shape(s, [(cx - 46, ft - 8), (cx, ft - 27), (cx + 46, ft - 8)], fill=[(0, "2A62A6"), (100, WHITE)], ang=90, name="Note pointer")
    txt(s, nx + 5, ft - 33 - nl * lh(12), nw - 10, nl * lh(12), note, 12, SLATE, align="c", name="Stage note")
    dash_box(s, 50, 548, 584, 67, name="Callout frame")
    txt(s, 62, 548, 560, 67, c["callout"], 14.5, NAVY, align="c", anchor="m", name="Callout")
    seg(s, 650, 130, 650, 609, "3E4F6B", 1.0, name="Middle rule")
    # right half
    txt(s, 669, 128, 692, 24, c["head2"], 14.5, MID, True, anchor="m", name="Section head")
    m = len(c["facts"])
    fw = (692 - 22 * (m - 1)) / m
    for i, (p, q) in enumerate(c["facts"]):
        x = 669 + i * (fw + 22)
        d = fw * .385
        box(s, x, 173, d, 57, fill="D3E0F1", name="Fact plate")
        txt(s, x + 6, 173, d - 12, 57, p, 12, INK, align="c", anchor="m", name="Fact words")
        box(s, x + d, 173, fw - d, 57, fill=PLATE, ang=25, name="Fact plate lit")
        txt(s, x + d + 8, 173, fw - d - 16, 57, q, 12.5, WHITE, align="c", anchor="m", name="Fact words lit")
    plate(s, 669, 281, 86, 27, c["launch_plate"], 10, rim="A3B7CC", name="Programme plate")
    txt(s, 764, 280, 597, 28, c["launch"], 14.5, NAVY, anchor="m", name="Launch line")
    g = len(c["pillars"])
    gw = 692 / g
    for i, q in enumerate(c["pillars"]):
        x = 669 + gw * i + (0 if i == 0 else 12)
        w = gw - (12 if i in (0, g - 1) else 24)
        txt(s, x, 326, w, 46, q["head"], 15, MID, align="c", anchor="m", name="Pillar head", gap=.95)
        seg(s, x, 379, x + w, 379, SILVER, 1.0, name="Pillar rule")
        rich(s, x + 10, 391, w - 20, 108, q["text"], 11.5, INK, name="Pillar text")
        dash_box(s, x + 14, 509, w - 28, 106, name="Result frame")
        bx, bw = x + 20, w - 40
        if q.get("plates"):
            txt(s, bx, 516, bw, 24, q["big"], 13.5, NAVY, True, align="c", anchor="m", name="Result figure")
            pw = 77
            bx = x + w / 2 - pw - 4
            for j, t in enumerate(q["plates"]):
                plate(s, bx + (j % 2) * (pw + 8), 545 + (j // 2) * 33, pw, 26, t, 10.5, bold=True, rim="A3B7CC", name="Developer plate")
        elif q.get("sub"):
            sl = lines_in(q["sub"], 11.5, bw)
            hh = lh(14.5) + 3 + sl * lh(11.5)
            txt(s, bx, 562 - hh / 2, bw, lh(14.5), q["big"], 14.5, NAVY, True, align="c", name="Result figure")
            ital(txt(s, bx, 562 - hh / 2 + lh(14.5) + 3, bw, sl * lh(11.5), q["sub"], 11.5, INK, align="c", name="Result words"))
        else:
            txt(s, bx, 512, bw, 100, q["big"], 14.5, NAVY, True, align="c", anchor="m", name="Result figure")
        if i:
            seg(s, x - 12, 329, x - 12, 614, SILVER, 1.0, name="Pillar divider")


make("stage_columns_pillars", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
