"""Trigger rows and fund bars.
Idea: why now, beside who acts. Each reason is a row of three cells that get lighter as the words get longer, and each fund is
one bar with its plate in front and the names it owns in a dashed frame behind.
Takes 3 to 5 reasons and 5 to 8 funds."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_charts import *

CONTENT = dict(
    title="Four changes bring specialist funds into pet care", no=13, head="What has changed in the last five years",
    rows=[dict(icon="dog", name="More pets in\ncity homes", points=["**Four homes in ten** now keep a pet, against three in ten before 2020, and most new owners are **under 35**", "Owners spend about **USD 420 a year** on care for each pet, and they rarely cut it in a weak year", "Pet insurance has reached one home in eight"]),
          dict(icon="syringe", name="Better\nmedicine", points=["**New scans and surgery** let clinics treat illness that had no cure ten years ago", "Such care earns **twice the margin** of a normal visit"]),
          dict(icon="store", name="Many small\nowners", points=["**Seven clinics in ten** have one owner, and half of these owners plan to **retire within ten years**", "A group can buy at **5 times earnings** and share staff"]),
          dict(icon="calendar-check", name="Care plans\nby phone", points=["Monthly plans bring **steady income** to a clinic and lift the number of **visits by a third**", "Online advice fills the quiet hours of the day"])],
    head2="Funds that focus on pet care, and what they own", cols=("Money to invest (USD Mn)", "Groups they own"),
    funds=[("Fund A", 860, ["Vet A", "Vet B", "Lab C"]), ("Fund B", 640, ["Vet D", "Food E", "Vet F"]), ("Fund C", 515, ["Lab G", "Vet H", "Plan I"]), ("Fund D", 430, ["Vet J", "Vet K", "Food L"]), ("Fund E", 290, ["Plan M", "Vet N", "Lab O"]), ("Fund F", 240, ["Vet P", "Vet Q", "Vet R"]), ("Fund G", 155, "First purchase planned for 2025"), ("Fund H", 90, ["Lab S", "Vet T", "Food U"])],
    unit="Money the fund can still invest",
    source="Source: sample data for this template, as of March 2024. Replace with the real source and date.")
ALT = dict(CONTENT, title="Three changes bring property funds into cold storage", head="What has changed in the last four years", rows=[
    dict(icon="shopping-cart", name="Fresh food\nonline", points=["**One order in six** now holds fresh food, so grocers need chilled space close to each large city", "Orders come at all hours, and a site must load vans day and night"]),
    dict(icon="file-check", name="Longer\ncontracts", points=["Food makers **sign for ten years** when a site is built for their goods", "The rent follows the price index, which funds like"]),
    dict(icon="leaf", name="Lower\npower cost", points=["New plant and solar roofs **cut the power bill by a third**", "Lenders give a better rate to sites that use less power"])],
    head2="Funds that focus on cold storage, and the sites they own", cols=("Money to invest (USD Mn)", "Sites they own"), funds=[("Fund J", 1240, ["Site A", "Site B", "Site C"]), ("Fund K", 780, ["Site D", "Site E", "Site F"]), ("Fund L", 610, ["Site G", "Site H", "Site I"]), ("Fund M", 350, "First site opens in 2025"), ("Fund N", 210, ["Site J", "Site K", "Site L"])])
STRESS = dict(CONTENT, title="Five changes in the market bring many specialist funds into pet care", rows=CONTENT["rows"] + [dict(icon="shield-check", name="Clear rules\nfor clinics", points=["**One licence** now covers all clinics of a group, so a new site can open in weeks"])], funds=[(a, b * 13, d) for a, b, d in CONTENT["funds"]])
NOTES = ("Trigger rows and fund bars. rows: 3 to 5 (icon, name, 1 to 3 points), row height follows the words. funds: 5 to 8 (name, size, three names or one sentence). All names go through the logo helper.")


def draw(s, c):
    plainpage(s, c, c["no"])
    sec(s, 42, 149, 640, c["head"], 14.5)
    R = c["rows"]
    pt, w = 11, 388
    need = [sq_height(q["points"], pt, w, 6, 20) + 18 for q in R]
    g = 26 if len(R) < 5 else 14
    free = (737 - 189 - g * (len(R) - 1) - sum(need)) / len(R)
    if free < -1:
        from avkit import WARN
        WARN.append(f"FIT rows: {-free * len(R):.0f} units too long")
    y = 189
    for q, h in zip(R, need):
        h += free
        box(s, 41, y, 101, h, fill="E3EEF9", name="Icon cell")
        fico(s, q["icon"], 91.5, y + h / 2, 54, NAVY, 1.5)
        box(s, 142, y, 121, h, fill="B7D4F1", name="Name cell")
        txt(s, 152, y, 109, h, q["name"], 12, NAVY, True, anchor="m", name="Reason name")
        box(s, 272, y, 413, h, fill="F3F4F6", name="Text cell")
        marks_mid(s, 283, y + 2, y + h - 2, w + 8, q["points"], pt, 6)
        y += h + g
    dashes(s, 701, 152, 701, 736)
    sec(s, 719, 149, 640, c["head2"], 14.5)
    for t, x, k in ((c["cols"][0], 869, "l"), (c["cols"][1], 1112, "c")):
        txt(s, x, 190, 249, 20, t, 11.5, INK, True, align=k, anchor="m", name="Column head")
    F = c["funds"]
    n = len(F)
    st = 482 / n
    top = max(q[1] for q in F)
    h = min(42, st - 16)
    lab = max(tw(num(q[1]), 12) for q in F) + 20
    k = (1112 - 869 - lab) / top
    for i, (t, v, own) in enumerate(F):
        cy = 217 + st * (i + .5)
        plate(s, 738, cy - 19, 118, 38, t, 12, rim="C3CCD6")
        box(s, 869, cy - h / 2, v * k, h, fill=SOFT["teal"], name=f"Bar {t}")
        txt(s, 869 + v * k + 8, cy - 10, 70, 20, num(v), 12, INK, anchor="m", name="Bar value")
        dash_box(s, 1116, cy - 22, 245, 44, MID, 1.25, 2, name="Holdings frame")
        if isinstance(own, str):
            txt(s, 1122, cy - 20, 233, 40, own, 11, INK, align="c", anchor="m", name="Holdings words")
        else:
            for j, o in enumerate(own):
                plate(s, 1123 + 78 * j, cy - 14, 74, 28, o, 10.5, rim="D5DAE0")
    keys(s, 985, 721, [(c["unit"], SOFT["teal"])], 11)


make("trigger_rows_fund_bars", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
