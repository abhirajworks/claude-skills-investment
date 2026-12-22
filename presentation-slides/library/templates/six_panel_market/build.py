"""Six panel market page.
Idea: three framed columns of two panels each, read as one argument. Every panel head finishes a sentence that the chart under
it proves, and one bright column in each chart marks the point. Takes 3 columns with 1 or 2 panels each, of any panel kind."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Frozen Meals at Home: What Should Drive Sales to 2028", sub="Sales should grow faster as people cook less and more of them live alone", icon="microwave", no=23,
    columns=[
        [dict(kind="cols", head="People cook less and less", unit="Hours of cooking in a home each week", data=[("1984", 13.5), ("1994", 11.2), ("2004", 8.9), ("2014", 7.4), ("2024", 5.8)]),
         dict(kind="points", head="Time and space are both short", groups=[
             ("Less time", "because of", ["**Longer trips to work and back**", "**Both parents with a job**", "**More classes for children** (about 3 a week)", "**Later opening hours** (until about 22:00)"]),
             ("Less space", "because of", ["**Smaller kitchens in new homes**\n(6 to 9 square metres, against 11 to 14 before)", "**More flats that share a kitchen**\n(about 12%)", "**More homes with one person** (24% to 31%)"])])],
        [dict(kind="cols", head="More people live alone", unit="Homes with one person (Mn)", data=[("1984", 12), ("1994", 19), ("2004", 29), ("2014", 41), ("2022", 53), ("2024", 57)]),
         dict(kind="bullets", head="Better food changes minds as well", points=[
             "**Frozen food tastes better than it did** because plants now freeze a meal within minutes, and cooks with a known name write many of the recipes for the makers",
             "**More shops have large freezers**, which gives space for forty meals where ten stood before", "**More people trust the label** as makers print each step of the trip from the farm to the freezer"])],
        [dict(kind="cols", head="More frozen meals are sold", unit="Meals sold in a year (Mn)", data=[("2018", 12), ("2023", 19), ("2028P", 35)], arrows=[(0, 1), (1, 2)]),
         dict(kind="stack", head="Known brands are growing faster", unit="Sales (USD Mn)", legend=[("Known brands", 0)],
              cols=[("2018", [(16, 17), 29]), ("2023", [(33, 35), (37, 41)]), ("2028P", [(75, 80), (55, 65)])])]],
    source="Source: sample data for this template\nNote: P marks a projected year. Ranges show the low and the high case. Replace with the real source and date.", report="Regional Food Report  |  Month Year")
F5 = ["HM", "CA", "CB", "CC", "CD"]
ALT = dict(CONTENT, title="World Spending on School Meals Should Reach USD 164 Bn by 2028", sub="The home market has the most pupils, too few kitchens and many children who skip breakfast", icon="apple", no=49, columns=[
    [dict(kind="cols", head="Spending on school meals is growing", unit="World spending on school meals (USD Bn)", data=[("2024", 118), ("2028P", 164)], arrows=[(0, 1)]),
     dict(kind="cols", head="The home market has the most pupils", unit="Children aged 6 to 15 (Mn)", data=list(zip(F5, [251, 173, 42, 11, 9])), lit=[0], flags=True, share_name="% of\nworld", share=["18%", "12%", "3%", "1%", "1%"],
          note="Almost one in five children of this age lives in the home market", note_w=.5)],
    [dict(kind="cols", head="Home serves the most free meals", unit="Free school meals in a day (Mn)", data=list(zip(F5, [118, 37, 26, 8, 3])), lit=[0], flags=True, share_name="% of\npupils", share=["47%", "21%", "62%", "73%", "33%"],
          note="The home market serves the most meals, yet to under half of its pupils", note_w=.53),
     dict(kind="cols", head="Fewer schools have their own kitchen", unit="Schools with a kitchen (%)", data=list(zip(F5, [34, 71, 58, 92, 88])), lit=[0], flags=True, fmt="{}%")],
    [dict(kind="cols", head="More pupils arrive without breakfast", unit="Pupils who skip breakfast (%)", data=list(zip(F5, [38.5, 17.4, 29.2, 12.3, 9.4])), lit=[0], flags=True,
          note="Long trips and an early start mean that many children do not eat before school", note_at="top"),
     dict(kind="cols", head="Pupils at home also miss more days", unit="School days missed in a year (for each pupil)", data=list(zip(F5, [11.6, 4.8, 6.2, 3.9, 3.1])), lit=[0], flags=True,
          note="Schools that serve breakfast saw fewer days missed within the first school year", note_w=.68)]],
    source="Source: sample data for this template\nNote: Data as of 2024. P marks a projected year. {codes}. Replace with the real source and date.")
STRESS = dict(CONTENT, title="Night Buses: What Should Drive Ticket Sales to 2028", sub="Sales to workers should reach about USD 41 Mn and sales to visitors about USD 95 Mn by 2028", icon="bus", no=50, columns=[
    [dict(kind="cols", head="More people work at night", unit="People who work after 22:00 (Mn)", data=[("1980", 8.4), ("1990", 11.2), ("2000", 14.9), ("2010", 19.6), ("2020", 23.1), ("2028P", 27.8)]),
     dict(kind="cols", head="More cities run a bus all night", unit="Cities with a night bus (%)", at=427, fmt="{}%", data=[("1995", 12), ("2002", 19), ("2009", 31), ("2015", 46), ("2022", 63), ("2028P", 74)])],
    [dict(kind="medals", head="Five things fill the seats", rules=True, r=24, items=[
        dict(icon="users", text="**More night workers** and **later trains** bring more people to the bus stops after midnight"),
        dict(icon="hand-coins", text="**A night ticket costs less** as cities pay a part of each trip (USD 1.40 now, USD 2.10 in 2015)"),
        dict(icon="moon", text="Cities make the trip **feel safe**, which brings back people who took a taxi before:", points=["**Bright light at each stop**", "**Cameras on all buses**", "**A guard on the busy lines** at weekends"]),
        dict(icon="smartphone", text="An app shows **where each bus is**, so nobody has to wait long in the cold"),
        dict(icon="package", text="**Parcels in the back of the bus** bring in a second income on lines that run half empty")], foot=[("96 to 98 Mn", "2028P trips a year"), ("74%", "2028P cities served")])],
    [dict(kind="stack", head="Ticket sales to night workers", unit="Ticket sales (USD Mn)", legend=[("Paid by phone", 0)], cols=[("2018", [2, (17, 18)]), ("2023", [(6, 7), (21, 23)]), ("2028P", [(15, 16), (24, 26)])], totals=["20", "29", "41"]),
     dict(kind="stack", head="Ticket sales to visitors", unit="Ticket sales (USD Mn)", legend=[("Paid by phone", 0)], cols=[("2018", [1.4, 33]), ("2023", [4.4, 52]), ("2028P", [(13, 14), 81])], totals=["34", "56", "95"])]], report="Regional Transport Report  |  Month Year")
NOTES = ("Six panel market page. columns: 3 lists of 1 or 2 panels. Each panel has a head and a kind: cols (columns, with arrows, flags, a share row or a pale note), stack (stacked columns with growth of the total and of the lit part), "
         "points, bullets, donut, medals, pins, icons or numbers. Rates come from the data and the years in the labels. A range is given as (low, high).")
GEO = [(139, 397, 165, 372), (570, 387, 591, 366), (986, 352, 1007, 330)]


def draw(s, c):
    tabpage(s, c, c["icon"], c["no"])
    columns_page(s, c, GEO)


make("six_panel_market", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
