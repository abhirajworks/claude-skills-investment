"""Then and now race track: yearly bars with a value in an oval on the left, and on the right a road from the first year to the last
with the same measures at both ends. One idea: the road and its two flags turn a before and after table into a race.
Takes 6 to 12 years and 4 or 5 measures."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

Y = list(range(2015, 2026))
CONTENT = {
    "title": "Night trains are back: 47 lines run today, up from 16 ten years ago", "sub": "New sleeping cars and shared booking brought people back from short flights", "no": 6, "report": "Report name",
    "source": "Source: Timetables, yearly reports of the rail firms  1. Counted at the first station. Sample figures.",
    "h1": "Night Train Lines Since 2015", "keys": ("Lines in use", "Travellers (m)^^1^^"),
    "bars": [(str(y), n, v) for y, n, v in zip(Y, (16, 13, 11, 12, 15, 19, 8, 17, 26, 35, 47), ("1.9", "1.6", "1.3", "1.4", "1.8", "2.4", "0.7", "2.2", "3.6", "4.9", "6.8"))],
    "years": ("2015", "2025"),
    "rows": [("Lines in Use", "16", "47"), ("Travellers\nin the Year", "1.9m", "6.8m"), ("Sleeping\nCars", "210", "640"), ("Countries\nReached", "5", "13"), ("Average\nTicket", "$74", "$89")],
    "words": ["Cheap flights closed almost a third of the lines by 2017. Then new sleeping cars and a later start won people back.", "Six in ten travellers now take the train in place of a flight, mostly for trips of 700 to 1,200 km.", "Four rail firms sell their beds on one booking page."],
    "names": ["Rail A", "Rail B", "Rail C", "Rail D"]}
ALT = dict(CONTENT, title="Seven years and four measures keep the race easy to read", bars=CONTENT["bars"][4:], years=("2019", "2025"), h1="Night Train Lines Since 2019",
           rows=[("Lines in Use", "15", "47"), ("Travellers\nin the Year", "1.8m", "6.8m"), ("Sleeping\nCars", "230", "640"), ("Countries\nReached", "6", "13")],
           words=["The number of lines has more than tripled since 2019, even though it halved for one year.", "Six in ten travellers now take the train in place of a flight."])
STRESS = dict(CONTENT, title="Twelve years of bars and longer words still leave the road clear", bars=[("2014", 18, "2.2")] + CONTENT["bars"], years=("2014", "2025"), h1="Night Train Lines Since 2014",
              rows=[("Lines in Use\nAll Year", "18", "47"), ("Travellers\nin the Year", "2.2m", "6.8m"), ("Sleeping Cars\non the Road", "235", "640"), ("Countries\nReached", "6", "13"), ("Average\nTicket", "$71", "$89")],
              words=["Cheap flights closed seven of the 18 lines by 2017. Then new sleeping cars and a later start won people back.", "Six in ten travellers now take the train in place of a flight, mostly for trips of 700 to 1,200 km that end near the city centre.", "Four rail firms sell their beds on one booking page and share the income."])
NOTES = "6 to 12 years: label, deals, value. 4 or 5 measures with a first and a last value that match the bars. Two or three short paragraphs of up to 120 letters. 2 or 4 names."


def draw(s, c):
    bankpage(s, c, c["no"])
    teal = HUES["teal"]
    bar_head(s, 40, 520, c["h1"])
    n = len(c["bars"])
    p = (708 - 194) / n
    top = max(b for _, b, _ in c["bars"])
    ln(s, 88.5, 194, 88.5, 708, "A9AEB5", 1.0, name="Bar base")
    for k, (yr, b, v) in enumerate(c["bars"]):
        y = 194 + p * (k + .5)
        h = min(24, p * .52)
        last = k in (0, n - 1)
        box(s, 89, y - h / 2, 89 + 313 * b / top, y + h / 2, fill=MID if last else "C5CAD1", name="Deal bar")
        rich(s, 40, y - 12, 86, y + 12, yr, 12.5, INK, last, anchor="m", name="Year")
        rich(s, 89 + 313 * b / top + 9, y - 12, 89 + 313 * b / top + 60, y + 12, str(b), 12.5, INK, last, anchor="m", name="Deals")
        r = min(15.5, p * .38)
        oval(s, 469 * U, (y - 6 - r) * U, 52 * U, 2 * r * U, fill=teal[3], line=teal[2], lw=1.0, name="Value oval")
        rich(s, 469, y - 6 - r, 521, y - 6 + r, v, 12, "26303C", True, "c", "m", italic=True, name="Value")
    box(s, 120, 717.5, 128, 725.5, fill="C5CAD1", name="Key mark")
    rich(s, 133, 710, 226, 733, c["keys"][0], 12.5, INK, anchor="m", name="Key")
    oval(s, 231 * U, 713 * U, 25 * U, 17 * U, fill=teal[3], line=teal[2], lw=1.0, name="Key mark")
    rich(s, 262, 710, 470, 733, c["keys"][1], 12.5, INK, anchor="m", name="Key")
    ln(s, 539.5, 151, 539.5, 731, "A9AEB5", 1.0, dash="dash", name="Page divider")
    # the road
    box(s, 698, 192, 1362, 215, fill=[(0, "8D9197"), (50, "A4A8AD"), (100, "8D9197")], ang=90, name="Road")
    for k in range(12):
        box(s, 706 + k * 54.8, 201, 752 + k * 54.8, 206, fill="FFFFFF", name="Road line")
    race_flag(s, 737, 193, 1)
    race_flag(s, 1294, 193, 1)
    rich(s, 786, 150, 900, 186, c["years"][0], 21, DARK, True, anchor="m", name="First year")
    rich(s, 1160, 150, 1275, 186, c["years"][1], 21, MID, True, "r", "m", name="Last year")
    m = len(c["rows"])
    q = (726 - 226 + 3) / m
    for k, (lab, a, b) in enumerate(c["rows"]):
        y0, y1 = 226 + k * q, 226 + (k + 1) * q - 6
        box(s, 557, y0, 693, y1, fill=[(0, "BDD3EE"), (100, "D6E4F5")], ang=0, name="Measure")
        rich(s, 561, y0, 689, y1, lab, 13.5, "1B2B45", True, "c", "m", name="Measure name")
        box(s, 700, y0, 842, y1, fill="ECEEF0", name="First value box")
        rich(s, 704, y0, 838, y1, a, 14.5, INK, align="c", anchor="m", name="First value")
        box(s, 1216, y0, 1361, y1, fill="ECEEF0", name="Last value box")
        rich(s, 1220, y0, 1357, y1, b, 14.5, MID, True, "c", "m", name="Last value")
    for k in range(m + 1):
        y = 251 + k * (694 - 251) / m
        for x in (874, 1189):
            block_arrow(s, x, y, 43, 38, 0, [(0, teal[2], 0), (45, teal[2], 70), (100, "5DB9AE", 100)], name="Race arrow", neck=.55, head=.44, fade=0)
    box(s, 905, 226, 1152, 720, fill="FFFFFF", line="E4E7EB", lw=1.0, name="Story panel")
    many = len(c["names"]) > 2
    foot = 622 if many else 660
    rich(s, 915, 236, 1142, foot, "\n".join(c["words"]), 12.5, "26303C", True, "c", "m", gap=1.10, after=17, name="Story")
    for k, t in enumerate(c["names"]):
        mark(s, 968 if k % 2 == 0 else 1090, (650 if k < 2 else 695) if many else 690, t, (3, 1, 4, 2)[k], 21, 12.5, room=(110, 34))
    ln(s, 557, 732, 1362, 732, MID, 1.5, name="Foot rule")


make("then_now_race_track", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
