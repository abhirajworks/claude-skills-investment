"""Blank design template: four filled blocks meet at one large centre star. All words live in CONTENT.
draw() lays out any such dict: 4 blocks in reading order, 1 or 2 hero numbers a block, an optional support line and foot line.
Every shape has a role name, each number is one group, and text shrinks on overflow. All editable PowerPoint, no pictures."""
import math
import os
import sys

TOOL = os.environ.get("PRESENTATION_SLIDES_TOOL") or next(  # finds the skill's tool folder on any PC
    (p for p in (os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * k, "tool")) for k in range(5))
     if os.path.isfile(os.path.join(p, "build_slides.py"))),
    os.path.join(os.path.expanduser("~"), ".claude", "skills", "presentation-slides", "tool"))
sys.path.insert(0, TOOL)
import build_slides as bs  # noqa: E402
from icons import icon  # noqa: E402
from kit import _width, FONT, RED, WHITE, L, R_, Inches, MSO_ANCHOR, MSO_CONNECTOR, MSO_SHAPE, PP_ALIGN, Pt, box, fill_tf, rgb, text  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.enum.text import MSO_AUTO_SIZE  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

LABEL = "Label for this number"
LINE = "Short supporting line goes here, with the comparison set beside it"
SUB = "Short supporting line goes here to set up the two numbers below"
STEP = "short condition or next step goes here"
RISK = "short risk statement goes here"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "centre": "Centre message",
    "source": "Source: add source",
    "blocks": [
        {"heading": "Heading one", "sub": SUB,
         "numbers": [{"icon": "trending-up", "value": "XX%", "label": LABEL, "detail": LINE},
                     {"icon": "hand-coins", "value": "XXx", "label": LABEL, "detail": LINE}],
         "foot": {"lead": "Main risk:", "text": RISK, "risk": True, "icon": "triangle-alert"}},
        {"heading": "Heading two", "sub": SUB,
         "numbers": [{"icon": "globe", "value": "Rs XX Cr", "label": LABEL, "detail": LINE},
                     {"icon": "target", "value": "XX%", "label": LABEL, "detail": LINE}],
         "foot": {"lead": "To prove:", "text": STEP}},
        {"heading": "Heading three", "sub": SUB,
         "numbers": [{"icon": "users", "value": "XXx", "label": LABEL, "detail": LINE},
                     {"icon": "wallet", "value": "XX%", "label": LABEL, "detail": LINE}],
         "foot": {"lead": "To prove:", "text": STEP}},
        {"heading": "Heading four", "sub": SUB,
         "numbers": [{"icon": "landmark", "value": "Rs XX Cr", "label": LABEL, "detail": LINE},
                     {"icon": "scale", "value": "XXx", "label": LABEL, "detail": LINE}],
         "foot": {"lead": "Next step:", "text": STEP}},
    ],
}

# second dict: 1 number in some blocks, a long number, no foot line or no support line in others
ALT = {
    "title": "Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    "centre": "Centre message",
    "source": "Source: add source",
    "blocks": [
        {"heading": "Heading one", "sub": SUB,
         "numbers": [{"icon": "rocket", "value": "Rs XX Cr", "label": LABEL, "detail": LINE + ", and a second sentence of detail"}],
         "foot": {"lead": "To prove:", "text": STEP}},
        {"heading": "Heading two",
         "numbers": [{"icon": "globe", "value": "XX%", "label": LABEL, "detail": LINE}, {"icon": "users", "value": "XXx", "label": LABEL, "detail": LINE}],
         "foot": {"lead": "To prove:", "text": STEP}},
        {"heading": "Heading three", "sub": SUB,
         "numbers": [{"icon": "package", "value": "XX%", "label": LABEL, "detail": LINE}],
         "foot": {"lead": "Main risk:", "text": RISK, "risk": True, "icon": "triangle-alert"}},
        {"heading": "Heading four", "sub": SUB,
         "numbers": [{"icon": "truck", "value": "Rs XX to XX Cr", "label": LABEL, "detail": LINE}, {"icon": "scale", "value": "XXx", "label": LABEL, "detail": LINE}]},
    ],
}

# third dict: the longest realistic text in every slot
LONG_SUB = "A full support line that sets up both numbers and runs close to the right edge"
LONG_LINE = "A full supporting line with the comparison, the period and the basis all set out"
LONG_FOOT = "a longer condition that still sits on one line"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "centre": "Centre message of five words",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "blocks": [
        {"heading": "A longer heading that fills most of the block width", "sub": LONG_SUB,
         "numbers": [{"icon": "trending-up", "value": "Rs 1,250 to 1,500 Cr", "label": "A longer label for this number", "detail": LONG_LINE},
                     {"icon": "hand-coins", "value": "12.5%", "label": "A longer label for this number", "detail": LONG_LINE}],
         "foot": {"lead": "Main risk:", "text": LONG_FOOT, "risk": True, "icon": "triangle-alert"}},
        {"heading": "A longer heading that fills most of the block width", "sub": LONG_SUB,
         "numbers": [{"icon": "globe", "value": "12.5%", "label": "A longer label for this number", "detail": LONG_LINE},
                     {"icon": "target", "value": "Rs 1,250 to 1,500 Cr", "label": "A longer label for this number", "detail": LONG_LINE}],
         "foot": {"lead": "To prove:", "text": LONG_FOOT}},
        {"heading": "A longer heading that fills most of the block width", "sub": LONG_SUB,
         "numbers": [{"icon": "users", "value": "Rs 1,250 to 1,500 Cr", "label": "A longer label for this number", "detail": LONG_LINE},
                     {"icon": "wallet", "value": "Rs 1,250 to 1,500 Cr", "label": "A longer label for this number", "detail": LONG_LINE}],
         "foot": {"lead": "To prove:", "text": LONG_FOOT}},
        {"heading": "A longer heading that fills most of the block width", "sub": LONG_SUB,
         "numbers": [{"icon": "landmark", "value": "Rs 1,250 to 1,500 Cr", "label": "A longer label for this number", "detail": LONG_LINE + ", then a little more"}],
         "foot": {"lead": "Next step:", "text": LONG_FOOT}},
    ],
}

# colour kit
NAVY, BLUE, MID, PALE, PALEST, INK = "002E47", "005A84", "2E7AA6", "B9D9EA", "E6F1F7", "1F2A30"
FILLS = [NAVY, BLUE, BLUE, NAVY]         # strong checker: all text, numbers and icons are white on it
# type kit
HERO_PT, H_PT, BODY_PT, MIN_PT = 32, 16, 12, 11     # body drops to MIN_PT only for the longest text
# page grid, inches: blocks sit on the template margins, with a clear gap above the source
TOP, BOTTOM = 1.10, 6.74
MIDX, MIDY = (L + R_) / 2, (TOP + BOTTOM) / 2
PAD = 0.22                      # the same inside every block: top, foot and outer side
CLEAR = 1.10                    # inner side: text stops this far from the centre line, so the star has room
TEXT_W = MIDX - CLEAR - L - PAD
SIDES = (L + PAD, MIDX + CLEAR)
GUTTER = 0.30
STAR_A, STAR_B, STAR_P = 2.0, 1.36, 0.62
ICON, BIG_ICON, HEAD_H, SUB_H, ROW_H, WORDS_H, FOOT_H = 0.54, 1.0, 0.34, 0.28, 0.62, 0.84, 0.30


def named(sh, name):
    sh.name = name
    return sh


def fit(tb, name):
    """Role name, and shrink on overflow: the box never grows over its neighbour."""
    tb.name = name
    tb.text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    tb.text_frame.word_wrap = True
    return tb


def mark(s, name, x, y, size, color, role, weight=1.75):
    g = icon(s, name, x, y, size, color=color, weight=weight)
    g.name = role
    for i, sh in enumerate(g.shapes):
        sh.name = f"{role} line {i + 1}"
    return g


def rule(s, x1, y1, x2, y2, name):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(PALE)
    c.line.width = Pt(0.75)
    c._element.spPr.append(c._element.spPr.makeelement(qn("a:effectLst"), {}))     # no theme shadow
    c.name = name


def star(s, label):
    """The main shape of the page: one freeform with concave sides, holding the centre message."""
    pts = []
    n = 26
    for q, (sx, sy) in enumerate(((1, -1), (-1, -1), (-1, 1), (1, 1))):
        for i in range(n):
            u = i / n if q % 2 == 0 else 1 - i / n     # walk each quarter from tip to tip
            pts.append((Inches(MIDX + sx * STAR_A * (1 - u) ** (1 / STAR_P)), Inches(MIDY + sy * STAR_B * u ** (1 / STAR_P))))
    fb = s.shapes.build_freeform(pts[0][0], pts[0][1], scale=1.0)
    fb.add_line_segments(pts[1:], close=True)
    sh = fb.convert_to_shape()
    sh.name = "Centre star"
    sh.shadow.inherit = False
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(WHITE)
    sh.line.fill.background()
    tf = sh.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(STAR_A - 0.72)
    tf.margin_top = tf.margin_bottom = 0
    fill_tf(tf, [(label, 1, True)], H_PT, NAVY, PP_ALIGN.CENTER)
    tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE


def foot(s, i, x, y, w, f):
    """One line at the foot of the block, kept short of the star. Only the main risk gets a shape."""
    role = f"Block {i} foot"
    g = s.shapes.add_group_shape()
    g.name = role
    tx, ink = x, WHITE
    if f.get("risk"):
        sh = named(box(g, x, y, w, FOOT_H, fill=WHITE, line=RED, lw=1.5, kind=MSO_SHAPE.ROUNDED_RECTANGLE), f"{role} risk ring")
        sh.adjustments[0] = 0.5
        mark(g, f.get("icon", "triangle-alert"), x + 0.12, y + (FOOT_H - 0.2) / 2, 0.2, RED, f"{role} icon", 1.5)
        tx, ink = x + 0.4, INK
    else:
        rule(g, x, y, x + w, y, f"{role} rule")
    tb = fit(text(g, tx, y + 0.01, x + w - tx - 0.1, FOOT_H - 0.02, [(f["lead"] + " ", 1, True)], pt=BODY_PT, color=ink, inset=0.0, anchor=MSO_ANCHOR.MIDDLE, floor=BODY_PT), f"{role} line")
    r = tb.text_frame.paragraphs[0].add_run()
    r.text = f["text"]
    r.font.name, r.font.size, r.font.bold = FONT, Pt(BODY_PT), False
    r.font.color.rgb = rgb(ink)


def words(g, x, y, w, n, role):
    """Label over its detail, in one box so a longer label pushes the detail down."""
    paras = [(n["label"], 1, False, WHITE)]
    if n.get("detail"):
        paras.append((n["detail"], 1, False, WHITE))
    tb = fit(text(g, x, y, w, WORDS_H, paras, pt=BODY_PT, color=WHITE, inset=0.0, floor=MIN_PT), f"{role} words")
    tb.text_frame.paragraphs[0].space_after = Pt(2)


def hero(s, i, k, x, y, w, n, pt):
    """Two numbers a block: icon and number on one line, label and detail below, straight on the block colour."""
    role = f"Block {i} number {k}"
    g = s.shapes.add_group_shape()
    g.name = role
    mark(g, n["icon"], x, y + (ROW_H - ICON) / 2, ICON, WHITE, f"{role} icon")
    tx = x + ICON + 0.12
    fit(text(g, tx, y, x + w - tx, ROW_H, [(n["value"], 1, True)], pt=pt, color=WHITE, inset=0.0, anchor=MSO_ANCHOR.MIDDLE, floor=pt), f"{role} value")
    words(g, x, y + ROW_H, w, n, role)


def hero_wide(s, i, x, y, w, n):
    """One number a block: a large icon on the left, number and words beside it."""
    role = f"Block {i} number 1"
    g = s.shapes.add_group_shape()
    g.name = role
    mark(g, n["icon"], x, y + (ROW_H + WORDS_H - BIG_ICON) / 2, BIG_ICON, WHITE, f"{role} icon")
    tx = x + BIG_ICON + 0.3
    tw = x + w - tx
    fit(text(g, tx, y, tw, ROW_H, [(n["value"], 1, True)], pt=HERO_PT, color=WHITE, inset=0.0, anchor=MSO_ANCHOR.MIDDLE, floor=HERO_PT), f"{role} value")
    words(g, tx, y + ROW_H, tw, n, role)


def number_pt(col, nums):
    """One number size for the block, so a long value fits its column without moving the grid."""
    room = col - ICON - 0.14
    need = max(_width(n["value"], HERO_PT, True) for n in nums)
    return max(14, math.floor(HERO_PT * min(1, room / need)))


def fill(s, i):
    col, row = i % 2, i // 2
    x0 = L if col == 0 else MIDX
    y0 = TOP if row == 0 else MIDY
    named(box(s, x0, y0, MIDX - L, MIDY - TOP, fill=FILLS[i]), f"Block {i + 1} fill")


def block(s, i, b):
    col, row = i % 2, i // 2
    n = i + 1
    x = SIDES[col]
    top = (TOP if row == 0 else MIDY) + PAD
    end = (MIDY if row == 0 else BOTTOM) - PAD
    fit(text(s, x, top, TEXT_W, HEAD_H, [(b["heading"], 1, True)], pt=H_PT, color=WHITE, inset=0.0, anchor=MSO_ANCHOR.MIDDLE, floor=H_PT), f"Block {n} heading")
    y = top + HEAD_H
    if b.get("sub"):
        fit(text(s, x, y, TEXT_W, SUB_H, [(b["sub"], 1, False)], pt=BODY_PT, color=WHITE, inset=0.0, anchor=MSO_ANCHOR.MIDDLE, floor=MIN_PT), f"Block {n} support line")
    y += SUB_H
    nums = b["numbers"]
    if len(nums) == 1:
        hero_wide(s, n, x, y, TEXT_W, nums[0])
    else:
        col = (TEXT_W - GUTTER) / 2
        pt = number_pt(col, nums[:2])
        hero(s, n, 1, x, y, col, nums[0], pt)
        hero(s, n, 2, x + col + GUTTER, y, col, nums[1], pt)
        rule(s, x + col + GUTTER / 2, y + 0.06, x + col + GUTTER / 2, y + ROW_H + WORDS_H - 0.10, f"Block {n} divider")
    if b.get("foot"):
        foot(s, n, x, end - FOOT_H, TEXT_W, b["foot"])


def draw(slide, content):
    blocks = content["blocks"][:4]
    for i in range(len(blocks)):
        fill(slide, i)
    for i, b in enumerate(blocks):
        block(slide, i, b)
    star(slide, content["centre"])
    for sh in slide.placeholders:     # template footer at the source size
        if sh.has_text_frame and "Confidential" in sh.text_frame.text:
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9)


def make(content, name):
    path = os.path.join(HERE, name)
    bs.STRUCTURES["quadrants"] = lambda s, d: draw(s, content)
    spec = [dict(structure="quadrants", tracker="TEMPLATE TEST", title=content["title"], source=content["source"])]
    bs.build(bs.clean(spec), "Template test", "Quadrants", path)
    prs = Presentation(path)          # tracker and source come from the shared kit, so name them here
    for sh in prs.slides[1].shapes:
        if sh.name.startswith("TextBox"):
            sh.name = "Section tracker" if sh.top < Inches(0.5) else "Source line"
    prs.save(path)
    for w in bs.STATE["warn"]:
        print(w)
    bs.STATE["warn"].clear()
    print("built", name)


if __name__ == "__main__":
    make(CONTENT, "quadrants.pptx")
    make(ALT, "quadrants_alt.pptx")
    make(STRESS, "quadrants_stress.pptx")
