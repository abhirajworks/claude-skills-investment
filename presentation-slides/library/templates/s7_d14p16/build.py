"""Blank design template: highlights tied to value drivers. A numbered list of highlights runs down the left; the last ones are
solid arrows, each in the tone of the driver it feeds, and point across to the drivers on the right. One driver is the wide hero
tile, the others stand in a row below it, each with a line icon, large type and the number of its highlight.
Form taken from a professional deck page, and made clearer. All words live in CONTENT; draw() holds layout only.
Takes 6 to 10 highlights and 2 to 4 drivers. Needs qkit.py in this folder. All editable, no pictures.
Each highlight and each driver is one named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, INK, L, MIDDLE, TOPA, MSO_SHAPE, NAVY, PALE, PP_ALIGN, R_, TOP, WHITE,
                  box, group, make, mark, named, rule, tidy_footer, write)

CTR = PP_ALIGN.CENTER
H_PT = 14                  # headings on this page; the hero tile takes the display size
TONES = [NAVY, BLUE, "5E9FCB", "7DB4D9"]   # even tonal steps, the last still reads as a filled tile
LIGHT = ("5E9FCB", "7DB4D9")
DISPLAY_PT = 22

HL = "Highlight heading states strength"
SUP = "Short line gives the proof behind this highlight, with its key number"


def hl(t=HL, s=SUP, driver=None):
    return {"text": t, "line": s, "driver": driver}


def dr(icon, name, line="Adds XX% to value by FY27"):
    return {"icon": icon, "name": name, "line": line}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "list_head": "Nine strengths of the business",
    "drivers_head": "Four value drivers to focus on",
    "highlights": [dict(h, line=l) for h, l in zip([hl("Leader in its segment"), hl("Recurring contract revenue"), hl("Margins above peers"), hl("Strong cash conversion"),
                   hl("Founders stay on"), hl("Reach in new markets", driver=0), hl("New products, one platform", driver=1),
                   hl("Cross-sell to clients", driver=2), hl("Room to buy and build", driver=3)], [
        "Proof line gives the share of the core segment, with its rank among peers", "Proof line gives the share of revenue under contract, and term",
        "Proof line gives the margin against the peer median this year", "Proof line gives the cash conversion over the last three years",
        "Proof line gives the who stays, and for how long after close", "Proof line gives the markets opened, and the first client wins",
        "Proof line gives the products added on the one platform", "Proof line gives the clients buying more than one product",
        "Proof line gives the targets in view, and the pipeline behind them"])],
    "drivers": [dict(dr("globe", "International growth", "Opens XX new markets by FY27"), figure="XX%", figure_line="of value added by FY27"),
                dr("brain", "New product lines", "Adds XX% to revenue"),
                dr("trending-up", "Cross-sell motion", "Lifts margin by XX points"),
                dr("handshake", "Buy and build", "Brings XX targets into reach")],
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           highlights=[hl(), hl(), hl(), hl(), hl(driver=0), hl(driver=1)], drivers=CONTENT["drivers"][:2])
ALT2 = dict(CONTENT, highlights=[hl(), hl(), hl(), hl(), hl(), hl(), hl(), hl(driver=0), hl(driver=1), hl(driver=2)], drivers=CONTENT["drivers"][:3])

LH = "A longer highlight heading states the strength in full"
LS = "A longer line gives the proof behind this highlight and its date"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "list_head": "A longer heading names the full list of highlights",
    "drivers_head": "A longer heading names the value drivers to focus on",
    "highlights": [hl(LH, LS, d) for d in (None, None, None, None, None, 0, 1, 2, 3)],
    "drivers": [dr("globe", "A longer main value driver heading runs across the wide tile in large type to its end", "A longer line says what this driver adds, for whom and by when"),
                dr("brain", "A longer driver heading runs to four short lines here", "A longer line on this driver"),
                dr("trending-up", "A longer driver heading runs to four short lines here", "A longer line on this driver"),
                dr("handshake", "A longer driver heading runs to four short lines here", "A longer line on this driver")],
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Column heads 55. Highlight heading 55, highlight line 65 (with 9 highlights).
Hero driver heading 85 and line 65. Other driver headings 55 and lines 30.
Set driver on a highlight to the number of the driver it feeds, from 0: it becomes a solid arrow in that driver's tone, and the driver shows the highlight's number. Leave it empty for a plain row.
The first driver is the hero: it takes the wide tile. Icons stand for each driver; pick a plain one.
To change the count, start from the alt file: slide 2 has 6 highlights and 2 drivers, slide 3 has 10 and 3. The main file has 9 and 4.
Each highlight and each driver is one group, so copy or delete it and close up the gap."""

COL_W = 6.42               # highlight list width
RX = L + COL_W + 0.34      # drivers start
HEAD_H = 0.42
NUM_W = 0.46
GUT = 0.12


def clear_art(slide):
    """A white field behind the content, under every other shape, so the template's pale art stays out of the content area."""
    sh = named(box(slide, 0, 0.98, 13.33, 6.52, fill=WHITE), "Content field")
    tree = slide.shapes._spTree
    tree.remove(sh._element)
    tree.insert(2, sh._element)


def badge(g, x, y, n, fill, role):
    """The highlight number as plain bold text in the tile's top left corner."""
    write(g, x, y, 0.7, 0.46, [(str(n), 1, False)], role, pt=DISPLAY_PT, color=INK if fill in LIGHT else WHITE, floor=DISPLAY_PT)


def draw(slide, c):
    clear_art(slide)
    hs = c["highlights"][:10]
    ds = c["drivers"][:4]
    # heads
    g = group(slide, "Heads")
    write(g, L, TOP, COL_W, HEAD_H - 0.06, [(c["list_head"], 1, True)], "List head", pt=H_PT, color=NAVY, floor=BODY_PT, anchor=MIDDLE)
    rule(g, L, TOP + HEAD_H, L + COL_W, TOP + HEAD_H, "List head rule", color=BLUE, w=2.0)
    write(g, RX, TOP, R_ - RX, HEAD_H - 0.06, [(c["drivers_head"], 1, True)], "Drivers head", pt=H_PT, color=NAVY, floor=BODY_PT, anchor=MIDDLE)
    rule(g, RX, TOP + HEAD_H, R_, TOP + HEAD_H, "Drivers head rule", color=BLUE, w=2.0)
    top = TOP + HEAD_H + 0.1
    n = len(hs)
    gap = 0.05
    rh = (BOTTOM - top - gap * (n - 1)) / n
    numbers = {}
    for i, h in enumerate(hs):
        role = f"Highlight {i + 1}"
        y = top + i * (rh + gap)
        g = group(slide, role)
        d = h.get("driver")
        ink = NAVY
        nink = BLUE
        if d is not None:
            tone = TONES[d]
            numbers[d] = i + 1
            nink = {NAVY: NAVY, BLUE: BLUE}.get(tone, "2E7AA6")
            named(box(g, L, y, 0.1, rh, fill=tone), f"{role} strip")     # a narrow tonal tab ties the row to its driver tile
            if i < n - 1:
                rule(g, L + NUM_W + 0.16, y + rh + gap / 2, L + COL_W, y + rh + gap / 2, f"{role} rule", color=PALE, w=0.75)
        elif i < n - 1 and hs[i + 1].get("driver") is None:
            rule(g, L + NUM_W + 0.16, y + rh + gap / 2, L + COL_W, y + rh + gap / 2, f"{role} rule", color=PALE, w=0.75)
        write(g, L + 0.04, y, NUM_W - 0.08, rh, [(str(i + 1), 1, False)], f"{role} number", pt=H_PT, color=nink, floor=BODY_PT,
              anchor=MIDDLE, align=CTR)
        write(g, L + NUM_W + 0.16, y - 0.05, COL_W - NUM_W - 0.2, rh + 0.1, [(h["text"], 1, True), (h["line"], BODY_PT / H_PT, False)], f"{role} text", pt=H_PT,
              color=ink, floor=BODY_PT, anchor=MIDDLE)
        if True:
            tb = g.shapes[-1]
            for r in tb.text_frame.paragraphs[-1].runs:
                r.font.color.rgb = __import__("qkit").rgb(INK)
    # drivers: the hero on top, the others in a row
    total = BOTTOM - top
    rest = ds[1:]
    hero_h = total * (0.52 if rest else 1.0)
    w = R_ - RX
    g = group(slide, "Driver 1")
    d0 = ds[0]
    named(box(g, RX, top, w, hero_h, fill=TONES[0]), "Driver 1 tile")
    k = 0.9
    fw = 1.8 if d0.get("figure") else 0
    ix = RX + 0.3                                  # icon and name side by side on the left; the figure owns the right
    mid = top + hero_h / 2 + 0.1
    mark(g, d0["icon"], ix, mid - k / 2, k, WHITE, "Driver 1 icon", 1.5)
    if fw:                                         # the hero's key figure fills the right of the tile
        rule(g, R_ - fw - 0.1, top + 0.4, R_ - fw - 0.1, top + hero_h - 0.4, "Driver 1 figure rule", color="5E9FCB", w=1.0)
        write(g, R_ - fw, mid - 0.75, fw - 0.2, 1.5, [(d0["figure"], 1, True), (d0.get("figure_line", ""), BODY_PT / 48, False)],
              "Driver 1 figure", pt=48, color=WHITE, floor=28, anchor=MIDDLE, align=CTR)
    write(g, ix + k + 0.2, mid - 0.7, w - fw - k - 0.66, 1.4, [(d0["name"], 1, False), (d0["line"], BODY_PT / 16, False)], "Driver 1 text", pt=16,
          color=WHITE, floor=H_PT, anchor=MIDDLE)
    if 0 in numbers:
        badge(g, RX + 0.16, top + 0.1, numbers[0], TONES[0], "Driver 1 number")
    if rest:
        y = top + hero_h + GUT
        h = BOTTOM - y
        tw = (w - GUT * (len(rest) - 1)) / len(rest)
        from kit import lines_needed
        est = max((lines_needed(d["name"], H_PT, True, tw - 0.24) * H_PT + lines_needed(d["line"], BODY_PT, False, tw - 0.24) * BODY_PT) * 1.2 / 72
                  for d in rest)
        oy = max(0.16, (h - (0.82 + est)) / 2)          # one block height for every tile, so icons and names share a line
        for j, d in enumerate(rest):
            role = f"Driver {j + 2}"
            g = group(slide, role)
            x = RX + j * (tw + GUT)
            tone = TONES[j + 1]
            ink = INK if tone in LIGHT else WHITE
            named(box(g, x, y, tw, h, fill=tone), f"{role} tile")
            k = 0.66
            mark(g, d["icon"], x + (tw - k) / 2, y + oy, k, NAVY if tone in LIGHT else WHITE, f"{role} icon", 1.6)
            write(g, x + 0.1, y + oy + 0.82, tw - 0.2, h - oy - 0.9, [(d["name"], 1, True), (d["line"], BODY_PT / H_PT, False)], f"{role} text", pt=H_PT, color=ink,
                  floor=BODY_PT, anchor=TOPA, align=CTR)
            if j + 1 in numbers:
                badge(g, x + 0.16, y + 0.1, numbers[j + 1], tone, f"{role} number")
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d14p16", draw, CONTENT, "s7_d14p16.pptx", NOTES)
    make("s7_d14p16", draw, [ALT, ALT2], "s7_d14p16_alt.pptx", NOTES)
    make("s7_d14p16", draw, STRESS, "s7_d14p16_stress.pptx", NOTES)
