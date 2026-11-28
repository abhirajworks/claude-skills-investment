"""Blank design template: a triangle in a ring, as the hero of the page. Three core factors fill a triangle split into three kites,
each with its icon; three surrounding factors fill the ring segments around it, their names curved along the ring. Each of the six
parts has its own tone in the navy to blue family. A thin orbit ring circles the wheel, broken by three icon satellites, one beside
each surrounding factor. A full-height navy panel with an arrow edge carries the statement in large type; a shape key with one-line
notes sits on the right. Form taken from a professional deck, and made richer.
All words live in CONTENT; draw() holds layout only. Needs qkit.py in this folder. All editable PowerPoint, no pictures.
Each kite, each segment with its satellite, and each key entry is one named group."""
import math

from pptx.oxml.ns import qn  # noqa: E402
from pptx.util import Pt  # noqa: E402
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PP_ALIGN, R_, TOP, WHITE,
                  arc_pts, bold_leads, box, curve, group, make, mark, named, plain, poly, rule, tidy_footer, write)
from kit import Inches, lines_needed, rgb  # noqa: E402

BODY_BIG = 12
WHEEL_PT = 18


def tone(sh, pair, angle=45):
    """A soft two-stop tone, so each part of the wheel has depth."""
    sh.fill.gradient()
    sh.fill.gradient_angle = angle
    st = sh.fill.gradient_stops
    st[0].color.rgb, st[0].position = rgb(pair[0]), 0.0
    st[1].color.rgb, st[1].position = rgb(pair[1]), 1.0
    return sh


def ground(s):
    """A white page ground under the content, so the template corner art stays out of the text."""
    named(box(s, 0, TOP - 0.02, 13.333, 7.2 - TOP, fill=WHITE), "Page ground")

PANEL = {"label": "Section label", "statement": "Panel sub-head frames the wheel",
         "hero": "XX%", "hero_line": "Short line on what the number measures and over which period, in full",
         "body": "Short line on how the core and the surrounding factors work together and which one moves first, and why it matters"}


def page(**kw):
    d = {"title": "Action title states the finding in one full sentence", "source": "Source: add source", "panel": PANEL,
         "core_label": "Core, inside the triangle", "ring_label": "Surrounding, round the ring",
         "core": [{"name": f"Core {w}", "icon": i, "note": f"Core {w} | short note on what it means and who owns it"}
                  for w, i in (("one", "database"), ("two", "scale"), ("three", "cpu"))],
         "ring": [{"name": f"Surrounding {w}", "icon": i, "note": f"Surrounding {w} | short note on what it adds and when it matters"}
                  for w, i in (("one", "users"), ("two", "network"), ("three", "handshake"))]}
    d.update(kw)
    return d


CONTENT = page()
ALT = [page(panel=dict(PANEL, statement="A shorter sub-head", hero="Rs XX Cr")),
       page(core_label="Inner: what we build", ring_label="Outer: what we change")]
STRESS = page(title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
              panel={"label": "A longer section label", "statement": "A longer panel sub-head states the frame of the wheel in two lines",
                     "hero": "Rs 1,250 Cr", "hero_line": "A longer line on what the number measures and over which period",
                     "body": "A longer supporting line goes here, to say how the core and the surrounding factors work together, which one moves first, and what the reader takes"},
              core_label="A longer core label", ring_label="A longer surrounding label")
for f in STRESS["core"]:
    f.update(name="A longer core name", note="A longer core name | with a short note on it")
for f in STRESS["ring"]:
    f.update(name="A longer factor", note="A longer factor | short note on it")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Panel label 24. Sub-head 70. Panel text 170. Number 12, for example Rs 1,250 Cr. Number line 70.
Core names 18, two lines inside each kite. Surrounding names 16, one line along the ring. Key labels 26. Notes 50 each, two lines.
The form takes exactly 3 core and 3 surrounding factors. Core: top kite, lower right, lower left. Surrounding: upper right, bottom, upper left segment, each with its satellite icon on the orbit. The key lists them in the same order.
Each of the six parts has its own tone: select a shape and change its fill to retone it. Curved names use the Arch text effect: type in the box, the curve stays.
Alt file: slide 2 has a shorter statement, slide 3 other key labels. Each kite, segment with its satellite, and key entry is one group."""

PANEL_W, TIP, PAD = 2.00, 0.30, 0.20
STATE_PT = 22
KX = 9.68                                    # key column, pulled in close to the wheel
CX = (L + PANEL_W + TIP + KX) / 2 + 0.05
CY = (TOP + BOTTOM) / 2 - 0.02
R = 2.32
SAT = 0.21
ORBIT = R + 0.26                            # the orbit hugs the wheel, so the two read as one object
CORE_TONES = [("062F4A", "09395A"), ("0C4668", "0F4E74"), ("12597F", "15618B")]   # navy family for the kites: darkest at the top, then one step lighter each way
RING_TONES = [("15608C", "1A6693"), ("2174A2", "277AA8"), ("3B8CBA", "4192C0")]   # blue family for the ring: three steps, deep to light


def pol(a, d):
    return CX + d * math.cos(math.radians(a)), CY + d * math.sin(math.radians(a))


def panel(s, p):
    """Navy panel: a sub-head and its text at the top, the key number at the foot, so the panel is full without a second headline."""
    g = group(s, "Side panel")
    y0, y1 = TOP, BOTTOM
    poly(g, [(L, y0), (L + PANEL_W, y0), (L + PANEL_W + TIP, (y0 + y1) / 2), (L + PANEL_W, y1), (L, y1)], NAVY, "Side panel fill")
    x, w = L + PAD, PANEL_W - 2 * PAD + 0.1
    GAP = 0.30                                    # one gap between the three blocks
    sh = lines_needed(p["statement"], H_PT, True, w - 0.04) * H_PT * 1.2 / 72 + 0.1
    bh = lines_needed(p["body"], BODY_BIG, False, w - 0.04) * BODY_BIG * 1.2 / 72 + 0.1
    hl = lines_needed(p["hero_line"], BODY_BIG, False, w - 0.04) * BODY_BIG * 1.2 / 72 + 0.1
    total = 0.5 + sh + 0.08 + bh + GAP + 1.00 + hl
    y = max(y0 + PAD, (y0 + y1) / 2 - total / 2)
    write(g, x, y - 0.03, w, 0.36, [(p["label"], 1, False)], "Side panel label", pt=BODY_BIG, color=PALE, floor=MIN_PT, anchor=MIDDLE)
    rule(g, x, y + 0.36, x + 0.6, y + 0.36, "Side panel label rule", color=PALE, w=2.0)
    y += 0.5
    write(g, x, y, w, sh, [(p["statement"], 1, True)], "Side panel sub-head", pt=H_PT, color=WHITE, floor=MIN_PT)
    y += sh + 0.08
    write(g, x, y, w, bh, [(p["body"], 1, False)], "Side panel text", pt=BODY_BIG, color=WHITE, floor=MIN_PT)
    y += bh + GAP
    rule(g, x, y, x + w, y, "Side panel number rule", color=PALE, w=0.75)
    write(g, x, y + 0.02, w + 0.1, 0.92, [(p["hero"], 1, True)], "Side panel number", pt=48, color=WHITE, floor=22, anchor=MIDDLE)
    write(g, x, y + 1.00, w, hl, [(p["hero_line"], 1, False)], "Side panel number line", pt=BODY_BIG, color=WHITE, floor=MIN_PT)


def arch_text(g, text_, a_mid, r_text, name, pt=H_PT):
    """A name curved along the ring: a square text box round the wheel centre with the Arch text effect, turned to its segment."""
    down = 45 < a_mid < 135
    rr = r_text + (0.0 if down else 0.0)
    tb = g.shapes.add_textbox(Inches(CX - rr), Inches(CY - rr), Inches(2 * rr), Inches(2 * rr))
    tb.name = name
    tf = tb.text_frame
    tf.word_wrap = False
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text_
    r.font.size, r.font.bold, r.font.name = Pt(pt), True, "Calibri"
    r.font.color.rgb = rgb(WHITE)
    r.font.color.rgb = rgb(WHITE)
    bp = tf._txBody.find(qn("a:bodyPr"))
    warp = bp.makeelement(qn("a:prstTxWarp"), {"prst": "textArchDown" if down else "textArchUp"})
    warp.append(warp.makeelement(qn("a:avLst"), {}))
    bp.insert(0, warp)
    tb.rotation = (a_mid - 90) if down else (a_mid + 90)
    return tb


def wheel(s, c):
    verts, mids = [-90, 30, 150], [-30, 90, 210]
    gaps = math.degrees(math.asin((SAT + 0.1) / ORBIT))
    for k, a in enumerate(verts):
        role = f"Kite {k + 1}"
        g = group(s, role)
        f = c["core"][k]
        tone(poly(g, [pol(a, R), pol(mids[k], R / 2), (CX, CY), pol(mids[k - 1], R / 2)], CORE_TONES[k][0], f"{role} shape", line=WHITE, lw=1.25), CORE_TONES[k], 90)
        if k == 0:
            tx, ty = CX, CY - 0.33 * R
        else:
            tx, ty = CX + (0.36 * R if k == 1 else -0.36 * R), CY + 0.24 * R
        isz = 0.44
        mark(g, f["icon"], tx - isz / 2, ty - 0.38 - isz, isz, WHITE, f"{role} icon", 1.6)
        bw = 1.6 if k == 0 else 1.18
        write(g, tx - bw / 2, ty - 0.30, bw, 0.66, [(f["name"], 1, True)], f"{role} name", pt=WHEEL_PT, color=WHITE, floor=14,
              anchor=MIDDLE, align=PP_ALIGN.CENTER)
    for k, (a0, a1) in enumerate(((-90, 30), (30, 150), (150, 270))):
        role = f"Segment {k + 1}"
        g = group(s, role)
        f = c["ring"][k]
        tone(poly(g, arc_pts(CX, CY, R, a0, a1, 40), RING_TONES[k][0], f"{role} shape", line=WHITE, lw=1.25), RING_TONES[k], 45)
        arch_text(g, f["name"], mids[k], R * 0.80, f"{role} name", pt=WHEEL_PT)
        # orbit arc from this satellite to the next, and the satellite itself
        m0, m1 = mids[k] + gaps, mids[(k + 1) % 3] + (360 if k == 2 else 0) - gaps
        curve(g, arc_pts(CX, CY, ORBIT, m0, m1, 40), f"{role} orbit arc", color=BLUE, w=1.5, head=False)
        sx, sy = pol(mids[k], ORBIT)
        named(box(g, sx - SAT, sy - SAT, 2 * SAT, 2 * SAT, fill=WHITE, line=RING_TONES[k][0], lw=2.0, kind=MSO_SHAPE.OVAL),
              f"{role} satellite")
        isz = SAT * 1.15
        mark(g, f["icon"], sx - isz / 2, sy - isz / 2, isz, NAVY, f"{role} satellite icon", 1.6)


def key(s, c):
    x, w = KX + 0.1, R_ - KX - 0.1
    blocks = [("Key core", c["core_label"], c["core"], "tri", CORE_TONES), ("Key ring", c["ring_label"], c["ring"], "ring", RING_TONES)]
    y = TOP + 0.04
    nh = (BOTTOM - y - 2 * 0.52 - 0.14 - 0.10) / 6     # notes spread to the panel's foot, one even pitch
    for role, lab, its, glyph, tones in blocks:
        g = group(s, role)
        if glyph == "tri":
            poly(g, [(x + 0.17, y + 0.04), (x + 0.34, y + 0.34), (x, y + 0.34)], NAVY, f"{role} shape")
        else:
            named(box(g, x + 0.03, y + 0.05, 0.30, 0.30, line=BLUE, lw=4.0, kind=MSO_SHAPE.OVAL), f"{role} shape")
        write(g, x + 0.42, y - 0.04, w - 0.42, 0.48, [(lab, 1, True)], f"{role} label", pt=BODY_BIG, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
        rule(g, x, y + 0.44, R_, y + 0.44, f"{role} rule", color=PALE, w=1.0)
        y += 0.52
        for j, it in enumerate(its):
            tn = tones[j][0]
            if glyph == "tri":
                poly(g, [(x + 0.07, y + 0.05), (x + 0.15, y + 0.19), (x - 0.01, y + 0.19)], tn, f"{role} note {j + 1} chip")
            else:
                named(box(g, x - 0.01, y + 0.05, 0.16, 0.16, fill=tn, kind=MSO_SHAPE.OVAL), f"{role} note {j + 1} chip")
            tb = write(g, x + 0.28, y, w - 0.28, nh, [(plain(it["note"]), 1, False)], f"{role} note {j + 1}", pt=BODY_BIG, floor=MIN_PT)
            bold_leads(tb, [it["note"]])
            tb.text_frame.paragraphs[0].runs[0].font.bold = False
            r0 = tb.text_frame.paragraphs[0].runs[0]
            r0.font.color.rgb = rgb(BLUE)
            if j < len(its) - 1:
                rule(g, x, y + nh - 0.07, R_, y + nh - 0.07, f"{role} note {j + 1} rule", color=PALE, w=0.75)
            y += nh
        y += 0.14


def draw(s, c):
    ground(s)
    panel(s, c["panel"])
    wheel(s, c)
    key(s, c)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d3p13", draw, CONTENT, "s7_d3p13.pptx", NOTES)
    make("s7_d3p13", draw, ALT, "s7_d3p13_alt.pptx", NOTES)
    make("s7_d3p13", draw, STRESS, "s7_d3p13_stress.pptx", NOTES)
