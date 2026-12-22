"""Executive summary in numbered rows: a round number on the corner, a two tone icon, a head on a fade that melts into the page, and four or five
points with the key words in bold. The one idea: the fade leads the eye from the head to the points, so each row reads as one sentence."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

R_ = lambda head, icon, *pts: dict(head=head, icon=icon, points=list(pts))  # noqa: E731
CONTENT = {
    "title": "Night Trains on One Page", "sub": "The Beds are Full on Six Lines, and the Shortage of Carriages Will Last Until 2029", "no": 3,
    "rows": [R_("People are Back\non the Night\nTrain", "train", "Beds on the six night lines were full on four nights out of five last year, even in the wet and cold months",
                "Most guests are **between 20 and 35 years old, and one in three of them had never taken a night train before**", "**Families book the small rooms first**, often five months ahead, and they pay the full price without a question",
                "Business guests come back for one reason, **which is that they arrive in the city centre at seven in the morning**", "A bed costs about the same as a cheap hotel, so the trip itself **feels free to most of the guests**"),
             R_("There are Not\nEnough Carriages", "carriage", "Only three plants build sleeping carriages, **and their order books are full until 2029**", "Old carriages can be rebuilt in nine months, so four of the six lines **now run with carriages from the 1980s**",
                "A rebuilt carriage costs **a third of the price of a new one**, and it lasts for another **fifteen years**", "Two operators share **one pool of spare carriages**, so a broken door no longer stops a whole train", "The first new ones, ordered in 2024, have **wider beds, a shower** and a lock that opens with a phone"),
             R_("Track Fees Decide\nWhich Lines Pay", "tracks", "**Fees for the use of the track** make up 31% of all costs, **and they double on some lines at a border**", "Lines of 800 to 1,200 kilometres **earn the most, because one crew can work the full night**",
                "A stop in the middle of the night brings few guests, but **it adds forty minutes and a second fee**", "**Two states have cut the fee** for trains that run between midnight and five in the morning"),
             R_("What an Operator\nCan Do Now", "chart-ok", "Start with **one line between two large cities**, and run it on every night of the week in summer and winter", "Sell breakfast and a late checkout at a hotel near the station, **which adds a tenth to each ticket**",
                "**Rebuild ten carriages first**, and order new ones only when the beds have been full for two winters", "Ask the towns on the way to pay for the platform, **since each stop brings them guests**")]}
ALT = dict(CONTENT, title="What We Learned", sub="Three Findings From Our Visits to Forty School Meal Kitchens", no=4, rows=[
    R_("Large Kitchens\nCost Less", "cook", "A kitchen that cooks **more than 9,000 meals a day** spends a fifth less on each meal than one that cooks two thousand", "The saving comes from **bulk buying and full trucks**, and not from lower pay, which was the same in all forty kitchens",
       "Small kitchens can close half of the gap when they **share one buying desk**, and five of them now order rice together", "Fuel and packing are the two costs that still differ between kitchens, because each region has its own rules on lids"),
    R_("Fresh Food Wins\nLong Contracts", "paper", "Schools renew **nine out of ten contracts** when the menu changes each month, and only six out of ten when it stays the same all year", "A visit from the cook in the first term **cuts complaints by half**, because the children then know who makes their food and what is in it",
       "Contracts last four years on average, and **prices follow the cost of food** once a year, so neither side has to bear a sudden jump alone", "Taste tests with children matter more than the lowest price, and the winner is often the kitchen with simple dishes"),
    R_("Trained Cooks\nare Hard to Find", "staff", "It takes **four months** to fill the post of a head cook, and in the hill districts the search can take the best part of a year", "Kitchens with their own training course **lose half as many people** in the first year, even though they pay the same as all the others",
       "Two of the forty kitchens now train cooks for the others, which **pays for the course** and gives them first choice")])
STRESS = dict(CONTENT, title="Five Rows Test How Much This Summary Page Can Hold", rows=[dict(r, points=r["points"][:3]) for r in CONTENT["rows"]] + [R_("What We Do\nNot Know Yet", "look", "Nobody has asked the guests **how much more they would pay** for a bed that is wider by ten centimetres", "The plan for two new lines **depends on a tunnel** that opens in 2027 at the earliest", "The heat of a sleeping carriage in a hot summer is **measured for the first time this year**")])

NOTES = "rows: 3 to 5, each head (2 or 3 lines of 18 letters), icon (a main icon and a small lit one) and points (3 to 5 lines of up to 120 letters, key words in **bold**). Rows with more points take more height."


def draw(s, c):
    g = Stage(s)
    page_bold(g, c, c["no"])
    rows_, y0, y1, gap = c["rows"], 148, 731, 12
    n = len(rows_)
    wt = [max(4, len(r["points"])) + .35 * (len(r["points"]) > 4) for r in rows_]
    unit = (y1 - y0 - gap * (n - 1)) / sum(wt)
    edge = "B9CCE4"
    g.poly([(39, y0), (1361, y0), (1361, y1), (39, y1)], close=False, line=edge, lw=1.1, name="Summary frame")
    y = y0
    for i, r in enumerate(rows_):
        h = wt[i] * unit
        g.rect(147, y, 214, h, fill=[(0, "B7CDE8"), (55, "DCE7F4"), (100, "FFFFFF")], ang=0, name="Head fade")
        g.rect(39, y, 108, h, fill=WHITE, line=edge, lw=1.1, name="Icon cell")
        if i:
            g.rect(148, y - gap, 230, gap - .6, fill=WHITE, name="Row gap"); g.line(366, y - gap / 2, 1358, y - gap / 2, "B9C2CD", .9, dash="sysDash", name="Row rule")
        z = min(66, h - 34)
        g.icon(r["icon"] + "-base", 93 - z / 2, y + h / 2 - z / 2 + 3, z, "2B3138", 1.9, name="Icon"); g.icon(r["icon"] + "-lit", 93 - z / 2, y + h / 2 - z / 2 + 3, z, MID, 1.9, name="Icon accent")
        g.text(162, y, 206, h, r["head"], 14, "22282F", True, anchor="m", gap=1.18 if h > 116 else 1.0, name="Row head")
        shadow(g.disc(39.5, y + 11, 18.6, fill=WHITE, name="Number rim"), 3, 1, 60, 25)
        g.disc(39.5, y + 11, 16.8, fill=[(0, "3F7FC4"), (55, "1C4A80"), (100, NAVY)], ang=70, name="Number disc")
        g.text(22, y - 6, 35, 34, str(i + 1), 14, WHITE, True, "c", "m", name="Number")
        m = len(r["points"])
        st = min(28, (h - 13) / m)
        for k, t in enumerate(r["points"]):
            yy = y + h / 2 + (k - (m - 1) / 2) * st
            g.rect(367, yy - 2.6, 5.2, 5.2, fill=MID, name="Point mark")
            g.text(386, yy - 12, 972, 24, t, 12, "2B3138", anchor="m", name="Point")
        y += h + gap


make("summary_icon_rows", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
