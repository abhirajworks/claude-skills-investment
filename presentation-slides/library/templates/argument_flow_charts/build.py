"""Argument flow with charts.
Idea: five panels make one argument and run in a loop. Top left states the cause, top right the reason, then the eye goes down
to the goal and back to the left through the limits to the conclusion, which is tinted and holds the icon.
Takes 4 to 6 pairs, 2 or 3 points, 4 to 6 columns and a goal, 1 or 2 limits."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Rail wins freight back from the road, and terminals set the pace", no=11,
    cause=dict(head="Road freight costs rise each year, while the price of rail freight has fallen since the new track opened", unit="Change against the year before (%)", kinds=("Road price for a ton", "Rail price for a ton"), pairs=[("2020", 4, 1), ("2021", 7, -3), ("2022", 12, -6), ("2023", 9, -4), ("2024", 8, -2)]),
    reason=["The new double track **cut the trip** from the port to the main cities **from 3 days to 30 hours**", "**Rail now beats the truck on price** for any load that travels more than 400 km, and trains leave on **fixed days**, so makers can plan their stock"],
    goal=dict(head="Freight on rail should double by 2030,\nled by food, steel and parcels", sub="(Million tons a year)", kinds=("Freight on rail", "Goal"), data=[("2020", 41), ("2021", 44), ("2022", 52), ("2023", 61), ("2024", 70)], end=("2030", 142)),
    limits=["**Few terminals** sit close to a main road, and a new one takes **3 years** to plan and build", "New trains arrive **18 months** after the order, so **early orders** decide who can grow first"],
    result=dict(icon="train-front", text="Groups that own terminals and trains today should take most of the new freight, because others need years to catch up"),
    source="Source: sample data for this template. Replace with the real source and date.")
ALT = dict(CONTENT, title="Online grocery needs small chilled sites close to the customer", cause=dict(head="Orders of fresh food at home grow fast,\nwhile visits to large shops fall each year", unit="Change against the year before (%)", kinds=("Online orders", "Shop visits"), pairs=[("2021", 38, -5), ("2022", 29, -4), ("2023", 24, -7), ("2024", 21, -6)]),
           reason=["Fresh food must reach the door **within two hours** of the order", "A site inside the city cuts the last trip **from 25 km to 6 km**"], goal=dict(head="Small chilled sites should more than triple by 2029", sub="(Number of sites in large cities)", kinds=("Sites open", "Goal"), data=[("2021", 60), ("2022", 95), ("2023", 140), ("2024", 190)], end=("2029", 640)),
           limits=["**City land is dear**, and most old shops lack the **power supply** that chilled rooms need"], result=dict(icon="store", text="Groups that rent old shops now and add chilled rooms first should lead fresh food in each city"))
STRESS = dict(CONTENT, title="Rail wins freight back from the road, and the terminals and trains set the pace", cause=dict(CONTENT["cause"], pairs=[("2019", 3, 2)] + CONTENT["cause"]["pairs"]), goal=dict(CONTENT["goal"], data=[("2019", 390)] + [(a, b * 10) for a, b in CONTENT["goal"]["data"]], end=("2030", 1420)),
              reason=CONTENT["reason"] + ["Shared trains leave from **six cities** each night"])
NOTES = ("Argument flow with charts. cause: 4 to 6 (year, first change, second change), above or below zero. reason: 2 or 3 points. goal: 4 to 6 columns and an end column after a dashed rule. limits: 1 or 2 points. result: an icon and one sentence.")


def tip(s, pts, ang, rev=False):
    f = [(0, "F3F6FA"), (100, FADE)]
    shape(s, pts, fill=list(reversed([(100 - a, b) for a, b in f])) if rev else f, ang=ang, name="Pointer")


def draw(s, c):
    plainpage(s, c, c["no"])
    P_ = "F5F6F8"
    soft_box(s, 39, 136, 625, 216, P_)
    soft_box(s, 808, 136, 553, 216, P_)
    soft_box(s, 808, 418, 553, 282, P_)
    soft_box(s, 455, 448, 257, 250, P_)
    soft_box(s, 42, 448, 325, 250, "DFF3EF", name="Result panel")
    tip(s, [(716, 160), (752, 244), (716, 328)], 0)
    tip(s, [(912, 370), (1255, 370), (1083, 403)], 90)
    tip(s, [(777, 460), (742, 579), (777, 698)], 0, True)
    tip(s, [(430, 460), (395, 579), (430, 698)], 0, True)
    # cause
    q = c["cause"]
    sec(s, 51, 144, 602, q["head"], 13.5)
    txt(s, 52, 188, 300, 20, q["unit"], 10.5, INK, anchor="m", name="Unit")
    tones = (SOFT["amber"], SOFT["blue"])
    x = 654
    for t, tone in list(zip(q["kinds"], tones))[::-1]:
        x -= key_w(t, 10.5)
        key(s, x, 198, t, tone, 10.5)
        x -= 22
    D = q["pairs"]
    n = len(D)
    st = 565 / n
    hi, lo = max(max(a, b, 0) for _, a, b in D), min(min(a, b, 0) for _, a, b in D)
    k = 70 / (hi - lo)
    base = 233 + hi * k
    bw = min(40, st * .36)
    for i, (yr, a, b) in enumerate(D):
        cx = 69 + st * (i + .5)
        for j, v in enumerate((a, b)):
            x = cx - bw + bw * j
            h = max(1.5, abs(v) * k)
            box(s, x, base - h if v >= 0 else base, bw, h, fill=tones[j], name=f"Column {yr}")
            txt(s, x - 12, base - h - 18 if v >= 0 else base + h + 1, bw + 24, 17, num(v), 11, INK, align="c", anchor="m", name="Column value")
        txt(s, cx - 45, 326, 90, 20, yr, 11.5, INK, align="c", anchor="m", name="Year")
    seg(s, 69, base, 634, base, "A4A9AF", .9, name="Axis")
    # reason
    marks_mid(s, 826, 144, 344, 520, c["reason"], 13, 16, 1.06, indent=24)
    # goal
    q = c["goal"]
    sec(s, 826, 430, 522, q["head"], 13.5)
    k2 = lines_in(q["head"], 13.5, 522, True)
    txt(s, 826, 432 + k2 * lh(13.5) * .95, 300, 20, q["sub"], 11, INK, anchor="m", name="Unit")
    D, e = q["data"], q["end"]
    n = len(D)
    st = 440 / n
    k = 106 / e[1]
    xs = [826 + st * (i + .5) for i in range(n)]
    w = min(47, st * .6)
    tops = vbars(s, xs, 653, k, [v for _, v in D], w, SOFT["blue"], names=[t for t, _ in D], npt=11.5, axis=(826, 1348))
    vbars(s, [1309], 653, k, [e[1]], w, SOFT["teal"], names=[e[0]], npt=11.5, bold=(0,))
    dashes(s, 1269, 546, 1269, 672)
    leap(s, xs[-1], tops[-1] - 27, 653 - e[1] * k - 11, 1309 - tw(num(e[1]), 11.5, True) / 2 - 8, times(D[-1][1], e[1]), 14)
    x = 826
    for t, tone in zip(q["kinds"], (SOFT["blue"], SOFT["teal"])):
        x = key(s, x, 510 + (0 if k2 > 1 else -18), t, tone, 10.5) + 22
    # limits and result
    marks_mid(s, 469, 456, 692, 232, c["limits"], 12.5, 18, 1.08, indent=22)
    q = c["result"]
    fico(s, q["icon"], 204, 500, 66, NAVY, 1.6)
    txt(s, 58, 548, 293, 134, q["text"], 14, NAVY, True, align="c", anchor="m", name="Conclusion", gap=1.18)


make("argument_flow_charts", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
