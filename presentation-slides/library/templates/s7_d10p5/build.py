"""Blank design template: a term sheet. A navy head band names the deal; below it one row per term: a blue label block with an
icon, the agreed points (with sub-points) on white, and a key figure column on the right, split off by a thin rule.
The one headline term can be marked, and its label block turns navy. Form taken from a professional deck page, and made richer.
All words live in CONTENT; draw() holds layout only. Takes 3 to 8 terms. Needs qkit.py in this folder. All editable, no pictures.
Each term is one named group with its block, icon, label, points, figure and rule."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, group, make, mark, named, plain, poly, rgb, rule, tidy_footer, write)
from kit import _width, lines_needed  # noqa: E402
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

PT = "Lead words | of this point go here, then the rest of the line runs on to say what was agreed, on what basis and by when it applies"
PT1 = "Lead words | of a shorter point go here, then the rest of the line"
SUB = "Sub-point adds the detail behind the point above, in one line"


def term(label, ic, points, value="XX%", line="Short line on the figure"):
    return {"label": label, "icon": ic, "points": points, "value": value, "value_line": line}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "head": "Heading names the set of terms on this page",
    "figure_head": "Key figure",
    "lead": 1,
    "terms": [
        term("Term heading one", "handshake", [PT, PT1], "XX%", "Short line on the figure"),
        term("Term heading two", "circle-dollar-sign", [PT1, PT1], "Rs XX Cr", "Short line on the figure"),
        term("Term heading three", "coins", [PT1], "Rs XX", "Short line on the figure"),
        term("Term heading four", "users", [PT1, PT1], "XX%", "Short line on the figure"),
        term("Term heading five", "scale", [PT1, {"text": PT1, "sub": [SUB]}], "XX", "Short line on the figure"),
        term("Term heading six", "calendar", [PT1, PT1], "XX months", "Short line on the figure"),
    ],
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           lead=0, terms=CONTENT["terms"][:4])
ALT2 = dict(CONTENT, lead=None, terms=CONTENT["terms"][:3])
ALT3 = dict(CONTENT, lead=2, terms=[dict(t, points=[PT]) for t in CONTENT["terms"]] + [
    term("Term heading seven", "shield-check", [PT]), term("Term heading eight", "flag", [PT])])

LONGPT = "Lead words | of a longer point go here, then the rest of the line runs on to say what was agreed, on what basis and by when"
LONGPT2 = "Lead words | of a second point run on here, to 70 letters"
LONGSUB = "A longer sub-point adds the detail behind the point above, to 80 letters"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "head": "A longer heading names the set of terms on this page and what they cover in full",
    "figure_head": "Key figure",
    "lead": 1,
    "terms": [term("A longer term heading in two lines", ic, [LONGPT2, {"text": LONGPT2, "sub": [LONGSUB]}] if k % 2 == 0 else [LONGPT, LONGPT2],
                   "Rs 1,250 to 1,500 Cr", "A longer line on the figure and its date")
              for k, ic in enumerate(("handshake", "circle-dollar-sign", "coins", "users", "scale", "calendar"))],
}


PHRASES = ["Price agreed", "Cash at close", "Stake held", "Vote needed", "Approvals sought", "Fee waived", "Date fixed", "Board backs",
           "Dividend kept", "Funding set", "Exit right", "Risk shared", "Scope limited", "Control kept", "Terms firm", "Buyer pays",
           "Staff retained", "Timing set", "Value held", "Costs capped", "Debt refinanced", "Lock-up agreed", "Rights kept", "Review done"]


def real_leads(node, k=[0]):
    """Placeholder lead words become short real-sounding phrases, each one different."""
    if isinstance(node, dict):
        return {a: real_leads(b, k) for a, b in node.items()}
    if isinstance(node, list):
        return [real_leads(b, k) for b in node]
    if isinstance(node, str) and node.startswith("Lead words | "):
        k[0] += 1
        return PHRASES[(k[0] - 1) % len(PHRASES)] + " | " + node[len("Lead words | "):]
    return node

CONTENT = real_leads(CONTENT)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Head band 90. Figure head 20.
Term label 34, in up to 2 lines. Points: with 6 terms, up to 3 lines a term: one point of 120 and one of 70, or two points of 70 and one sub-point of 80. With 4 terms, up to 5 lines a term. With 8 terms keep one point of 120 each.
Key figure 22, for example Rs 1,250 to 1,500 Cr; it drops a size by itself if long. Figure line 30 at 6 terms, 60 at 4 or fewer.
Bold lead words: select the first words of each point and bold them.
Headline term: set 'lead' to its row number (from 0); its row gets a pale band and its figure cell turns navy with a pointer. All other cells stay pale with dark figures. Leave it empty for no headline.
Rows grow with their text and share out the page. To add or remove a term, start from the alt file: slide 2 has 4 terms, slide 3 has 3, slide 4 has 8. The main file has 6.
Each term is one group with its disc, icon, label, points, figure and rule, so copy or delete the group and close up the rows."""

# grid, inches
HEAD_H = 0.42
LAB_W = 2.85        # label block width
PAD = 0.12          # inside padding of blocks
DISC = 0.54         # icon disc on the spine
BX = L + LAB_W + 0.24          # points start
FX = 9.05                      # figure column start
BW = FX - 0.42 - BX            # points width
FW = R_ - FX
LEAD_EXTRA = 0.0    # every row the same height
LAB_PT = 14         # row labels a step below the figures


def clear_art(slide):
    """A white field behind the content, under every other shape, so the template's pale art stays out of the content area."""
    sh = named(box(slide, 0, 0.98, 13.33, 6.52, fill=WHITE), "Content field")
    tree = slide.shapes._spTree
    tree.remove(sh._element)
    tree.insert(2, sh._element)


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.04) * pt * 1.2 / 72


def flat(points):
    """Points as (text, level) pairs."""
    out = []
    for p in points:
        if isinstance(p, dict):
            out.append((p["text"], 0))
            out += [(s, 1) for s in p.get("sub", [])]
        else:
            out.append((p, 0))
    return out


def body_h(points):
    return sum(tall(t, BODY_PT, BW - (0.18 if lv == 0 else 0.42)) + 0.055 for t, lv in flat(points))


def value_pt(v, lead=False):
    """One figure size for every row outside the hero; the hero figure is a clear step larger."""
    for size in ((28, 22) if lead else (22, H_PT)):
        if _width(v, size, True) <= FW - 0.26:
            return size
    return H_PT


def levels(tb, lv, color):
    """Hanging bullets: a round dot for points, a dash for sub-points one step in."""
    for p, k in zip(tb.text_frame.paragraphs, lv):
        pPr = p._p.get_or_add_pPr()
        ind = 0.18 if k == 0 else 0.42
        pPr.set("marL", str(Inches(ind)))
        pPr.set("indent", str(-Inches(0.16)))
        c = pPr.makeelement(qn("a:buClr"), {})
        c.append(c.makeelement(qn("a:srgbClr"), {"val": color}))
        pPr.append(c)
        pPr.append(pPr.makeelement(qn("a:buChar"), {"char": "•" if k == 0 else "–"}))
        p.space_after = Pt(3)


def one_term(s, i, t, y, h, lead, last):
    role = f"Term {i + 1}"
    g = group(s, role)
    cx = FX - 0.12
    if lead:
        cy0, cy1 = y + 0.012, y + h - 0.012           # the cell sits exactly between the two rules
        named(box(g, cx, cy0, R_ - cx, cy1 - cy0, fill=NAVY), f"{role} figure cell")
        m = (cy0 + cy1) / 2
        poly(g, [(cx + 0.01, m - 0.15), (cx - 0.15, m), (cx + 0.01, m + 0.15)], NAVY, f"{role} figure pointer")
    dy = y + (h - DISC) / 2
    named(box(g, L + 0.08, dy, DISC, DISC, fill=PALEST, kind=MSO_SHAPE.OVAL, line=PALE, lw=1.0), f"{role} icon disc")
    k = 0.32
    mark(g, t["icon"], L + 0.08 + (DISC - k) / 2, dy + (DISC - k) / 2, k, NAVY, f"{role} icon", 1.6)
    tx = L + 0.08 + DISC + 0.16
    write(g, tx, y + 0.04, L + LAB_W - 0.05 - tx, h - 0.08, [(t["label"], 1, True)], f"{role} label",
          pt=LAB_PT, color=NAVY, floor=LAB_PT, anchor=MIDDLE)
    pts = flat(t["points"])
    tb = write(g, BX, y + 0.03, BW, h - 0.06, [(plain(p), 1, False) for p, _ in pts], f"{role} points", color=INK, floor=MIN_PT,
               anchor=MIDDLE)
    bold_leads(tb, [p for p, _ in pts])
    levels(tb, [lv for _, lv in pts], BLUE)
    if t.get("value"):
        vp = value_pt(t["value"], lead)
        tf = write(g, FX + 0.06, y + 0.03, FW - 0.24, h - 0.06, [(t["value"], vp / BODY_PT, True), (t["value_line"], 1, False)],
                   f"{role} figure", pt=BODY_PT, color=WHITE if lead else NAVY, floor=BODY_PT, anchor=MIDDLE)
        if not lead:
            for r in tf.text_frame.paragraphs[-1].runs:
                r.font.color.rgb = rgb("5F6B73")
    if not last:
        rule(g, L, y + h, R_, y + h, f"{role} rule", color=PALE, w=0.75)


def draw(slide, c):
    clear_art(slide)
    terms = c["terms"][:8]
    g = group(slide, "Head band")
    rule(g, L, TOP + HEAD_H, R_, TOP + HEAD_H, "Head rule", color=NAVY, w=2.0)
    write(g, L, TOP, FX - 0.3 - L, HEAD_H - 0.04, [(c["head"], 1, True)], "Head text", pt=14, color=NAVY,
          floor=14, anchor=MIDDLE)
    write(g, FX + 0.06, TOP, FW - 0.24, HEAD_H - 0.04, [(c["figure_head"], 1, True)], "Head figure head", pt=14, color=NAVY, floor=14, anchor=MIDDLE)
    top = TOP + HEAD_H
    need = []
    for i, t in enumerate(terms):
        lab = tall(t["label"], LAB_PT, L + LAB_W - 0.05 - (L + 0.08 + DISC + 0.16), True)
        val = (value_pt(t["value"], c.get("lead") == i) * 1.2 / 72 + tall(t["value_line"], BODY_PT, FW)) if t.get("value") else 0
        need.append(max(body_h(t["points"]), lab, val, DISC) + 0.2 + (LEAD_EXTRA if c.get("lead") == i else 0))
    room = BOTTOM - top
    if (max(need) - 0.14) * len(terms) > room:                       # the longest text: rows give up their padding first
        hs = [n * room / sum(need) for n in need]
    else:
        hs = [room / len(terms)] * len(terms)  # one row height for all terms
    ys = [top + sum(hs[:i]) for i in range(len(hs))]
    rule(slide, FX - 0.12, top, FX - 0.12, BOTTOM, "Figure column spine", color=PALE, w=1.5)
    for i, t in enumerate(terms):
        one_term(slide, i, t, ys[i], hs[i], c.get("lead") == i, i == len(terms) - 1)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d10p5", draw, CONTENT, "s7_d10p5.pptx", NOTES)
    make("s7_d10p5", draw, [ALT, ALT2, ALT3], "s7_d10p5_alt.pptx", NOTES)
    make("s7_d10p5", draw, STRESS, "s7_d10p5_stress.pptx", NOTES)
