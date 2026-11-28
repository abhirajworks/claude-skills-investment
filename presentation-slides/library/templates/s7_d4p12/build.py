"""Blank design template: a spectrum between two models. A tapered wedge runs across the page from one pole to the other; under its ends
sit the two models, joined by chevrons. A value axis in a pale strip runs level with them, and each case stands on the axis at its own
value, so its place on the page says how far it sits between the poles. Each case drops a thin stem to its name, number and text. One
case is the hero: a blue column at its place on the axis. Light row labels with a thin bracket name the three layers.
Form taken from a professional deck, and made richer. All words live in CONTENT; draw() holds layout only.
Takes 4 to 7 cases. Needs qkit.py in this folder. All editable PowerPoint, no pictures. Each case is one named group."""
from pptx.enum.shapes import MSO_SHAPE as MS  # noqa: E402
from qkit import (BLUE, BODY_PT, BOTTOM, INK, L, MIDDLE, MIN_PT, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, bullets, box, group, make, mark, named, plain, poly, rule, tidy_footer, write)
from kit import Pt, rgb  # noqa: E402

H1, H2 = 20, 14
ICONS = ["landmark", "building-2", "globe", "map-pin", "flag", "compass", "anchor"]
WORDS = ["one", "two", "three", "four", "five", "six", "seven"]
TEXT = "Note on case"


def case(k, p, hero=False, value="X,XXX", text=TEXT):
    return {"name": f"Case {WORDS[k]}", "at": p, "value": value, "icon": ICONS[k], "text": text, "hero": hero,
            "hero_text": "Short line on why this case leads the others"}


def pole(k):
    return {"heading": f"Model {WORDS[k]} heading", "quote": "Short name for this model goes here",
            "points": ["First feature of this model, in one short line", "Second feature of this model, in one short line",
                       "Third feature of this model, in one short line"]}


def page(at, hero=4, **kw):
    d = {"title": "Action title states the finding in one full sentence", "source": "Source: add source",
         "ends": ["Best fit for the first kind of setting", "Best fit for the second kind of setting"],
         "wedge": "Strength of the first model", "poles": [pole(0), pole(1)],
         "rows": [("Model features", "What each pole means in practice"), ("Value axis", "XX = the measure"), ("Cases", "Where each one stands and why")],
         "ticks": [(0.51, "X,XXX"), (0.95, "XX,XXX")], "close": "Where the cases sit | short closing line on what the spread between the two models means for the reader",
         "cases": [case(k, p, k == hero) for k, p in enumerate(at)]}
    d.update(kw)
    return d


CONTENT = page([0.0, 0.14, 0.27, 0.42, 0.60, 0.84])
ALT = [page([0.0, 0.22, 0.44, 0.80], hero=2), page([0.0, 0.115, 0.23, 0.345, 0.46, 0.70, 0.85], hero=5)]
for c_ in ALT[1]["cases"]:
    c_["text"] = "Short line on what this case did and how it stands"
STRESS = page([0.0, 0.14, 0.27, 0.42, 0.60, 0.84],
              title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
              ends=["Best fit for a longer first kind of setting here", "Best fit for a longer second kind of setting here"])
for c_ in STRESS["cases"]:
    c_.update(name="A longer case", value="Rs 1,250 Cr", hero_text="A longer supporting line goes here, to say what this case did and how it stands now", text="A longer supporting line goes here, to say what this case did and how it stands now")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. End labels 48. Wedge label 30. Model heading 30, short name 40, features 50 each, up to 3.
Row labels 16, with a line of 30. Case name 14. Case number 11. Case text 35 in a narrow column, 90 in the hero column.
'at' places a case on the axis at its true value, 0 at the left pole and 1 at the right. Keep cases at least 0.115 apart so the text columns do not meet. Text runs from its stem to the next case.
Set 'hero' to the case that carries the page: it takes the blue column. Ticks are placed the same way.
Start from the alt file for other counts: slide 2 has 4 cases, slide 3 has 7. The main file has 6. Each case is one group with its disc, stem, name, number and text."""

X0 = L + 1.72            # spectrum starts
END_Y = TOP + 0.02
WEDGE_Y, WEDGE_H = TOP + 0.34, 0.62
POLE_Y = WEDGE_Y + WEDGE_H + 0.10
AXIS_Y = POLE_Y + 1.80   # top of the axis row
AXIS_H = 0.50
CASE_Y = AXIS_Y + AXIS_H + 0.06
END = CASE_Y + 1.40
DISC = 0.40



def tone(sh, c0, c1, angle=0):
    sh.fill.gradient()
    sh.fill.gradient_angle = angle
    st = sh.fill.gradient_stops
    st[0].color.rgb, st[0].position = rgb(c0), 0.0
    st[1].color.rgb, st[1].position = rgb(c1), 1.0
    return sh


def ground(s):
    """A white page ground under the content, so the template's corner art stays out of the text."""
    named(box(s, 0, TOP - 0.02, 13.333, 7.2 - TOP, fill=WHITE), "Page ground")


def spectrum(s, c):
    g = group(s, "Spectrum")
    a, b = c["ends"]
    w = (R_ - X0) / 2 - 0.2
    write(g, X0, END_Y - 0.02, w, 0.33, [(a, 1, False)], "End label left", pt=H2, floor=MIN_PT, anchor=MIDDLE)
    write(g, R_ - w, END_Y - 0.02, w, 0.33, [(b, 1, False)], "End label right", pt=H2, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
    tone(poly(g, [(X0, WEDGE_Y), (R_, WEDGE_Y + WEDGE_H - 0.02), (R_, WEDGE_Y + WEDGE_H), (X0, WEDGE_Y + WEDGE_H)], NAVY, "Spectrum wedge"), "0B5078", "2E7AA6", 0)


def pole_block(s, k, p, x, w, right):
    role = f"Model {k + 1}"
    g = group(s, role)
    write(g, x, POLE_Y - 0.02, w, 0.45, [(p["heading"], 1, True)], f"{role} heading", pt=H1, color=NAVY, floor=H2, anchor=MIDDLE)
    tb = write(g, x, POLE_Y + 0.40, w, 0.33, [(p["quote"], 1, False)], f"{role} short name", pt=H2, color=BLUE, floor=MIN_PT, anchor=MIDDLE)
    for r in tb.text_frame.paragraphs[0].runs:
        r.font.italic = True
    tb = write(g, x, POLE_Y + 0.76, w, 1.16, [(t, 1, False) for t in p["points"]], f"{role} features", pt=H2, floor=MIN_PT)
    bullets(tb, BLUE)
    for q in tb.text_frame.paragraphs:
        q.space_after = Pt(6)


def chevrons(s, x, y):
    g = group(s, "Chevrons")
    for j, col in enumerate(("A3CCE3", "62A5CC", "2A7CAB")):
        sh = named(box(g, x + j * 0.17, y, 0.26, 0.38, fill=col, kind=MS.CHEVRON), f"Chevron {j + 1}")
        sh.adjustments[0] = 0.62


def rows(s, c):
    ys = [(POLE_Y + 0.02, AXIS_Y - 0.08), (AXIS_Y - 0.10, AXIS_Y + AXIS_H), (CASE_Y + 0.10, END)]
    for j, ((a, b), (y0, y1)) in enumerate(zip(c["rows"], ys)):
        g = group(s, f"Row label {j + 1}")
        h = y1 - y0
        write(g, L, y0, X0 - L - 0.3, max(h, 0.74), [(a, 1, True), (b, 1, False)], f"Row {j + 1} label", color=NAVY, floor=MIN_PT)


def label_rule(s):
    rule(s, X0 - 0.16, POLE_Y + 0.02, X0 - 0.16, END, "Row label rule", color=PALE, w=2.25)


def axis(s, c):
    g = group(s, "Value axis")
    ym = AXIS_Y + AXIS_H / 2
    line = rule(g, X0, ym, R_ - 0.08, ym, "Axis line", color=NAVY, w=2.25)
    ln = line.line._get_or_add_ln()
    ln.append(ln.makeelement("{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd", {"type": "triangle", "w": "med", "len": "med"}))
    W = R_ - X0
    for p, lab in c["ticks"]:
        x = X0 + p * (W - 0.1)
        rule(g, x, ym - 0.08, x, ym + 0.08, f"Tick {lab}", color=NAVY, w=1.5)
        write(g, x - 0.5, AXIS_Y - 0.10, 1.0, 0.28, [(lab, 1, True)], f"Tick {lab} value", color=NAVY, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)


def cases(s, c):
    cs = c["cases"][:7]
    W = R_ - X0 - 0.1
    xs = [X0 + q["at"] * W for q in cs] + [R_ + 0.14]
    for k, q in enumerate(cs):
        role = f"Case {k + 1}"
        g = group(s, role)
        x, nx = xs[k], xs[k + 1]
        w = nx - x - 0.14
        hero = q["hero"]
        dx = x + (0.0 if not hero else 0.14)
        ym = AXIS_Y + AXIS_H / 2
        if hero:
            named(box(g, x, CASE_Y, w, END - CASE_Y, fill=NAVY), f"{role} column")
            rule(g, dx + DISC / 2, ym, dx + DISC / 2, CASE_Y, f"{role} stem", color=NAVY, w=1.5)
        else:
            rule(g, x + DISC / 2, ym, x + DISC / 2, CASE_Y + 1.14, f"{role} stem", color=PALE, w=1.0)
        named(box(g, dx, ym - DISC / 2, DISC, DISC, fill=NAVY if hero else WHITE, line=NAVY, lw=1.75, kind=__import__("qkit").MSO_SHAPE.OVAL), f"{role} disc")
        mark(g, q["icon"], dx + 0.09, ym - DISC / 2 + 0.09, DISC - 0.18, WHITE if hero else NAVY, f"{role} icon", 1.6)
        tx = x + 0.14 if hero else x + DISC / 2 + 0.1
        tw = x + w - tx - (0.14 if hero else 0)
        tc = WHITE if hero else INK
        write(g, tx, CASE_Y + 0.04, tw, 0.33, [(q["name"], 1, True)], f"{role} name", pt=H2, color=WHITE if hero else NAVY, floor=MIN_PT, anchor=MIDDLE)
        write(g, tx, CASE_Y + 0.33, tw, 0.45, [(q["value"], 1, True)], f"{role} number", pt=H1, color=WHITE if hero else BLUE, floor=BODY_PT, anchor=MIDDLE)
        write(g, tx, CASE_Y + 0.80, tw, END - CASE_Y - 0.84, [(q.get("hero_text", q["text"]) if hero else q["text"], 1, False)], f"{role} text", color=tc, floor=MIN_PT)


def draw(s, c):
    ground(s)
    spectrum(s, c)
    W = R_ - X0
    pw = W / 2 - 0.62
    pole_block(s, 0, c["poles"][0], X0, pw, False)
    pole_block(s, 1, c["poles"][1], R_ - pw, pw, True)
    chevrons(s, X0 + W / 2 - 0.46, POLE_Y + 0.78)
    rows(s, c)
    label_rule(s)
    axis(s, c)
    cases(s, c)
    g = group(s, "Closing line")
    yc = END + 0.22
    rule(g, X0, yc, R_, yc, "Closing rule", color=NAVY, w=1.5)
    tb = write(g, X0, yc + 0.06, R_ - X0, 0.4, [(plain(c["close"]), 1, False)], "Closing text", pt=H2, floor=MIN_PT, anchor=MIDDLE)
    bold_leads(tb, [c["close"]])
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d4p12", draw, CONTENT, "s7_d4p12.pptx", NOTES)
    make("s7_d4p12", draw, ALT, "s7_d4p12_alt.pptx", NOTES)
    make("s7_d4p12", draw, STRESS, "s7_d4p12_stress.pptx", NOTES)
