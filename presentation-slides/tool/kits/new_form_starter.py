"""Starter for a NEW slide form, for when no library template fits the data. Read NEW_DESIGN.md first.

Copy this file and qkit.py (plus dkit.py and b7a_kit.py if you import them) into the deal's work folder,
rename this file to the name of your form, then change CONTENT and draw().

The rules a form must keep:
  CONTENT holds every word. draw() holds layout only, and reads every word from content.
  Every shape gets a name an analyst can read: named(shape, "Hero number").
  One hero object, clearly the largest. No needless boxes: use margins, thin rules and brackets.
  No pictures. No text under 11 pt. No more than 5 font sizes plus one display number.

This starter draws one small real form so you can see the calls work: one hero number on the left under a
kicker, and three ruled facts on the right. Replace it; do not ship it.

Run:    python <name>.py
Check:  python "<skill>/tool/gate.py" <name> 0        (from this folder; must read 9 of 9)
Look:   python "<skill>/tool/render_check.py" --pptx <name>.pptx --dpi 150
"""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MID, NAVY, PALE, R_, TOP,
                  box, make, named, rule, tidy_footer, write)

NAME = "new_form"          # change to the file name, with no .py

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "kicker": "01 | SECTION NAME",
    "hero": "XX%",
    "hero_label": "Label for the one number that carries the page",
    "hero_why": "Short line on what this number proves, what it is measured on, and what it rules out for the reader.",
    "facts": [
        {"head": "Fact heading one", "body": "Short line on what this fact shows, the figure or the event behind it, and why it supports the number on the left of the page."},
        {"head": "Fact heading two", "body": "Short line on what this fact shows, the figure or the event behind it, and why it supports the number on the left of the page."},
        {"head": "Fact heading three", "body": "Short line on what this fact shows, the figure or the event behind it, and why it supports the number on the left of the page."},
    ],
    "close": "Closing line: the one thing the reader should do or believe after this page.",
}

NOTES = "How to fill this page. Hero: up to 9 characters. Facts: 2 to 4, heading up to 40 characters, body up to 150."


def draw(slide, c):
    split = L + (R_ - L) * 0.36                      # uneven space: about one third to two thirds
    write(slide, L, TOP + 0.10, split - L - 0.4, 0.3, [(c["kicker"], 1, True)], "Kicker", pt=BODY_PT, color=BLUE)
    rule(slide, L, TOP + 0.46, L + 1.2, TOP + 0.46, "Kicker rule", color=BLUE, w=2.0)
    write(slide, L, TOP + 0.70, split - L - 0.4, 1.5, [(c["hero"], 1, True)], "Hero number", pt=80, color=NAVY)
    write(slide, L, TOP + 2.35, split - L - 0.4, 0.7, [(c["hero_label"], 1, False)], "Hero label", pt=H_PT, color=NAVY)
    write(slide, L, TOP + 3.10, split - L - 0.4, 1.6, [(c["hero_why"], 1, False)], "Hero reason", pt=BODY_PT, color=INK)
    rule(slide, split, TOP + 0.10, split, BOTTOM - 0.75, "Divider", color=PALE, w=1.0)

    facts = c["facts"]
    x, w = split + 0.4, R_ - split - 0.4
    top, room = TOP + 0.10, BOTTOM - 0.85 - TOP
    step = room / len(facts)
    for i, f in enumerate(facts):
        y = top + i * step
        n = f"Fact {i + 1}"
        named(box(slide, x, y + 0.06, 0.42, 0.42, fill=MID, paras=[(f"{i + 1:02d}", 1, True)], pt=BODY_PT, color="FFFFFF"), n + " marker")
        write(slide, x + 0.62, y, w - 0.62, 0.4, [(f["head"], 1, True)], n + " heading", pt=H_PT, color=NAVY)
        write(slide, x + 0.62, y + 0.42, w - 0.62, step - 0.6, [(f["body"], 1, False)], n + " text", pt=BODY_PT, color=INK)
        if i < len(facts) - 1:
            rule(slide, x, y + step - 0.10, R_, y + step - 0.10, n + " rule", color=PALE)

    named(box(slide, L, BOTTOM - 0.58, R_ - L, 0.50, fill=NAVY, paras=[(c["close"], 1, False)], pt=BODY_PT, color="FFFFFF"), "Closing band")
    tidy_footer(slide)


if __name__ == "__main__":
    make(NAME, draw, CONTENT, NAME + ".pptx", NOTES)
