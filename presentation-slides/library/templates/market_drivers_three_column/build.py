"""Market drivers in three columns.
Idea: need on the left, the reasons for it in the middle, the size of the prize on the right. The middle column numbers the
drivers and puts a chart inside the first one. Takes 1 or 2 panels in each column, 3 or 4 drivers and 3 to 5 slices."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

F5 = ["HM", "CA", "CB", "CC", "CD"]
CONTENT = dict(
    title="Flood Repair at Home: What Should Drive Work to 2028", sub="More homes stand on low land, the drains are old and storms are shorter and harder", icon="cloud-rain", no=36,
    columns=[
        [dict(kind="cols", head="Home has the most flooded homes", unit="Homes flooded in a year (thousand)", data=list(zip(F5, [43, 36, 19, 12, 7])), lit=[0], flags=True),
         dict(kind="donut", head="Most water comes from drains", unit="Where the water comes from (%)", note="Blocked drains cause more damage than all other reasons together", big=14, cx=.545, r=86, hole=.66, wl=86, wr=64, note_w=.84, air=20, edge=6,
              parts=[("Blocked\ndrains", 58), ("Rivers", 17), ("Pipes", 11), ("Sea", 5), ("Others", 9)])],
        [dict(kind="numbers", head="Why more homes take in water", items=[
            dict(head="More homes on low land", chart=dict(note="The share of homes near a river rises from 14% to 20% by 2026", unit="Homes near a river (Mn)", data=[("2004", 1.4), ("2010", 1.9), ("2016", 2.7), ("2022", 3.6), ("2026P", 4.4), ("2028P", 4.8)], lit=[4, 5])),
            dict(head="Hard city ground", text="Streets and car parks let **no rain into the soil**, so it runs to the lowest door"),
            dict(head="Old and narrow drains", text="Most city drains were built for half of the rain that falls in a storm today", fact=("cloud-rain^waves", "About 61,000 km of drains")),
            dict(head="More sudden storms", text="A month of rain now falls within two days, above all in late summer when the ground is dry")])],
        [dict(kind="cols", head="Repairs: 39,000 to 43,000 by 2028", unit="Homes repaired in a year (thousand)", data=[("2018", 17), ("2023", (26, 28)), ("2028P", (39, 43))], arrows=[(0, 1), (1, 2)]),
         dict(kind="stack", head="Market to reach USD 152 to 168 Mn", unit="Flood repair market size (USD Mn)", legend=[("Large repair firms", 0)],
              cols=[("2018", [4, 45]), ("2023", [(11, 13), (78, 84)]), ("2028P", [(34, 38), (118, 130)])])]],
    source="Source: sample data for this template\nNote: P marks a projected year. Ranges show the low and the high case. {codes}. Replace with the real source and date.", report="Regional Repair Report  |  Month Year")
ALT = dict(CONTENT, title="Laundry Shops at Home: What Should Drive Sales to 2028", sub="Sales should reach USD 73 Mn, and chains should grow the fastest", icon="washing-machine", no=88, geo=1, columns=[
    [dict(kind="stack", head="Sales should grow at 11% a year", at=451, unit="Sales of laundry shops (USD Mn)", legend=[("Chains", 0), ("Single shops", 1), ("Pick up", 2)], grow=["total", 1, 0], show_all=True, drop=14,
          cols=[("2020", [3, 24, 7]), ("2024", [6, 33, 9]), ("2028P", [13, 41, 19])]),
     dict(kind="pins", head="Few homes use a laundry shop yet", at=451, items=["**Three homes in four** wash all clothes by hand or in one small machine", "**Only 8% of homes** use a laundry shop in a normal week", "**Five hours a week** go into washing, drying and ironing in a home with two children"])],
    [dict(kind="cols", head="Few homes have water all day", unit="Homes with water all day (%)", data=list(zip(F5, [31, 44, 62, 78, 97])), lit=[0], flags=True, fmt="{}%"),
     dict(kind="icons", head="Other reasons to wash outside", at=451, items=[dict(icon="building-2", text="Small flats, no\nbalcony"), dict(icon="zap-off", text="Power cuts in\nsummer"), dict(icon="briefcase", text="Both parents\nat work"), dict(icon="shirt", text="Clothes that\nneed care")])],
    [dict(kind="donut", head="Most orders are for daily clothes", unit="Share of all orders (%)", note="Daily clothes are **more than half** of all orders", note_w=1, r=86, cx=.56, hole=.68, wl=78, wr=50, air=20,
          parts=[("Daily\nclothes", 57), ("Bed linen", 18), ("Suits and\ndresses", 14), ("Others", 11)]),
     dict(kind="cols", head="The north has 39% of all shops", at=463, unit="Laundry shops by region (%)", data=[("North", 39), ("Coast", 27), ("Centre", 18), ("South", 11), ("Hills", 5)], lit=[0], fmt="{}%")]],
    source="Source: sample data for this template\nNote: P marks a projected year. {codes}. Replace with the real source and date.", report="Regional Laundry Report  |  Month Year")
STRESS = dict(CONTENT, no=62, columns=[
    CONTENT["columns"][0],
    [dict(kind="numbers", head="Why more homes take in water", items=[
        dict(head="More homes on low land", text="A home on low land is **three to four times** as likely to flood within ten years", strip=[("6%", "On a hill", "3x to 4x", "18% to 24%", "On low land")]),
        dict(head="Hard ground and old drains", text="Paved streets and old drains together cause **61% to 66%** of all floods in homes", strip=[("22%", "1995", "2x", "44%", "2022", "Paved city ground"), ("9%", "1995", "3x", "27%", "2022", "Drains over 60 years old")]),
        dict(head="More sudden storms", text="A month of rain now falls within two days, and dry ground cannot take it in"),
        dict(head="Rooms below the street", text="More people sleep and work in the cellar, so each flood costs a family far more")])],
    CONTENT["columns"][2]])
NOTES = ("Market drivers in three columns. columns: 3 lists of 1 or 2 panels, each with a head and a kind (cols, stack, donut, numbers, pins, icons, medals, points or bullets). numbers: 3 or 4 drivers, each with a head and text, "
         "and one of chart, fact (icon, words) or strip (before, name, change, after, name). Rates come from the data and the years in the labels.")
GEO = [[(139, 372, 165, 346), (530, 387, 550, 367), (935, 403, 978, 329)], [(139, 397, 155, 353), (556, 387, 577, 346), (966, 372, 987, 330)]]


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"])
    columns_page(s, c, GEO[c.get("geo", 0)])


make("market_drivers_three_column", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
