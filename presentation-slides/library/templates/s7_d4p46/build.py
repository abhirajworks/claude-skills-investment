"""Blank design template: rising phase steps, drawn as the source page draws them (user's call: same layout, no redesign).
A thin line staircase climbs left to right. Each phase name and icon ride above its tread; its text hangs under the tread;
a thin arrow carries a phase's text forward under the next step. All words live in CONTENT; draw() holds layout only.
Takes 3 to 6 steps. Needs qkit.py in this folder. All editable PowerPoint, no pictures."""
from qkit import (BLUE, BOTTOM, H_PT, INK, L, MIN_PT, NAVY, PP_ALIGN, R_, TOP, WHITE,
                  box, group, make, mark, named, plain, rule, tidy_footer, write)
from kit import lines_needed  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

T1 = ["Short supporting line goes here, to say what this phase asks of the team at the very start of the work",
      "Second short line goes here, to say how the phase folds into the day to day work over time, as the work settles"]
T2 = ["Short supporting line goes here, to say when this phase matters most, once the first wave is clear and the pace of change slows, and the team can plan for the next one"]
T4 = ["Short supporting line goes here, to say when this phase starts to matter, after the earliest phase and once the first signs of the next one appear in the market"]


def step(name, ic, text=None, carry=False):
    return {"name": name, "icon": ic, "text": text or [], "carry": carry}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "subtitle": "Subtitle line goes here, to say what stays the same across the phases and what changes from one phase to the next",
    "source": "Source: add source",
    "steps": [step("Phase one", "presentation", T1), step("Phase two", "footprints", T2, carry=True), step("Phase three", "trending-up"),
              step("Phase four", "lightbulb", T4, carry=True), step("Phase five", "atom")],
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           steps=[step("Phase one", "presentation", T1), step("Phase two", "footprints", T2, carry=True), step("Phase three", "trending-up"),
                  step("Phase four", "lightbulb", T4)])
ALT2 = dict(CONTENT, steps=CONTENT["steps"] + [step("Phase six", "rocket", ["Short supporting line goes here, over three lines of text"])])

LT = ["A longer supporting line goes here, to say what this phase asks of the team, when it peaks and what it hands on"]
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              subtitle="A longer subtitle line goes here, to say what stays the same across the phases, what changes and how to read them",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              steps=[dict(s, name="A longer phase name", text=LT if s["text"] else []) for s in CONTENT["steps"]])

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Subtitle 130. Phase name 20. Phase text: up to 2 short paragraphs, 150 in all.
A phase with no text shows only its name and icon. carry draws a thin arrow that runs the phase's text on under the next step.
To add or remove a step, start from the alt file: slide 2 has 4 steps, slide 3 has 6. The main file has 5.
Each step is one group with its tread, riser, name, icon, text and arrow."""

S = (R_ - L) / 12.23          # the source page, scaled to our margins
Y_LAST, Y_FIRST = TOP + 1.8, TOP + 3.84   # tread of the last and the first step
LABEL_UP, ICON_UP = 1.32, 0.52            # name and icon centre, above the tread
LINE = "1F2A30"


def arrow(c):
    ln = c.line._get_or_add_ln()
    ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))
    return c


def draw(slide, content):
    named(box(slide, 0, TOP - 0.02, 13.333, BOTTOM - TOP + 0.06, fill=WHITE), "Content backdrop")
    write(slide, L, TOP - 0.06, R_ - L, 0.36, [(content["subtitle"], 1, False)], "Subtitle", pt=H_PT, color=INK, floor=MIN_PT)
    sts = content["steps"][:6]
    n = len(sts)
    w = (R_ - L) / n
    rise = (Y_FIRST - Y_LAST) / (n - 1)
    for i, st in enumerate(sts):
        role = f"Step {i + 1}"
        g = group(slide, role)
        x, y = L + i * w, Y_FIRST - i * rise
        if i == 0:
            rule(g, x, y, x, y + 0.52 * S, f"{role} riser", color=LINE, w=1.0)
        else:
            rule(g, x, y + rise, x, y, f"{role} riser", color=LINE, w=1.0)
        rule(g, x, y, x + w, y, f"{role} tread", color=LINE, w=1.0)
        write(g, x, y - LABEL_UP - 0.2, w, 0.42, [(st["name"], 1, True)], f"{role} name", pt=H_PT, color=NAVY, floor=MIN_PT,
              align=PP_ALIGN.CENTER)
        ic = 0.62
        mark(g, st["icon"], x + w / 2 - ic / 2, y - ICON_UP - ic / 2 - 0.05, ic, NAVY, f"{role} icon", 1.4)
        if st["text"]:
            tw = w - 0.2
            ty = y + 0.12
            h = sum(lines_needed(plain(t), 12, False, tw - 0.04) * 0.2 + 0.08 for t in st["text"]) + 0.06
            tb = write(g, x + 0.14, ty, tw, min(h, BOTTOM - ty), [(t, 1, False) for t in st["text"]], f"{role} text", color=INK, floor=MIN_PT)
            for p in tb.text_frame.paragraphs:
                p.space_after = __import__("pptx").util.Pt(4)
            if st["carry"] and i < n - 1:
                ay = y + 0.62
                arrow(rule(g, x + w + 0.02, ay, x + 2 * w - 0.02, ay, f"{role} carry arrow", color=LINE, w=1.0))
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d4p46", draw, CONTENT, "s7_d4p46.pptx", NOTES)
    make("s7_d4p46", draw, [ALT, ALT2], "s7_d4p46_alt.pptx", NOTES)
    make("s7_d4p46", draw, STRESS, "s7_d4p46_stress.pptx", NOTES)
