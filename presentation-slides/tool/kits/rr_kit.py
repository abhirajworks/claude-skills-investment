"""Shared helpers for stage_lanes, rating_causes and chevron_from_to: one design kit, role names, shrink on overflow."""
import os
import sys

TOOL = os.environ.get("PRESENTATION_SLIDES_TOOL") or next(  # finds the skill's tool folder on any PC
    (p for p in (os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * k, "tool")) for k in range(5))
     if os.path.isfile(os.path.join(p, "build_slides.py"))),
    os.path.join(os.path.expanduser("~"), ".claude", "skills", "presentation-slides", "tool"))
sys.path.insert(0, TOOL)
import build_slides as bs  # noqa: E402
from icons import icon  # noqa: E402,F401
import kit as _kit  # noqa: E402
from kit import (L, MSO_ANCHOR, MSO_CONNECTOR, MSO_SHAPE, PP_ALIGN, Inches, Presentation, Pt, R_, _width, box, qn, rgb, shape, text)  # noqa: E402,F401
from pptx.enum.shapes import MSO_SHAPE_TYPE  # noqa: E402
from pptx.enum.text import MSO_AUTO_SIZE  # noqa: E402
from pptx.enum.dml import MSO_LINE as MSO_LINE_DASH  # noqa: E402,F401

HERE = os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", None) or __file__))   # the form being built, not this shared kit
TITLE, HERO, HEADING, BODY = 22, 32, 16, 12
NAVY, BLUE, MID, PALE, PALEST, INK, WHITE, RED = "002E47", "005A84", "2E7AA6", "B9D9EA", "E6F1F7", "1F2A30", "FFFFFF", "EE3224"
GUT, PAD, RADIUS = 0.12, 0.12, 0.1
MID_A, TOP_A = MSO_ANCHOR.MIDDLE, MSO_ANCHOR.TOP
LEFT, CENTER, RIGHT = PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT


def named(sh, name):
    sh.name = name
    return sh


def group(s, name):
    return named(s.shapes.add_group_shape(), name)


def rr(s, x, y, w, h, r=RADIUS, **k):
    k.setdefault("kind", MSO_SHAPE.ROUNDED_RECTANGLE)
    sh = box(s, x, y, w, h, **k)
    sh.adjustments[0] = min(0.5, r / min(w, h))
    return sh


def tx(s, role, x, y, w, h, paras, pt=BODY, color=INK, anchor=MID_A, floor=11, align=LEFT):
    return named(text(s, x, y, w, h, paras, pt=pt, color=color, anchor=anchor, inset=0.0, floor=floor, align=align), role)


def rule(s, x1, y1, x2, y2, color, w, name):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(w)
    c._element.spPr.append(c._element.spPr.makeelement(qn("a:effectLst"), {}))
    return named(c, name)


def bullets(tb, color=None):
    """Native bullets, so a point is one paragraph an analyst can type over."""
    for p in tb.text_frame.paragraphs:
        pr = p._p.get_or_add_pPr()
        pr.set("marL", "137160")
        pr.set("indent", "-137160")
        pr.append(pr.makeelement(qn("a:buChar"), {"char": "\u2022"}))
        p.space_before = Pt(2)
    return tb


def poly(s, pts, name, fill=None, line=None, lw=1.0):
    """A straight sided shape from inch points. Edit Points in PowerPoint reshapes it."""
    p = [(Inches(x), Inches(y)) for x, y in pts]
    fb = s.shapes.build_freeform(p[0][0], p[0][1], scale=1.0)
    fb.add_line_segments(p[1:], close=True)
    sh = fb.convert_to_shape()
    sh.shadow.inherit = False
    if fill:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = rgb(line)
        sh.line.width = Pt(lw)
    else:
        sh.line.fill.background()
    return named(sh, name)


def lead_bold(tb, sep=":"):
    """Bold the words before sep in every paragraph that has it. Only this run is bold, so the line still reads as body."""
    for p in tb.text_frame.paragraphs:
        r = p.runs[0] if p.runs else None
        if r is None or sep not in r.text:
            continue
        head, tail = r.text.split(sep, 1)
        r.text = head + (sep if sep.strip() else "")
        r.font.bold = True
        n = p.add_run()
        n.text = (" " if sep.strip() else "  ") + tail.strip()
        n.font.name, n.font.size, n.font.bold = r.font.name, r.font.size, False
        n.font.color.rgb = r.font.color.rgb
    return tb


def alpha(sh, pct):
    """See-through fill, so overlaps read deeper."""
    c = sh.fill._xPr.find(qn("a:solidFill"))[0]
    c.append(c.makeelement(qn("a:alpha"), {"val": str(pct * 1000)}))
    return sh


def vtext(s, role, x, y, w, h, t, color, bold=True):
    """Text that reads bottom to top."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf._txBody.bodyPr.set("vert", "vert270")
    tf._txBody.bodyPr.set("anchor", "ctr")
    p = tf.paragraphs[0]
    p.alignment = CENTER
    r = p.add_run()
    r.text = t
    r.font.name, r.font.size, r.font.bold = _kit.FONT, Pt(BODY), bold
    r.font.color.rgb = rgb(color)
    return named(tb, role)


def footer(s):
    """Footer ends on the right margin."""
    for sh in s.placeholders:
        if sh.has_text_frame and "Confidential" in sh.text_frame.text:
            top, w, h = sh.top, sh.width, sh.height
            sh.left, sh.top, sh.width, sh.height = Inches(R_) - w, top, w, h
            sh.text_frame.margin_right = 0
            for p in sh.text_frame.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)


def finish(path):
    """Role names for what the kit adds, names for icon strokes, and shrink on overflow on every text frame."""
    prs = Presentation(path)

    def walk(shapes, parent):
        for i, sh in enumerate(shapes):
            if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
                walk(sh.shapes, sh.name)
                continue
            if parent and sh.name.startswith("Freeform"):
                sh.name = f"{parent} stroke {i + 1}"
            if getattr(sh, "has_text_frame", False) and sh.text_frame.text.strip() and not sh.is_placeholder:
                t = sh.text_frame.text
                if t.startswith("Source"):
                    sh.name = "Source line"
                    sh.left, sh.width = Inches(L), Inches(R_ - L)    # starts on the left margin
                    sh.text_frame.margin_left = 0
                elif t.isupper() and sh.name.startswith("TextBox"):
                    sh.name = "Section tracker"
                    sh.left = Inches(L)
                    sh.text_frame.margin_left = 0
                sh.text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
                sh.text_frame.word_wrap = True

    for sl in list(prs.slides)[1:]:
        walk(sl.shapes, None)
    prs.save(path)


def make(structure, fn, contents, name, subtitle, notes=None):
    def wrapper(s, d):
        fn(s, d["content"])
        footer(s)
        if notes:
            s.notes_slide.notes_text_frame.text = notes
    bs.STRUCTURES[structure] = wrapper
    spec = [dict(structure=structure, tracker=c["tracker"], title=c["title"], source=c["source"], content=c) for c in contents]
    bs.STATE["warn"].clear()
    path = os.path.join(HERE, name)
    bs.build(spec, "Template test", subtitle, path)
    finish(path)
    for w in bs.STATE["warn"]:
        print(name, w)
