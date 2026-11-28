"""Blank design template: a statement panel and one snaking path. A full height blue panel with an arrow edge holds the statement and a
star emblem; its point feeds one thin path that runs through numbered discs, turns back at the end of each row and ends in an arrow
at the last, larger disc. Each disc has its belief below it, with bold key words.
Form taken from a professional deck (photo panel, six red numerals joined by thin arrows), made better: the thin arrows become one continuous path, the
numbers sit in discs on that path, the last belief is the hero, and the photo becomes an editable emblem.
All words live in CONTENT; draw() holds layout only. Takes 4, 6 or 8 beliefs. Needs qkit.py and dkit.py in this folder. All editable PowerPoint."""
import math

from dkit import ground
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  arc_pts, bold_leads, box, curve, group, make, mark, named, plain, poly, rgb, rule, tidy_footer, write)

B = "Key | NOTE"
WORDS = ["one", "two", "three", "four", "five", "six", "seven", "eight"]


BN = ["Engage, do not tell", "Talk both ways", "Sponsors matter", "Tell real stories", "Keep it human", "Plan it early", "Measure it", "Repeat it"]
BT = ["so people own the change, not just hear about it in a memo", "because people commit to what they helped shape and test", "since line leaders carry the message furthest down the line to staff", "that people can see themselves in at work, in their own team", "as people still want to hear it from people they trust", "and build it into the plan from day one of the work"]
BK = ["Talk builds commitment", "Two way beats one way", "Sponsors give leverage", "Stories land", "People want people", "Start early"]


def beliefs(n, t=B):
    return [{"heading": BN[i % 8], "text": t.replace("Key", BK[i % 6]).replace("NOTE", BT[i % 6])} for i in range(n)]


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "panel": {"kicker": "Six beliefs on", "statement": "engaging for results", "line": "Short line that frames the beliefs, says who holds them, why they matter and where they came from", "icon": "star"},
    "beliefs": beliefs(6),
}
ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit", beliefs=beliefs(4))
ALT2 = dict(CONTENT, beliefs=beliefs(8, "Key phrase | short line on what this means"))
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              panel={"kicker": "A longer short lead-in on", "statement": "the big idea of the whole page", "line": "A longer line that frames the beliefs, says who holds them and why", "icon": "star"},
              beliefs=[{"heading": "A longer belief heading", "text": "A longer key phrase | a longer line on what this belief means and why"}] * 6)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Panel lead-in 26, statement 34, panel line 60. Belief heading 24; belief text 80, with a bold key phrase of three to five words.
The path is one line: drag its points, or start from the alt file for another count. Each belief is one group: disc, heading and text.
The last disc is the hero: larger and navy, because the path ends there.
Start from the alt file: slide 2 has 4 beliefs, slide 3 has 8. The main file has 6."""

PW = 3.46              # panel width
TIP = 0.42
X0 = L + PW + TIP + 0.50
DISC = 0.62
HERO_D = 0.92
TURN = 0.2            # corner radius of the path
PATH = "5E8CA8"


def panel(s, p):
    g = group(s, "Statement panel")
    y0, y1 = TOP + 0.06, BOTTOM
    ty = y0 + 1.10                  # the point sits level with the first row of the path
    x1 = L + PW
    poly(g, [(L, y0), (x1, y0), (x1, ty - 0.46), (x1 + TIP, ty), (x1, ty + 0.46), (x1, y1), (L, y1)], BLUE, "Panel shape")
    # emblem: rings and a star stand in for a photo
    cx, cy, r = L + PW / 2 - 0.1, ty + 1.30, 1.00
    named(box(g, cx - r, cy - r, 2 * r, 2 * r, line=WHITE, lw=1.0, kind=MSO_SHAPE.OVAL), "Emblem outer ring")
    named(box(g, cx - r * 0.72, cy - r * 0.72, 2 * r * 0.72, 2 * r * 0.72, fill=NAVY, kind=MSO_SHAPE.OVAL), "Emblem disc")
    st = named(box(g, cx - r * 0.46, cy - r * 0.48, 2 * r * 0.46, 2 * r * 0.46, fill=WHITE, kind=MSO_SHAPE.STAR_5_POINT), "Emblem star")
    for a in (-30, 60, 150):
        x, y = cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
        named(box(g, x - 0.07, y - 0.07, 0.14, 0.14, fill=WHITE, kind=MSO_SHAPE.OVAL), f"Emblem node {a}")
    tw = PW - 0.44
    tb = write(g, L + 0.22, y1 - 2.92, tw, 2.04, [(p["kicker"], 22 / HERO_PT, False), (p["statement"], 1, True)], "Panel statement", pt=HERO_PT, color=WHITE, floor=22, anchor=MSO_BOTTOM)
    rule(g, L + 0.24, y1 - 0.84, L + 1.1, y1 - 0.84, "Panel rule", color=WHITE, w=2.0)
    write(g, L + 0.22, y1 - 0.76, tw, 0.68, [(p["line"], 1, False)], "Panel line", color=WHITE, floor=MIN_PT)
    return ty


from pptx.enum.text import MSO_ANCHOR  # noqa: E402
MSO_BOTTOM = MSO_ANCHOR.BOTTOM


def corner(cx, cy, a0, a1):
    return arc_pts(cx, cy, TURN, a0, a1, 8)


def draw(slide, content):
    ground(slide)
    ty = panel(slide, content["panel"])
    bs = content["beliefs"][:8]
    n = len(bs)
    cols = (n + 1) // 2
    cw = (R_ - X0) / cols
    y1 = ty                                     # first row of the path
    y2 = BOTTOM - 1.95                          # second row of the path
    ym = y2 - 0.74                              # the return run, in the gap between the rows
    xr = R_ - 0.16                              # right turn
    xl = X0 + 0.08                              # left turn, clear of the discs
    # one path: from the panel point, along row one, back along the gap, along row two to the last disc
    pts = [(L + PW + TIP - 0.01, y1), (xr - TURN, y1)] + corner(xr - TURN, y1 + TURN, 270, 360)
    pts += corner(xr - TURN, ym - TURN, 0, 90) + corner(xl + TURN, ym + TURN, 270, 180)
    pts += corner(xl + TURN, y2 - TURN, 180, 90)
    pts += [(X0 + (cols - 1) * cw + 0.1, y2)]
    curve(slide, pts, "Belief path", color=PATH, w=2.25, head=False)
    for i, b in enumerate(bs):
        row, col = divmod(i, cols)
        y = y1 if row == 0 else y2
        x = X0 + col * cw
        hero = i == n - 1
        d = HERO_D if hero else DISC
        role = f"Belief {i + 1}"
        g = group(slide, role)
        sh = box(g, x, y - d / 2, d, d, fill=NAVY if hero else BLUE, kind=MSO_SHAPE.OVAL, paras=[(str(i + 1), 1, True)], pt=HERO_PT if hero else 22,
                 color=WHITE, floor=22, inset=0.0)
        named(sh, f"{role} disc")
        tx = X0 + col * cw + 0.02
        tw = cw - 0.26
        ty0 = y + 0.5
        hh = (ym - 0.08 - ty0) if row == 0 else (BOTTOM - ty0)
        tb = write(g, tx, ty0, tw, hh, [(b["heading"], H_PT / BODY_PT, False), (plain(b["text"]), 1, False)], f"{role} text", color=INK, floor=MIN_PT)
        tb.text_frame.paragraphs[0].runs[0].font.color.rgb = rgb(NAVY)
        bold_leads(tb, [b["heading"], b["text"]])
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d7p8", draw, CONTENT, "s7_d7p8.pptx", NOTES)
    make("s7_d7p8", draw, [ALT, ALT2], "s7_d7p8_alt.pptx", NOTES)
    make("s7_d7p8", draw, STRESS, "s7_d7p8_stress.pptx", NOTES)
