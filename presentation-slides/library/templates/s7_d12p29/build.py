"""Blank design template: a process timeline. Actions run down the page in tinted phase bands; months and weeks run across the head.
Each action is an arrow bar on the week grid in its phase's tone, one critical step is the navy hero bar, and a last band of key
dates sets diamonds with their dates on the same grid. A navy milestone line runs down all rows to a flag at the foot.
Form taken from a professional deck M&A process timeline, and made clearer. All words live in CONTENT; draw() holds layout only.
Takes 2 to 5 bands, up to 24 rows and 8 to 18 weeks. Needs qkit.py in this folder. All editable, no pictures.
Each row is one named group with its text, bar or diamonds and rule; each band tab is one group."""
from qkit import (BLUE, BODY_PT, BOTTOM, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  box, group, make, named, rule, tidy_footer, write)
from kit import _width  # noqa: E402

CTR = PP_ALIGN.CENTER
TONES = ["7FB0D2", "4E92BF", BLUE]
A = "Action line says what the team does in this step"
A2 = "Action line says what the team does in this step, and with whom"
D = "Key date line names the payment, test or filing due here"


def bar(a, b, t=A, label=None):
    return {"text": t, "start": a, "end": b, "label": label}


def dates(t, *marks):
    return {"text": t, "marks": [{"week": w, "label": x} for w, x in marks]}


MONTHS = [("Month one", 4), ("Month two", 5), ("Month three", 4), ("Month four", 2)]
WEEKS = ["XX"] * 15

BANDS = [
    {"name": "Prepare", "rows": [bar(0, 2, "Agree the scope and the advisers' terms"), bar(0, 3, "Talk to lenders about short-term funding"),
                                   bar(1, 3, "Finish the forecast model and the sale papers"), bar(1, 4, "Sound out other likely buyers"),
                                   bar(0, 2, "Draft the confidentiality agreement"), bar(0, 2, "Set up the online data room")]},
    {"name": "Market", "rows": [bar(1, 3, "Sign the agreements and send the papers"), bar(1, 3, "Load the data room in full"),
                                   bar(1, 5, "Give buyers access to the data room"), bar(2, 5, "Hold management meetings with buyers")]},
    {"name": "Sign", "rows": [bar(0, 2, "Plan what to tell staff and clients"), bar(0, 5, "Negotiate terms with the preferred buyer"),
                                     bar(4, 9, "Sign the final agreement on time", "Critical step"), bar(5, 6, "Gain the holder vote"),
                                     bar(5, 8, "Prepare the regulatory filings"), bar(7, 11, "Answer the regulator's questions"), bar(10, 13, "Receive all approvals and close")]},
    {"name": "Key dates", "dates": True, "rows": [dates("Funding drawn down", (1, "DD Mon")), dates("Quarter accounts due", (3, "DD Mon")),
                                                  dates("Interest payments due", (3, "DD Mon"), (6, "DD Mon")), dates("Grace period ends", (5, "DD Mon")),
                                                  dates("Covenant test date", (7, "DD Mon"))]},
]

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "action_head": "Action",
    "months": MONTHS,
    "weeks": WEEKS,
    "bands": BANDS,
    "milestone": {"week": 9, "label": "Signing target  DD Mon"},
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           months=[("Month one", 4), ("Month two", 4), ("Month three", 2)], weeks=["XX"] * 10,
           bands=[{"name": "Prepare", "rows": [bar(0, 2), bar(1, 3), bar(1, 4), bar(2, 4)]},
                  {"name": "Market", "rows": [bar(2, 5), bar(3, 7, "Critical step line says what must close on time", "Critical step"), bar(4, 6), bar(6, 9)]},
                  {"name": "Key dates", "dates": True, "rows": [dates(D, (2, "DD Mon")), dates(D, (5, "DD Mon")), dates(D, (7, "DD Mon"))]}],
           milestone={"week": 7, "label": "Milestone name  DD Mon"})
ALT2 = dict(CONTENT, months=[("Month one", 5), ("Month two", 4), ("Month three", 4), ("Month four", 5)], weeks=["XX"] * 18,
            bands=[{"name": "Prepare", "rows": [bar(0, 3), bar(1, 3), bar(2, 5), bar(2, 6)]},
                   {"name": "Market", "rows": [bar(4, 7), bar(5, 8), bar(5, 9), bar(6, 10)]},
                   {"name": "Sign", "rows": [bar(8, 12, "Critical step line says what must close on time", "Critical step"), bar(9, 12), bar(10, 13), bar(11, 15)]},
                   {"name": "Phase four", "rows": [bar(12, 15), bar(13, 16), bar(14, 17), bar(15, 18)]},
                   {"name": "Key dates", "dates": True, "rows": [dates(D, (3, "DD Mon")), dates(D, (9, "DD Mon")), dates(D, (14, "DD Mon"))]}],
            milestone={"week": 12, "label": "Milestone name  DD Mon"})

LONG = "A longer action line says what the team does in this step, and with whom here"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "action_head": "Action and owner",
    "months": [("A long month", 4), ("A long month", 5), ("A long month", 4), ("Month", 2)],
    "weeks": ["XX"] * 15,
    "bands": [dict(b, name="A longer phase name", rows=[dict(r, text=LONG) for r in b["rows"]]) for b in BANDS],
    "milestone": {"week": 9, "label": "A longer milestone name  DD Mon YYYY"},
}
STRESS["bands"][-1]["dates"] = True

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Band name 20 (it reads upward in the tab). Action line 70 at this width. Month name 12, week number 2.
Milestone label 36. Diamond date 8. Hero bar label 20.
Bars: set start and end as week numbers from 0 and the arrow draws itself. Give one step a label and it becomes the navy hero bar, with its label inside.
Key dates: a row takes one or more marks, each a week and a date; the date sits beside its diamond.
The milestone is one navy line down every row, ending in a flag at the foot. Set its week, or leave it out.
Bands step darker from first to last. To change the count, start from the alt file: slide 2 has 3 bands, 11 rows and 10 weeks; slide 3 has 5 bands, 19 rows and 18 weeks. The main file has 4 bands, 22 rows and 15 weeks.
Each row is one group, so copy or delete a row and close up the gap."""

TAB_W = 0.44
TX = L + TAB_W + 0.1       # action text starts
GX = 5.90                  # week grid starts
HEAD_M, HEAD_W = 0.28, 0.25
BGAP = 0.09                # gap between bands
FLAG_H = 0.28


def clear_art(slide):
    """A white field behind the content, under every other shape, so the template's pale art stays out of the content area."""
    sh = named(box(slide, 0, 0.98, 13.33, 6.52, fill=WHITE), "Content field")
    tree = slide.shapes._spTree
    tree.remove(sh._element)
    tree.insert(2, sh._element)


def upright(tb):
    """Text reads upward in its tab, and the box stays inside the tab."""
    tb.text_frame._txBody.bodyPr.set("vert", "vert270")
    return tb


def draw(slide, c):
    clear_art(slide)
    n = len(c["weeks"])
    cw = (R_ - GX) / n

    def X(w):
        return GX + w * cw

    # head: navy band with months over weeks, the action head at left
    g = group(slide, "Head")
    head_h = HEAD_M + HEAD_W
    rule(g, L, TOP + head_h, R_, TOP + head_h, "Head rule", color=NAVY, w=2.0)
    write(g, TX, TOP, GX - TX - 0.1, head_h, [(c["action_head"], 1, True)], "Action head", pt=BODY_PT, color=NAVY, floor=BODY_PT, anchor=MIDDLE)
    w0 = 0
    for k, (m, span) in enumerate(c["months"]):
        write(g, X(w0), TOP + 0.01, span * cw, HEAD_M, [(m, 1, True)], f"Month {k + 1}", color=NAVY, floor=MIN_PT, anchor=MIDDLE, align=CTR)
        rule(g, X(w0) + 0.04, TOP + HEAD_M, X(w0 + span) - 0.04, TOP + HEAD_M, f"Month {k + 1} rule", color=BLUE, w=0.75)
        w0 += span
    for k, t in enumerate(c["weeks"]):
        write(g, X(k), TOP + HEAD_M, cw, HEAD_W, [(t, 1, False)], f"Week {k + 1}", color=INK, floor=MIN_PT, anchor=MIDDLE, align=CTR)
    bands = c["bands"]
    ms = c.get("milestone")
    top = TOP + head_h + 0.07 + (FLAG_H + 0.06 if ms else 0)     # the milestone flag hangs under the head, so it reads first
    bottom = BOTTOM
    nrows = sum(len(b["rows"]) for b in bands)
    rh = min(0.34, (bottom - top - BGAP * (len(bands) - 1)) / nrows)
    end = top + nrows * rh + BGAP * (len(bands) - 1)
    # month rules behind the rows
    gg = group(slide, "Week grid")
    w0 = 0
    for k, (m, span) in enumerate(c["months"]):
        if k:
            rule(gg, X(w0), top, X(w0), end, f"Month line {k}", color=PALE, w=0.75)
        for j in range(1, span):
            rule(gg, X(w0 + j), top, X(w0 + j), end, f"Week line {w0 + j}", color=PALEST, w=0.5)
        w0 += span
    y = top
    r_no = 0
    plain_bands = [b for b in bands if not b.get("dates")]
    for bi, b in enumerate(bands):
        tone = NAVY if b.get("dates") else TONES[min(len(TONES) - 1, round(plain_bands.index(b) * (len(TONES) - 1) / max(1, len(plain_bands) - 1)))]
        h = len(b["rows"]) * rh
        tg = group(slide, f"Band {bi + 1} tab")
        named(box(tg, L, y, TAB_W, h, fill=PALE), f"Band {bi + 1} tab fill")
        upright(write(tg, L + 0.09, y, TAB_W - 0.09, h, [(b["name"], 1, True)], f"Band {bi + 1} name", color=NAVY, floor=BODY_PT, anchor=MIDDLE, align=CTR))
        for ri, r in enumerate(b["rows"]):
            r_no += 1
            rg = group(slide, f"Row {r_no}")
            hero = bool(r.get("label"))
            write(rg, TX, y - 0.05, GX - TX - 0.1, rh + 0.1, [(r["text"], 1, hero)], f"Row {r_no} text", color=NAVY if hero else "56646C", floor=MIN_PT, anchor=MIDDLE)
            if "marks" in r:
                for k, m in enumerate(r["marks"]):
                    d = 0.16
                    x = X(m["week"]) + cw / 2
                    named(box(rg, x - d / 2, y + (rh - d) / 2, d, d, fill=NAVY, kind=MSO_SHAPE.DIAMOND), f"Row {r_no} diamond {k + 1}")
                    write(rg, x + d / 2 + 0.04, y - 0.05, _width(m["label"], 11, False) + 0.12, rh + 0.1, [(m["label"], 1, False)], f"Row {r_no} date {k + 1}",
                          pt=11, color=INK, floor=11, anchor=MIDDLE).text_frame.paragraphs[0].runs[0].font.italic = True
            else:
                bh = rh - 0.01 if hero else rh * 0.62
                sh = named(box(rg, X(r["start"]) + 0.02, y + (rh - bh) / 2, (r["end"] - r["start"]) * cw - 0.04, bh, fill=NAVY if hero else tone,
                               kind=MSO_SHAPE.PENTAGON), f"Row {r_no} bar")
                sh.adjustments[0] = 0.45
                if hero:
                    write(rg, X(r["start"]) + 0.1, y - 0.05, (r["end"] - r["start"]) * cw - 0.3, rh + 0.1, [(r["label"], 1, True)], f"Row {r_no} bar label",
                          color=WHITE, floor=MIN_PT, anchor=MIDDLE)
            if ri < len(b["rows"]) - 1:
                rule(rg, TX, y + rh, R_, y + rh, f"Row {r_no} rule", color=PALEST, w=0.75)
            y += rh
        y += BGAP
    if ms:
        x = X(ms["week"])
        mg = group(slide, "Milestone")
        fy = TOP + head_h + 0.05
        rule(mg, x, fy + FLAG_H, x, end + 0.02, "Milestone line", color=NAVY, w=2.25)
        for ob in slide.shapes._spTree.iter():
            pass
        fw = _width(ms["label"], BODY_PT, True) + 0.3
        fx = min(x - fw / 2, R_ - fw)
        named(box(mg, fx, fy, fw, FLAG_H, fill=NAVY), "Milestone flag")
        write(mg, fx, fy, fw, FLAG_H, [(ms["label"], 1, True)], "Milestone label", color=WHITE, floor=MIN_PT, anchor=MIDDLE, align=CTR)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d12p29", draw, CONTENT, "s7_d12p29.pptx", NOTES)
    make("s7_d12p29", draw, [ALT, ALT2], "s7_d12p29_alt.pptx", NOTES)
    make("s7_d12p29", draw, STRESS, "s7_d12p29_stress.pptx", NOTES)
