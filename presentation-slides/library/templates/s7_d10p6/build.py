"""Blank design template: an offer ladder table. Column heads are a chain of arrows, one per proposal in time order, coloured by
the party that made it; the last column is the proposed deal, navy, with a pale band down the whole table. Below, sections of
measures run across all columns, and the last section can group its rows under labelled blocks (for example two forecasts).
Form taken from a professional deck page, and made clearer. All words live in CONTENT; draw() holds layout only.
Takes 3 to 7 proposal columns plus the final one, and 2 to 4 sections. Needs qkit.py in this folder. All editable, no pictures.
Each row is one named group with its label, statistic, cells and rule; each column head is one group."""
from qkit import (BLUE, BODY_PT, BOTTOM, INK, L, MID, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  box, group, make, named, rule, tidy_footer, write)

CTR, RIGHT = PP_ALIGN.CENTER, PP_ALIGN.RIGHT
FILL = {"base": PALEST, "a": BLUE, "b": PALE, "final": NAVY}


def col(kind, party, date):
    return {"kind": kind, "party": party, "date": date}


COLS = [col("base", "Base point", "DD Mon YY"), col("a", "Party A offer", "DD Mon YY"), col("b", "Party B offer", "DD Mon YY"),
        col("a", "Party A offer", "DD Mon YY"), col("b", "Party B offer", "DD Mon YY"), col("a", "Party A offer", "DD Mon YY"),
        col("final", "Proposed deal", "DD Mon YY")]


def row(label, vals, stat=""):
    return {"label": label, "stat": stat, "values": vals}


def cells(n, v):
    return [v] * n


def sections(n):
    return [
        {"heading": "Price and value", "stat_head": "Statistic", "rows": [
            row("Share price", cells(n, "Rs XX"), "Rs XX"), row("Market value", cells(n, "Rs XX Cr"), "Rs XX"),
            row("Enterprise value", cells(n, "Rs XX Cr"), "Rs XX"), row("Dividend per share", ["Rs XX", "n.a."] + cells(n - 2, "Rs XX"), "Various")]},
        {"heading": "Implied offer premia", "stat_head": "Statistic", "rows": [
            dict(row("Premium to unaffected price", ["n.a."] + cells(n - 1, "XX%"), "Rs XX"), key=True),
            row("Premium to current price", cells(n, "(XX%)"), "Rs XX"),
            row("Premium to price at offer", ["n.a."] + cells(n - 1, "(XX%)"), "Various"),
            row("Premium to deal price", cells(n - 1, "XX%") + ["n.a."], "Rs XX"),
            row("Premium to 30-day average", cells(n, "XX%"), "Rs XX"),
            row("Premium to 52-week high", cells(n, "(XX%)"), "Rs XX")]},
        {"heading": "Implied earnings multiples", "stat_head": "Statistic", "groups": [
            {"name": "Broker forecast", "rows": [row(y, cells(n, "XX.Xx"), "Rs XX") for y in ("FY25E", "FY26E", "FY27E")]},
            {"name": "Company forecast", "rows": [row(y, cells(n, "XX.Xx"), "Rs XX") for y in ("FY25E", "FY26E", "FY27E")]}]},
    ]


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "units": "(Rs in Cr, except per share amounts)",
    "note": "Reading note: the premium to the unaffected price, in the framed column, decides the offer",
    "columns": COLS,
    "sections": sections(7),
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           columns=[COLS[0], COLS[1], COLS[2], COLS[6]], sections=sections(4))
S5 = sections(5)
ALT2 = dict(CONTENT, columns=[COLS[0], COLS[1], COLS[2], COLS[3], COLS[6]], sections=S5[:2])
COLS8 = COLS[:6] + [col("b", "Party B offer", "DD Mon YY"), COLS[6]]
ALT3 = dict(CONTENT, columns=COLS8, sections=[dict(s, rows=s["rows"][:3]) if "rows" in s else s for s in sections(8)])

STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "units": "(Rs in Cr, except per share amounts, all figures as at the last date)",
    "columns": [col(c["kind"], c["party"].replace("offer", "revised offer"), "DD Mon YYYY") for c in COLS],
    "sections": [
        {"heading": "A longer section heading one", "stat_head": "Statistic", "rows": [
            row("A longer measure name runs here", cells(7, "Rs 1,250.5"), "Rs 1,250.5") for _ in range(4)]},
        {"heading": "A longer section heading two", "stat_head": "Statistic", "rows": [
            row("A longer premium measure name", cells(7, "(125.5%)"), "Rs 1,250.5") for _ in range(6)]},
        {"heading": "A longer section heading three", "stat_head": "Statistic", "groups": [
            {"name": "A longer group name in two lines", "rows": [row(y, cells(7, "125.5x"), "Rs 1,250.5") for y in ("FY25E", "FY26E", "FY27E")]},
            {"name": "A longer group name in two lines", "rows": [row(y, cells(7, "125.5x"), "Rs 1,250.5") for y in ("FY25E", "FY26E", "FY27E")]}]},
    ],
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Units line 70. Column head: party 22 in up to 2 lines, date 12. Section heading 40.
Row label 32. Statistic 10. Cell 10, for example Rs 1,250.5 or (125.5%). Group name 34, in up to 2 lines.
Column colours carry the party: the base point is palest, Party A blue, Party B pale blue, and the proposed deal navy with a framed pale band
down the table. Keep that meaning when you add a column. Columns run left to right in date order, so the heads are a chain of arrows.
To add or remove columns, start from the alt file: slide 2 has 3 columns plus the deal, slide 3 has 4 plus the deal with two sections,
slide 4 has 7 plus the deal. The main file has 6 plus the deal. Each row is one group, so copy or delete a row and close up the gap.
Set key to true on the one row that matters most: it gets a pale band and bold figures, and its deal figure steps up to 14 pt in a navy cell. The last section can group its rows under labelled blocks, for example one forecast against another."""

LAB_W = 2.55         # row label column
STAT_W = 1.62        # statistic column
HEAD_H = 0.86        # the deal head at full height
STEP_H = 0.64        # every other head, level at the foot
NOTE_H = 0.32
SEC_H = 0.31         # section heading row
SEC_GAP = 0.13


def clear_art(slide):
    """A white field behind the content, under every other shape, so the template's pale art stays out of the table."""
    sh = named(box(slide, 0, 0.98, 13.33, 6.52, fill=WHITE), "Content field")
    tree = slide.shapes._spTree
    tree.remove(sh._element)
    tree.insert(2, sh._element)


def key_line(slide, c, cols):
    """Colour key and units, top left, level with the column heads and directly above section one."""
    seen, x = [], L
    g = group(slide, "Colour key")
    y = TOP + HEAD_H - STEP_H + 0.02
    for k in cols:
        if k["kind"] in seen or k["kind"] == "base":
            continue
        seen.append(k["kind"])
        named(box(g, x, y + 0.04, 0.16, 0.16, fill=FILL[k["kind"]]), f"Key chip {len(seen)}")
        name = k["party"].replace(" revised", "").replace(" offer", "")
        w = 0.2 + 0.085 * len(name)
        write(g, x + 0.22, y, w, 0.24, [(name, 1, False)], f"Key label {len(seen)}", color=INK, floor=MIN_PT, anchor=MIDDLE)
        x += 0.3 + w
    write(slide, L, TOP + HEAD_H - 0.3, LAB_W + STAT_W - 0.2, 0.28, [(c["units"], 1, False)], "Units line", color=INK, floor=MIN_PT, anchor=MSO_BOTTOM)


def draw(slide, c):
    clear_art(slide)
    cols = c["columns"]
    n = len(cols)
    x0 = L + LAB_W + STAT_W
    cw = (R_ - x0) / n
    key_line(slide, c, cols)
    hc = []                                    # visible centre of each head, shared by its column of cells
    for j, k in enumerate(cols):
        g = group(slide, f"Column {j + 1} head")
        fill = FILL[k["kind"]]
        last = j == n - 1
        hh = HEAD_H if last else STEP_H
        hy = TOP + HEAD_H - hh
        kind = MSO_SHAPE.PENTAGON if j == 0 else MSO_SHAPE.CHEVRON
        sh = named(box(g, x0 + j * cw, hy, cw + (0.14 if not last else 0), hh, fill=fill, kind=kind), f"Column {j + 1} arrow")
        sh.adjustments[0] = 0.2 if not last else 0.2 * STEP_H / HEAD_H
        ink = INK if fill in (PALE, PALEST) else WHITE
        tx = x0 + j * cw + (0.14 if j else 0.04)
        tw = cw - 0.2
        hc.append(tx + tw / 2)
        if last:
            write(g, tx, hy + 0.03, tw, hh - 0.06, [(k["party"], 1, True), (k["date"], BODY_PT / 14, False)], f"Column {j + 1} head text",
                  pt=14, color=ink, floor=BODY_PT, anchor=MIDDLE, align=CTR)
        else:
            write(g, tx, hy + 0.03, tw, hh - 0.06, [(k["party"], 1, True), (k["date"], 1, False)], f"Column {j + 1} head text", color=ink,
                  floor=MIN_PT, anchor=MIDDLE, align=CTR)
    secs = c["sections"]
    nrows = sum(len(s.get("rows", [])) + sum(len(gp["rows"]) for gp in s.get("groups", [])) for s in secs)
    top = TOP + HEAD_H + 0.04
    rh = (BOTTOM - NOTE_H - top - len(secs) * SEC_H - (len(secs) - 1) * SEC_GAP) / nrows
    rh = min(rh, 0.34)
    y = top
    r_no = 0
    for si, s in enumerate(secs):
        g = group(slide, f"Section {si + 1} heading")
        write(g, L, y - 0.04, LAB_W, SEC_H, [(s["heading"], 1, True)], f"Section {si + 1} heading text", pt=14, color=NAVY, floor=BODY_PT, anchor=MIDDLE)
        if s.get("stat_head"):
            write(g, L + LAB_W, y, STAT_W - 0.1, SEC_H, [(s["stat_head"], 1, True)], f"Section {si + 1} statistic head", color=NAVY,
                  floor=MIN_PT, anchor=MIDDLE, align=RIGHT)
        rule(g, L, y + SEC_H, R_, y + SEC_H, f"Section {si + 1} heading rule", color=BLUE, w=1.25)
        y += SEC_H
        blocks = [(None, s["rows"])] if "rows" in s else [(gp["name"], gp["rows"]) for gp in s["groups"]]
        for gi, (gname, rows) in enumerate(blocks):
            lx = L
            if gname:
                gg = group(slide, f"Section {si + 1} row block {gi + 1}")
                rule(gg, L + 0.03, y + 0.05, L + 0.03, y + len(rows) * rh - 0.05, f"Section {si + 1} row block {gi + 1} rule", color=BLUE, w=3.0)
                write(gg, L + 0.16, y + 0.03, 1.35, len(rows) * rh - 0.06, [(gname, 1, True)], f"Section {si + 1} row block {gi + 1} name", color=NAVY,
                      floor=MIN_PT, anchor=MIDDLE)
                lx = L + 1.75
            for ri, r in enumerate(rows):
                r_no += 1
                rg = group(slide, f"Row {r_no}")
                key = r.get("key", False)
                if key:
                    named(box(rg, x0 + (n - 1) * cw + 0.04, y - 0.02, cw - 0.04, rh + 0.04, fill=NAVY), f"Row {r_no} deal cell")
                write(rg, lx, y - 0.05, L + LAB_W - lx, rh + 0.1, [(r["label"], 1, key)], f"Row {r_no} label", color=INK, floor=MIN_PT, anchor=MIDDLE)
                if r.get("stat"):
                    write(rg, L + LAB_W, y - 0.05, STAT_W - 0.1, rh + 0.1, [(r["stat"], 1, False)], f"Row {r_no} statistic", color=INK,
                          floor=MIN_PT, anchor=MIDDLE, align=RIGHT)
                for j, v in enumerate(r["values"][:n]):
                    hero = key and j == n - 1
                    write(rg, hc[j] - cw * 0.47, y - 0.05, cw * 0.72, rh + 0.1,
                          [(v, 1, j == n - 1 or key)], f"Row {r_no} cell {j + 1}", pt=14 if hero else BODY_PT,
                          color=WHITE if hero else (NAVY if j == n - 1 or key else INK), floor=14 if hero else MIN_PT, anchor=MIDDLE, align=RIGHT)
                if not key and (ri < len(rows) - 1 or gname is None):
                    rule(rg, lx, y + rh, R_, y + rh, f"Row {r_no} rule", color=PALE, w=0.5)
                y += rh
        y += SEC_GAP
    if c.get("note"):
        write(slide, L, y - SEC_GAP + 0.1, R_ - L, NOTE_H - 0.06, [(c["note"], 1, False)], "Reading note", color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    band_top = TOP + HEAD_H
    band = named(box(slide, x0 + (n - 1) * cw + 0.02, band_top, cw - 0.02, y - SEC_GAP + 0.03 - band_top, fill=PALEST, line=NAVY, lw=1.25, dash=True),
                 "Proposed deal frame")
    tree = slide.shapes._spTree
    tree.remove(band._element)
    tree.insert(3, band._element)          # behind the rows, above the content field
    tidy_footer(slide)


from pptx.enum.text import MSO_ANCHOR  # noqa: E402
from kit import _width  # noqa: E402
MSO_BOTTOM = MSO_ANCHOR.BOTTOM

if __name__ == "__main__":
    make("s7_d10p6", draw, CONTENT, "s7_d10p6.pptx", NOTES)
    make("s7_d10p6", draw, [ALT, ALT2, ALT3], "s7_d10p6_alt.pptx", NOTES)
    make("s7_d10p6", draw, STRESS, "s7_d10p6_stress.pptx", NOTES)
