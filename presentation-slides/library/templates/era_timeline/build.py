"""Blank design template: eras as a chain of chevrons over one dashed time line. Each era starts at a ringed year, drops a stem
to a round icon disc with its number, and lists its points below. The latest era is framed and ends at a Today marker.
Form taken from Booz Allen, page 3, and made richer. All words live in CONTENT; draw() holds layout only.
Takes 2 to 5 eras. Needs qkit.py in this folder. All editable PowerPoint, no pictures. Each era is one named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP,
                  WHITE, bold_leads, box, bullets, group, make, mark, named, plain, poly, rule, tidy_footer, write)
from kit import _width, lines_needed  # noqa: E402
from pptx.enum.dml import MSO_LINE  # noqa: E402

POINT = "Lead words | of this point go here, then the rest"


def era(head, year, label, ic, hero, n=4):
    return {"heading": head, "year": year, "label": label, "icon": ic, "hero": hero, "hero_line": "Short line on what the number measures",
            "points": [POINT] * (n - 1) + ["Lead words | then a short end"],
            "shift": "Handed on: | short line on what this era left behind, and why the next era needed it"}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "eras": [era("Era heading one", "XXXX", "Milestone label", "landmark", "XX%", 4),
             era("Era heading two", "XXXX", "Milestone label", "globe", "Rs XX Cr", 5),
             era("Era heading three", "XXXX", "Milestone label", "cpu", "XXx", 6)],
    "today": {"label": "Today", "year": "XXXX"},
}

MID_PT = "Lead words | of this point go here"
ALT = {
    "title": "Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    "source": "Source: add source",
    "eras": [dict(era(f"Era heading {w}", "XXXX", "Milestone label", i, h, k), points=[MID_PT] * (k - 1) + ["Lead words | then a short end"],
                  shift="Handed on: | short line on what this era left behind")
             for w, i, h, k in (("one", "landmark", "XX%", 4), ("two", "factory", "Rs XX Cr", 4), ("three", "globe", "XXx", 5), ("four", "cpu", "XX%", 5))],
    "today": {"label": "Today", "year": "XXXX"},
}

ALT2 = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "eras": [era("Era heading one", "XXXX", "Milestone label", "landmark", "XX%", 5),
             era("Era heading two", "XXXX", "Milestone label", "cpu", "Rs XX Cr", 6)],
    "today": {"label": "Today", "year": "XXXX"},
}

SHORT = "Lead words | of a point here"
ALT3 = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "eras": [dict(era(f"Era heading {w}", "XXXX", "Milestone label", i, h, 5), points=[SHORT] * 4 + ["Lead words | then an end"],
                  hero_line="Short line on the number", shift="Handed on: | what this era left")
             for w, i, h in (("one", "landmark", "XX%"), ("two", "factory", "Rs XX Cr"), ("three", "globe", "XXx"), ("four", "route", "XX%"), ("five", "cpu", "XXx"))],
    "today": {"label": "Today", "year": "XXXX"},
}

LONG = "Lead words | of a longer point run on here, to the end of two full lines"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "eras": [{"heading": "A longer era heading that runs to two lines", "year": "XXXX", "label": "A longer milestone label", "icon": i, "hero": h,
              "hero_line": "A longer line on what the number measures", "points": [LONG] * 3,
              "shift": "Handed on: | a longer line on what this era left for the next one"}
             for i, h in (("landmark", "Rs 1,250 to 1,500 Cr"), ("factory", "12.5% to 18.5%"), ("globe", "11.5x to 14.5x"), ("cpu", "Rs 1,250 Cr"))],
    "today": {"label": "Today", "year": "XXXX"},
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Era heading 40 on two lines, or 20 with 5 eras. Year 4. Milestone label 26. Number 22, for example Rs 1,250 to 1,500 Cr; the number drops a size by itself if it is long. Number line 45.
Points: 55 each on one line with 3 eras, up to 6 points; with 4 or 5 eras keep points near 32 and up to 5. Handed on line 70, or 40 with 4 or 5 eras; delete it if not needed. Leave the Today marker out by deleting its group if the last era has closed.
Bold lead words: select the first words of each point and bold them.
The latest era is the framed one, in navy. All earlier eras share one blue.
Era widths follow the number of points; set weight in an era to widen it.
To add or remove an era, start from the alt file: slide 2 has 4 eras, slide 3 has 2, slide 4 has 5. The main file has 3. Each era is one group with its chevron, year, stem, disc and points, so copy or delete the group and close up the row."""

# grid, inches
BAND_Y, BAND_H, TIP = TOP + 0.12, 0.70, 0.30
LABEL_Y = BAND_Y + BAND_H + 0.12
LINE_Y = LABEL_Y + 0.66
YEAR_D = 0.70
DISC = 1.04
DISC_Y = LINE_Y + YEAR_D / 2 + 0.22          # top of the icon disc
SHIFT_H = 0.50
PAD = 0.16
GAP = 0.05


def chevron(g, x, y, w, h, first, fill, name):
    if first:
        pts = [(x, y), (x + w - TIP, y), (x + w, y + h / 2), (x + w - TIP, y + h), (x, y + h)]
    else:
        pts = [(x, y), (x + w - TIP, y), (x + w, y + h / 2), (x + w - TIP, y + h), (x, y + h), (x + TIP, y + h / 2)]
    return poly(g, pts, fill, name)


def size_for(values, room):
    for pt in (HERO_PT, 22, H_PT):
        if max(_width(v, pt, True) for v in values) <= room:
            return pt
    return H_PT


def hero_room(x, w, last):
    """Left edge and width of the number beside the disc."""
    dx = x + PAD + DISC / 2 + (0.06 if last else 0)
    hx = dx + DISC / 2 + 0.16
    return hx, x + w - PAD - hx - (0.1 if last else 0)


def hero_heights(e, hw, pt):
    """The number may wrap to two lines in a narrow era; the line under it follows."""
    a = lines_needed(e["hero"], pt, True, hw - 0.04) * pt * 1.2 / 72 + 0.1
    b = lines_needed(e["hero_line"], BODY_PT, False, hw - 0.04) * BODY_PT * 1.2 / 72 + 0.1
    return a, b


def one_era(s, i, e, x, w, last, first, hero_pt, end, line_end, pts_y):
    role = f"Era {i + 1}"
    g = group(s, role)
    fill = NAVY if last else BLUE
    if last:
        named(box(g, x, TOP, end - x, BOTTOM - TOP, fill=PALEST, line=NAVY, lw=1.5), f"{role} frame")
    ln = rule(g, x, LINE_Y, line_end if last else x + w, LINE_Y, f"{role} time line", color=MID, w=2.0)   # the dashed line runs on to Today
    ln.line.dash_style = MSO_LINE.DASH
    cx0 = x + (0.1 if last else 0)
    cw = w - (0.1 if last else 0) - (0.1 if last else GAP)
    chevron(g, cx0, BAND_Y, cw, BAND_H, first, fill, f"{role} chevron")
    tx = cx0 + (0.18 if first else TIP + 0.1)
    write(g, tx, BAND_Y, cx0 + cw - TIP - tx, BAND_H, [(e["heading"], 1, True)], f"{role} heading", pt=H_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    dx = x + PAD + DISC / 2 + (0.06 if last else 0)            # the year, the stem and the disc share one centre line
    write(g, dx - YEAR_D / 2 - 0.02, LABEL_Y, w - PAD - (dx - YEAR_D / 2 - x), 0.34, [(e["label"], 1, False)], f"{role} label", color=INK, floor=MIN_PT, anchor=MIDDLE)
    rule(g, dx, LINE_Y + YEAR_D / 2, dx, DISC_Y, f"{role} stem", color=fill, w=2.0)
    named(box(g, dx - YEAR_D / 2, LINE_Y - YEAR_D / 2, YEAR_D, YEAR_D, fill=WHITE, line=fill, lw=2.5, kind=MSO_SHAPE.OVAL,
              paras=[(e["year"], 1, True)], pt=H_PT, color=NAVY, inset=0.0, floor=MIN_PT), f"{role} year")
    named(box(g, dx - DISC / 2, DISC_Y, DISC, DISC, fill=fill, kind=MSO_SHAPE.OVAL), f"{role} disc")
    k = DISC * 0.52
    mark(g, e["icon"], dx - k / 2, DISC_Y + (DISC - k) / 2, k, WHITE, f"{role} icon", 1.75)
    hx, hw = hero_room(x, w, last)
    a, b = hero_heights(e, hw, hero_pt)
    hy = DISC_Y + max(0.0, (DISC - a - b) / 2)
    write(g, hx, hy, hw, a, [(e["hero"], 1, True, NAVY)], f"{role} number", pt=hero_pt, color=NAVY, floor=hero_pt)
    write(g, hx, hy + a, hw, b, [(e["hero_line"], 1, False)], f"{role} number line", color=INK, floor=MIN_PT)
    px = x + PAD - 0.02 + (0.06 if last else 0)
    pw = x + w - PAD - px - (0.1 if last else 0)
    sh_h = max(SHIFT_H, lines_needed(plain(e.get("shift", "")), BODY_PT, False, pw - 0.04) * BODY_PT * 1.2 / 72 + 0.1)
    sy = BOTTOM - 0.1 - sh_h
    tb = write(g, px, pts_y, pw, sy - 0.12 - pts_y, [(plain(t), 1, False) for t in e["points"]], f"{role} points", color=INK, floor=MIN_PT)
    bold_leads(tb, e["points"])
    bullets(tb, fill)
    if e.get("shift"):
        rule(g, px, sy - 0.04, px + pw, sy - 0.04, f"{role} hand on rule", color=fill, w=1.0)
        tb = write(g, px, sy, pw, sh_h, [(plain(e["shift"]), 1, False)], f"{role} hand on", color=INK, floor=MIN_PT, anchor=MIDDLE)
        bold_leads(tb, [e["shift"]])


def draw(slide, content):
    eras = content["eras"][:5]
    n = len(eras)
    wts = [e.get("weight", 1 + 0.08 * len(e["points"]) + (0.12 if k == n - 1 else 0)) for k, e in enumerate(eras)]
    xs = [L]
    for wt in wts:
        xs.append(xs[-1] + (R_ - L) * wt / sum(wts))
    end = R_ - 0.12 - YEAR_D / 2
    pt = size_for([e["hero"] for e in eras], min(hero_room(xs[k], xs[k + 1] - xs[k], k == n - 1)[1] for k in range(n)) - 0.04)
    pts_y = max([DISC_Y + DISC] + [DISC_Y + sum(hero_heights(e, hero_room(xs[k], xs[k + 1] - xs[k], k == n - 1)[1], pt)) for k, e in enumerate(eras)]) + 0.16
    for i, e in enumerate(eras):
        one_era(slide, i, e, xs[i], xs[i + 1] - xs[i], i == n - 1, i == 0, pt, R_, end if content.get("today") else R_, pts_y)
    t = content.get("today")
    if t:
        g = group(slide, "Today marker")
        write(g, end - 1.0, LABEL_Y, 1.0 + YEAR_D / 2, 0.34, [(t["label"], 1, True)], "Today label", color=NAVY, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
        named(box(g, end - YEAR_D / 2, LINE_Y - YEAR_D / 2, YEAR_D, YEAR_D, fill=NAVY, line=NAVY, lw=2.5, kind=MSO_SHAPE.OVAL,
                  paras=[(t["year"], 1, True)], pt=H_PT, color=WHITE, inset=0.0, floor=MIN_PT), "Today year")
    tidy_footer(slide)


if __name__ == "__main__":
    make("era_timeline", draw, CONTENT, "era_timeline.pptx", NOTES)
    make("era_timeline", draw, [ALT, ALT2, ALT3], "era_timeline_alt.pptx", NOTES)
    make("era_timeline", draw, STRESS, "era_timeline_stress.pptx", NOTES)
