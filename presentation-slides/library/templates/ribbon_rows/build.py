"""Template: ribbon rows. Form studied from a professional deck.
Blank template. Each row is one object: a navy name tile, a blue ribbon of facts that points at a count badge, then icon discs in
place of flags. Row height follows the number of facts. The icon key sits at the foot.
Edit CONTENT only. draw() takes any number of rows and 1 to 3 facts a row. Duplicate a "Row n" group to add a row by hand."""
from rr_kit import (INK, PALE, BLUE, BODY, CENTER, GUT, L, LEFT, MSO_SHAPE, NAVY, R_, WHITE,
                    _width, box, group, icon, lead_bold, make, named, rr, rule, shape, tx)

F = "Lead words: short supporting line for this fact goes here, with one further clause of detail on this line"
MARKS = {"a": "globe", "b": "factory", "c": "flask-conical", "d": "store"}


def row(i, facts, badge, marks):
    return {"name": "Heading one", "line": "Short line here", "icon": i, "facts": [F] * facts, "badge": badge, "marks": marks}


CONTENT = {
    "tracker": "TEMPLATE TEST",
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "columns": ["Heading two", "Heading two", "Count", "Heading two"],
    "rows": [row("layers", 3, "X", "abc"), row("globe", 1, "X", "a"), row("users", 2, "X", "ab"), row("store", 2, "X", "bd"), row("wallet", 1, "X", "a"),
             row("factory", 1, "X", "c"), row("target", 2, "X", "acd"), row("rocket", 1, "X", "a")],
    "marks": {"a": "Type one", "b": "Type two", "c": "Type three", "d": "Type four"},
    "badge": "Count of sites in each row",
}
ALT_A = dict(CONTENT, rows=[row("layers", 3, "X", "abc"), row("globe", 2, "X", "ab"), row("users", 3, "X", "bcd"), row("store", 2, "X", "ad"), row("wallet", 3, "X", "abd")])
ALT_B = dict(CONTENT, rows=[row(i, n, "X", m) for i, n, m in (("layers", 2, "ab"), ("globe", 1, "a"), ("users", 1, "b"), ("store", 2, "bd"), ("wallet", 1, "a"), ("factory", 1, "c"), ("target", 1, "a"), ("rocket", 1, "d"), ("flag", 1, "a"), ("gauge", 1, "b"))])

LF = "Longer lead words: longest realistic supporting line for this fact goes here, with one further clause in full"
STRESS = dict(CONTENT,
              title="Action title states the finding in one full sentence and runs on to a second line, as a long title will on a real page",
              source="Source: add source, with a longer line that names the data room file, the model tab and the date of the management call",
              columns=["Longer heading two", "Longer heading two for the ribbon", "Count", "Longer heading"],
              rows=[dict(r, name="Longer heading one", line="Longer short line", badge="XX", facts=[LF] * len(r["facts"])) for r in CONTENT["rows"]],
              marks={"a": "Longer type one", "b": "Longer type two", "c": "Longer type three", "d": "Longer type four"},
              badge="Count of sites in each row")

NOTES = """How to fill this page.
Limits: title 90 characters. Row name 20. Row line 20. Each fact 110, on one line, with lead words before a colon. Count badge: fixed slot, up to 3 characters at 12 pt. Up to 3 icons a row.
Add a row: duplicate a Row group, move it down, and close the spacing. A row takes 1 to 3 facts. To add a fact, stretch the tile and ribbon and type a new paragraph.
Icons stand in for flags or logos. Copy one from the key. Each row is one group.
Start from: slide 2 of the alt file for 5 rows of many facts; slide 3 of the alt file for 10 rows."""

# grid, inches
TOP, HEAD, ROWS_END, KEY_Y, KEY_H = 1.12, 0.34, 6.36, 6.44, 0.32
TILE_W, BADGE, MARK, MARK_GAP = 2.4, 0.44, 0.36, 0.08
ROW_GAP, LINE_H = 0.06, 0.205
TIP = 0.22


def draw(s, c):
    rows = c["rows"]
    n = len(rows)
    y0 = TOP + HEAD + 0.05
    room = ROWS_END - y0 - ROW_GAP * (n - 1)
    need = [len(r["facts"]) * LINE_H + 0.1 for r in rows]
    extra = max(0, (room - sum(need)) / n)
    hs = [v + extra for v in need]
    mw = 3 * MARK + 2 * MARK_GAP
    mx = R_ - mw
    bx = mx - GUT - BADGE
    rx = L + TILE_W + 0.03
    re_ = bx + BADGE / 2                     # the point ends inside the badge

    # header, on the columns of the rows
    g = group(s, "Header")
    for i, (x, w, a) in enumerate(((L, TILE_W, LEFT), (rx + 0.1, bx - rx - 0.2, LEFT), (bx - 0.2, BADGE + 0.4, CENTER), (mx, mw, LEFT))):
        tx(g, f"Header {i + 1}", x, TOP - 0.02, w, HEAD, [(c["columns"][i], 1, True)], align=a)
    rule(g, L, TOP + HEAD, R_, TOP + HEAD, NAVY, 2, "Header rule")

    y = y0
    for i, r in enumerate(rows):
        role = f"Row {i + 1}"
        h = hs[i]
        g = group(s, role)
        sh = named(box(g, rx, y, re_ - rx, h, fill=PALE, kind=MSO_SHAPE.PENTAGON), role + " ribbon")
        sh.adjustments[0] = min(0.5, TIP / min(re_ - rx, h))
        named(rr(g, L, y, TILE_W, h, r=0.08, fill=NAVY), role + " tile")
        isz = min(0.34, h - 0.1)
        named(icon(g, r["icon"], L + 0.12, y + h / 2 - isz / 2, isz, color=WHITE, weight=1.5), role + " icon")
        one = h < 0.46
        paras = [(r["name"], 1, True)] + ([] if one else [(r["line"], 1, False)])
        tx(g, role + " name", L + 0.12 + isz + 0.1, y - 0.03, TILE_W - 0.3 - isz, h + 0.06, paras, color=WHITE)
        tb = tx(g, role + " facts", rx + 0.1, y - 0.03, bx - rx - 0.2, h + 0.06, [(f, 1, False) for f in r["facts"]], color=INK)
        lead_bold(tb)
        named(box(g, bx, y + h / 2 - BADGE / 2, BADGE, BADGE, fill=WHITE, line=NAVY, lw=2, kind=MSO_SHAPE.OVAL, paras=[(r["badge"], 1, True)], pt=BODY, color=NAVY, inset=0.0, floor=BODY), role + " count")
        for j, m in enumerate(r["marks"]):
            d = min(MARK, h - 0.04)
            x = mx + j * (MARK + MARK_GAP)
            named(shape(g, MSO_SHAPE.OVAL, x, y + h / 2 - d / 2, d, d, fill=NAVY), f"{role} mark {j + 1} disc")
            p = d * 0.2
            named(icon(g, MARKS[m], x + p, y + h / 2 - d / 2 + p, d - 2 * p, color=WHITE, weight=1.5), f"{role} mark {j + 1} glyph")
        y += h + ROW_GAP

    # key
    kx, d = L, 0.24
    cy = KEY_Y + KEY_H / 2
    for k, (m, t) in enumerate(c["marks"].items()):
        g = group(s, f"Key item {k + 1}")
        named(shape(g, MSO_SHAPE.OVAL, kx, cy - d / 2, d, d, fill=NAVY), f"Key disc {k + 1}")
        p = d * 0.2
        named(icon(g, MARKS[m], kx + p, cy - d / 2 + p, d - 2 * p, color=WHITE, weight=1.25), f"Key glyph {k + 1}")
        w = _width(t, BODY, False) + 0.08
        tx(g, f"Key text {k + 1}", kx + d + 0.06, KEY_Y, w, KEY_H, [(t, 1, False)])
        kx += d + 0.06 + w + 0.26
    g = group(s, "Key count")
    named(shape(g, MSO_SHAPE.OVAL, kx, cy - d / 2, d, d, fill=WHITE, line=NAVY, lw=1.5), "Key count disc")
    tx(g, "Key count text", kx + d + 0.06, KEY_Y, _width(c["badge"], BODY, False) + 0.08, KEY_H, [(c["badge"], 1, False)])


def build():
    make("ribbon_rows", draw, [CONTENT], "ribbon_rows.pptx", "Ribbon rows", NOTES)
    make("ribbon_rows", draw, [ALT_A, ALT_B], "ribbon_rows_alt.pptx", "Ribbon rows", NOTES)
    make("ribbon_rows", draw, [STRESS], "ribbon_rows_stress.pptx", "Ribbon rows", NOTES)
    print("built")


if __name__ == "__main__":
    build()
