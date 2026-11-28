"""Blank design template: grouped world map. One editable world map is the hero: each group of countries takes its own tone,
and a numbered marker sits on each group. A navy panel on the right holds the one big number and the statement; a row of
readouts under the map gives each group its number, name, key figure and text. Form taken from a professional deck (spread across
regions dashboard), made richer: the legend becomes readouts with numbers, and markers tie map to text.
All words live in CONTENT; draw() holds layout only. Takes 2 to 5 groups.
Needs qkit.py in this folder and maps.py in the skill tool folder. All editable PowerPoint, no pictures."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, group, make, named, plain, rule, tidy_footer, write)
from kit import _width, lines_needed  # noqa: E402
from maps import world_map  # noqa: E402

BASE = "DDE3E7"
TONES = [NAVY, BLUE, "5E9FC6", "9CCAE3", "C4DFEE"]
EUROPE = ["United Kingdom", "Ireland", "France", "Spain", "Portugal", "Germany", "Italy", "Netherlands", "Belgium", "Luxembourg",
          "Switzerland", "Austria", "Denmark", "Norway", "Sweden", "Finland", "Poland", "Czechia", "Slovakia", "Hungary", "Slovenia",
          "Croatia", "Bosnia and Herz.", "Serbia", "Montenegro", "Albania", "Macedonia", "Greece", "Bulgaria", "Romania", "Estonia",
          "Latvia", "Lithuania", "Iceland", "Kosovo", "Moldova"]
AMERICAS = ["United States of America", "Canada", "Mexico", "Guatemala", "Belize", "Honduras", "El Salvador", "Nicaragua", "Costa Rica",
            "Panama", "Cuba", "Colombia", "Venezuela", "Ecuador", "Peru", "Brazil", "Bolivia", "Paraguay", "Chile", "Argentina", "Uruguay",
            "Guyana", "Suriname"]
ASIA = ["India", "Pakistan", "Bangladesh", "Sri Lanka", "Nepal", "Bhutan", "Myanmar", "Thailand", "Vietnam", "Laos", "Cambodia",
        "Malaysia", "Indonesia", "Philippines", "Japan", "South Korea", "Mongolia", "Afghanistan"]
MIDEAST = ["Saudi Arabia", "Iran", "Iraq", "Syria", "Jordan", "Israel", "Lebanon", "United Arab Emirates", "Oman", "Yemen", "Kuwait",
           "Qatar"]
TXT = "Fastest | spread is here, so this line says what the group shares"


def grp(n, countries, at, disc, value="XX", text=TXT):
    return {"name": f"Group name {n}", "countries": countries, "marker": at, "disc": disc, "value": value, "value_line": "Short line on the number here",
            "text": text}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "panel": {"label": "Section label", "hero": "XX", "hero_line": "Short line on what the big number counts and when",
              "text": "Short statement on what the map shows and why it matters this year"},
    "groups": [grp("one", EUROPE, (4, 47), (-1, -1)), grp("two", AMERICAS, (-100, 40), (-1, 1), text="Late | peak in cases here, so this line says what the group shares"),
               grp("three", ASIA, (98, 16), (-1, 1), text="Slowing | spread is seen here, so this line says what the group shares"), grp("four", MIDEAST, (46, 24), (1, 1), text="Isolated | with few links out of here, so this line says what the group shares")],
    "note": "Note: what each group includes and where the data comes from",
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           groups=CONTENT["groups"][:2])
ALT2 = dict(CONTENT, groups=CONTENT["groups"] + [grp("five", ["South Africa", "Namibia", "Botswana", "Zimbabwe", "Mozambique", "Zambia"], (25, -22), (45, -38))])

LT = "A longer supporting line goes here, to say what the group shares"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              panel={"label": "A longer section label", "hero": "Rs 1,250 Cr", "hero_line": "A longer line on what the big number counts",
                     "text": "A longer statement on what the map shows"},
              groups=[dict(g, name="A longer group name", value="Rs 1,250 Cr", value_line="A longer line on the number", text=LT)
                      for g in CONTENT["groups"]],
              note="Note: a longer note on each group")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Panel label 24, big number 12 (for example Rs 1,250 Cr), number line 50, statement 120.
Group name 22. Group number 12. Number line 28. Group text 80 with 4 groups, 50 with 5. Note 55.
countries: names exactly as the map file spells them (see maps.country_names()). marker: longitude and latitude of the point on the group; disc: the direction of the numbered disc from the point, (-1 or 1, -1 or 1), so every leader runs at 45 degrees; pick the side that is open sea.
Each country is its own shape named Map <country>, so recolour by hand if needed.
To change the number of groups, start from the alt file: slide 2 has 2 groups, slide 3 has 5. The main file has 4."""

BOUNDS = (-180, -57, 180, 84)
PANEL_W = 2.62
MAP_W = R_ - L - PANEL_W - 0.25
K = MAP_W / (BOUNDS[2] - BOUNDS[0])
MAP_H = (BOUNDS[3] - BOUNDS[1]) * K
MAP_Y = TOP + 0.02


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.04) * pt * 1.2 / 72 + 0.08


def fit_pt(t, w):
    for size in (HERO_PT, 22, H_PT):
        if _width(t, size, True) <= w - 0.05:
            return size
    return H_PT


def marker(g, k, x, y, name, fill=WHITE, col=NAVY, d=0.36):
    sh = named(box(g, x - d / 2, y - d / 2, d, d, fill=fill, line=NAVY, lw=1.5, kind=MSO_SHAPE.OVAL, paras=[(str(k), 1, True)],
                   pt=BODY_PT, color=col, inset=0, floor=BODY_PT), name)
    sh.text_frame.margin_top = sh.text_frame.margin_bottom = 0
    return sh


def panel(s, p, h, note):
    g = group(s, "Side panel")
    x = R_ - PANEL_W
    named(box(g, x, MAP_Y, PANEL_W, h, fill=NAVY), "Side panel fill")
    pad = 0.2
    tx, tw = x + pad, PANEL_W - 2 * pad
    y = MAP_Y + 0.16
    write(g, tx, y, tw, 0.3, [(p["label"], 1, True)], "Side panel label", color=PALE, floor=MIN_PT, anchor=MIDDLE)
    rule(g, tx, y + 0.33, tx + 0.6, y + 0.33, "Side panel label rule", color=PALE, w=2.0)
    y += 0.50
    pt = 54 if len(p["hero"]) < 5 else fit_pt(p["hero"], tw)
    write(g, tx, y - 0.04, tw, 1.12, [(p["hero"], 1, True)], "Side panel number", pt=pt, color=WHITE, floor=pt, anchor=MIDDLE)
    y += 0.98
    hl = tall(p["hero_line"], BODY_PT, tw)
    write(g, tx, y, tw, hl, [(p["hero_line"], 1, False)], "Side panel number line", color=WHITE, floor=MIN_PT)
    y += hl + 0.1
    rule(g, tx, y, tx + tw, y, "Side panel rule", color=PALE, w=0.75)
    y += 0.12
    write(g, tx, y, tw, MAP_Y + h - 0.76 - y, [(p["text"], 1, False)], "Side panel statement", color=WHITE, floor=MIN_PT)
    rule(g, tx, MAP_Y + h - 0.7, tx + tw, MAP_Y + h - 0.7, "Side panel note rule", color=PALE, w=0.75)
    write(g, tx, MAP_Y + h - 0.64, tw, 0.56, [(note, 1, False)], "Note", color=WHITE, floor=MIN_PT, anchor=MIDDLE)


def readouts(s, gs, y0):
    n = len(gs)
    gut = 0.26
    w = (R_ - L - (n - 1) * gut) / n
    y1 = BOTTOM
    for i, gr in enumerate(gs):
        role = f"Region {i + 1} readout"
        g = group(s, role)
        x = L + i * (w + gut)
        tone = TONES[i % len(TONES)]
        named(box(g, x, y0, w, 0.1, fill=tone), f"{role} tone bar")
        marker(g, i + 1, x + 0.18, y0 + 0.36, f"{role} marker")
        write(g, x + 0.44, y0 + 0.16, w - 0.44, 0.4, [(gr["name"], 1, True)], f"{role} name", pt=H_PT, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
        pt = (32 if i == 0 else 22) if _width(gr["value"], 32 if i == 0 else 22, True) <= w * 0.45 else H_PT
        vw = min(w * 0.5, _width(gr["value"], pt, True) + 0.12)
        write(g, x, y0 + 0.48, vw, 0.58, [(gr["value"], 1, True)], f"{role} number", pt=pt, color=BLUE, floor=pt, anchor=MIDDLE)
        write(g, x + vw + 0.06, y0 + 0.54, w - vw - 0.06, 0.44, [(gr["value_line"], 1, False)], f"{role} number line", color=INK,
              floor=MIN_PT, anchor=MIDDLE)
        tb = write(g, x, y0 + 0.98, w, y1 - y0 - 0.98, [(plain(gr["text"]), 1, False)], f"{role} text", color=INK, floor=MIN_PT)
        bold_leads(tb, [gr["text"]])


def draw(slide, content):
    named(box(slide, 0, TOP - 0.02, 13.333, BOTTOM - TOP + 0.06, fill=WHITE), "Content backdrop")
    gs = content["groups"][:5]
    hl = {}
    for i, gr in enumerate(gs):
        for c in gr["countries"]:
            hl[c] = TONES[i % len(TONES)]
    m = world_map(slide, L, MAP_Y, MAP_W, fill=BASE, highlight=hl, bounds=BOUNDS)
    m.name = "Map"
    mg = group(slide, "Map markers")
    def at(p):
        return L + (p[0] - BOUNDS[0]) * K, MAP_Y + (BOUNDS[3] - p[1]) * K
    for i, gr in enumerate(gs):
        (tx, ty) = at(gr["marker"])
        sx, sy = gr.get("disc", (1, 1))
        dx, dy = tx + sx * 0.44, ty + sy * 0.44          # every leader runs at 45 degrees
        rule(mg, tx, ty, dx, dy, f"Map marker {i + 1} leader", color=NAVY, w=1.25)
        named(box(mg, tx - 0.05, ty - 0.05, 0.1, 0.1, fill=NAVY, line=WHITE, lw=0.75, kind=MSO_SHAPE.OVAL), f"Map marker {i + 1} point")
        marker(mg, i + 1, dx, dy, f"Map marker {i + 1}")
    panel(slide, content["panel"], MAP_H, content["note"])
    readouts(slide, gs, MAP_Y + MAP_H + 0.24)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d4p50", draw, CONTENT, "s7_d4p50.pptx", NOTES)
    make("s7_d4p50", draw, [ALT, ALT2], "s7_d4p50_alt.pptx", NOTES)
    make("s7_d4p50", draw, STRESS, "s7_d4p50_stress.pptx", NOTES)
