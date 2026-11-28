"""Blank design template: option schedules. A navy panel shows the current operating pattern as a small week schedule, and a
pale fan opens from it to 2 to 4 option rows. Each option row has its own schedule (lanes of pointed bars across the days),
then a description, the pros and the cons. Form taken from a professional deck (shift pattern options), made cleaner and richer.
All words live in CONTENT; draw() holds layout only. Needs qkit.py in this folder. All editable PowerPoint, no pictures."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP,
                  WHITE, bold_leads, box, bullets, group, make, mark, named, plain, poly, rule, tidy_footer, write)
from kit import lines_needed  # noqa: E402

DAYS = ["M", "T", "W", "T", "F"]
PT = "Short point in one line"


def opt(name, lanes, n=3):
    return {"heading": name, "lanes": lanes,
            "description": ["Two shifts | run each day", "Short line on how it runs", "Short line on what it needs"][:n],
            "pros": ["Easy to start | with no hires", PT, "Short third point in a line"][:n],
            "cons": ["Higher cost for each unit", "Short point in one line"][:max(1, n - 1)]}


FULL = [[0, 5]]
CURRENT = {
    "label": "Current state",
    "heading": "Heading states today's pattern",
    "points": ["Today's model goes here in one line", "Short supporting line on how the work is split today"],
    "lanes": [{"name": "Lane 1", "bars": FULL}, {"name": "Lane 2", "bars": FULL}],
    "note": "Short note on what the lanes stand for",
}

SPLIT = [[d, d + 0.62] for d in range(5)]
CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "days": DAYS,
    "heads": {"schedule": "Weekly pattern", "description": "Description", "pros": "Pros", "cons": "Cons"},
    "current": CURRENT,
    "options": [
        opt("Option one heading", [{"name": "Lane 1", "bars": SPLIT}, {"name": "Lane 2", "bars": SPLIT}]),
        dict(opt("Option two heading", [{"name": "Lane 1", "bars": FULL, "light": True}, {"name": "Lane 2", "bars": FULL, "light": True}]),
             description=["Slower pace | all day long", "Fewer staff on each lane", "Short line on what it needs"],
             pros=["One ramp up | each week", "Same teams on each lane", "Short third point in a line"], cons=["Lower output per hour", "Short point in one line"]),
        dict(opt("Option three heading", [{"name": "Lane 1", "bars": [[0, 2.4]]}, {"name": "Lane 2", "bars": [[2.6, 5]]}]),
             description=["One lane at a time | in turn", "Staff move between lanes", "Short line on what it needs"],
             pros=["Best use | of each machine", "Fewer handovers per week", "Short third point in a line"], cons=["Cross training for all staff", "Needs a firm demand plan"]),
    ],
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           options=CONTENT["options"][:2])
ALT2 = dict(CONTENT, options=[dict(o, description=o["description"][:2], pros=o["pros"][:2], cons=o["cons"][:1]) for o in CONTENT["options"]] +
            [dict(opt("Option four heading", [{"name": "Lane 1", "bars": [[0, 1.6], [2, 3.6]]}, {"name": "Lane 2", "bars": [[1.6, 2], [3.6, 5]]}], 2))])

LONG = "Lead words | of a longer point go here now"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "days": DAYS,
    "heads": {"schedule": "A longer pattern head", "description": "Longer description", "pros": "Longer pros head", "cons": "Longer cons head"},
    "current": dict(CURRENT, label="A longer current label", heading="A longer heading states today's pattern in full",
                    points=[LONG, LONG], lanes=[{"name": "Lane 1", "bars": FULL}, {"name": "Lane 2", "bars": FULL}, {"name": "Lane 3", "bars": [[0, 3]]}],
                    note="A longer note goes here, to say what the lanes stand for and how the reader can apply the same logic to other parts of the business"),
    "options": [dict(o, heading="A longer option heading", description=[LONG, LONG, "Short line on what it needs"], pros=[LONG, LONG, LONG], cons=[LONG, LONG])
                for o in CONTENT["options"]],
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Current label 24, heading 50, points 2 at 60, note 150. Column heads 20.
Option heading 30. With 3 options: description, pros and cons up to 3 points each at 45. With 4 options: 2 points each at 40.
Schedules: each lane is a list of bars as [start day, end day], days counted from 0 at the left edge to 5 at the right. Mark a lane light to show a slower or reduced pace.
Bold lead words: select the first words of a point and bold them.
To add or remove an option, start from the alt file: slide 2 has 2 options, slide 3 has 4. The main file has 3. Each option row is one group, so copy or delete it and close the rows up."""

# grid, inches
PANEL_W = 2.46
FAN_X0, FAN_X1 = L + PANEL_W, L + PANEL_W + 0.5
OX = FAN_X1 + 0.26                  # options start
COLS = [2.70, 2.12, 2.12, 0]        # schedule, description, pros, cons (cons takes the rest)
GUT = 0.24
HEAD_H = 0.40
REC = 0                             # the recommended option, framed and tagged


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.04) * pt * 1.2 / 72 + 0.08


def col_x():
    xs, x = [], OX
    for w in COLS[:-1]:
        xs.append((x, w))
        x += w + GUT
    xs.append((x, R_ - 0.14 - x))
    return xs


def day_row(g, role, x, y, w, days, dark=False):
    lab_w = 0.62
    tx, tw = x + lab_w, w - lab_w
    for k, d in enumerate(days):
        write(g, tx + k * tw / len(days), y, tw / len(days), 0.30, [(d, 1, True)], f"{role} day {k + 1}",
              color=WHITE if dark else BLUE, floor=MIN_PT, align=PP_ALIGN.CENTER, anchor=MIDDLE)


def schedule(g, role, x, y, w, h, days, lanes, dark=False, show_days=True, faint=False, track=PALEST):
    """Day labels on top (once per page for the options), then one track per lane with pointed bars on it."""
    lab_w = 0.62
    tx, tw = x + lab_w, w - lab_w
    day_h = (0.28 if faint else 0.30) if show_days else -0.06
    for k, d in enumerate(days if show_days else []):
        write(g, tx + k * tw / len(days), y, tw / len(days), day_h, [(d, 1, not faint)], f"{role} day {k + 1}",
              color=WHITE if dark else ("2A6F98" if faint else BLUE), floor=MIN_PT, align=PP_ALIGN.CENTER, anchor=MIDDLE)
    n = len(lanes)
    gap = 0.08
    lh = (h - day_h - 0.06 - (n - 1) * gap) / n
    for j, ln in enumerate(lanes):
        ly = y + day_h + 0.06 + j * (lh + gap)
        write(g, x, ly + lh / 2 - 0.16, lab_w - 0.06, 0.32, [(ln["name"], 1, False)], f"{role} lane {j + 1} name", color=WHITE if dark else INK,
              floor=MIN_PT, anchor=MIDDLE)
        if dark:      # on the navy panel: no pasted boxes, chevrons sit straight on the panel between faint day rules
            pass
        else:
            named(box(g, tx, ly, tw, lh, fill=track), f"{role} lane {j + 1} track")
            for k in range(1, len(days)):
                rule(g, tx + k * tw / len(days), ly, tx + k * tw / len(days), ly + lh, f"{role} lane {j + 1} day rule {k}",
                     color=WHITE, w=1.0)
        col = ("5E9FC6" if j % 2 == 0 else "3F86B3") if ln.get("light") else (BLUE if j % 2 == 0 else NAVY)
        if dark:
            col = "9CC8E3" if j % 2 == 0 else WHITE
        bh = lh * 0.62
        for b, (a, z) in enumerate(ln["bars"]):
            bx, bw = tx + a / len(days) * tw + 0.03, (z - a) / len(days) * tw - 0.06
            # a running block is a chain of chevrons: continuous work reads as one unbroken chain
            m = max(1, round(bw / 0.15))
            cw = bw / m
            for q in range(m):
                sh = named(box(g, bx + q * cw, ly + (lh - bh) / 2, cw + 0.03, bh, fill=col,
                               kind=MSO_SHAPE.PENTAGON if q == 0 else MSO_SHAPE.CHEVRON), f"{role} lane {j + 1} bar {b + 1} link {q + 1}")
                sh.adjustments[0] = min(0.9, 0.06 / max(0.01, min(cw + 0.03, bh)))
                sh.line.color.rgb = __import__("kit").rgb("0B5078" if dark else WHITE)
                sh.line.width = __import__("pptx").util.Pt(0.75)


def current(s, c, days):
    g = group(s, "Current state panel")
    named(box(g, L, TOP, PANEL_W, BOTTOM - TOP, fill=NAVY), "Current state fill")
    pad = 0.22
    x, w = L + pad, PANEL_W - 2 * pad
    y = TOP + pad - 0.04
    write(g, x, y, w, 0.3, [(c["label"], 1, True)], "Current state label", color=PALE, floor=MIN_PT, anchor=MIDDLE)
    y += 0.34
    rule(g, x, y, x + 0.6, y, "Current state label rule", color=PALE, w=2.0)
    y += 0.12
    h = tall(c["heading"], H_PT, w, True)
    write(g, x, y, w, h, [(c["heading"], 1, True)], "Current state heading", pt=H_PT, color=WHITE, floor=MIN_PT)
    y += h + 0.04
    h = sum(tall(p, BODY_PT, w - 0.14) for p in c["points"]) + 0.04
    tb = write(g, x, y, w, h, [(plain(p), 1, False) for p in c["points"]], "Current state points", color=WHITE, floor=MIN_PT)
    bold_leads(tb, c["points"])
    bullets(tb, PALE)
    GAP = 0.30                                   # one gap between points, schedule and note
    y += h + GAP
    hn = tall(c["note"], BODY_PT, w)
    room = BOTTOM - pad - hn - 0.12 - y
    sh_h = min(room - 2 * GAP, 0.36 + 0.80 * len(c["lanes"]))
    schedule(g, "Current state", x, y + (room - sh_h) / 2 - GAP / 2, w, sh_h, days, c["lanes"], dark=True)
    ny = BOTTOM - pad + 0.04 - hn
    rule(g, x, ny - 0.12, x + w, ny - 0.12, "Current state note rule", color=PALE, w=0.75)
    write(g, x, ny, w, hn, [(c["note"], 1, False)], "Current state note", color=WHITE, floor=MIN_PT)


def heads(s, h, days):
    g = group(s, "Column heads")
    keys = ["schedule", "description", "pros", "cons"]
    icons = ["calendar-days", "file-text", "thumbs-up", "thumbs-down"]
    for k, ((x, w), key, ic) in enumerate(zip(col_x(), keys, icons)):
        write(g, x, TOP, w, 0.36, [(h[key], 1, True)], f"Column head {k + 1}", pt=BODY_PT, color=BLUE, floor=MIN_PT, anchor=MIDDLE)
    rule(g, OX, TOP + HEAD_H, R_, TOP + HEAD_H, "Column head rule", color=NAVY, w=1.5)


def option(s, i, o, y, h, days, last):
    role = f"Option {i + 1}"
    g = group(s, role)
    if i == REC:      # the recommended option: a pale tint band, full row, no outline
        named(box(g, OX - 0.12, y + 0.02, R_ - OX + 0.12, h - 0.04, fill=PALEST), f"{role} recommended band")
    cx = col_x()
    x, w = cx[0]
    d = 0.34
    named(box(g, x, y + 0.10, d, d, fill=NAVY if i == 0 else BLUE, kind=MSO_SHAPE.OVAL, paras=[(str(i + 1), 1, True)], pt=BODY_PT, color=WHITE), f"{role} number")
    write(g, x + d + 0.1, y + 0.08, w - d - 0.1, 0.38, [(o["heading"], 1, True)], f"{role} heading", pt=H_PT, color=NAVY, floor=MIN_PT,
          anchor=MIDDLE)
    sy = y + 0.56
    schedule(g, role, x, sy, w, min(h - 0.62, 0.30 + 0.40 * len(o["lanes"])), days, o["lanes"], show_days=True, faint=True, track=WHITE if i == REC else PALEST)
    for k, key in enumerate(("description", "pros", "cons")):
        tx, tw = cx[k + 1]
        need = max(sum(tall(t, BODY_PT, cx[q + 1][1] - 0.14) + 0.06 for t in o[kk]) for q, kk in enumerate(("description", "pros", "cons")))
        ty = y + 0.54 if need <= h - 0.56 else y + 0.08      # long points use the full row height, beside the option heading
        tb = write(g, tx, ty, tw, y + h - 0.06 - ty, [(plain(t), 1, False) for t in o[key]], f"{role} {key}", color=INK, floor=MIN_PT)
        bold_leads(tb, o[key])
        bullets(tb, BLUE if key != "cons" else NAVY)
        for p in tb.text_frame.paragraphs:
            p.space_after = __import__("pptx").util.Pt(5 if need <= h - 0.56 else 3)
    if i == REC:
        write(g, R_ - 1.80, y + 0.10, 1.66, 0.38, [("Recommended", 1, True)], f"{role} recommended tag", color=BLUE,
              floor=MIN_PT, align=PP_ALIGN.RIGHT, anchor=MIDDLE)
    if not last and i + 1 != REC and i != REC:
        rule(g, OX, y + h, R_, y + h, f"{role} rule", color=PALE, w=1.0)


def draw(slide, content):
    days = content.get("days", DAYS)
    opts = content["options"][:4]
    n = len(opts)
    # the fan: a pale wedge from the panel edge that opens to the full height of the options
    top = TOP + HEAD_H + 0.12
    mid = (TOP + BOTTOM) / 2
    named(box(slide, 0, TOP - 0.02, 13.333, BOTTOM - TOP + 0.06, fill=WHITE), "Content backdrop")
    current(slide, content["current"], days)
    ys = [top + i * (BOTTOM - top) / n + 0.27 for i in range(n)]     # the centre of each option badge
    bx0 = FAN_X0 + 0.16
    from kit import shape as _shape
    br = named(_shape(slide, MSO_SHAPE.LEFT_BRACE, bx0, ys[0], FAN_X1 - bx0, ys[-1] - ys[0], None, BLUE, 2.25, False), "Fan brace")
    br.adjustments[0] = 0.05
    br.adjustments[1] = 0.5
    rule(slide, FAN_X0, (ys[0] + ys[-1]) / 2, bx0, (ys[0] + ys[-1]) / 2, "Fan link", color=BLUE, w=2.25)
    named(box(slide, FAN_X0 - 0.08, (ys[0] + ys[-1]) / 2 - 0.08, 0.16, 0.16, fill=WHITE, line=BLUE, lw=2.25, kind=MSO_SHAPE.OVAL), "Fan node")
    for i, yy in enumerate(ys):
        poly(slide, [(FAN_X1, yy - 0.12), (FAN_X1 + 0.17, yy), (FAN_X1, yy + 0.12)], BLUE, f"Fan pointer {i + 1}")
    heads(slide, content["heads"], days)
    h = (BOTTOM - top) / n
    for i, o in enumerate(opts):
        option(slide, i, o, top + i * h, h, days, i == n - 1)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d4p31", draw, CONTENT, "s7_d4p31.pptx", NOTES)
    make("s7_d4p31", draw, [ALT, ALT2], "s7_d4p31_alt.pptx", NOTES)
    make("s7_d4p31", draw, STRESS, "s7_d4p31_stress.pptx", NOTES)
