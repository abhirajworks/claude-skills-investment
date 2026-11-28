"""Blank design template: grouped icon panels, plus more. Solid panels of unequal width hold round icon discs, so the size of a panel
says how much sits in that theme; a large plus adds an open list of what is still to come. The first panel is the hero, in the
deeper colour. Form taken from a professional deck (disruptive dozen), made stronger: one hero panel, larger type, a clean two row grid.
All words live in CONTENT; draw() holds layout only. Takes 2 or 3 rows of up to 2 panels, 2 to 4 discs each.
Needs qkit.py in this folder. All editable PowerPoint, no pictures."""
from qkit import (BLUE, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, bullets, group, make, mark, named, plain, rule, tidy_footer, write)
from kit import lines_needed  # noqa: E402


def it(label, ic):
    return {"label": label, "icon": ic}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "lead": "Lead line goes here, to say how the items were chosen, by whom and over what period of time",
    "rows": [
        [{"heading": "Digital channels", "why": "Where most of the new revenue comes from today and over the plan", "items": [it("Online sales", "smartphone"), it("Data platform", "cloud"), it("Field sensors", "laptop"),
                                                    it("Smart pricing", "brain")]},
         {"heading": "New products", "why": "Bets for the next five years of the plan", "items": [it("Lab testing", "dna"), it("New packaging", "layers")]}],
        [{"heading": "Operations", "why": "Lower cost to serve and faster delivery to every customer", "items": [it("Plant automation", "bot"), it("Fleet routing", "car"), it("Printed parts", "printer")]},
         {"heading": "Energy", "why": "Cheaper and cleaner power for every site the group runs", "items": [it("Battery packs", "sun"), it("Plant upgrades", "factory"), it("Solar sites", "zap")]}],
    ],
    "more": {"heading": "Still to come", "items": ["Partner programmes with key suppliers", "Shared service centres in each region", "Customer data sharing with key partners",
                                                  "Trade finance tools for suppliers", "Recycling loops for used goods"],
             "note": "Short line on what would move an item into the panels above, and who decides"},
}

R = CONTENT["rows"]
ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           rows=[[dict(R[0][0], items=R[0][0]["items"][:3]), dict(R[0][1])], [dict(R[1][0], items=R[1][0]["items"][:2]), dict(R[1][1])]])
ALT2 = dict(CONTENT, rows=[[R[0][0]], [R[1][0], dict(R[0][1])]])

LI = "A longer item name goes here"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              lead="A longer lead line goes here, to say how the items were chosen, by whom and over what period",
              rows=[[dict(p, heading="A longer theme heading here", why="A longer line on why this theme matters", items=[dict(i, label=LI) for i in p["items"]]) for p in row] for row in R],
              more={"heading": "A longer more heading", "items": ["A longer list item goes here, over two lines"] * 5,
                    "note": "A longer line on what would move an item into the panels"})

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Lead line 95. Theme heading 30, theme line 50. Item name 30, over two or three lines. More heading 22, list items 45 each, up to 5. More note 60.
A panel's width follows its number of items, so a theme with more items takes more room. The first panel is the hero, in the deeper colour.
To change the counts, start from the alt file: slide 2 has fewer items, slide 3 has 3 panels. The main file has 4 panels and 12 items.
Each item is one group with its disc, icon and name. Each panel is one fill: copy an item in, then widen the panel to suit."""

# grid, inches
GUT = 0.2
LEAD_H = 0.48
RIGHT_X = 10.72               # the open list
PANELS_R = 9.62               # panels end here
LAB_H = 0.36
WHY_H = 0.3
DISC = 0.7


def panel(s, k, p, x, y, w, h, hero):
    role = f"Panel {k + 1}"
    g = group(s, f"{role} head")
    write(g, x, y, w, LAB_H, [(p["heading"], 1, True)], f"{role} heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    tb = write(g, x, y + LAB_H - 0.02, w, WHY_H, [(plain(p.get("why", "")), 1, False)], f"{role} line", color=INK, floor=MIN_PT, anchor=MIDDLE)
    bold_leads(tb, [p.get("why", "")])
    py = y + LAB_H + WHY_H + 0.04
    ph = h - LAB_H - WHY_H - 0.04 - 0.5          # the panel ends just under the item names
    named(box(g, x, py, w, ph, fill=NAVY if hero else PALEST), f"{role} fill")
    n = len(p["items"])
    cw = w / n
    d = min(DISC, ph - 0.86, cw - 0.28)
    for i, item in enumerate(p["items"]):
        ri = f"{role} item {i + 1}"
        gi = group(s, ri)
        cx = x + cw * (i + 0.5)
        dy = py + 0.13
        named(box(gi, cx - d / 2, dy, d, d, fill=WHITE if hero else BLUE, kind=MSO_SHAPE.OVAL), f"{ri} disc")
        ic = d * 0.56
        mark(gi, item["icon"], cx - ic / 2, dy + (d - ic) / 2, ic, NAVY if hero else WHITE, f"{ri} icon", 1.9)
        ty = dy + d + 0.05
        write(gi, x + cw * i + 0.08, ty, cw - 0.16, py + ph - ty - 0.05, [(item["label"], 1, False)], f"{ri} name", pt=14, color=WHITE if hero else INK, floor=MIN_PT,
              align=PP_ALIGN.CENTER)


def more(s, m, y0):
    g = group(s, "More list")
    w = R_ - RIGHT_X
    rule(g, RIGHT_X, y0 + LAB_H + 0.02, R_, y0 + LAB_H + 0.02, "More rule", color=NAVY, w=2.25)
    write(g, RIGHT_X, y0, w, LAB_H, [(m["heading"], 1, True)], "More heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    nh = 0.74
    y = y0 + LAB_H + 0.14
    tb = write(g, RIGHT_X, y, w, BOTTOM - nh - 0.1 - y, [(t, 1, False) for t in m["items"]], "More items", pt=14, color=INK, floor=MIN_PT)
    bullets(tb, BLUE)
    for p in tb.text_frame.paragraphs:
        p.space_after = __import__("pptx").util.Pt(14)
    used = sum(lines_needed(t, 14, False, w - 0.18) * 14 * 1.2 / 72 + 14 / 72 for t in m["items"])
    ny = min(BOTTOM - nh, y + used + 0.24)                   # the note sits just under the last item
    rule(g, RIGHT_X, ny - 0.04, R_, ny - 0.04, "More note rule", color=PALE, w=1.0)
    write(g, RIGHT_X, ny, w, nh, [(m["note"], 1, False)], "More note", color=INK, floor=MIN_PT, anchor=MIDDLE)


def draw(slide, content):
    named(box(slide, 0, TOP - 0.02, 13.333, BOTTOM - TOP + 0.06, fill=WHITE), "Content backdrop")
    write(slide, L, TOP + 0.02, R_ - L, LEAD_H - 0.08, [(content["lead"], 1, True)], "Lead line", pt=H_PT, color=BLUE, floor=MIN_PT, anchor=MIDDLE)
    y0 = TOP + LEAD_H + 0.02
    rows = content["rows"][:3]
    nr = len(rows)
    rh = (BOTTOM + 0.5 - y0 - (nr - 1) * 0.14) / nr
    k = 0
    for r, row in enumerate(rows):
        y = y0 + r * (rh + 0.14)
        tot = sum(len(p["items"]) for p in row)
        unit = (PANELS_R - L - (len(row) - 1) * GUT) / tot
        x = L
        for p in row:
            w = unit * len(p["items"])
            panel(slide, k, p, x, y, w, rh, k == 0)
            x += w + GUT
            k += 1
    mid = (y0 + BOTTOM) / 2
    d = 0.26
    sh = named(box(slide, (PANELS_R + RIGHT_X) / 2 - d / 2, mid - d / 2, d, d, fill=NAVY, kind=MSO_SHAPE.CROSS), "Plus")
    sh.adjustments[0] = 0.34
    more(slide, content["more"], y0)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d5p4", draw, CONTENT, "s7_d5p4.pptx", NOTES)
    make("s7_d5p4", draw, [ALT, ALT2], "s7_d5p4_alt.pptx", NOTES)
    make("s7_d5p4", draw, STRESS, "s7_d5p4_stress.pptx", NOTES)
