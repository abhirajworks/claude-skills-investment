"""Blank design template: pillar columns with numbered items. A frame line splits by a bracket into 3 to 5 blue pillar heads,
each with an icon, a heading and a support line; under each head a spine carries numbered items, numbered on across the page.
A closing line under a navy rule says what the frame adds up to. Form taken from a professional deck, and made richer.
All words live in CONTENT; draw() holds layout only. Needs qkit.py in this folder. All editable PowerPoint, no pictures.
Each pillar is one named group with its head, spine, numbers and items."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, group, make, mark, named, plain, poly, rule, tidy_footer, write)
from kit import lines_needed  # noqa: E402

ITEM = "Lead words | x"
TAILS = ["one record for each customer", "one view across all channels", "ranked by lifetime value", "set once and used by all", "made weekly and reused often", "tuned every quarter",
         "agreed by every team", "credit split by each touch", "two live tests each month", "set jointly with finance", "one squad for each goal", "one shared roadmap"]
BODIES = ["What we know about each customer and where it sits", "How we run campaigns and decide what to test", "How we measure results and link them to spend",
          "Who does the work and how teams share it", "How partners and tools fit around the team", "How the plan scales from pilot to the whole firm"]
LEADS = ["Data audit", "Customer view", "Segments", "Campaign rules", "Content engine", "Media mix", "Shared KPIs", "Attribution",
         "Test plan", "Team goals", "Working ways", "Partners", "Data owner", "Spend review", "Skills plan", "Tool stack", "Budget link", "Review cycle", "Pilot plan", "Scale plan"]
ICONS = ["database", "settings", "bar-chart-3", "users", "shield-check", "globe"]
WORDS = ["one", "two", "three", "four", "five", "six"]


def pillar(k, n=3, item=ITEM):
    return {"heading": ["Data", "Campaigns", "Measurement", "People", "Partners", "Scale"][k], "icon": ICONS[k],
            "body": "Short supporting line goes here, to say what this pillar covers and why",
            "items": [item] * n}


def page(cols, n=3, **kw):
    d = {"title": "Action title states the finding in one full sentence", "source": "Source: add source",
         "frame": "Frame label | what the four pillars measure together, and why they are read as one frame here",
         "hero": 0, "close_value": "Rs XX Cr", "close": "So what | short closing line on what the frame adds up to, and why the number on the left matters to the reader",
         "pillars": [pillar(k, n) for k in range(cols)]}
    d.update(kw)
    return d


CONTENT = page(4, 3)
ALT = [page(3, 4), page(5, 3), page(4, 2)]
for k, p in enumerate(ALT[1]["pillars"]):
    p.update(heading=f"Pillar {WORDS[k]}", body="Short line on what this pillar covers")
LONG = "Longest lead words | a longer line runs on here"
STRESS = page(4, 4, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
              frame="A longer frame label | a longer line on what the pillars measure together, and why they are read as one frame across the page",
              close_value="Rs 1,250 Cr", close="So what: | a longer closing line on what the frame adds up to, and why the number on the left matters to the reader here")
for p in STRESS["pillars"]:
    p.update(heading="A longer pillar heading", body="A longer supporting line goes here, to say what this pillar covers", items=[LONG] * 4)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Frame line 130, bold lead words first, then a bar. Pillar heading 24 with 3 or 4 pillars, 14 with 5. Pillar line 75 with 3 or 4 pillars, 40 with 5.
Items: 55 each, lead words and one short line, up to 4 a pillar. Closing number 12, for example Rs 1,250 Cr. Closing line 120. Numbers run on across the page by themselves.
Bold lead words: in CONTENT write 'Lead words | the rest'; in PowerPoint select the first words and bold them.
Pillar heads share one blue; the lead pillar is navy and wider: set "hero" in CONTENT, or swap fills in PowerPoint. The first item of each pillar leads it, in larger type with a navy disc.
To add or remove a pillar or an item, start from the alt file: slide 2 has 3 pillars of 4 items, slide 3 has 5 pillars of 2, slide 4 has 4 pillars of 2. The main file has 4 pillars of 3.
Each pillar is one group with its head, spine, numbers and items, so copy or delete the group and space the rest evenly."""

GAP = 0.30           # one gutter between pillars
ROOF_Y, ROOF_H = TOP + 0.04, 0.54
HEAD_Y = ROOF_Y + ROOF_H + 0.08
HEAD_H = 1.72        # filled pillar head
TIP = 0.20           # head points down at its items
HERO_W = 1.0         # every pillar keeps the column grid; the lead pillar is marked by its fill
ITEM_Y = HEAD_Y + HEAD_H + TIP + 0.12
CLOSE_Y = BOTTOM - 0.56
DISC = 0.33
AXIS = 0.17          # item spine, from the pillar left edge (heads end in a rule, so the spine drops from it)
TEXT_X = 0.48        # one text edge for the items
KEY_PT = 14


def ground(s):
    """A white page ground under the content, so the template corner art stays out of the text."""
    named(box(s, 0, TOP - 0.02, 13.333, 7.2 - TOP, fill=WHITE), "Page ground")


def one_pillar(s, k, p, x, w, start, hero):
    p = dict(p, body=BODIES[k % len(BODIES)])
    role = f"Pillar {k + 1}"
    g = group(s, role)
    cxm = x + w / 2
    tip = TIP + (0.06 if hero else 0)
    if hero:
      hb = HEAD_Y + HEAD_H - tip          # the point ends on the same line as the other heads' rules
      poly(g, [(x, HEAD_Y), (x + w, HEAD_Y), (x + w, hb), (cxm, HEAD_Y + HEAD_H), (x, hb)],
         NAVY if hero else BLUE, f"{role} head")
    isz = 0.62 if hero else 0.54
    mark(g, p["icon"], cxm - isz / 2, HEAD_Y + 0.70 - isz, isz, WHITE if hero else NAVY, f"{role} icon", 2.25)
    write(g, x + 0.1, HEAD_Y + 0.74, w - 0.2, 0.38, [(p["heading"], 1, True)], f"{role} heading", pt=H_PT, color=WHITE if hero else NAVY, floor=MIN_PT,
          anchor=MIDDLE, align=PP_ALIGN.CENTER)
    write(g, x + 0.14, HEAD_Y + 1.10, w - 0.28, 0.62, [(p["body"], 1, False)], f"{role} line", color=WHITE if hero else INK, floor=MIN_PT, align=PP_ALIGN.CENTER)
    if not hero:
        rule(g, x, HEAD_Y + HEAD_H, x + w, HEAD_Y + HEAD_H, f"{role} head rule", color=NAVY, w=2.0)
    items = p["items"]
    n = len(items)
    top, bot = ITEM_Y, CLOSE_Y - 0.08

    slot = (bot - top) / n
    cx = x + AXIS
    tx = x + TEXT_X
    for j, it in enumerate(items):
        it = f"{LEADS[(start + j - 1) % len(LEADS)]} | {TAILS[(start + j - 1) % len(TAILS)]}"
        y = top + j * slot
        key = False
        d = named(box(g, cx - DISC / 2, y, DISC, DISC, fill=NAVY if key else "2E7AA6", kind=MSO_SHAPE.OVAL, paras=[(str(start + j), 1, True)], pt=BODY_PT,
                      color=WHITE, inset=0.0), f"{role} item {j + 1} number")
        d.text_frame.margin_top = d.text_frame.margin_bottom = 0
        th = min(slot - 0.06, 0.62)            # each item's first line sits level with its number; a second line runs below
        tb = write(g, tx, y + DISC / 2 - 0.12, x + w - tx, th, [(plain(it), 1, False)], f"{role} item {j + 1} text", pt=KEY_PT if key else BODY_PT, floor=MIN_PT)
        bold_leads(tb, [it])


def draw(s, c):
    ground(s)
    ps = c["pillars"][:5]
    n = len(ps)
    hero = c.get("hero", 0)
    unit = (R_ - L - (n - 1) * GAP) / (n - 1 + HERO_W)
    # the frame is one roof over all the pillars
    g = group(s, "Frame")
    tb = write(g, L, ROOF_Y, R_ - L, ROOF_H, [(plain(c["frame"]), 1, False)], "Frame line", pt=KEY_PT, floor=MIN_PT, anchor=MIDDLE)
    bold_leads(tb, [c["frame"]])
    tb.text_frame.paragraphs[0].runs[0].font.color.rgb = __import__("kit").rgb(NAVY)
    start, x = 1, L
    for k, p in enumerate(ps):
        w = unit * (HERO_W if k == hero else 1)
        one_pillar(s, k, p, x, w, start, k == hero)
        start += len(p["items"])
        x += w + GAP
    g = group(s, "Closing line")
    vw = 1.55
    rule(g, L, CLOSE_Y, R_, CLOSE_Y, "Closing rule", color=NAVY, w=1.5)
    hw = unit * HERO_W if hero == 0 else 0
    if hw:                                       # a heavy tab under the lead pillar ties the closing number to it
        named(box(g, L, CLOSE_Y - 0.03, hw, 0.06, fill=NAVY), "Closing tab")
    write(g, L, CLOSE_Y + 0.04, vw, BOTTOM - CLOSE_Y - 0.04, [(c["close_value"], 1, True)], "Closing number", pt=22, color=NAVY, floor=16, anchor=MIDDLE)
    rule(g, L + vw + 0.20, CLOSE_Y + 0.14, L + vw + 0.20, BOTTOM - 0.10, "Closing divider", color=PALE, w=1.0)
    tb = write(g, L + vw + 0.42, CLOSE_Y + 0.04, R_ - L - vw - 0.42, BOTTOM - CLOSE_Y - 0.04, [(plain(c["close"]), 1, False)], "Closing text", pt=KEY_PT,
               floor=MIN_PT, anchor=MIDDLE)
    bold_leads(tb, [c["close"]])
    tidy_footer(s)

if __name__ == "__main__":
    make("s7_d3p6", draw, CONTENT, "s7_d3p6.pptx", NOTES)
    make("s7_d3p6", draw, ALT, "s7_d3p6_alt.pptx", NOTES)
    make("s7_d3p6", draw, STRESS, "s7_d3p6_stress.pptx", NOTES)
