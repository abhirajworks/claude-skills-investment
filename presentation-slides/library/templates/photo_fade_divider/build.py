"""Picture section page. The photo fills the slide and melts into white on the left third. A number stands under a thin accent arch,
the section name sits on an accent rule, and two or three lines under it say what the section proves. A white foot strip with a
raised tab holds the page number. "photo" and "focus" as on the picture cover. With no path a plain road and skyline stand in."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames import *

CONTENT = {"firm": "Firm Name", "num": "2", "title": "The Shape of Fresh Food", "sub": "Shoppers buy smaller baskets more often, and the stores near home win most of those trips", "no": 11, "photo": "", "focus": "right", "stand_in": "bright"}
ALT = {"firm": "Firm Name", "num": "3", "title": "Water Works", "sub": "Old pipes cost more than new ones", "no": 31, "photo": "", "focus": "centre", "stand_in": "dark"}
STRESS = {"firm": "Longer Firm Name", "num": "12", "title": "How Farmers Choose\nTheir Next Machine", "sub": "Four questions that a farm family asks before it buys, leases or repairs, set out in the order they come up", "no": 141, "photo": "", "focus": "right", "stand_in": "dark"}
NOTES = ("Add photo: put the path of a wide picture in CONTENT['photo'], or delete the group 'Stand-in, replace with a photo' and place your own picture behind the fade. "
         "The photo must fit the subject of the section and be at least 3840 pixels wide. focus: left, centre, right, top, bottom. Title 1 or 2 lines of up to 24 letters, line under it up to 3 lines.")


def draw(s, c):
    picture_page(s, c, "road")
    melt(s, 39, 72, 12)
    melt(s, 0, 46, 90, "FFFFFF", 88, name="Fade to the sky")
    foot_tab(s, WHITE)
    put(s, 10.3, .1, 2.85, .24, c["firm"], 14, "14181D", True, name="Firm name", align="r", anchor="m")
    k = c["title"].count("\n") + 1
    up = .58 * (k - 1)
    # the arch over the number: two straight legs and a round head, open at the foot
    x, y, w, h, r = .95, 2.33 - up, 1.04, .80, .30
    pts = [(x, y + h), (x, y + r)] + arc(x + r, y + r, r, 180, 270, 10) + arc(x + w - r, y + r, r, 270, 360, 10) + [(x + w, y + h)]
    fade_line(s, pts, MID, 1.5, ((0, 100), (70, 100), (100, 25)), ang=90, name="Number arch")
    put(s, x, y + .16, w, h - .10, c["num"], 34, SKY, True, name="Number", align="c", anchor="m")
    big_title(s, .94, 3.22 - up - .09 * (k - 1), 5.2, .60 + .56 * (k - 1), c["title"], 32, "2B3848", False, gap=.95, anchor="b")
    reach = max(4.53, max(width(t, 32) for t in c["title"].split("\n")) + .05)
    line(s, .945, 3.865, .945 + reach, 3.865, MID, 1.75, name="Title rule")
    put(s, .96, 3.98, 4.6, 1.05, c["sub"], 20, "44546A", name="Section line", gap=.98, font=LIGHT)
    put(s, 12.5, 7.17, .68, .24, str(c["no"]), 11, SLATE, name="Page number", align="r", anchor="m")


make("photo_fade_divider", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
