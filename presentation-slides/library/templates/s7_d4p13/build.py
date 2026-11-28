"""Blank design template: a contents page that says where the reader is. A very large word turned on its side stands on a white strip beside
one deep field. Sections run in order on a strict grid, each with a very large number, a short thick rule, a name and one line. The section the
reader is in lights up: bright number and rule, bold white name, a wider column and its topics. Everything else stays quiet. A note runs under a
thin rule at the foot of the field. Form taken from a professional deck, and made richer. All words live in CONTENT; draw() holds
layout only. Takes 3 to 6 sections. Needs qkit.py in this folder. All editable PowerPoint, no pictures. Each section is one named group."""
from pptx.oxml.ns import qn  # noqa: E402
from qkit import (BODY_PT, BOTTOM, L, MIDDLE, MIN_PT, NAVY, PP_ALIGN, R_, TOP, WHITE,
                  bullets, box, group, make, named, rule, tidy_footer, write)
from kit import FONT, Inches, Pt, rgb  # noqa: E402

NUM_PT, NAME_PT, H2 = 66, 20, 14
FIELD = "083F60"
DIM_NUM, DIM_RULE, DIM_TEXT, LIT = "7BA6C2", "5C8FB0", "C4D9E6", "8CD2F5"
WORDS = ["one", "two", "three", "four", "five", "six"]
TOPIC = "Short topic line goes here in full"
LINES = ["Where the market stands today and what moved it", "Paths forward and the case for each one", "How each sector is hit and how hard",
         "How to plan, staff and run the response", "Signals to watch each week and month", "What comes after and who leads it"]


def sec(k, active=False):
    return {"name": f"Section {WORDS[k]}", "page": f"Pages {k * 6 + 3:02d} to {k * 6 + 8:02d}", "line": LINES[k],
            "topics": [TOPIC] * 4 if active else [], "lead": "One line states the question this section answers for the reader"}


def page(n, active=1, **kw):
    d = {"title": "Action title states the finding in one full sentence", "source": "Source: add source", "word": "Contents",
         "active": active, "sections": [sec(k, k == active) for k in range(n)],
         "note": "Short note on how to read this document, who it is for, what changed since the last version and where the data and its sources sit, all in one place for you"}
    d.update(kw)
    return d


CONTENT = page(5)
ALT = [page(3, 0), page(4, 2), page(6, 3)]
STRESS = page(5, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot")
for q in STRESS["sections"]:
    q.update(name="A longer section name here", line="A longer line on what this section covers in full", lead="One longer line states the question this section answers for the reader, in full",
             topics=["A longer topic line goes here, in one line"] * len(q["topics"]))

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Side word 12. Section name 26. Section line 45. Lead line 75. Topics 30 each, up to 4, in the lit section only. Page label 8. Note 150.
Set 'active' to the section the reader is in; it lights up and takes the wider column. Copy this slide once per section and move the light along.
Start from the alt file for other counts: slide 2 has 3 sections, slide 3 has 4, slide 4 has 6. The main file has 5. Each section is one group with its number, rule, name, line and page."""

STRIP = 1.36             # white strip with the side word
FX = L + STRIP           # field left
FY, FB = TOP + 0.02, BOTTOM
INSET = 0.28             # one left inset for every column
GUT = 0.26
HERO = 1.30              # the lit section is this much wider
NUM_Y = FY + 0.46
BAR_Y = NUM_Y + 1.22
NAME_Y = BAR_Y + 0.16
BAR_H = 0.07
NOTE_Y = FB - 0.74


def ground(s):
    """A white page ground under the content, so the template's corner art stays out."""
    named(box(s, 0, TOP - 0.02, 13.333, 7.2 - TOP, fill=WHITE), "Page ground")


def side_word(s, c):
    tb = s.shapes.add_textbox(Inches(L), Inches(FY), Inches(STRIP - 0.16), Inches(FB - FY))
    tb.name = "Side word"
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf._txBody.find(qn("a:bodyPr")).set("vert", "vert270")
    tf.vertical_anchor = MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = c["word"]
    r.font.size, r.font.bold, r.font.name = Pt(72), True, FONT
    r.font.color.rgb = rgb("3F7BA3")


def section(s, k, q, x, w, active):
    role = f"Section {k + 1}"
    g = group(s, role)
    write(g, x, NUM_Y, w, 1.18, [(f"{k + 1:02d}", 1, True)], f"{role} number", pt=NUM_PT, color=LIT if active else DIM_NUM, floor=NUM_PT, anchor=MIDDLE)
    named(box(g, x, BAR_Y, w, BAR_H, fill=LIT if active else DIM_RULE), f"{role} rule")
    write(g, x, NAME_Y, w, 0.46, [(q["name"], 1, active)], f"{role} name", pt=NAME_PT, color=WHITE if active else DIM_TEXT, floor=H2)
    if active:
        y = NAME_Y + 0.48
        write(g, x, y, w, 0.54, [(q["lead"], 1, False)], f"{role} lead", pt=H2, color=LIT, floor=MIN_PT)
        y += 0.56
        tb = write(g, x, y, w, len(q["topics"]) * 0.26 + 0.06, [(t, 1, False) for t in q["topics"]], f"{role} topics", pt=BODY_PT, color=WHITE, floor=MIN_PT)
        bullets(tb, LIT)
    else:
        write(g, x, NAME_Y + 0.50, w, 0.98, [(q["line"], 1, False)], f"{role} line", color=DIM_TEXT, floor=MIN_PT)
    yp = NAME_Y + 2.16                              # one baseline for every page reference
    write(g, x, yp, w, 0.28, [(q["page"], 1, False)], f"{role} page", color=LIT if active else DIM_TEXT, floor=MIN_PT, anchor=MIDDLE)


def draw(s, c):
    ground(s)
    side_word(s, c)
    named(box(s, FX, FY, R_ - FX, FB - FY, fill=FIELD), "Field")
    qs = c["sections"][:6]
    n = len(qs)
    act = c["active"]
    x0, x1 = FX + INSET, R_ - INSET
    unit = (x1 - x0 - (n - 1) * GUT) / (n - 1 + HERO)
    x = x0
    for k, q in enumerate(qs):
        w = unit * (HERO if k == act else 1)
        section(s, k, q, x, w, k == act)
        x += w + GUT
    g = group(s, "Note")
    rule(g, x0, NOTE_Y, x1, NOTE_Y, "Note rule", color=DIM_RULE, w=0.75)
    write(g, x0, NOTE_Y + 0.08, x1 - x0, 0.56, [(c["note"], 1, False)], "Note text", color=DIM_TEXT, floor=MIN_PT)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d4p13", draw, CONTENT, "s7_d4p13.pptx", NOTES)
    make("s7_d4p13", draw, ALT, "s7_d4p13_alt.pptx", NOTES)
    make("s7_d4p13", draw, STRESS, "s7_d4p13_stress.pptx", NOTES)
