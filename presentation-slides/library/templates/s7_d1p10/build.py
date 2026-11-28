"""Blank design template: voices behind each challenge. Each challenge is a solid arrow block on the left, and its point runs
straight at the quotes that prove it. The stronger challenge is the hero: a taller block, and one very large quote across the page with shorter quotes under it. Other rows set a lead quote beside short quotes on thin rules.
Form taken from a professional deck and made richer. All words live in CONTENT; draw() holds layout only.
Needs qkit.py and b7a_kit.py in this folder. All editable PowerPoint, no pictures. Each block and each quote is a named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PP_ALIGN, R_, TOP,
                  WHITE, box, bullets, group, make, mark, named, poly, rule, tidy_footer, write)
from kit import lines_needed  # noqa: E402
from qkit import MSO_ANCHOR
from b7a_kit import clean_page, rich

HERO_Q = "Now *I have to fish through five sites* just to find one piece I can use in a lesson this week"
Q = "Short quote goes here in the speaker's words, with the *key phrase in bold* and a little more"
PTS = ["No single place to look", "Not sorted on one list", "No rating to judge quality", "Search misses most of it"]


QS = ["We look in five places and still *cannot find what we need* in time for the class we teach", "Most of what we find is good, but *none of it fits together* into one course we can run",
      "If it came *ready to use* and sorted by subject, we would switch to it tomorrow morning", "We spend more of our week *fixing the material* than we ever spend using it with people",
      "There is plenty out there; the real problem is *finding the right piece* when it is needed", "It only works once someone *packages it for us* and keeps it up to date over time"]
WHO = ["Speaker role, team one", "Speaker role, team two", "Speaker role, region one", "Speaker role, region two", "Speaker role, team three", "Speaker role, region three"]
LEAD2 = "What is out there is *a data dump*: no one has made it usable as a course"
PTS2 = ["Rarely usable off the shelf", "Hard to build into a course", "Each user rebuilds the same"]
_Q = [0]


def row(head, n_small=2, pts=PTS, hero=False):
    qs = []
    for _ in range(n_small):
        qs.append({"text": QS[_Q[0] % 6], "who": WHO[_Q[0] % 6]})
        _Q[0] += 1
    return {"heading": head, "points": pts, "hero": hero,
            "lead": {"text": HERO_Q if hero else LEAD2, "who": "Speaker role, lead voice"},
            "quotes": qs}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "left_head": "Key challenges",
    "right_head": "What users say",
    "rows": [row("Hard to find what works", hero=True), row("Not ready to use", pts=PTS2)],
    "takeaway": "Users want *one trusted place* with material that is sorted, rated and ready to use",
}
ALT = dict(CONTENT, rows=[row("Challenge heading one", 1, PTS[:2]), row("Challenge heading two", 1, PTS[:2]), row("Challenge heading three", 1, PTS[:2])])
ALT2 = dict(CONTENT, rows=[row("Challenge heading one states the problem", 0, hero=True), row("Challenge heading two states the problem", 2)])
LQ = "A longer lead quote goes here in the speaker's own words, with the *longer key phrase set in bold*, and it runs on for one more long clause"
LS = "A longer short quote goes here in the speaker's words, with the *key phrase in bold* and more"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "left_head": "A longer left column heading",
    "right_head": "A longer right column heading",
    "rows": [{"heading": "A longer challenge heading that states the problem", "points": ["A longer supporting point goes here", "A longer point with an example", "A longer point on what follows"],
              "hero": h, "lead": {"text": LQ, "who": "A longer speaker role"}, "quotes": [{"text": LS, "who": "A longer speaker role"}] * 2} for h in (True, False)],
    "takeaway": "*A longer takeaway line* states what the voices mean for the page, and runs on to the end of the band",
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Column heading 30. Challenge heading 50, two lines. Point 36 each, up to 3. Lead quote 150. Short quote 95, up to 2 a row. Speaker role 24. Takeaway 100.
Put a star on each side of the words to set them in bold, for example *key phrase*, then rebuild. By hand, select the words and press bold.
Set hero to true on the stronger challenge: its block is taller and its lead quote runs across the page at 22 pt with the short quotes under it. The first quote of any row is the lead quote. Pick the strongest. With no short quotes it fills the row.
To change counts, start from the alt file: slide 2 has 3 rows and 1 short quote a row; slide 3 has a row with the lead quote alone. The main file has 2 rows. Each block and each quote is one group."""

HEAD_H = 0.40
TAKE_H = 0.50
BLOCK_W = 3.30
HERO_SHARE = 0.59     # the hero row takes this share of the height
TIP = 0.30
G = 0.16
TAIL = 0.20
TONE = [NAVY, BLUE, MID]


def draw(s, c):
    clean_page(s)
    rows = c["rows"][:3]
    n = len(rows)
    qx = L + BLOCK_W + 0.16
    g = group(s, "Column heads")
    write(g, L, TOP, BLOCK_W, HEAD_H - 0.06, [(c["left_head"], 1, True)], "Left column heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    write(g, qx, TOP, R_ - qx, HEAD_H - 0.06, [(c["right_head"], 1, True)], "Right column heading", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    rule(g, L, TOP + HEAD_H, L + BLOCK_W, TOP + HEAD_H, "Left column rule", color=NAVY, w=2.0)
    rule(g, qx, TOP + HEAD_H, R_, TOP + HEAD_H, "Right column rule", color=NAVY, w=2.0)

    take_y = BOTTOM - TAKE_H
    top = TOP + HEAD_H + 0.12
    room = take_y - G - top - (n - 1) * G
    hero = any(r.get("hero") for r in rows)
    hs = [room / n] * n
    if hero and n > 1:
        hs = [room * HERO_SHARE if r.get("hero") else room * (1 - HERO_SHARE) / (n - 1) for r in rows]
    y = top - G
    for i, r in enumerate(rows):
        y += G
        rh = hs[i]
        fill = TONE[i % 3] if i == 0 else MID
        g = group(s, f"Challenge {i + 1}")
        poly(g, [(L, y), (L + BLOCK_W - TIP, y), (L + BLOCK_W, y + rh / 2), (L + BLOCK_W - TIP, y + rh), (L, y + rh)], fill, f"Challenge {i + 1} block")
        d = 0.46
        named(box(g, L + 0.16, y + 0.14, d, d, fill=WHITE, kind=MSO_SHAPE.OVAL, paras=[(str(i + 1), 1, True)], pt=H_PT, color=NAVY, inset=0.0), f"Challenge {i + 1} number")
        hh = 0.66
        write(g, L + 0.16 + d + 0.12, y + 0.07, BLOCK_W - TIP - d - 0.20, hh, [(r["heading"], 1, True)], f"Challenge {i + 1} heading", pt=H_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
        tb = write(g, L + 0.18, y + 0.12 + hh, BLOCK_W - TIP - 0.22, rh - hh - 0.20, [(p, 1, False) for p in r["points"]], f"Challenge {i + 1} points",
                   pt=14, color=WHITE, floor=MIN_PT)
        bullets(tb, WHITE)

        small = r.get("quotes", [])[:2]
        big = r.get("hero") or not small
        tx = qx + 0.66
        half = (R_ - tx - 0.24) / 2
        sx = tx + half + 0.24                 # one right column edge for every row
        xr = R_ if big else sx - 0.20
        g = group(s, f"Row {i + 1} lead quote")
        pt = 22 if big else H_PT
        lw = xr - tx - 0.04
        lh = lines_needed(r["lead"]["text"].replace("*", ""), pt, False, lw - 0.06) * pt * 1.22 / 72 + 0.08
        block = lh + 0.06 + 0.30
        ty = y + 0.04        # the speaker sits right under the quote
        write(g, qx, ty - 0.14, 0.62, 1.0, [("\u201c", 1, True)], f"Row {i + 1} quote mark", pt=72, color=MID, floor=72)
        tb = write(g, tx, ty, lw, lh, [(r["lead"]["text"].replace("*", ""), 1, False)], f"Row {i + 1} lead quote text", pt=pt, color=INK, floor=H_PT)
        rich(tb, 0, r["lead"]["text"])
        sy = ty + lh + 0.06
        mark(g, "user", tx, sy + 0.04, 0.22, BLUE, f"Row {i + 1} speaker icon", 1.5)
        write(g, tx + 0.28, sy, 2.8, 0.30, [(r["lead"]["who"], 1, False)], f"Row {i + 1} speaker", color=BLUE, floor=MIN_PT, anchor=MIDDLE)
        if i < n - 1:
            rule(g, qx, y + rh + G / 2, R_, y + rh + G / 2, f"Row {i + 1} rule", color=PALE, w=1.0)

        # short quotes: no box, a thin rule and the words. Under the hero quote they sit side by side; in other rows they stack
        if small:
            m = len(small)
            if big:
                qy = sy + 0.42
                qh = y + rh - qy - 0.06
                cells = [(tx + k * (half + 0.24), qy, half, qh) for k in range(m)]
            else:
                qh = (rh - (m - 1) * 0.14) / m
                cells = [(sx, y + k * (qh + 0.14), R_ - sx, qh) for k in range(m)]
            for k, (ax, ay, aw, ah) in enumerate(cells):
                q = small[k]
                g = group(s, f"Row {i + 1} quote {k + 1}")
                qt = min(lines_needed(q["text"].replace("*", ""), BODY_PT, False, aw - 0.24) * BODY_PT * 1.22 / 72 + 0.14, ah - 0.30)
                rule(g, ax, ay, ax, ay + qt + 0.30, f"Row {i + 1} quote {k + 1} rule", color=MID, w=2.25)
                tb = write(g, ax + 0.14, ay, aw - 0.14, qt, [(q["text"].replace("*", ""), 1, False)], f"Row {i + 1} quote {k + 1} text",
                           color=INK, floor=BODY_PT)
                rich(tb, 0, q["text"])
                write(g, ax + 0.14, ay + qt, aw - 0.14, 0.29, [(q["who"], 1, False)], f"Row {i + 1} quote {k + 1} speaker", color=BLUE, floor=MIN_PT, anchor=MIDDLE)
        y += rh

    g = group(s, "Takeaway")
    named(box(g, L, take_y, R_ - L, TAKE_H, fill=NAVY), "Takeaway fill")
    tb = write(g, L + 0.30, take_y + 0.04, R_ - L - 0.60, TAKE_H - 0.08, [(c["takeaway"].replace("*", ""), 1, False)], "Takeaway text", pt=H_PT, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    rich(tb, 0, c["takeaway"], italic=False)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d1p10", draw, CONTENT, "s7_d1p10.pptx", NOTES)
    make("s7_d1p10", draw, [ALT, ALT2], "s7_d1p10_alt.pptx", NOTES)
    make("s7_d1p10", draw, STRESS, "s7_d1p10_stress.pptx", NOTES)
