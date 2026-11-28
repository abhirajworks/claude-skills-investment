"""Blank design template: scope boundary. One heavy boundary line and tab mark what is in scope. Inside it, families stand as columns and each
holds its parts, with a line on what each part leaves out. Outside the field, on white, a plain list says what is out of scope,
so the edge of the field is the boundary the page is about. The lead family is wider and its parts carry solid navy heads; the
other families set their part heads as bold words on a thin rule.
Form taken from a professional deck and made richer. All words live in CONTENT; draw() holds layout only.
Needs qkit.py and b7a_kit.py in this folder. All editable PowerPoint, no pictures. Each family, part and out of scope item is a named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP,
                  WHITE, box, bullets, group, make, mark, named, poly, rule, tidy_footer, write)
from b7a_kit import clean_page, rich
from kit import lines_needed  # noqa: E402

BODY = "Short line says what this part includes and the firms it covers today, with one example"
NOTE = "Leaves out one thing, named here"


PARTS = {"one": ("Direct sales", "Firms that sell to end users through their own teams and stores", "Leaves out resellers, counted below"),
         "two": ("Partner sales", "Firms that reach users through agents, dealers and marketplaces", "Leaves out pure marketplaces"),
         "three": ("Service contracts", "Firms paid each year to run and look after the product for users", "Leaves out one-off repair work"),
         "four": ("Upgrades", "Firms that sell add-ons and upgrades to the installed base of users", "Leaves out spare parts"),
         "five": ("Online channels", "Firms born online that sell and support users through digital routes", "Online arms of older firms excluded"),
         "six": ("Funds and incubators", "Investors and incubators that back new firms in the space here", "Leaves out general funds")}


def part(n):
    h, b, no = PARTS.get(n, (f"Part heading {n}", BODY, NOTE))
    return {"heading": h, "body": b, "note": no}


def fam(head, icon, a, b):
    return {"heading": head, "icon": icon, "parts": [part(a), part(b)]}


OUT = [{"heading": "Hardware making", "points": []},
       {"heading": "Live events", "points": ["Venues", "Ticketing", "Touring"]},
       {"heading": "Distribution", "points": ["Networks", "Logistics"]},
       {"heading": "Firms with second-order effects only", "points": []}]

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "in_tab": "In scope",
    "out_tab": "Out of scope",
    "lead": 0,
    "families": [fam("Core selling", "layers", "one", "two"), fam("After-sale services", "globe", "three", "four"), fam("New models", "rocket", "five", "six")],
    "out": OUT,
    "takeaway": "The study counts firms that *sell to or serve users directly*, and leaves out the supply chain behind them",
}
ALT = dict(CONTENT, families=[fam("Family heading one", "layers", "one", "two"), fam("Family heading two", "globe", "three", "four")], out=OUT[:3], lead=1)
ALT2 = dict(CONTENT, lead=-1, families=[dict(fam(f"Family {w}", i, "one", "two")) for w, i in (("one", "layers"), ("two", "globe"), ("three", "rocket"), ("four", "target"))])
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              in_tab="A longer in scope tab", out_tab="A longer out tab",
              families=[{"heading": "A longer family heading", "icon": f["icon"], "parts": [{"heading": "A longer part heading", "body": BODY + " in full", "note": "Leaves out one longer thing, named here"}] * 2} for f in CONTENT["families"]],
              out=[{"heading": "A longer out of scope item", "points": ["A longer short item", "A longer short item"]}] * 3 + OUT[3:],
              takeaway="*A longer takeaway line* states where the boundary falls and why, and runs on to the end of the band")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Tab 22. Family heading 24, two lines. Part heading 24. Part text 120. Leaves out line 36, in italics, may be empty. Out of scope heading 44, points 22 each. Takeaway 100.
Set lead to the number of the family that matters most, from 0: its part heads are solid navy bars. Set it to -1 for equal families.
Anything inside the pale field is in scope; anything on the white beside it is out. Moving an item across the edge moves it across the boundary.
To change counts, start from the alt file: slide 2 has 2 families; slide 3 has 4. The main file has 3. Each family, part and out of scope item is one group."""

TAB_H = 0.36
TAKE_H = 0.46
OUT_W = 2.62
PAD = 0.18
G = 0.16
FAM_H = 0.66
LEAD_W = 1.0
TONE = [NAVY, BLUE, MID, MID]


def tab(s, g, x, y, w, h, fill, name):
    return poly(g, [(x, y + h), (x, y), (x + w - 0.22, y), (x + w, y + h)], fill, name)


def draw(s, c):
    clean_page(s)
    take_y = BOTTOM - TAKE_H
    bot = take_y - G
    fx = L
    fw = R_ - OUT_W - 0.26 - L
    fy = TOP + TAB_H

    # the field: the one large shape on the page; its edge is the boundary
    g = group(s, "In scope field")
    tab(s, g, fx, TOP, 2.2, TAB_H, NAVY, "In scope tab")
    write(g, fx + PAD, TOP, 1.75, TAB_H, [(c["in_tab"], 1, True)], "In scope tab text", pt=H_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    rule(g, fx + fw, fy, fx + fw, bot, "Boundary line", color=NAVY, w=2.0)

    fams = c["families"][:4]
    n = len(fams)
    lead = c.get("lead", -1)
    k = LEAD_W if 0 <= lead < n else 1.0
    room = fw - 2 * PAD - (n - 1) * G
    w0 = room / (n - 1 + k)
    ws = [w0 * (k if i == lead else 1.0) for i in range(n)]
    xs = [fx + PAD + sum(ws[:i]) + i * G for i in range(n)]
    y0 = fy + 0.12
    for i, f in enumerate(fams):
        x, w = xs[i], ws[i]
        tone = NAVY if i == lead else (TONE[i] if lead < 0 else (BLUE if i < n - 1 or n < 3 else MID))
        g = group(s, f"Family {i + 1} head")
        d = 0.44
        named(box(g, x, y0 + (FAM_H - 0.12 - d) / 2, d, d, fill=BLUE, kind=MSO_SHAPE.OVAL), f"Family {i + 1} disc")
        mark(g, f["icon"], x + 0.10, y0 + (FAM_H - 0.12 - d) / 2 + 0.10, d - 0.20, WHITE, f"Family {i + 1} icon", 1.5)
        write(g, x + d + 0.10, y0, w - d - 0.10, FAM_H - 0.12, [(f["heading"], 1, True)], f"Family {i + 1} heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)

        ps = f["parts"][:3]
        py = y0 + FAM_H + 0.04
        ph = (bot - 0.14 - py - (len(ps) - 1) * 0.12) / len(ps)
        for j, p in enumerate(ps):
            y = py + j * (ph + 0.12)
            g = group(s, f"Family {i + 1} part {j + 1}")
            hh = 0.42
            if i == lead:      # the lead family: solid heads
                named(box(g, x, y, w, hh, fill=NAVY), f"Family {i + 1} part {j + 1} head")
                write(g, x + 0.12, y + 0.03, w - 0.2, hh - 0.06, [(p["heading"], 1, True)], f"Family {i + 1} part {j + 1} heading", pt=H_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
            else:              # the others: bold words on a thin rule
                write(g, x, y + 0.03, w, hh - 0.06, [(p["heading"], 1, True)], f"Family {i + 1} part {j + 1} heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
                rule(g, x, y + hh, x + w, y + hh, f"Family {i + 1} part {j + 1} rule", color=tone, w=1.5)
            nh = 0.30 if p.get("note") else 0
            bh = lines_needed(p["body"], 14, False, w - 0.10) * 14 * 1.22 / 72 + 0.10
            write(g, x + 0.02, y + hh + 0.14, w - 0.04, bh, [(p["body"], 1, False)], f"Family {i + 1} part {j + 1} text", pt=14, color=INK, floor=BODY_PT)
            if nh:
                tb = write(g, x + 0.02, y + hh + 0.14 + bh + 0.04, w - 0.04, nh, [(p["note"], 1, False)], f"Family {i + 1} part {j + 1} leaves out", color=BLUE, floor=MIN_PT, anchor=MIDDLE)
                rich(tb, 0, p["note"])

    # out of scope: plain words on white, beyond the boundary
    ox = fx + fw + 0.26
    g = group(s, "Out of scope head")
    tab(s, g, ox, TOP, 2.2, TAB_H, "8DBBD6", "Out of scope tab")
    write(g, ox + 0.14, TOP, 1.8, TAB_H, [(c["out_tab"], 1, True)], "Out of scope tab text", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    rule(g, ox, fy, R_, fy, "Out of scope rule", color=PALE, w=2.5)
    outs = c["out"][:5]
    need = [0.36 + 0.24 * len(o["points"]) + (0.32 if len(o["heading"]) > 26 else 0) for o in outs]
    pitch = max(max(need) + 0.20, (bot - fy - 0.14) / max(len(outs), 1))
    pitch = min(pitch, max(need) + 0.50)          # one pitch between item headings
    y = fy + 0.14
    for i, o in enumerate(outs):
        g = group(s, f"Out of scope {i + 1}")
        mark(g, "x", ox, y + 0.05, 0.20, BLUE, f"Out of scope {i + 1} mark", 2.0)
        hh = need[i] - 0.24 * len(o["points"])
        write(g, ox + 0.28, y, OUT_W - 0.28, hh, [(o["heading"], 1, True)], f"Out of scope {i + 1} heading", pt=14, color=NAVY, floor=14)
        if o["points"]:
            tb = write(g, ox + 0.28, y + hh - 0.04, OUT_W - 0.28, 0.24 * len(o["points"]) + 0.06, [(t, 1, False) for t in o["points"]], f"Out of scope {i + 1} points", color=INK, floor=MIN_PT)
            bullets(tb, BLUE)
        y += need[i] + 0.34       # one gap after the end of each item

    g = group(s, "Takeaway")
    named(box(g, L, take_y, R_ - L, TAKE_H, fill=NAVY), "Takeaway fill")
    tb = write(g, L + 0.30, take_y + 0.04, R_ - L - 0.60, TAKE_H - 0.08, [(c["takeaway"].replace("*", ""), 1, False)], "Takeaway text", pt=H_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    rich(tb, 0, c["takeaway"], italic=False)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d2p4", draw, CONTENT, "s7_d2p4.pptx", NOTES)
    make("s7_d2p4", draw, [ALT, ALT2], "s7_d2p4_alt.pptx", NOTES)
    make("s7_d2p4", draw, STRESS, "s7_d2p4_stress.pptx", NOTES)
