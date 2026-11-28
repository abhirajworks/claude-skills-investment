"""Small shared kit for the sliders, chevron_phases and swimlane templates: colours, type sizes, role naming, build wrapper."""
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
from kit import FONT, RED, WHITE, L, R_, Inches, MSO_ANCHOR, MSO_CONNECTOR, MSO_SHAPE, PP_ALIGN, Pt, box, rgb, text  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.enum.dml import MSO_LINE  # noqa: E402
from pptx.enum.text import MSO_AUTO_SIZE  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

HERE = os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", None) or __file__))   # the form being built, not this shared kit
NAVY, BLUE, MID, PALE, PALEST, INK = "002E47", "005A84", "2E7AA6", "B9D9EA", "E6F1F7", "1F2A30"
HERO_PT, H_PT, BODY_PT, MIN_PT = 32, 16, 12, 11      # body drops to MIN_PT only for the longest text
TOP, BOTTOM = 1.10, 6.74                             # content area: template title line to a clear gap above the source
LEFT, MIDDLE, TOPA = PP_ALIGN.LEFT, MSO_ANCHOR.MIDDLE, MSO_ANCHOR.TOP


def on(fill):
    """Text colour for a fill."""
    return INK if fill in (PALE, PALEST, WHITE) else WHITE


def named(sh, name):
    sh.name = name
    return sh


def fit(tb, name):
    """Role name, and shrink on overflow: the box never grows over its neighbour."""
    tb.name = name
    tb.text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    tb.text_frame.word_wrap = True
    return tb


def write(s, x, y, w, h, paras, name, pt=BODY_PT, color=INK, floor=None, anchor=TOPA, align=LEFT):
    return fit(text(s, x, y, w, h, paras, pt=pt, color=color, inset=0.0, anchor=anchor, align=align, floor=floor or pt), name)


def group(s, name):
    g = s.shapes.add_group_shape()
    g.name = name
    return g


def mark(s, name, x, y, size, color, role, weight=1.75):
    g = icon(s, name, x, y, size, color=color, weight=weight)
    g.name = role
    for i, sh in enumerate(g.shapes):
        sh.name = f"{role} line {i + 1}"
    return g


def rule(s, x1, y1, x2, y2, name, color=PALE, w=0.75, dots=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(w)
    if dots:
        c.line.dash_style = MSO_LINE.ROUND_DOT
    c._element.spPr.append(c._element.spPr.makeelement(qn("a:effectLst"), {}))     # no theme shadow
    c.name = name
    return c


def poly(s, pts, fill, name, line=None, lw=1.0):
    """A filled freeform from points in inches."""
    p = [(Inches(a), Inches(b)) for a, b in pts]
    fb = s.shapes.build_freeform(p[0][0], p[0][1], scale=1.0)
    fb.add_line_segments(p[1:], close=True)
    sh = fb.convert_to_shape()
    sh.name = name
    sh.shadow.inherit = False
    s.shapes._recalculate_extents()
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(fill)
    if line:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(lw)
    else:
        sh.line.fill.background()
    return sh


def arc_pts(cx, cy, r, a0, a1, n=24):
    """Points on a circle, angles in degrees, clockwise on the page as the angle grows."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def curve(s, pts, name, color=WHITE, w=2.0, head=True):
    """An open line through points, with an arrow head at the end."""
    p = [(Inches(a), Inches(b)) for a, b in pts]
    fb = s.shapes.build_freeform(p[0][0], p[0][1], scale=1.0)
    fb.add_line_segments(p[1:], close=False)
    sh = fb.convert_to_shape()
    sh.name = name
    sh.shadow.inherit = False
    s.shapes._recalculate_extents()
    sh.fill.background()
    sh.line.color.rgb = rgb(color)
    sh.line.width = Pt(w)
    ln = sh._element.spPr.find(qn("a:ln"))
    if head:
        ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))
    return sh


def bullets(tb, color, skip=0):
    """Real hanging bullets on the paragraphs of a text box, after the first `skip` lead lines."""
    for p in tb.text_frame.paragraphs[:skip]:
        p.space_after = Pt(2)
    for p in tb.text_frame.paragraphs[skip:]:
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(Inches(0.14)))
        pPr.set("indent", str(-Inches(0.14)))
        c = pPr.makeelement(qn("a:buClr"), {})
        c.append(c.makeelement(qn("a:srgbClr"), {"val": color}))
        pPr.append(c)
        pPr.append(pPr.makeelement(qn("a:buChar"), {"char": "\u2022"}))
        p.space_after = Pt(2)


def lead_run(tb, rest, color):
    """Add a regular run after a bold lead in a text box."""
    r = tb.text_frame.paragraphs[0].add_run()
    r.text = rest
    r.font.name, r.font.size, r.font.bold = FONT, Pt(BODY_PT), False
    r.font.color.rgb = rgb(color)


def plain(t):
    """Text with the lead marker taken out. In CONTENT, 'Lead words | the rest' bolds the lead words."""
    return t.replace(" | ", " ")


def bold_leads(tb, originals):
    """Bold the lead words of each paragraph, after the box has been sized on the full text."""
    for p, t in zip(tb.text_frame.paragraphs, originals):
        if " | " not in t:
            continue
        lead, rest = t.split(" | ", 1)
        r = p.runs[0]
        size, color = r.font.size, r.font.color.rgb
        r.text = lead + " "
        r.font.bold = True
        r2 = p.add_run()
        r2.text = rest
        r2.font.name, r2.font.size, r2.font.bold = FONT, size, False
        r2.font.color.rgb = color


def tidy_footer(slide):
    for sh in slide.placeholders:     # template footer at the source size, ending on the right margin
        if sh.has_text_frame and "Confidential" in sh.text_frame.text:
            t, w, h = sh.top, sh.width, sh.height
            sh.left, sh.top, sh.width, sh.height = Inches(R_) - w, t, w, h
            sh.text_frame.margin_right = 0
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9)


def make(key, draw, content, name, notes=""):
    """Build one file. content is one dict, or a list of dicts for a file with one slide per item count."""
    path = os.path.join(HERE, name)
    bs.STRUCTURES[key] = lambda s, d: draw(s, d["content"])
    items = content if isinstance(content, list) else [content]
    spec = [dict(structure=key, tracker="TEMPLATE TEST", title=c["title"], source=c["source"], content=c) for c in items]
    bs.build(bs.clean(spec), "Template test", key, path)
    prs = Presentation(path)          # tracker and source come from the shared kit, so name them here
    for slide in list(prs.slides)[1:]:
        for sh in slide.shapes:
            if sh.name.startswith("TextBox"):
                sh.name = "Section tracker" if sh.top < Inches(0.5) else "Source line"
                sh.text_frame.margin_left = 0      # tracker and source start on the left margin
        if notes:
            slide.notes_slide.notes_text_frame.text = notes
    prs.save(path)
    for w in bs.STATE["warn"]:
        print(w)
    bs.STATE["warn"].clear()
    print("built", name)
