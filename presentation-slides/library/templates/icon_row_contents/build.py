"""Contents page of icon rows. Each section is a pale grey bar with a numbered block cut into its left edge, a two tone line icon,
the section name, one line in italics, and its page in a box of its own at the right. Takes 3 to 7 sections."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_frames_glyphs import *

CONTENT = {"title": "What This Paper Covers", "no": 3, "side": "For Discussion Only", "firm": "Firm Name", "rows": [
    (("clipboard-list", "monitor-check", (0,)), "The Repair Trade In Five Figures", "Owners keep their machines for longer, and a good workshop is now booked out for six weeks or more", "Slide 05"),
    ("cash in hand", "What Customers Pay For In A Workshop", "Speed, a fair price and a call when it is done", "Slide 09"),
    ("ways out", "Where A Workshop Can Go From Here", "Some stay with the family, some join a chain, and some are sold to the staff who run them", "Slide 17"),
    ("climbing blocks", "Four Workshops That Doubled Their Size", "What the owners changed first, and what they left alone", "Slide 24"),
    ("cup in hand", "What We Bring To The Owner Of A Workshop", "The people, the plan and the first steps", "Slide 35")]}
ALT = {"title": "Contents", "no": 2, "side": "For Discussion Only", "firm": "Firm Name", "rows": [
    ("pin on map", "Where The Market Stands", "Six regions, one leader in each", "Slide 03"), ("arrow in target", "Where The Growth Comes From", "Three sources that add up to the plan", "Slide 11"),
    ("umbrella over coins", "What Could Go Wrong", "Risks in order of size, with the answer to each", "Slide 19")]}
STRESS = {"title": "What This Paper Covers for the Owners of the Firm", "no": 12, "side": "For Discussion Only", "firm": "Longer Firm Name", "rows": [
    (i, "A Longer Section Name That Runs Close To The Full Width Of The Bar And Stops", "A longer line that says what the section proves, set in italics, and still ends before the page number box starts", f"Slide 1{k}4")
    for k, i in enumerate(("sheet and lens", "cash in hand", ("warehouse", "truck", (3,)), "climbing blocks", "pin on map", "ways out", "cup in hand"))]}
NOTES = "Contents page of icon rows. 3 to 7 sections. icon: one of our own drawings (cash in hand, ways out, climbing blocks, cup in hand, sheet and lens, pin on map, arrow in target, umbrella over coins), or a pair of line icons and which small stroke of the front one is in the accent. Name up to 78 letters, line up to 112 letters."


def draw(s, c):
    title(s, c["title"], .37, .2, 11.8, .5, 25, INK, True, FONT)
    line(s, .36, 1.2, 12.97, 1.2, "7C8187", 1.0, name="Title rule")
    k = len(c["rows"])
    gap = .165
    h = min(.985, (5.57 - gap * (k - 1)) / k) if k > 4 else 1.27
    if k > 5:
        gap = .12
        h = (5.57 - gap * (k - 1)) / k
    d = min(.42, h * .5)
    for i, (ic, name, sub, pg) in enumerate(c["rows"]):
        y = 1.41 + i * (h + gap)
        m = y + h / 2
        rect(s, .62, y, 11.24, h, fill="F0F1F3", name="Section bar")
        rect(s, 12.0, y, .985, h, fill="F0F1F3", name="Page box")
        rect(s, .36, m - d / 2 - .075, d + .105, d + .15, fill=WHITE, name="Number cut")
        rect(s, .38, m - d * .455, d, d * .91, fill=NAVY, name="Number block")
        put(s, .38, m - d / 2, d, d, f"{i + 1:02d}.", 15 if d > .38 else 13, WHITE, name="Number", align="c", anchor="m", font=LIGHT)
        z = min(.80, h * .72)
        duo(s, ic[0], ic[1], 1.54 - z / 2, m - z / 2, z, part=ic[2]) if isinstance(ic, tuple) else glyph(s, ic, 1.54, m, z)
        big, small = (15.5, 13) if h > .8 else (14, 12)
        t = m - (big + small) * 1.2 / 72 / 2 - .035
        put(s, 2.22, t, 9.4, big * 1.2 / 72, name, big, INK, True, name="Section name")
        italic(put(s, 2.22, t + big * 1.2 / 72 + .07, 9.5, small * 1.2 / 72, sub, small, INK, name="Section line"))
        put(s, 12.0, y, .985, h, pg, 14.5, "8B9096", name="Page", align="c", anchor="m", font=LIGHT)
    put(s, .1, 7.17, .22, .18, str(c["no"]), 9, GREY, name="Page number", align="r", anchor="m")
    rect(s, .36, 7.15, .018, .2, fill=MID, name="Foot mark")
    put(s, 10.9, 7.14, 2.07, .24, c["firm"], 13, INK, True, name="Firm name", align="r", anchor="m")
    side_note(s, 13.1, 5.4, .2, 2.0, c["side"], 8.5)


make("icon_row_contents", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
