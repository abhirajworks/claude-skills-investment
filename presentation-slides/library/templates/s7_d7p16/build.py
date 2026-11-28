"""Blank design template: one finding fans out to multipliers. A full height blue panel with an arrow edge states the finding; three
curved arrows leave its point and reach blades that grow with the multiple, each holding a very large number. One bracket ties the
blades to a shared phrase; each row ends in its outcome with an icon. The longest blade is the hero, in navy.
Form taken from a professional deck (a statement, three arrows, three big multiples, a shared phrase, three outcomes), made better: the numbers sit in
blades that step with their size, the statement gets a real panel, and the shared phrase is held by a bracket, not broken rules.
All words live in CONTENT; draw() holds layout only. Takes 2 to 4 rows. Blade length comes from the value. Needs qkit.py and dkit.py in this folder.
All editable PowerPoint."""
from dkit import ground
from kit import _width  # noqa: E402
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, curve, group, make, mark, named, plain, poly, rule, tidy_footer, write)

ROWS = [{"hero": "XXx", "value": 2.0, "heading": "Hit full results", "text": "Reach the full result they set out to get, on the plan, time and budget they first agreed on at the start", "icon": "thumbs-up"},
        {"hero": "XXx", "value": 2.5, "heading": "Make it last", "text": "Keep the change in place a full year on, without sliding back to the old habits of work they had before", "icon": "sprout"},
        {"hero": "XXx", "value": 3.2, "heading": "Keep key staff", "text": "Report far less unwanted loss of the staff they most need to keep, train and grow over the next years", "icon": "users"}]
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "panel": {"icon": "search", "lead": "In a study of hundreds of firms going through major change, those that", "key": "took the main action early", "tail": "were...", "base": "Base: XX companies across XX sectors, the period, the source and the method of the sample, in full"},
    "shared": "were more likely to",
    "heads": {"left": "Multiple against the base group of companies", "right": "What they were then more likely to do"},
    "rows": ROWS,
}
ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit", rows=[ROWS[0], ROWS[2]])
ALT2 = dict(CONTENT, rows=[ROWS[0], ROWS[1], dict(ROWS[1], value=2.9, icon="star", heading="Outcome heading three"), dict(ROWS[2], heading="Outcome heading four")])
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              panel={"icon": "search", "lead": "In a longer short line on the whole sample set, those that", "key": "took the main action early on", "tail": "were...", "base": "Base: XX companies, period, source of the sample set out in full, with a longer note"},
              shared="much more likely to",
              rows=[dict(r, hero=h, heading="A longer outcome heading", text="A longer line on what this outcome means and how it is measured") for r, h in zip(ROWS, ("11.5x", "12.5%", "Rs 1,250 Cr"))])

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Panel lead 60, key phrase 34, tail 12, base line 70. Shared phrase 20. Column heads 34. Hero number 11; it drops a size by itself. Number note 24, beside the number. Outcome heading 28, outcome line 70.
Blade length steps with the value in CONTENT by rank, not to scale; drag the blade by hand if you edit in PowerPoint, so longer blades mean larger multiples. The longest blade is the hero, in navy.
Each row is one group: curve, blade, number, outcome and icon. Icons are general; pick another from the icon library.
Start from the alt file: slide 2 has 2 rows, slide 3 has 4. The main file has 3."""

PW = 3.20
TIP = 0.42
BX = L + PW + TIP + 0.62      # blades start here
BMAX = 3.30                   # longest blade
BRX = BX + BMAX + 0.12        # the bracket
SW = 0.96                     # shared phrase column
OX = BRX + SW + 0.30
DISC = 0.64
GUT = 0.14


def panel(s, p, cy):
    g = group(s, "Finding panel")
    y0, y1 = TOP + 0.06, BOTTOM
    x1 = L + PW
    poly(g, [(L, y0), (x1, y0), (x1, cy - 0.5), (x1 + TIP, cy), (x1, cy + 0.5), (x1, y1), (L, y1)], BLUE, "Panel shape")
    w = PW - 0.42
    k = 0.8
    named(box(g, L + 0.24, y0 + 0.24, k, k, fill=NAVY, kind=MSO_SHAPE.OVAL), "Panel icon disc")
    mark(g, p["icon"], L + 0.24 + k * 0.2, y0 + 0.24 + k * 0.2, k * 0.6, WHITE, "Panel icon", 1.7)
    rule(g, L + 0.26, y1 - 1.08, L + PW - 0.26, y1 - 1.08, "Panel rule", color=WHITE, w=0.75)
    write(g, L + 0.24, y1 - 1.02, w, 0.80, [(p["base"], 1, False)], "Panel base line", color=WHITE, floor=MIN_PT)
    tb = write(g, L + 0.24, y0 + 1.06, w, y1 - y0 - 2.20, [(p["lead"], H_PT / HERO_PT, False), (p["key"], 1, True), (p["tail"], H_PT / HERO_PT, False)], "Panel text", pt=HERO_PT, color=WHITE,
               floor=22, anchor=MIDDLE)
    for para in tb.text_frame.paragraphs:
        para.space_after = __import__("qkit").Pt(8)


def row(s, i, r, y, h, vmax, cy, top, rows):
    role = f"Row {i + 1}"
    g = group(s, role)
    hero = r["value"] == vmax
    col = NAVY if hero else BLUE
    mid = y + h / 2
    x0 = L + PW + TIP + 0.03
    # a curved arrow from the panel point to the blade
    pts = []
    for j in range(25):
        t = j / 24
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        px = a * x0 + b * (x0 + 0.34) + c * (BX - 0.36) + d * (BX - 0.05)
        py = a * cy + b * cy + c * mid + d * mid
        pts.append((px, py))
    curve(g, pts, f"{role} arrow", color=NAVY, w=1.75)
    vmin = min(x["value"] for x in rows)
    bw = BMAX * (0.54 + 0.46 * (r["value"] - vmin) / max(vmax - vmin, 0.01))        # steps by rank; the shortest blade still reaches toward the bracket
    bh = h - 0.36
    b = box(g, BX, mid - bh / 2, bw, bh, fill=NAVY if hero else PALE, kind=MSO_SHAPE.PENTAGON)
    b.adjustments[0] = 0.26
    named(b, f"{role} blade")
    room = bw - 0.5
    pt = HERO_PT
    if hero and _width(r["hero"], 48, True) <= room:
        pt = 48
    elif _width(r["hero"], HERO_PT, True) > room:
        pt = 22
    nw = _width(r["hero"], pt, True) + 0.1
    write(g, BX + 0.16, mid - bh / 2, nw, bh, [(r["hero"], 1, True)], f"{role} number", pt=pt, color=WHITE if hero else NAVY, floor=pt, anchor=MIDDLE)
    cw = bw - nw - 0.62
    if cw > 0.5:
        write(g, BX + 0.22 + nw, mid - bh / 2, cw, bh, [(r.get("note", "x base"), 1, False)], f"{role} number note", color=WHITE if hero else INK, floor=MIN_PT, anchor=MIDDLE)
    tw = R_ - DISC - GUT - OX
    tb = write(g, OX, y, tw, h, [(r["heading"], H_PT / BODY_PT, True), (r["text"], 1, False)], f"{role} outcome", color=NAVY if hero else INK, floor=MIN_PT, anchor=MIDDLE)
    tb.text_frame.paragraphs[1].runs[0].font.color.rgb = __import__("qkit").rgb(INK)
    named(box(g, R_ - DISC, mid - DISC / 2, DISC, DISC, fill=col, kind=MSO_SHAPE.OVAL), f"{role} icon disc")
    mark(g, r["icon"], R_ - DISC + DISC * 0.2, mid - DISC * 0.3, DISC * 0.6, WHITE, f"{role} icon", 1.6)


def draw(slide, content):
    ground(slide)
    rows = content["rows"][:4]
    n = len(rows)
    y0, y1 = TOP + 0.06, BOTTOM
    hd = content["heads"]
    g = group(slide, "Column heads")
    write(g, BX, y0, BMAX, 0.34, [(hd["left"], 1, False)], "Left head", color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    write(g, OX, y0, R_ - OX, 0.34, [(hd["right"], 1, False)], "Right head", color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    rule(g, BX, y0 + 0.36, BRX + 0.14, y0 + 0.36, "Left head rule", color=NAVY, w=1.0)
    rule(g, OX, y0 + 0.36, R_, y0 + 0.36, "Right head rule", color=NAVY, w=1.0)
    y0 += 0.4
    cy = (y0 + y1) / 2
    panel(slide, content["panel"], cy)
    h = (y1 - y0) / n
    vmax = max(r["value"] for r in rows)
    for i, r in enumerate(rows):
        row(slide, i, r, y0 + i * h, h, vmax, cy, y0, rows)
        if i < n - 1:
            rule(slide, OX, y0 + (i + 1) * h, R_, y0 + (i + 1) * h, f"Row {i + 1} rule", color=PALE, w=0.75)
    # the bracket that holds the shared phrase
    g = group(slide, "Shared phrase")
    a, b = y0 + 0.14, y1 - 0.14
    rule(g, BRX + 0.14, a, BRX + 0.14, b, "Bracket spine", color=NAVY, w=2.0)
    rule(g, BRX, a, BRX + 0.14, a, "Bracket top", color=NAVY, w=2.0)
    rule(g, BRX, b, BRX + 0.14, b, "Bracket foot", color=NAVY, w=2.0)
    write(g, BRX + 0.24, cy - 0.6, OX - BRX - 0.44, 1.2, [(content["shared"], 1, True)], "Shared text", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d7p16", draw, CONTENT, "s7_d7p16.pptx", NOTES)
    make("s7_d7p16", draw, [ALT, ALT2], "s7_d7p16_alt.pptx", NOTES)
    make("s7_d7p16", draw, STRESS, "s7_d7p16_stress.pptx", NOTES)
