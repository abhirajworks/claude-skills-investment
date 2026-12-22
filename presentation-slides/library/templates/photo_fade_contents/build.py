"""Contents page beside a picture. The list stands on the white half at the left: number, section name, a fine leader line and the
page. The photo fills the right half and melts into white behind the page numbers. A two line heading sits at the top left.
Takes 4 to 10 sections. "photo" and "focus" as on the picture cover. With no path a plain bridge stands in."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames import *

CONTENT = {"firm": "Firm Name", "over": "What is", "title": "Inside", "no": 2, "photo": "", "focus": "right", "stand_in": "bright", "rows": [
    ("Why Fresh Food Moves", "05"), ("Lessons From Island Farms", "11"), ("The Greenhouse Next to the City", "17"), ("From Seed to Shelf in Twelve Hours", "26"),
    ("How Growers Choose a Site", "36"), ("Who Pays for New Glass Roofs", "43"), ("The Next Ten Harvests", "50"), ("Data Tables", "58")]}
ALT = {"firm": "Firm Name", "over": "Table of", "title": "Contents", "no": 3, "photo": "", "focus": "centre", "stand_in": "dark", "rows": [
    ("The Market Today", "03"), ("What Changes Next", "09"), ("Who Is Placed To Win", "16"), ("What We Would Do", "22"), ("Method and Sources", "30")]}
STRESS = {"firm": "Longer Firm Name", "over": "What is", "title": "Inside", "no": 12, "photo": "", "focus": "right", "stand_in": "dark", "rows": [
    ("Why Fresh Food Moves and What Slows It Down", "103"), ("Lessons From Farms on Six Islands", "109"), ("The Greenhouse Next to the City", "116"), ("From Seed to Shelf in Twelve Hours", "124"),
    ("How Growers Choose a Site for Glass", "133"), ("Who Pays for New Glass Roofs and Pumps", "142"), ("Risks, and How Contracts Handle Them", "150"), ("The Next Ten Harvests in Four Climates", "158"), ("Case Studies From Four Regions", "164"), ("Data Tables", "172")]}
NOTES = ("Add photo: put the path of a wide picture in CONTENT['photo'], or delete the group 'Stand-in, replace with a photo' and place your own picture behind the fade. "
         "The photo must fit the subject of the deck and be at least 3840 pixels wide. focus: left, centre, right, top, bottom. 4 to 10 sections, names up to 42 letters.")


def draw(s, c):
    picture_page(s, c, "bridge")
    melt(s, 52, 78, 4)
    melt(s, 0, 34, 90, "FFFFFF", 88, name="Fade to the sky")
    foot_tab(s, WHITE)
    put(s, 10.3, .1, 2.85, .24, c["firm"], 14, "14181D", True, name="Firm name", align="r", anchor="m")
    put(s, .38, .52, 5, .38, c["over"], 23, "2B3848", name="Heading line one", anchor="m", font=LIGHT)
    big_title(s, .37, .84, 5, .52, c["title"], 34, "2B3848", True, gap=.95, anchor="m")
    line(s, .39, 1.355, .39 + width(c["title"], 34, True) - .02, 1.355, MID, 1.3, name="Heading rule")
    k = len(c["rows"])
    p = min(.62, 3.92 / (k - 1)) if k < 9 else 4.45 / (k - 1)
    y0 = 2.19 if k > 5 else 2.3
    if k == 8:
        p = .49
    for i, (name, pg) in enumerate(c["rows"]):
        y = y0 + i * p
        put(s, 1.02, y - .15, .36, .3, f"{i + 1:02d}.", 14, "2B3848", name="Number", anchor="m")
        put(s, 1.39, y - .15, 4.75, .3, name, 13.5, "2B3848", True, name="Section", anchor="m")
        a = 1.39 + width(name, 13.5, True) + .10
        if a < 6.2:
            line(s, a, y + .075, 6.33, y + .075, "C3CAD3", .7, name="Leader")
        put(s, 6.36, y - .15, .42, .3, pg, 13.5, "2B3848", True, name="Page", align="c", anchor="m")
    put(s, 12.5, 7.17, .68, .24, str(c["no"]), 11, SLATE, name="Page number", align="r", anchor="m")


make("photo_fade_contents", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
