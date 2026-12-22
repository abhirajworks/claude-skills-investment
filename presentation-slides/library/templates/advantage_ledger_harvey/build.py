"""Advantage ledger with Harvey balls: two models side by side on many factors, with a ball and a word for each and one comment per line. The one
idea: two tinted columns run the full height, so the stronger model can be seen from the balls alone, and the comment gives the reason."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

F_ = lambda name, a, b, text: dict(name=name, a=a, b=b, text=text)  # noqa: E731
CONTENT = {
    "title": "On Busy Streets a Tram Beats a Bus on Six Points Out of Nine", "sub": "A tram line costs far more to build, but it carries more people and runs for three times as long", "no": 10, "icon": "tram-front", "report": "City Transport Report [[|]] Month Year",
    "source": "**Note:** (1) One driver for the full length of the vehicle", "heads": ["Tram", "Bus"], "last": "What we found", "words": {"4": "High", "2": "Medium", "0": "Low"},
    "groups": [{"name": "What it means for the city", "rows": [
        F_("Cost of the first\nkilometre", 4, 0, "Rails, wires and stops cost about Rs 900 Mn for each kilometre, while a bus can start next week on a road that is already there"),
        F_("Years in service", 4, 2, "A tram runs for 36 years with one large repair in the middle. A city bus is sold after 12 years, when repairs cost more than it earns"),
        F_("Riders for each\ndriver", 4, 2, "One driver^(1)^ can take 240 people in a long tram and about 90 in a bus with a joint, so the wages for each trip are less than half"),
        F_("Freedom to\nchange the route", 0, 4, "A bus can go around road works or serve a new school within a week. A tram stays where its rails are, for good and for bad")]},
        {"name": "What it means for the rider", "rows": [
            F_("A smooth ride", 4, 2, "Rails have no holes, so people can read on the way, and those who stand do not need to hold on with both hands"),
            F_("Noise in the street", 0, 2, "New trams on soft track are quieter than the cars beside them. Only the bend at the market still squeals"),
            F_("Price of a ticket", 2, 2, "Both take the same card at the same price, and a change between them is free"),
            F_("Time lost in traffic", 0, 4, "The tram has its own lane on nine tenths of the way. The bus shares the road with cars and loses eleven minutes each morning"),
            F_("Trust in the\ntimetable", 4, 2, "Nine trams out of ten leave within two minutes of the printed time, and most riders say they no longer look it up")]}]}
ALT = dict(CONTENT, title="Renting the Trucks Beats Owning Them for a Young Fleet", sub="Seven factors compared for a fleet of 40 trucks over five years", icon="truck", no=11, source="**Note:** (1) Based on 60,000 kilometres a year", heads=["Rent", "Own"], words={"4": "Strong", "3": "Good", "2": "Fair", "1": "Weak", "0": "Poor"},
           report="Road Freight Report [[|]] Month Year",
           groups=[{"name": "Money", "rows": [F_("Cash at the start", 4, 0, "Rent needs one month of fees up front, while a purchase needs a fifth of the price for each truck"), F_("Cost over five years", 2, 3, "Owning is cheaper by about 6% if every truck is in use for all five years^(1)^"), F_("Easy to forecast", 4, 1, "The fee covers repairs and tyres, so the monthly cost stays the same")]},
                   {"name": "Daily work", "rows": [F_("Time off the road", 3, 2, "The rental firm sends a spare truck within a day, but owners must wait for the repair"), F_("Size of the fleet", 4, 1, "Trucks can go back with three months of notice when a contract ends"), F_("Fit for the job", 1, 4, "Owners can change the body and the lift, while a rented truck must go back as it came"), F_("Drivers", 2, 2, "Drivers see no difference between the two, as long as the cabin is new")]}])
STRESS = dict(CONTENT, title="Ten Factors and Three Groups Test the Height of This Ledger", groups=[dict(CONTENT["groups"][0], name="The city"), {"name": "The rider", "rows": CONTENT["groups"][1]["rows"][:3]}, {"name": "The trip", "rows": CONTENT["groups"][1]["rows"][3:] + [F_("Room for bikes", 4, 0, "Two bikes fit at each end of a tram after nine in the morning, while a bus has no space for them at any hour of the day")]}])

NOTES = ("groups: 1 to 3 with 6 to 10 rows in all. a and b: quarters of the ball, 0 to 4, and words names each level that is used. name: 1 or 2 lines of 19 letters. "
         "text: up to 145 letters on 2 lines. A group name must fit the height of its tab.")


def draw(s, c):
    g = Stage(s)
    page_tab(g, c, c["icon"], c["no"], "l")
    n = sum(len(q["rows"]) for q in c["groups"])
    y0, y1 = 191, 727
    st = (y1 - y0) / n
    for x, w, f, t in ((333, 108.5, "DDE5F3", c["heads"][0]), (443.5, 108.5, "E6E7E9", c["heads"][1])):
        g.frame(x, 138, w, y1 - 138, r=20, corners="tl tr", fill=f, name="Model column")
        g.text(x - 2, 149, w + 4, 36, t, 12, "14181D", True, "c", "m", name="Model name")
    # the open frame of the comment column, and the round frame of the ledger
    g.poly([(565, 138.5), (1290, 138.5)] + arc(1290, 162.5, 24, 270, 360, 10) + [(1314, 182)], close=False, line=MID, lw=1.4, name="Comment frame")
    g.text(565, 149, 740, 36, c["last"], 12, "14181D", True, "c", "m", name="Comment head")
    g.poly([(150, y0), (1290, y0)] + arc(1290, y0 + 24, 24, 270, 360, 10) + [(1314, y1), (172, y1)], close=False, line=NAVY, lw=1.6, name="Ledger frame")
    y = y0
    for gi, q in enumerate(c["groups"]):
        h = st * len(q["rows"])
        g.frame(137.5, y + (1.2 if gi else 0), 29.5, h - (1.2 if gi < len(c["groups"]) - 1 else 0), r=14, corners="tl bl", fill=NAVY, name="Group tab")
        g.text(139, y + 4, 27, h - 8, q["name"], 12, WHITE, True, "c", "m", up=True, name="Group name")
        for i, r in enumerate(q["rows"]):
            yy = y + i * st
            m = yy + st / 2
            if i or gi:
                g.line(172, yy, 1314, yy, "A9B8D6" if i else NAVY, .8 if i else 1.5, name="Row rule")
            g.text(172, yy, 158, st, r["name"], 12, "14181D", True, anchor="m", gap=.95, name="Factor")
            for x, v in ((387, r["a"]), (497.5, r["b"])):
                harvey(g, x, m - 9.5, 9.6, v, MID, 1.3)
                g.text(x - 52, m + 2, 104, 20, c["words"][str(v)], 11.5, "14181D", align="c", anchor="m", name="Ball word")
            g.text(560, yy, 746, st, r["text"], 11.5, "1B1F24", anchor="m", gap=.97, name="Comment")
        y += h


make("advantage_ledger_harvey", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
