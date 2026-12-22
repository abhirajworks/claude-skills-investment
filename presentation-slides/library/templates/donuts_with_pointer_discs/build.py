"""Donuts with pointer discs.
Idea: two framed panels of rings give the split, and each frame points down to its own reason cards, whose icon discs sit
half over the card. Panel widths follow the number of cards.
Takes 2 panels, 1 or 2 rings each, 4 to 6 cards in all."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Most New Delivery Vans in Large Cities Are Now Rented", sub="Electric vans made up 27% of the vans that joined city fleets in 2024", no=7,
    panels=[dict(head="Rented Vans Lead the New Fleet", rings=[dict(name="New Vans by Owner", centre="2024", parts=[("Rented", 59, "amber"), ("Own", 41, "blue")]), dict(name="New Vans by Load: Weight in Tonnes", centre="2024", parts=[("Under 0.5", 38, "blue"), ("0.5 to 1", 47, "violet"), ("Over 1", 15, "grey")])],
                 cards=[dict(icon="wrench>truck", text="Rental firms take care of repairs and spare vans, so a delivery group can plan its routes with a fixed cost for each van"), dict(icon="map-pin>building-2", text="Smaller vans reach more doors in an hour in old city streets, where large trucks lose time on every turn and at every stop"), dict(icon="trending-up^package", text="Groups that fill each van on both legs of a trip earn the best margin and win the longest contracts")]),
            dict(head="Electric Vans Gain Ground", rings=[dict(name="New Vans by Power", centre="2024", parts=[("Fuel", 73, "amber"), ("Electric", 27, "blue")])],
                 cards=[dict(icon="clock>building-2", text="Cities give electric vans longer access hours, so one van can serve shops early in the morning and homes in the evening"), dict(icon="zap^truck", text="Night charging at the depot costs less than fuel, and lower repair bills bring the payback of a van down to four years")])],
    source="Source: sample data for this template. Replace with the real source and date.")
ALT = dict(CONTENT, title="Most New Storage Space Is Built by Shared Operators", sub="Own depots now make up less than a third of the new space", panels=[
    dict(head="Shared Sites Lead the New Space", rings=[dict(name="New Space by Owner", centre="2024", parts=[("Shared", 71, "amber"), ("Own depots", 29, "blue")])], cards=[dict(icon="warehouse>key-round", text="Food groups close old depots and rent shared space near large cities, so the money that was tied up in land pays for new trucks and new shelves"), dict(icon="truck>package", text="A shared site fills its trucks on the way out and on the way back, so one delivery costs a fifth less than from a small depot")]),
    dict(head="Food Still Fills Most of the Space", rings=[dict(name="Use of Space", centre="2024", parts=[("Food", 64, "blue"), ("Drugs", 25, "violet"), ("Others", 11, "grey")]), dict(name="Length of Contract", centre="2024", parts=[("Over 5 years", 58, "amber"), ("Under 5 years", 42, "blue")])],
         cards=[dict(icon="shopping-cart>clock", text="Food that people order by phone must leave within the hour, so shops look for small sites with many doors in every part of the city"), dict(icon="thermometer>pill", text="Drug makers pay a third more for a site that can prove the temperature of each pallet on each day, and they sign long contracts for it")])])
STRESS = dict(CONTENT, panels=[CONTENT["panels"][0], dict(CONTENT["panels"][1], rings=[CONTENT["panels"][1]["rings"][0], dict(name="Electric Vans by City Size", centre="2024", parts=[("Large", 52, "blue"), ("Middle", 31, "violet"), ("Small", 17, "grey")])],
                                                              cards=CONTENT["panels"][1]["cards"] + [dict(icon="route>battery-charging", text="Routes in a city are short, so one charge lasts for a whole day of stops, and the van is back at the depot before the evening")])])
NOTES = ("Donuts with pointer discs. panels: 2, each with 1 or 2 rings (parts: name, share, hue) that add to 100, and 2 or 3 cards (icon, words). Hues: blue, amber, violet, teal, coral, grey.")


def draw(s, c):
    boldpage(s, c, c["no"])
    P = c["panels"]
    n = sum(len(p["cards"]) for p in P)
    g = 21
    w = (1324 - g * (n - 1)) / n
    x = 38
    # the longest text sets one starting line for all cards, midway between the discs and the foot of the cards
    need = max(rlines(q["text"], 11.5, w - 20) for p in P for q in p["cards"]) * lh(11.5) * 1.06
    ty = max(622, 619 + (738 - 619 - need) / 2)
    for p in P:
        m = len(p["cards"])
        pw = w * m + g * (m - 1)
        frame_head(s, x, 148, pw, p["head"], 33, 14.5)
        thick_frame(s, x, 187, pw, 313, 9)
        cx = x + pw / 2
        tip = min(93, pw * .16)
        shape(s, [(cx - tip, 499), (cx + tip, 499), (cx, 521)], fill="D9DBDE", name="Frame pointer")
        R = p["rings"]
        cw = (pw - 18) / len(R)
        r = min(94, cw * .40)
        for i, q in enumerate(R):
            rx = x + 9 + cw * (i + .5)
            txt(s, rx - cw / 2 + 4, 203, cw - 8, 24, q["name"], 13, "2A2F36", align="c", anchor="m", name="Ring name")
            vals = [v for _, v, _ in q["parts"]]
            shares_ok(vals, q["name"])
            tones = [SOFT[h] for _, _, h in q["parts"]]
            mids = donut(s, rx, 344, r, r * .555, vals, tones, lw=1.25, name="Ring slice")
            for v, a in zip(vals, mids):
                a = math.radians(a)
                rr = r * .775
                txt(s, rx + rr * math.cos(a) - 28, 344 + rr * math.sin(a) - 10, 56, 20, f"{v}%", 12, INK, align="c", anchor="m", name="Share")
            txt(s, rx - 45, 329, 90, 30, q["centre"], 17, "2A2F36", True, align="c", anchor="m", name="Ring centre")
            tot = sum(key_w(t, 11.5) for t, _, _ in q["parts"])
            keys(s, rx, 465, [(t, SOFT[h]) for t, _, h in q["parts"]], 11.5, gap=min(46, (cw - 24 - tot) / max(1, len(q["parts"]) - 1)))
        for i, q in enumerate(p["cards"]):
            cx = x + (w + g) * i + w / 2
            box(s, cx - w / 2, 572, w, 170, fill=[(0, "F9FAFB"), (100, "E2E5E9")], ang=90, name="Reason card")
            disc(s, cx, 570, 49, fill=WHITE, name="Disc rim")
            disc(s, cx, 570, 41, fill=LEADF, ang=90, name="Icon disc")
            ico(s, q["icon"], cx, 570, 54 if ">" in q["icon"] or "^" in q["icon"] else 50, WHITE, 1.5, accent=WHITE)
            centre_rich(s, cx - w / 2 + 10, ty, 736, w - 20, q["text"], 11.5, 1.06, anchor="t", name="Reason")
        x += pw + g


make("donuts_with_pointer_discs", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
