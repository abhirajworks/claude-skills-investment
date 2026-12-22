"""Twin theme lists: two lettered lists side by side, each under its own bar, with large icon discs. The last item on the left opens into a small tree.
One idea: two hues part the two lists, and the tree shows that one item holds more than the others.
Takes 2 or 3 items with 2 to 4 branches on the left and 4 to 6 themes on the right."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *

CONTENT = {
    "title": "Hotel guests name six wishes, and five changes answer all of them", "sub": "Taken from 2,600 cards that guests filled in on their last morning", "no": 11, "report": "Report name", "source": "Source: Guest cards, spring and summer",
    "left": "What Guests Ask For", "right": "What the Hotel Will Change",
    "items": [("key-round", "A Room Key Without a Queue"), ("alarm-clock", "A Late Breakfast at the Weekend"), (("bed-double", "moon-star"), "One Good Night of Sleep")],
    "branches": [("lamp", "A Light Next to the Bed"), ("blinds", "Dark Curtains"), ("air-vent", "Cool and Fresh Air"), (("door-closed", "volume-x"), "No Noise From the Hall")],
    "themes": [(("bed-double", "sparkles"), "New Beds and Lights in Two Winters"), (("smartphone", "lock-open"), "Door Codes on the Phone"), (("door-closed", "shield-check"), "Thicker Doors and Curtains"), (("thermometer", "wind"), "One Dial for Heat and Air"), (("coffee", "clock"), "Breakfast Until Eleven")]}
ALT = dict(CONTENT, title="Two items and four themes leave more air", items=CONTENT["items"][1:], branches=CONTENT["branches"][:3], themes=[CONTENT["themes"][i] for i in (0, 2, 3, 4)])
STRESS = dict(CONTENT, title="Six themes with long names still keep their discs in line",
              items=[("key-round", "A Room Key Without a Queue at the Front Desk"), ("alarm-clock", "A Late Breakfast at the Weekend and on Holidays"), CONTENT["items"][2]],
              themes=[(i, t) for (i, _), t in zip(CONTENT["themes"], ("New Beds for All 140 Rooms in Two Winters", "Door Codes That Arrive on the Phone", "Thicker Doors and Curtains on the Street Side", "One Dial for Heat and Air in Each Room", "Breakfast Until Eleven on Four Days a Week"))] + [(("lamp", "zap"), "Lights That Guests Can Set From the Bed")])
NOTES = "Left: 2 or 3 items, the last one opens into 2 to 4 branches. Right: 4 to 6 themes. Names up to 50 letters. The two hues can be set with hues."


def draw(s, c):
    bankpage(s, c, c["no"])
    a_, b_ = (HUES[q] for q in c.get("hues", ("blue", "teal")))
    navy = NAVY if a_ is HUES["blue"] else a_[0]
    bar_head(s, 40, 677, c["left"], navy)
    bar_head(s, 723, 1362, c["right"], "12857A" if b_ is HUES["teal"] else b_[1])
    n, m = len(c["items"]), len(c["branches"])
    p = (734 - 186) / (n + m)
    r = min(30, p * .41)
    y = lambda k: 186 + p * (k + .5)  # noqa: E731
    for k in range(m):                                          # the tree behind the discs
        path(s, [(69, y(n - 1) + r), (69, y(n + k)), (126, y(n + k))], "8DB4DF" if a_ is HUES["blue"] else a_[2], 1.25, name="Tree line")
    for k, (icn, t) in enumerate(c["items"]):
        disc_icon(s, icn, 69, y(k), r, navy)
        rich(s, 132, y(k) - 16, 160, y(k) + 16, f"{chr(65 + k)}.", 16, a_[1], True, anchor="m", name="Item letter")
        rich(s, 157, y(k) - 16, 676, y(k) + 16, t, 16, DARK, True, anchor="m", name="Item")
        ln(s, 125, y(k) + p / 2, 677, y(k) + p / 2, "9AA0A8", .9, dash="sysDash", name="Item rule")
    for k, (icn, t) in enumerate(c["branches"]):
        disc_icon(s, icn, 154, y(n + k), r, "D3E1F3" if a_ is HUES["blue"] else a_[3], "0B2A4A")
        rich(s, 217, y(n + k) - 16, 672, y(n + k) + 16, t, 15.5, DARK, True, anchor="m", name="Branch")
        if k < m - 1:
            ln(s, 217, y(n + k) + p / 2, 677, y(n + k) + p / 2, "9AA0A8", .9, dash="sysDash", name="Branch rule")
    ln(s, 40, 734.5, 677, 734.5, a_[1], 1.5, name="Foot rule")
    q = len(c["themes"])
    p = (736 - 185) / q
    r = min(36, p * .42)
    for k, (icn, t) in enumerate(c["themes"]):
        yy = 185 + p * (k + .5)
        disc_icon(s, icn, 759, yy, r, "12857A" if b_ is HUES["teal"] else b_[1])
        rich(s, 816, yy - 16, 842, yy + 16, f"{chr(65 + k)}.", 16, "12857A" if b_ is HUES["teal"] else b_[1], True, anchor="m", name="Theme letter")
        rich(s, 846, yy - 16, 1360, yy + 16, t, 16, DARK, True, anchor="m", name="Theme")
        if k < q - 1:
            ln(s, 811, yy + p / 2, 1362, yy + p / 2, "9AA0A8", .9, dash="sysDash", name="Theme rule")
    ln(s, 725, 734.5, 1362, 734.5, "12857A" if b_ is HUES["teal"] else b_[1], 1.5, name="Foot rule")


make("twin_theme_lists", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
