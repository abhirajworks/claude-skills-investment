"""Credential rows: one row for each line of business, with two or three large numbers, a cup and the prizes it won. The one idea: a wall of facts
stays calm because every row has the same rhythm: name, numbers between upright rules, then proof. Two looks: glow rows and thin ruled rows."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

S_ = lambda big, *words, **k: dict(big=big, words="\n".join(words), **k)  # noqa: E731
CONTENT = {
    "look": "glow", "title": "City Sports Service", "sub": "Five teams that share one card, one desk and one budget", "no": 33, "report": "City Sports | Who We Are", "tag": "As of June 2026",
    "rows": [{"name": "Swimming\nPools", "stats": [S_("9", "**Pools Open**", "Visits: 1.4 Mn"), S_("62", "**Lanes in Use**", "Length: 25 or 50 m"), S_("310", "**Lessons a Week**", "Pupils: 4,650")],
              "prizes": ["**Cleanest Water** in the yearly check by the health office, 2026", "**Most Visits per Lane** in a survey of forty cities"]},
             {"name": "Sports\nFields", "stats": [S_("48", "**Fields mown twice", "a week from April", "to October**"), S_("215", "**Teams with a", "Fixed Evening**"), S_("7", "**Kinds of sport", "(football has half", "of the hours)**")], "over": "Players\nSurvey",
              "years": [("2025", "**Best Grass in the Region** after new drains on six of the fields"), ("2023", "**Best Changing Rooms** after all showers were repaired")]},
             {"name": "Evening\nClasses", "stats": [S_("Rs 36 Mn", up="Fees in a Year"), S_("5,200", "**Adults Who Took at", "Least One Class**", wide=True)],
              "prizes": ["**Best Choice of Classes,** City Learning Prize 2025", "**Best Class for Beginners,** Dance Week 2024", "**Best Teaching Team,** Night School Awards 2022"]},
             {"name": "Summer\nCamps", "stats": [S_("Rs 22 Mn", up="Paid for by Gifts"), S_("6", "**Camps Each", "Summer**", more="**Sailing on the Lake\nClimbing\nCircus for Beginners**")]},
             {"name": "Bike\nHire", "stats": [S_("2.1 Mn", down="Trips in one year"), S_("1,150", "Bikes at", "90 stands"), S_("94%", "**Ready to Ride**")]}]}
ALT = {"look": "ruled", "title": "Our Year in Numbers", "icon": "waves", "no": 33, "report": "City Sports Service [[|]] Month Year", "source": "**Note:** All numbers are from the count in June 2025",
       "rows": [{"name": "Swimming\nPools", "stats": [S_("8", "Pools Open", "Visits: **1.2 Mn**"), S_("56", "Lanes in Use", "Length: **25 or 50 m**"), S_("280", "Lessons a Week", "Pupils: **4,200**")],
                 "prizes": ["**Cleanest Water** in the yearly check by the health office, 2025", "**Most Visits per Lane** in a survey of forty cities"]},
                {"name": "Sports\nFields", "stats": [S_("45", "Fields that are mown", "**twice a week**"), S_("198", "Teams with a", "Fixed Evening"), S_("7", "Kinds of sport", "(football has half)")], "over": "Players\nSurvey",
                 "years": [("2025", "**Best Grass in the Region** after new drains on six of the fields"), ("2023", "**Best Changing Rooms** after all showers were repaired")]},
                {"name": "Evening\nClasses", "stats": [S_("Rs 31 Mn", up="Fees in a Year"), S_("4,700", "Adults Who Took", "at Least One", "Class")],
                 "prizes": ["**Best Choice of Classes,** City Learning Prize 2025", "**Best Class for Beginners,** Dance Week 2024", "**Best Teaching Team,** Night School Awards 2022", "**Class of the Year** for wheelchair dance, Sport for All 2021 to 2023", "**Best Booking Page,** City Web Prize 2023"]},
                {"name": "Summer\nCamps", "stats": [S_("Rs 19 Mn", up="Paid for by Gifts"), S_("5", "Camps Each Summer"), S_("", "**Sailing on the Lake", "Climbing", "Circus for Beginners**")]},
                {"name": "Bike\nHire", "stats": [S_("1.7 Mn", "Trips in one year"), S_("980", "Bikes at 74 stands"), S_("Rs 14", "Price of the first", "half hour"), S_("91%", "Ready to Ride")]}]}
STRESS = dict(CONTENT, title="Four rows with longer words show how the page opens up", sub="Four teams that share one card, one desk and one budget", rows=[dict(CONTENT["rows"][0], name="Swimming\nand Diving"), CONTENT["rows"][1], dict(CONTENT["rows"][2], prizes=CONTENT["rows"][2]["prizes"] + ["**Class of the Year** for wheelchair dance, Sport for All 2023"]), CONTENT["rows"][4]])

NOTES = ("look: 'glow' or 'ruled'. rows: 3 to 6, each with a name on 1 or 2 lines and 2 or 3 stats (4 without prizes). A stat has a big text and small words beside it (glow) or under it (ruled), "
         "or a small line over (up) or under (down) it. prizes: 2 to 5 lines, or years with one line each and a short name over the cup.")


def cup(g, cx, cy, z, look):
    if look == "glow":
        t = lambda x, y: (cx + (x - .5) * z, cy + (y - .5) * z)  # noqa: E731
        g.poly([t(.44, .10), t(.67, .10), t(.67, .22), t(.62, .36), t(.60, .26), t(.55, .17)], fill="8DB4DF", name="Cup shine")
        g.icon("cup", cx - z / 2, cy - z / 2, z, ["1F3E8A", MID], 1.5, 45, "Prize cup")
    else:
        g.icon("cup-star", cx - z / 2, cy - z / 2, z, "33383F", 1.5, name="Prize cup")


def glow(g, c):
    page_glow(g, c, c["no"])
    ink, soft_ = "262B31", "6C737C"
    R = c["rows"]
    n = len(R)
    y0, y1 = 106, 679
    st = (y1 - y0) / n
    for i, q in enumerate(R):
        m = y0 + (i + .5) * st
        if i:
            g.rect(38, y0 + i * st - 1.5, 1324, 3, fill=[(0, TEAL), (9, mix(TEAL, "8F949A", .35)), (30, "8F949A"), (62, "C3C7CC", 80), (100, "D8DBDF", 0)], ang=0, name="Row rule")
        g.text(38, m - 30, 134, 60, q["name"], 15, "1F4E94", True, anchor="m", gap=.95, name="Row name")
        proof = q.get("prizes") or q.get("years")
        X = [172, 414, 655]
        for k in range(1, len(q["stats"])):
            g.rect(X[k] - 28, m - 34, 2.4, 68, fill="8D9197", name="Upright rule")
        for k, a in enumerate(q["stats"]):
            x = X[k] + (6 if k == 0 and not (a.get("up") or a.get("down")) else 0)
            if a.get("up") or a.get("down"):
                g.text(x, m - 34 if a.get("up") else m + 6, 210, 22, a.get("up") or a["down"], 11.5, soft_, bool(a.get("up")), anchor="m", name="Number label")
                g.text(x, m - 13 if a.get("up") else m - 32, 212, 40, a["big"], 23, ink, anchor="m", name="Big number")
                continue
            w = width(a["big"], 25) * K
            g.text(x, m - 24, w + 10, 48, a["big"], 25, ink, anchor="m", name="Big number", check=False)
            xe = 838 if a.get("wide") or len(q["stats"]) == 2 or k == 2 else X[k + 1] - 34
            if a.get("more"):
                w2 = max(width(plain(t), 11.5, True) for t in a["words"].split("\n")) * K + 8
                g.text(x + w + 15, m - 32, w2, 64, a["words"], 11.5, soft_, anchor="m", name="Number words")
                g.text(x + w + 15 + w2 + 10, m - 32, 300, 64, a["more"], 11.5, soft_, anchor="m", name="Number words")
            else:
                g.text(x + w + 14, m - 32, xe - x - w - 14, 64, a["words"], 11.5, soft_, anchor="m", name="Number words")
        if proof:
            g.rect(844, m - 34, 2.4, 68, fill="8D9197", name="Upright rule")
            if q.get("over"):
                g.text(855, m - 48, 88, 32, q["over"], 10, soft_, True, "c", "b", gap=.9, name="Cup name")
                cup(g, 899, m + 16, 54, "glow")
            else:
                cup(g, 899, m, 56, "glow")
            if q.get("years"):
                for (yr, t), yy in zip(q["years"], (m - 21, m + 21)):
                    g.text(946, yy - 19, 36, 38, yr, 11, soft_, True, anchor="m", name="Prize year")
                    g.text(984, yy - 19, 330, 38, t, 11, soft_, anchor="m", gap=.95, name="Prize")
            else:
                g.text(946, m - st / 2 + 6, 414, st - 12, "\n".join(q["prizes"]), 11, soft_, anchor="m", after=1.5, gap=.97, name="Prize")
    g.line(38, 702, 1362, 702, "1F3E8A", 1.7, name="Closing rule")
    g.rect(1186, 701, 178, 27, fill=[(0, "7DB2EE"), (45, "3A76BE"), (100, "0F3568")], ang=90, name="Date tag")
    g.text(1186, 701, 178, 27, c["tag"], 13.5, WHITE, align="c", anchor="m", name="Date words")


def ruled(g, c):
    page_tab(g, c, c["icon"], c["no"])
    R = c["rows"]
    n = len(R)
    y0, y1 = 138, 665
    tall = [6 if q.get("over") else 0 for q in R]
    base = (y1 - y0 - sum(tall)) / n
    top = [y0 + i * base + sum(tall[:i]) for i in range(n + 1)]
    for y in top:
        g.line(137, y, 1338, y, "DFE1E4", .8, name="Row rule")
    X, OFF = [305, 519, 728, 938], (23, 16, 30, 40)
    for i, q in enumerate(R):
        st = base + tall[i]
        m = top[i] + st / 2
        g.line(137.5, m - 27, 137.5, m + 27, "3A3F46", 1.2, name="Upright rule")
        g.text(151, m - 27, 126, 54, q["name"], 12.5, "33383F", True, anchor="m", gap=.92, name="Row name")
        proof = q.get("prizes") or q.get("years")
        for k, a in enumerate(q["stats"]):
            x = X[k]
            g.line(x - OFF[k], m - 27, x - OFF[k], m + 27, "3A3F46", 1.2, name="Upright rule")
            w = (X[k + 1] - OFF[k + 1] if k < 3 else 1330) - x - 8
            if a.get("up"):
                g.text(x, m - 28, w, 18, a["up"], 10.5, "1B1F24", anchor="m", name="Number label")
                g.text(x, m - 12, w, 34, a["big"], 18, "33383F", True, anchor="m", name="Big number")
            elif a["big"]:
                nl = a["words"].count("\n") + 1
                t = m - (28 + nl * 17) / 2
                g.text(x, t - 3, w, 32, a["big"], 18, "33383F", True, anchor="m", name="Big number")
                g.text(x, t + 27, w + 14, nl * 18 + 2, a["words"], 10.5, "1B1F24", gap=.95, name="Number words")
            else:
                g.text(x + 9, m - 30, w, 60, a["words"], 10.5, "1B1F24", anchor="m", gap=.95, name="Number words")
        if proof:
            k = len(q["stats"])
            lx = X[k] - OFF[k]
            g.line(lx, m - 27 - (13 if q.get("over") else 0), lx, m + 27 + (13 if q.get("over") else 0), "3A3F46", 1.2, name="Upright rule")
            cx = lx + 50
            if q.get("over"):
                g.text(cx - 44, m - 47, 88, 32, q["over"], 10.5, "1B1F24", align="c", anchor="b", gap=.9, name="Cup name")
                cup(g, cx, m + 19, 54, "ruled")
            else:
                cup(g, cx, m, 56, "ruled")
            tx = cx + (47 if k == 3 else 54)
            if q.get("years"):
                for (yr, t), yy in zip(q["years"], (m - 19, m + 19)):
                    g.text(tx, yy - 17, 38, 34, yr, 10.5, "1B1F24", True, name="Prize year")
                    g.text(tx + 41, yy - 17, 1336 - tx - 41, 34, t, 10.5, "1B1F24", gap=.93, name="Prize")
            else:
                P = q["prizes"]
                g.text(tx, m - st / 2 + 3, 1338 - tx, st - 6, "\n".join(P), 10.5, "1B1F24", anchor="m", after=3 if len(P) < 4 else 0, gap=.97, name="Prize")


def draw(s, c):
    (glow if c["look"] == "glow" else ruled)(Stage(s), c)


make("credential_stat_rows", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
