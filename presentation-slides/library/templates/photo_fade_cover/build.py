"""Picture cover that fades into the page. One wide photo fills the slide and melts into a near white page under the words, solid behind
the words and clear at the foot and the right. Firm name, one large title in the accent, a light subtitle, a short rule and
the date stand on the solid side. A pale foot strip with a raised tab closes the page.
"photo" is a path to any picture: it is cropped to fill, "focus" says which part to keep. With no path a plain skyline stands in."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames import *

CONTENT = {"firm": "Firm Name", "title": "Grown Close to Home", "sub": "Greenhouses, Cold Rooms and\nthe Fresh Food Question", "date": "Month Year", "photo": "", "focus": "right", "stand_in": "bright"}
ALT = {"firm": "Firm Name", "title": "Cities Ahead", "sub": "Where the next ten years\nof demand will sit", "date": "Month Year", "photo": "", "focus": "centre", "stand_in": "dark"}
STRESS = {"firm": "Longer Firm Name", "title": "Rural Clinics and\nHome Care Outlook", "sub": "Small teams, shared machines and\nthe search for steady care in\nplaces with few doctors", "date": "Report twelve, Month Year", "photo": "", "focus": "right top", "stand_in": "dark"}
NOTES = ("Add photo: put the path of a wide picture in CONTENT['photo'], or delete the group 'Stand-in, replace with a photo' and place your own picture behind the fade. "
         "The photo must fit the subject of the deck and be at least 3840 pixels wide. focus: left, centre, right, top, bottom. Title 1 or 2 lines of up to 24 letters, subtitle 1 to 3 lines of up to 34 letters.")
PAGE = "F6F7F9"


def draw(s, c):
    picture_page(s, c, "city")
    k = c["title"].count("\n") + 1
    pt = 46 if k == 1 else 38
    h = k * pt * 1.2 * .92 / 72 + .06
    top = 1.90 if k == 1 else 1.55
    m = c["sub"].count("\n") + 1
    sp = 28 if m < 3 else 23
    hs = rows(c["sub"], sp, 5.6) * sp * 1.2 / 72
    y = max(4.27, top + h + hs + .32)
    reach = max([width(t, pt, True) for t in c["title"].split("\n")] + [width(t, sp) for t in c["sub"].split("\n")])
    cx, cy, b = 1.4, 1.5, max(4.75, (y + .46 - 1.5) / .67)
    melt(s, 0, 62, 90, PAGE, 62, name="Fade to the sky")
    melt_oval(s, cx, cy, max(8.6, (.9 + reach - cx) / .60), b, PAGE)
    foot_tab(s, PAGE)
    put(s, .84, .74, 6, .5, c["firm"], 28, "14181D", True, name="Firm name", anchor="m")
    big_title(s, .9, top, 7.0, h, c["title"], pt, MID, True, gap=.92, anchor="m")
    put(s, .9, top + h + .07, 5.6, hs, c["sub"], sp, "44546A", name="Subtitle", font=LIGHT)
    line(s, .93, y, 2.03, y, MID, 1.4, name="Short rule")
    put(s, .93, y + .13, 4, .34, c["date"], 16, "44546A", name="Date", anchor="m")


make("photo_fade_cover", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
