"""Build a full deck in one run: cover, agenda, section dividers, every content slide from the library, closing.

  python deck.py --plan deck.json [--brand standard] [--force]
  python deck.py --example                      prints a sample deck.json to copy

deck.json:
{
 "title": "Project name", "subtitle": "One line on the deal", "out": "<work folder>/Deck.pptx",
 "slides": [
   {"divider": "01 | The asset", "answer": "One sentence that answers the section's question"},
   {"template": "<form id>", "content": "content_x.json", "tracker": "The asset", "name": "s01_glance"},
   ...
 ]
}

A content slide is one library form, filled by fill.py exactly as for a single slide (same checks, same brand).
A divider slide states the section's answer, not only its name. The cover is made from the title and subtitle.
Content files are found next to deck.json when the path is not absolute.

It writes <out>.pptx, <out>.pdf, <out>_overview.png (every slide on one sheet, numbered) and <out>_report.json,
and prints one line per slide: CLEAN, or what is still wrong. A slide whose template and content have not changed
since the last run is not built again, so after a swap only that slide is rebuilt. --force rebuilds all.
"""
import argparse
import copy
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

EXAMPLE = {
    "title": "Project Name",
    "subtitle": "Investment committee discussion document",
    "brand_line": "Investment committee",
    "out": "C:/work/deal/Deck_Project_Name.pptx",
    "photos": {"cover": "photos/cover.jpg", "strip": "photos/strip.jpg", "closing": "photos/closing.jpg"},
    "disclaimer": "This document is for discussion only.\nIt is not an offer to buy or sell any security.",
    "slides": [
        {"template": "quadrants", "content": "content_glance.json", "tracker": "Deal at a glance", "name": "s01_glance"},
        {"divider": "01 | Why this deal", "word": "Proof", "question": "Why is this business worth backing?",
         "answer": "It turns less capital into more profit than its peers", "photo": "photos/proof.jpg"},
        {"template": "sliders", "content": "content_peers.json", "tracker": "Why this deal", "name": "s03_peers"},
    ],
}


def die(msg):
    print("STOP:", msg)
    sys.exit(1)


def digest(*paths_or_text):
    h = hashlib.md5()
    for x in paths_or_text:
        h.update(open(x, "rb").read() if os.path.isfile(x) else str(x).encode())
    return h.hexdigest()


FRAME_STYLES = ("photo", "navy", "chevron", "diagonal", "split", "band", "card")    # how the cover and dividers carry their photo
TEMPLATE_COVER = False     # True: the cover is the brand template's own title slide, filled but not redrawn
KEEP_LOGO = False          # True: the logo and pictures of the template layout are put back on top of every frame page


def split_section(label):
    """'01 | The asset' -> ('01', 'The asset')."""
    if "|" in label:
        n, name = label.split("|", 1)
        return n.strip(), name.strip()
    return "", label.strip()


def _noop(s, d):
    pass


_noop.layout = "title_only"


def furniture(plan, dividers, brand, out, base):
    """Cover, agenda, every divider and the disclaimer, one file, in that order, drawn on the brand template.
    These pages carry the deck's frame the way consulting decks do: a designed cover, a contents page that lists
    each section with its answer, and dividers that light the current section in the running list."""
    os.environ["PRESENTATION_SLIDES_BRAND"] = brand
    import build_slides as bs
    import kit as K
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    bs.STRUCTURES["x_page"] = _noop
    spec = []
    if plan.get("agenda", True) and dividers:
        spec.append(dict(structure="x_page", title=plan.get("agenda_title", "Contents"), no_source=True))
    spec += [dict(structure="divider", title=d["divider"], no_source=True) for d in dividers]
    if plan.get("thank_you"):
        spec.append(dict(structure="divider", title="Thank you", no_source=True))
    if plan.get("disclaimer"):
        spec.append(dict(structure="x_page", title="Disclaimer", no_source=True))
    bs.build(bs.clean(spec), plan["title"], plan.get("subtitle", ""), out)

    prs = Presentation(out)
    slides = list(prs.slides)
    sections = [split_section(d["divider"]) + (d.get("answer", ""),) for d in dividers]

    def clear(s, keep_title=False):
        for sh in list(s.shapes):
            if sh.is_placeholder and not (keep_title and sh.placeholder_format.type == 1):
                sh._element.getparent().remove(sh._element)

    import datetime as dt
    from pptx.util import Inches, Pt
    from pptx.oxml.ns import qn
    from lxml import etree
    WHITE = "FFFFFF"
    SERIF = plan.get("display_font", "Georgia")          # the big words on the frame pages, as in a printed report
    photos = plan.get("photos", {})

    def ph(key):
        p = photos.get(key, key) if isinstance(key, str) else key      # a role name ("cover") or a path
        if not p or p in ("cover", "strip", "closing"):
            return None
        p = p if os.path.isabs(p) else os.path.join(base, p)
        if not os.path.isfile(p):
            die(f"no photo at {p}")
        return p

    def picture(s, path, x, y, w, h):
        """A photo that fills the box exactly: scaled to cover it and cropped in the middle, never stretched."""
        pic = s.shapes.add_picture(path, Inches(x), Inches(y))
        iw, ih = pic.image.size
        box, img = w / h, iw / ih
        if img > box:
            c = (1 - box / img) / 2
            pic.crop_left = pic.crop_right = c
        else:
            c = (1 - img / box) / 2
            pic.crop_top = c * 0.6                      # keep a little more of the top: skylines and faces sit high
            pic.crop_bottom = c * 1.4
        pic.left, pic.top, pic.width, pic.height = Inches(x), Inches(y), Inches(w), Inches(h)
        return pic

    def veil(s, x, y, w, h, stops):
        """A dark wash over a photo so white words read on it. stops: [(position 0-100, alpha 0-100), ...] left to right."""
        sh = K.shape(s, MSO_SHAPE.RECTANGLE, x, y, w, h, fill=K.NAVY)
        spPr = sh._element.spPr
        old = spPr.find(qn("a:solidFill"))
        g = etree.SubElement(spPr, qn("a:gradFill"), rotWithShape="1")
        gs = etree.SubElement(g, qn("a:gsLst"))
        for pos, alpha in stops:
            st = etree.SubElement(gs, qn("a:gs"), pos=str(int(pos * 1000)))
            c = etree.SubElement(st, qn("a:srgbClr"), val=K.NAVY)
            etree.SubElement(c, qn("a:alpha"), val=str(int(alpha * 1000)))
        etree.SubElement(g, qn("a:lin"), ang="0", scaled="0")
        old.addprevious(g)
        spPr.remove(old)
        sh.name = "Photo shade"
        return sh

    def words(s, x, y, w, h, text, pt, color=WHITE, bold=False, serif=False, alpha=None, anchor=MSO_ANCHOR.TOP,
              floor=11, align=PP_ALIGN.LEFT):
        tb = K.text(s, x, y, w, h, [(text, 1, bold)], pt=pt, color=color, anchor=anchor, floor=floor, align=align)
        for p in tb.text_frame.paragraphs:
            for r in p.runs:
                if serif:
                    r.font.name = SERIF
                if alpha is not None:
                    c = r._r.find(qn("a:rPr")).find(qn("a:solidFill")).find(qn("a:srgbClr"))
                    etree.SubElement(c, qn("a:alpha"), val=str(int(alpha * 1000)))
        return tb

    def poly(s, pts, color, alpha=None, name="Shape"):
        """A filled polygon from points in inches, with an optional see-through fill."""
        fb = s.shapes.build_freeform(pts[0][0], pts[0][1], scale=914400.0)
        fb.add_line_segments(pts[1:], close=True)
        sh = fb.convert_to_shape()
        sh.shadow.inherit = False
        sh.fill.solid()
        sh.fill.fore_color.rgb = K.rgb(color)
        sh.line.fill.background()
        if alpha is not None:
            c = sh._element.spPr.find(qn("a:solidFill")).find(qn("a:srgbClr"))
            etree.SubElement(c, qn("a:alpha"), val=str(int(alpha * 1000)))
        sh.name = name
        return sh

    when = plan.get("date") or dt.date.today().strftime("%B %Y")
    style = plan.get("frame_style", "photo")
    if style not in FRAME_STYLES:
        die(f"frame_style must be one of {', '.join(FRAME_STYLES)}")
    contents_style = plan.get("contents_style", "tracker" if style == "navy" else "list")
    divider_style = plan.get("divider_style", "frame")
    conf = plan.get("confidential", "Strictly private and confidential")

    def draw_cover(s, title, sub, closing=False):
        """The cover, or the closing page that mirrors it."""
        clear(s)
        pic = ph("closing" if closing and photos.get("closing") else "cover")
        st = style if pic else "photo"
        small = (lambda c: None) if closing else (lambda c: (words(s, 0.72, 6.55, 6, 0.4, conf, 11, color=c),))
        if st == "photo":
            if pic:
                picture(s, pic, 0, 0, 13.333, 7.5)
                veil(s, 0, 0, 13.333, 7.5, [(0, 88), (45, 62), (100, 8)])
            else:
                K.shape(s, MSO_SHAPE.RECTANGLE, 0, 0, 13.333, 7.5, fill=K.NAVY)
            if plan.get("brand_line"):
                words(s, 0.7, 0.55, 6, 0.4, plan["brand_line"], 13, bold=True)
            words(s, 0.7, 2.0, 7.6, 2.6, title, 48, serif=True, anchor=MSO_ANCHOR.BOTTOM, floor=30)
            if sub:
                words(s, 0.72, 4.75, 7.2, 1.0, sub, 18, floor=13)
            small(WHITE)
            words(s, 8.6, 6.5, 4.1, 0.45, when, 14, bold=True, align=PP_ALIGN.RIGHT)
        elif st == "navy":
            # a navy field, the title on the left, the picture on the right fading into the navy
            K.shape(s, MSO_SHAPE.RECTANGLE, 0, 0, 13.333, 7.5, fill=K.NAVY)
            picture(s, pic, 5.6, 0, 7.733, 7.5)
            veil(s, 5.6, 0, 7.733, 7.5, [(0, 100), (30, 70), (65, 15), (100, 0)])
            if plan.get("brand_line"):
                words(s, 0.7, 0.55, 6, 0.4, plan["brand_line"], 13, bold=True)
            words(s, 0.7, 1.7, 6.6, 2.7, title, 46, serif=True, anchor=MSO_ANCHOR.BOTTOM, floor=28)
            if sub:
                words(s, 0.72, 4.6, 6.0, 1.0, sub, 17, alpha=85, floor=12)
            words(s, 0.72, 5.9, 6, 0.4, when, 13, bold=True)
            small(WHITE)
        elif st == "chevron":
            # a full photo, a large see-through arrow pointing right, the title centred in it
            picture(s, pic, 0, 0, 13.333, 7.5)
            veil(s, 0, 0, 13.333, 7.5, [(0, 25), (100, 25)])
            poly(s, [(1.0, -0.01), (7.6, -0.01), (11.4, 3.75), (7.6, 7.51), (1.0, 7.51), (4.8, 3.75)], K.NAVY, 62, "Arrow")
            if plan.get("brand_line"):
                words(s, 0.6, 0.45, 6, 0.4, plan["brand_line"], 13, bold=True)
            words(s, 3.2, 2.2, 6.6, 1.9, title, 40, serif=True, anchor=MSO_ANCHOR.BOTTOM, align=PP_ALIGN.CENTER, floor=26)
            if sub:
                words(s, 3.6, 4.2, 5.8, 1.0, sub, 16, alpha=85, align=PP_ALIGN.CENTER, floor=12)
            words(s, 3.6, 5.3, 5.8, 0.4, when, 13, bold=True, align=PP_ALIGN.CENTER)
            small(WHITE)
        elif st == "diagonal":
            # a colour panel with a slanted edge over a full photo, a lighter stripe beside the edge
            picture(s, pic, 0, 0, 13.333, 7.5)
            poly(s, [(0, 0), (7.0, 0), (5.0, 7.5), (0, 7.5)], K.BLUE, 92, "Panel")
            poly(s, [(7.25, 0), (7.7, 0), (5.7, 7.5), (5.25, 7.5)], K.MID, 70, "Stripe")
            if plan.get("brand_line"):
                words(s, 0.7, 0.6, 5, 0.4, plan["brand_line"], 13, bold=True)
            words(s, 0.7, 1.9, 5.2, 2.6, title, 40, serif=True, anchor=MSO_ANCHOR.BOTTOM, floor=26)
            if sub:
                words(s, 0.72, 4.65, 4.6, 1.1, sub, 16, alpha=90, floor=12)
            words(s, 0.72, 6.0, 4.2, 0.4, when, 13, bold=True)
            small(WHITE)
        elif st == "split":
            picture(s, pic, 6.2, 0, 7.133, 7.5)
            K.shape(s, MSO_SHAPE.RECTANGLE, 6.2, 0, 0.08, 7.5, fill=K.BLUE)
            if plan.get("brand_line"):
                words(s, 0.7, 0.6, 5, 0.4, plan["brand_line"], 13, color=K.BLUE, bold=True)
            words(s, 0.7, 1.6, 5.2, 2.9, title, 44, color=K.NAVY, serif=True, anchor=MSO_ANCHOR.BOTTOM, floor=28)
            K.shape(s, MSO_SHAPE.RECTANGLE, 0.72, 4.7, 1.0, 0.05, fill=K.BLUE)
            if sub:
                words(s, 0.72, 4.9, 5.1, 1.2, sub, 17, color=K.GREY, floor=12)
            words(s, 0.72, 6.2, 5, 0.4, when, 13, color=K.NAVY, bold=True)
            small(K.GREY)
        elif st == "band":
            picture(s, pic, 0, 0, 13.333, 4.3)
            veil(s, 0, 0, 13.333, 4.3, [(0, 35), (100, 5)])
            if plan.get("brand_line"):
                words(s, 0.7, 0.5, 6, 0.4, plan["brand_line"], 13, bold=True)
            words(s, 0.7, 4.55, 9.5, 1.5, title, 44, color=K.NAVY, serif=True, floor=28)
            if sub:
                words(s, 0.72, 5.75, 9.0, 0.8, sub, 17, color=K.GREY, floor=12)
            small(K.GREY)
            words(s, 8.6, 6.7, 4.1, 0.4, when, 13, color=K.NAVY, bold=True, align=PP_ALIGN.RIGHT)
        else:  # card
            picture(s, pic, 0, 0, 13.333, 7.5)
            K.shape(s, MSO_SHAPE.RECTANGLE, 0.7, 0.9, 6.0, 5.7, fill=WHITE)
            K.shape(s, MSO_SHAPE.RECTANGLE, 0.7, 0.9, 6.0, 0.08, fill=K.BLUE)
            if plan.get("brand_line"):
                words(s, 1.15, 1.3, 5, 0.4, plan["brand_line"], 12, color=K.BLUE, bold=True)
            words(s, 1.15, 1.8, 5.1, 2.6, title, 40, color=K.NAVY, serif=True, anchor=MSO_ANCHOR.BOTTOM, floor=26)
            if sub:
                words(s, 1.17, 4.55, 5.0, 1.1, sub, 16, color=K.GREY, floor=12)
            words(s, 1.17, 5.85, 5, 0.4, when, 13, color=K.NAVY, bold=True)
            words(s, 1.17, 6.15, 5, 0.35, conf, 11, color=K.GREY)

    if not plan.get("template_cover", TEMPLATE_COVER):
        draw_cover(slides[0], plan["title"], plan.get("subtitle", ""))
    i = 1

    def section_list(s, x, y, w, lit, on_photo):
        """The running list of sections, the current one lit."""
        row = min(0.6, 4.4 / max(1, len(sections)))
        for k, (n, name, _) in enumerate(sections):
            yy = y + k * row
            on = k == lit
            if on:
                K.shape(s, MSO_SHAPE.RECTANGLE, x, yy + 0.08, 0.06, row - 0.16, fill=WHITE if on_photo else K.BLUE)
            col = WHITE if on_photo else (K.NAVY if on else K.GREY)
            words(s, x + 0.2, yy, 0.6, row, n, 15 if on else 13, color=col, bold=on, anchor=MSO_ANCHOR.MIDDLE,
                  alpha=None if on else (70 if on_photo else None))
            words(s, x + 0.75, yy, w - 0.75, row, name, 15 if on else 13, color=col, bold=on, anchor=MSO_ANCHOR.MIDDLE,
                  alpha=None if on else (70 if on_photo else None))

    def tracker_page(s, lit, d=None):
        """A dark page with 'Contents' running up the left side and the sections across the page as large serif
        numbers over a rule; on a divider the current section is lit, and its question and answer sit below."""
        clear(s)
        K.shape(s, MSO_SHAPE.RECTANGLE, 0, 0, 13.333, 7.5, fill=K.NAVY)
        K.shape(s, MSO_SHAPE.RECTANGLE, 0, 0, 1.55, 7.5, fill=WHITE)
        tb = words(s, -2.35, 3.2, 6.5, 1.1, plan.get("agenda_title", "Contents"), 60, color=K.NAVY, serif=True,
                   bold=True, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER, floor=40)
        tb.rotation = 270
        x0, x1 = 2.1, 12.85
        cw = (x1 - x0) / max(1, len(sections))
        for k, (n, name, ans) in enumerate(sections):
            x = x0 + k * cw
            on = k == lit
            words(s, x, 1.6, cw - 0.2, 1.0, n or str(k + 1), 44, color=(K.MID if on else WHITE), serif=True,
                  bold=on, alpha=None if (on or lit is None) else 45, floor=28)
            K.shape(s, MSO_SHAPE.RECTANGLE, x + 0.04, 2.75, cw - 0.3, 0.07 if on else 0.03,
                    fill=K.MID if on else WHITE)
            words(s, x, 2.95, cw - 0.25, 1.6, name, 16, color=WHITE, bold=on,
                  alpha=None if (on or lit is None) else 55, floor=11)
            if lit is None and ans:
                words(s, x, 4.15, cw - 0.3, 2.2, ans, 12, color=WHITE, alpha=70, floor=10)
        if d is not None:
            words(s, 2.1, 4.75, 4, 0.4, f"PART {sections[lit][0] or lit + 1}", 13, color=K.MID, bold=True)
            words(s, 2.1, 5.15, 10.6, 0.9, d.get("question") or sections[lit][1], 28, serif=True, floor=18)
            if sections[lit][2]:
                words(s, 2.1, 6.05, 10.6, 0.9, sections[lit][2], 16, alpha=85, floor=11)

    # ---- contents
    if plan.get("agenda", True) and dividers:
        s = slides[i]
        i += 1
        if contents_style == "tracker":
            tracker_page(s, None)
        else:
            clear(s)
            strip = ph(photos.get("strip") or photos.get("cover"))
            words(s, 0.6, 0.45, 8, 0.8, plan.get("agenda_title", "Contents"), 34, color=K.NAVY, serif=True)
            top, bottom = 1.55, (5.45 if strip else 6.85)
            row = (bottom - top) / max(1, len(sections))
            for k, (n, name, ans) in enumerate(sections):
                y = top + k * row
                K.shape(s, MSO_SHAPE.RECTANGLE, 0.6, y, 12.13, 0.015, fill=K.LGREY)
                words(s, 0.6, y + 0.08, 1.3, row - 0.12, n, 34 if row > 0.9 else 26, color=K.BLUE, serif=True, floor=18)
                words(s, 2.0, y + 0.16, 3.9, row - 0.2, name, 19, color=K.NAVY, bold=True, floor=12)
                if ans:
                    words(s, 6.1, y + 0.18, 6.6, row - 0.22, ans, 14, color=K.GREY, floor=11)
            if strip:
                picture(s, strip, 0, 5.75, 13.333, 1.75)

    def stats_box(s, x, y, w, stats):
        """Three big numbers in a dark box over the photo, each with its line."""
        h = 1.55
        K.shape(s, MSO_SHAPE.RECTANGLE, x, y, w, h, fill="000000")
        cw = w / len(stats)
        for j, (v, lab) in enumerate(stats):
            words(s, x + j * cw + 0.2, y + 0.12, cw - 0.3, 0.6, v, 26, bold=True, floor=16)
            words(s, x + j * cw + 0.2, y + 0.72, cw - 0.3, 0.75, lab, 12, alpha=85, floor=10)
            if j:
                K.shape(s, MSO_SHAPE.RECTANGLE, x + j * cw, y + 0.2, 0.01, h - 0.4, fill="7F7F7F")

    # ---- dividers
    for k, d in enumerate(dividers):
        s = slides[i]
        i += 1
        if divider_style == "tracker":
            tracker_page(s, k, d)
            continue
        clear(s)
        n, name, ans = sections[k]
        pic = ph(d.get("photo"))
        word = d.get("word") or name
        big = 110 if len(word) <= 12 else 80
        q = d.get("question") or name
        stats = d.get("stats")
        st = style if pic else "photo"
        if st == "photo":
            if pic:
                picture(s, pic, 0, 0, 13.333, 7.5)
                veil(s, 0, 0, 13.333, 7.5, [(0, 86), (55, 70), (100, 55)])
            else:
                K.shape(s, MSO_SHAPE.RECTANGLE, 0, 0, 13.333, 7.5, fill=K.NAVY)
            words(s, 0.45, 0.25, 12.4, 2.2, word, big, serif=True, alpha=38, floor=48)
            words(s, 0.72, 3.55, 4, 0.4, f"PART {n or k + 1}", 13, bold=True)
            words(s, 0.7, 3.95, 7.6, 1.3, q, 30, serif=True, floor=20)
            if ans:
                words(s, 0.72, 5.3, 7.4, 1.3, ans, 17, alpha=88, floor=12)
            if stats:
                stats_box(s, 6.9, 5.55, 6.0, stats)
            else:
                section_list(s, 9.3, 3.55, 3.6, k, True)
        elif st == "navy":
            K.shape(s, MSO_SHAPE.RECTANGLE, 0, 0, 13.333, 7.5, fill=K.NAVY)
            picture(s, pic, 5.6, 0, 7.733, 7.5)
            veil(s, 5.6, 0, 7.733, 7.5, [(0, 100), (30, 70), (65, 15), (100, 0)])
            words(s, 0.55, 0.3, 5.5, 2.0, n or str(k + 1), 110, color=K.MID, serif=True, floor=60)
            words(s, 0.72, 2.75, 4, 0.4, f"PART {n or k + 1}", 13, bold=True)
            words(s, 0.7, 3.15, 6.0, 1.6, q, 32, serif=True, floor=20)
            if ans:
                words(s, 0.72, 4.85, 5.8, 1.3, ans, 16, alpha=85, floor=12)
            if stats:
                stats_box(s, 0.7, 5.75, 6.2, stats)
        elif st == "chevron":
            picture(s, pic, 0, 0, 13.333, 7.5)
            veil(s, 0, 0, 13.333, 7.5, [(0, 25), (100, 25)])
            poly(s, [(1.0, -0.01), (7.6, -0.01), (11.4, 3.75), (7.6, 7.51), (1.0, 7.51), (4.8, 3.75)], K.NAVY, 62, "Arrow")
            words(s, 3.6, 1.7, 5.8, 0.4, f"PART {n or k + 1}", 14, bold=True, align=PP_ALIGN.CENTER)
            words(s, 3.0, 2.15, 7.0, 1.7, q, 34, serif=True, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER, floor=20)
            if ans:
                words(s, 3.6, 4.0, 5.8, 1.3, ans, 15, alpha=85, align=PP_ALIGN.CENTER, floor=11)
            if stats:
                stats_box(s, 3.4, 5.55, 6.5, stats)
        elif st == "diagonal":
            picture(s, pic, 0, 0, 13.333, 7.5)
            poly(s, [(0, 0), (7.0, 0), (5.0, 7.5), (0, 7.5)], K.BLUE, 92, "Panel")
            poly(s, [(7.25, 0), (7.7, 0), (5.7, 7.5), (5.25, 7.5)], K.MID, 70, "Stripe")
            words(s, 0.7, 2.2, 5.0, 0.8, f"/ PART {n or k + 1}", 30, bold=True, floor=18)
            words(s, 0.7, 3.05, 4.8, 1.5, q, 28, serif=True, floor=18)
            if ans:
                words(s, 0.72, 4.6, 4.3, 1.5, ans, 15, alpha=90, floor=11)
        elif st == "split":
            picture(s, pic, 6.2, 0, 7.133, 7.5)
            K.shape(s, MSO_SHAPE.RECTANGLE, 6.2, 0, 0.08, 7.5, fill=K.BLUE)
            words(s, 0.55, 0.3, 5.6, 2.0, n or str(k + 1), 120, color=K.PALE2, serif=True, floor=60)
            words(s, 0.72, 2.55, 4, 0.4, f"PART {n or k + 1}", 13, color=K.BLUE, bold=True)
            words(s, 0.7, 2.95, 5.2, 1.6, q, 30, color=K.NAVY, serif=True, floor=20)
            if ans:
                words(s, 0.72, 4.55, 5.1, 1.2, ans, 16, color=K.INK, floor=12)
            if len(sections) <= 3:                   # a longer list would crowd the white half
                section_list(s, 0.72, 5.75, 5.2, k, False)
        elif st == "band":
            picture(s, pic, 0, 0, 13.333, 4.3)
            veil(s, 0, 0, 13.333, 4.3, [(0, 70), (60, 35), (100, 15)])
            words(s, 0.45, 1.75, 12.4, 2.4, word, big, serif=True, alpha=85, floor=48)
            words(s, 0.72, 4.55, 4, 0.4, f"PART {n or k + 1}", 13, color=K.BLUE, bold=True)
            words(s, 0.7, 4.95, 8.0, 1.0, q, 28, color=K.NAVY, serif=True, floor=18)
            if ans:
                words(s, 0.72, 5.95, 8.0, 1.0, ans, 15, color=K.INK, floor=11)
            section_list(s, 9.4, 4.6, 3.5, k, False)
        else:  # card
            picture(s, pic, 0, 0, 13.333, 7.5)
            K.shape(s, MSO_SHAPE.RECTANGLE, 0.7, 0.9, 6.0, 5.7, fill=WHITE)
            K.shape(s, MSO_SHAPE.RECTANGLE, 0.7, 0.9, 6.0, 0.08, fill=K.BLUE)
            words(s, 1.1, 1.15, 5.2, 1.6, word, 60 if len(word) <= 10 else 44, color=K.PALE2, serif=True, floor=32)
            words(s, 1.17, 2.85, 4, 0.4, f"PART {n or k + 1}", 13, color=K.BLUE, bold=True)
            words(s, 1.15, 3.25, 5.1, 1.5, q, 28, color=K.NAVY, serif=True, floor=18)
            if ans:
                words(s, 1.17, 4.8, 5.0, 1.5, ans, 15, color=K.INK, floor=11)

    # ---- closing page: a thank-you page that mirrors the cover
    if plan.get("thank_you"):
        draw_cover(slides[i], plan.get("thank_you_text", "Thank you"), plan.get("contact", ""), closing=True)
        i += 1

    # ---- disclaimer: the big word on the left, a thin rule, the text in one column on the right
    if plan.get("disclaimer"):
        s = slides[i]
        clear(s)
        words(s, 0.6, 2.9, 3.9, 1.2, "Disclaimer", 40, color=K.NAVY, serif=True, anchor=MSO_ANCHOR.MIDDLE, floor=28)
        K.shape(s, MSO_SHAPE.RECTANGLE, 4.55, 1.0, 0.02, 5.5, fill=K.LGREY)
        K.text(s, 5.0, 1.0, 7.7, 5.5, [(p, 1, False) for p in plan["disclaimer"].split("\n") if p.strip()],
               pt=12, color=K.INK, anchor=MSO_ANCHOR.MIDDLE, floor=10)
    if plan.get("keep_logo", KEEP_LOGO):
        import copy as _copy
        import io as _io
        for k, s in enumerate(slides):
            if k == 0 and plan.get("template_cover", TEMPLATE_COVER):
                continue
            # the template's logo sits on the master or the layout; put a logo-sized picture back on top of the
            # drawn page, on a white plate so it reads on a dark photo. Large template art is left off: it would
            # clutter the photo.
            for sh in list(s.slide_layout.slide_master.shapes) + list(s.slide_layout.shapes):
                if sh.shape_type == 13 and sh.height < Inches(1.0) and sh.width < Inches(4.0):
                    part = sh.part
                    rid = sh._element.blipFill.blip.rEmbed
                    blob = part.related_part(rid).blob
                    pad = Inches(0.12)
                    plate = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, sh.left - pad, sh.top - pad // 2,
                                               sh.width + 2 * pad, sh.height + pad)
                    plate.fill.solid()
                    plate.fill.fore_color.rgb = K.rgb(WHITE)
                    plate.line.fill.background()
                    plate.shadow.inherit = False
                    plate.name = "Logo plate"
                    _, new_rid = s.part.get_or_add_image_part(_io.BytesIO(blob))
                    el = _copy.deepcopy(sh._element)
                    el.blipFill.blip.set(qn("r:embed"), new_rid)
                    s.shapes._spTree.append(el)
    prs.save(out)
    from rebrand import rebrand_pptx              # the frame pages are drawn without heavy boxes, so lighten is not run
    rebrand_pptx(out, brand)


def fill_one(item, base, work, brand, force):
    content = item["content"] if os.path.isabs(item["content"]) else os.path.join(base, item["content"])
    if not os.path.isfile(content):
        die(f"no content file {content} for slide '{item.get('name')}'")
    stem = f"{item['name']}__{item['template']}"
    pptx = os.path.join(work, stem + ".pptx")
    stamp = os.path.join(work, "_build", stem + ".stamp")
    key = digest(content, item["template"], item.get("tracker", ""), brand,
                 os.path.join(HERE, "..", "library", "templates", item["template"], "build.py"))
    if not force and os.path.isfile(pptx) and os.path.isfile(stamp) and open(stamp).read() == key:
        rep = os.path.splitext(pptx)[0] + "_report.json"
        return pptx, (json.load(open(rep, encoding="utf-8")) if os.path.isfile(rep) else {}), "kept"
    r = subprocess.run([sys.executable, os.path.join(HERE, "fill.py"), "--template", item["template"], "--content", content,
                        "--work", work, "--slide", item["name"], "--tracker", item.get("tracker", ""), "--brand", brand,
                        "--no-render"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode or not os.path.isfile(pptx):
        print(out[-2000:])
        die(f"slide '{item['name']}' ({item['template']}) did not build. Fix its content and run again.")
    rep = json.load(open(os.path.splitext(pptx)[0] + "_report.json", encoding="utf-8"))
    rep["fill_output"] = [ln for ln in out.splitlines() if ln.strip().startswith(("FIT", "UNKNOWN KEY"))]
    os.makedirs(os.path.dirname(stamp), exist_ok=True)
    open(stamp, "w").write(key)
    return pptx, rep, "built"


def copy_slide(deck, layouts, src_slide):
    lay = layouts.get(src_slide.slide_layout.name) or layouts.get("Title Only") or list(layouts.values())[0]
    new = deck.slides.add_slide(lay)
    for sh in list(new.shapes):
        sh._element.getparent().remove(sh._element)
    for sh in src_slide.shapes:
        el = copy.deepcopy(sh._element)
        # a picture keeps working only if its image is related to the new slide under the same id
        for blip in el.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}blip"):
            rid = blip.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
            if rid and rid in src_slide.part.rels:
                import io
                blob = src_slide.part.rels[rid]._target.blob       # add the image to this deck as its own part
                _, new_rid = new.part.get_or_add_image_part(io.BytesIO(blob))
                blip.set("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed", new_rid)
        new.shapes._spTree.insert_element_before(el, "p:extLst")
    return new


def assemble(order, out):
    from pptx import Presentation
    first = order[0]
    deck = Presentation(first[0])
    ids = deck.slides._sldIdLst
    for sid in list(ids)[first[1] + 1:] + list(ids)[:first[1]]:          # keep only the first slide asked for
        deck.part.drop_rel(sid.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"))
        ids.remove(sid)
    layouts = {l.name: l for l in deck.slide_layouts}
    cache = {}
    for path, idx in order[1:]:
        src = cache.setdefault(path, Presentation(path))
        s = src.slides[idx]
        copy_slide(deck, layouts, s)
    deck.save(out)
    return len(deck.slides)


def overview(pngs, out):
    from PIL import Image, ImageDraw
    if not pngs:
        return
    cols = 4
    w, h = 480, 270
    rows = (len(pngs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 16) + 16, rows * (h + 40) + 16), "white")
    d = ImageDraw.Draw(sheet)
    for i, p in enumerate(pngs):
        im = Image.open(p).convert("RGB")
        im.thumbnail((w, h))
        x, y = 16 + (i % cols) * (w + 16), 16 + (i // cols) * (h + 40)
        sheet.paste(im, (x, y + 24))
        d.rectangle([x, y + 24, x + im.width - 1, y + 24 + im.height - 1], outline=(200, 205, 212))
        d.text((x, y + 4), f"{i + 1}", fill=(20, 40, 80))
    sheet.save(out)


def chart_pages(plan, items, brand, out, base):
    """Chart slides: a chart made by presentation-charts, placed inside a designed slide. The chart's own title and
    source are dropped; the slide gets a message title, the section tracker, the chart on the left two thirds with
    numbered markers on the data, a panel of numbered points on the right, a so-what line and the source.
    Returns one list of faults per chart."""
    import re as _re
    import io as _io
    from pptx import Presentation
    from pptx.util import Inches, Emu, Pt
    from pptx.oxml.ns import qn
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    os.environ["PRESENTATION_SLIDES_BRAND"] = brand
    import build_slides as bs
    import kit as K
    bs.STRUCTURES["x_page"] = _noop
    spec = [dict(structure="x_page", title=it["title"], tracker=it.get("tracker", ""), source=it.get("source", ""),
                 no_source=not it.get("source")) for it in items]
    bs.build(bs.clean(spec), plan["title"], "", out)
    prs = Presentation(out)
    pages = list(prs.slides)[1:]
    allfaults = []
    for s, it in zip(pages, items):
        faults = []
        path = it["chart"] if os.path.isabs(it["chart"]) else os.path.join(base, it["chart"])
        if not os.path.isfile(path):
            die(f"no chart file {path}")
        src = Presentation(path)
        ss = src.slides[it.get("slide", 1) - 1]
        sh_h = Emu(src.slide_height).inches
        keep = []
        for sh in ss.shapes:
            if sh.is_placeholder or _re.match(r"gen_(title|subtitle|source)", sh.name or ""):
                continue
            top = Emu(sh.top).inches
            if sh.has_text_frame and sh.text_frame.text.strip() and (top < 1.25 or top > sh_h - 0.65):
                continue                                      # a title or source line the chart drew as plain text
            if getattr(sh, "has_chart", False) and sh.has_chart:
                faults.append("NATIVE CHART: this chart is a PowerPoint chart object, not drawn shapes; rebuild it "
                              "with presentation-charts")
                continue
            keep.append(sh)
        if not keep:
            die(f"chart file {path} has no chart shapes on slide {it.get('slide', 1)}")
        bx = min(sh.left for sh in keep)
        by = min(sh.top for sh in keep)
        bw = max(sh.left + sh.width for sh in keep) - bx
        bh = max(sh.top + sh.height for sh in keep) - by
        points = it.get("points", [])
        x0, y0 = 0.35, 1.35
        w = 8.25 if points else 12.6
        h = (6.05 if it.get("so_what") else 6.55) - y0
        f = min(Inches(w) / bw, Inches(h) / bh, 1.35)
        ox = Inches(x0) + (Inches(w) - bw * f) / 2
        oy = Inches(y0) + (Inches(h) - bh * f) / 2
        smallest = 99.0
        for sh in keep:
            el = copy.deepcopy(sh._element)
            xf = None
            for tag in ("p:spPr", "p:grpSpPr"):
                node = el.find(qn(tag))
                if node is not None and node.find(qn("a:xfrm")) is not None:
                    xf = node.find(qn("a:xfrm"))
            if xf is None and el.find(qn("p:xfrm")) is not None:
                xf = el.find(qn("p:xfrm"))
            if xf is None:
                continue
            off, ext = xf.find(qn("a:off")), xf.find(qn("a:ext"))
            off.set("x", str(int(ox + (sh.left - bx) * f)))
            off.set("y", str(int(oy + (sh.top - by) * f)))
            ext.set("cx", str(max(0, int(sh.width * f))))
            ext.set("cy", str(max(0, int(sh.height * f))))
            for node in el.iter(qn("a:rPr"), qn("a:defRPr"), qn("a:endParaRPr")):
                if node.get("sz"):
                    new = max(900, int(int(node.get("sz")) * f))   # never under 9 pt
                    smallest = min(smallest, int(node.get("sz")) * f / 100)
                    node.set("sz", str(new))
            for blip in el.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}blip"):
                rid = blip.get(qn("r:embed"))
                if rid and rid in ss.part.rels:
                    _, nr = s.part.get_or_add_image_part(_io.BytesIO(ss.part.rels[rid]._target.blob))
                    blip.set(qn("r:embed"), nr)
            s.shapes._spTree.insert_element_before(el, "p:extLst")
        # colour by meaning, not by habit: the category that carries the message is lit in the brand colour, the
        # rest stay a quiet grey, a loss can take the accent; every chart word takes the brand font
        lit = set(it.get("highlight", []))
        lit_col, rest_col, neg_col = K.BLUE, it.get("rest_colour", "B8C2CC"), K.RED
        for el in s.shapes._spTree.iterchildren():
            name = el.find(".//" + qn("p:cNvPr"))
            nm = name.get("name", "") if name is not None else ""
            m = _re.match(r"gen_seg_s(\d+)_(\d+)", nm)
            if m:
                cat = int(m.group(1))                    # presentation-charts names bars gen_seg_s<category>_<series>
                col = lit_col if (not lit or cat in lit) else rest_col
                if cat in set(it.get("accent", [])):     # a loss or a risk, named in the plan
                    col = neg_col
                for c in el.iter(qn("a:srgbClr")):
                    if c.getparent().tag == qn("a:solidFill") and c.getparent().getparent().tag == qn("p:spPr"):
                        c.set("val", col)
            for latin in el.iter(qn("a:latin")):
                latin.set("typeface", K.FONT)
            for rpr in el.iter(qn("a:rPr"), qn("a:defRPr")):
                if rpr.find(qn("a:latin")) is None:
                    lt = rpr.makeelement(qn("a:latin"), {"typeface": K.FONT})
                    fill = rpr.find(qn("a:solidFill"))
                    (fill.addnext(lt) if fill is not None else rpr.insert(0, lt))
        if smallest < 9:
            faults.append(f"SMALL LABELS: the chart had to shrink, so some labels were raised to 9 pt and may crowd. "
                          f"Give the chart fewer categories or no side panel")

        def disc(x, y, num, d=0.34):
            c = K.shape(s, MSO_SHAPE.OVAL, x, y, d, d, fill=K.NAVY, line="FFFFFF", lw=1.25)
            tf = c.text_frame
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            r = tf.paragraphs[0].add_run()
            r.text = str(num)
            r.font.size, r.font.bold, r.font.name = Pt(12), True, K.FONT
            r.font.color.rgb = K.rgb("FFFFFF")
            tf.paragraphs[0].alignment = PP_ALIGN.CENTER
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            return c

        # numbered markers on the data, where the plan says the point sits (per cent of the chart's width and height)
        for j, p in enumerate(points):
            if p.get("at"):
                px, py = p["at"]
                disc(Emu(int(ox + bw * f * px / 100)).inches - 0.17, Emu(int(oy + bh * f * py / 100)).inches - 0.17, j + 1)
        # the panel of points on the right
        if points:
            px0 = 8.95
            K.text(s, px0, 1.4, 3.95, 0.4, [(it.get("panel_title", "What the chart shows"), 1, True)], pt=14,
                   color=K.NAVY)
            K.shape(s, MSO_SHAPE.RECTANGLE, px0, 1.85, 3.95, 0.02, fill=K.BLUE)
            top, bottom = 2.05, (6.05 if it.get("so_what") else 6.55)
            row = (bottom - top) / len(points)
            for j, p in enumerate(points):
                y = top + j * row
                disc(px0, y + 0.04, j + 1)
                paras = [(p.get("lead", ""), 1, True)] if p.get("lead") else []
                paras.append((p.get("text", ""), 1, False))
                K.text(s, px0 + 0.48, y, 3.45, row - 0.1, paras, pt=13, color=K.INK, floor=11)
        if it.get("so_what"):
            K.shape(s, MSO_SHAPE.RECTANGLE, 0.35, 6.15, 12.6, 0.015, fill=K.LGREY)
            K.text(s, 0.35, 6.22, 12.6, 0.5, [("So what: " + it["so_what"], 1, False)], pt=13, color=K.NAVY, floor=11)
            r = s.shapes[-1].text_frame.paragraphs[0].runs
            if r:
                r[0].font.bold = True
        allfaults.append(faults)
    prs.save(out)
    if brand not in ("kaizenvest",):
        try:
            from rebrand import rebrand_pptx
            rebrand_pptx(out, brand)
        except KeyError:
            pass
    return allfaults


def frames_options(plan, dividers, brand, base, work):
    """One picture with the cover and the first divider in every frame style, A to D, for the user to pick."""
    from PIL import Image, ImageDraw, ImageFont
    rows = []
    for k, style in enumerate(FRAME_STYLES):
        p = dict(plan, frame_style=style, agenda=False, disclaimer=None)
        f = os.path.join(work, "_build", f"frames_{style}.pptx")
        os.makedirs(os.path.dirname(f), exist_ok=True)
        furniture(p, dividers[:1], brand, f, base)
        subprocess.run([sys.executable, os.path.join(HERE, "render_check.py"), "--pptx", f, "--dpi", "60"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
        d = os.path.splitext(f)[0] + "_png"
        pngs = sorted(os.path.join(d, x) for x in os.listdir(d))[:2] if os.path.isdir(d) else []
        rows.append((chr(65 + k), style, pngs))
    w, h, pad, head = 640, 360, 18, 44
    sheet = Image.new("RGB", (pad + 2 * (w + pad), pad + len(rows) * (h + head + pad) + 50), "white")
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 22)
    except Exception:
        font = ImageFont.load_default()
    names = {"photo": "Full photo with a dark wash", "navy": "Navy field, picture fading in from the right",
             "chevron": "Full photo with a see-through arrow", "diagonal": "Colour panel with a slanted edge over a photo",
             "split": "White half and photo half",
             "band": "Photo band over a white page", "card": "White card on a full photo"}
    for r, (letter, style, pngs) in enumerate(rows):
        y = pad + r * (h + head + pad)
        dr.text((pad, y + 8), f"{letter}   {names[style]}   (frame_style: {style})", fill=(11, 34, 57), font=font)
        for c, p in enumerate(pngs):
            im = Image.open(p).convert("RGB").resize((w, h))
            sheet.paste(im, (pad + c * (w + pad), y + head))
            dr.rectangle([pad + c * (w + pad), y + head, pad + c * (w + pad) + w - 1, y + head + h - 1], outline=(200, 205, 212))
    dr.text((pad, sheet.height - 40), "Left: cover. Right: a section opener. Pick a letter, or ask for a mix.",
            fill=(90, 95, 100), font=font)
    out = os.path.join(work, "frame_options.png")
    sheet.save(out)
    print("frame options", out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan")
    ap.add_argument("--brand", default="standard")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--example", action="store_true")
    ap.add_argument("--frames", action="store_true", help="only make frame_options.png: the cover and a divider in every frame style")
    a = ap.parse_args()
    if a.example:
        print(json.dumps(EXAMPLE, indent=1))
        return
    if not a.plan:
        ap.print_help()
        return
    plan_path = os.path.abspath(a.plan)
    plan = json.load(open(plan_path, encoding="utf-8-sig"))
    base = os.path.dirname(plan_path)
    out = os.path.abspath(plan.get("out") or os.path.join(base, "Deck.pptx"))
    work = os.path.dirname(out)
    os.makedirs(work, exist_ok=True)
    slides = plan["slides"]
    if a.frames:
        frames_options(plan, [s for s in slides if "divider" in s], a.brand, base, work)
        return

    # variety: the same form twice in a deck, or within three slides, reads as machine made
    used = [s["template"] for s in slides if "template" in s]
    warn = []
    for t in sorted(set(used)):
        if used.count(t) > 1:
            warn.append(f"REPEAT: form {t} is used {used.count(t)} times. Use another form for one of them.")
    for s in slides:
        if "template" in s and "name" not in s:
            die(f"a slide with template {s['template']} has no name")

    dividers = [s for s in slides if "divider" in s]
    furn = os.path.join(work, "_build", "furniture.pptx")
    os.makedirs(os.path.dirname(furn), exist_ok=True)
    furniture(plan, dividers, a.brand, furn, base)

    charts = [s for s in slides if "chart" in s]
    chartfile = os.path.join(work, "_build", "charts.pptx")
    chart_faults = chart_pages(plan, charts, a.brand, chartfile, base) if charts else []
    c_i = 0

    order = [(furn, 0)]
    report = []
    has_agenda = bool(plan.get("agenda", True) and dividers)
    d_i = 1 if has_agenda else 0
    n = 1
    for s in slides:
        if "divider" in s:
            if has_agenda and d_i == 1:                      # the contents page goes just before the first section
                n += 1
                order.append((furn, 1))
                report.append(dict(slide=n, kind="agenda", title="Contents", status="CLEAN"))
            d_i += 1
            n += 1
            order.append((furn, d_i))
            report.append(dict(slide=n, kind="divider", title=s["divider"], status="CLEAN"))
            continue
        n += 1
        if "chart" in s:                                     # a presentation-charts chart inside a designed slide
            c_i += 1
            order.append((chartfile, c_i))
            fl = chart_faults[c_i - 1]
            report.append(dict(slide=n, kind="chart", name=s.get("name") or os.path.basename(s["chart"]),
                               template="chart", how="built", status="CLEAN" if not fl else "NOT CLEAN", faults=fl))
            continue
        pptx, rep, how = fill_one(s, base, work, a.brand, a.force)
        order.append((pptx, 0))
        faults = rep.get("placeholders_left", []) + rep.get("text_under_11pt", []) + rep.get("fit_warnings", []) \
            + rep.get("fill_output", [])
        report.append(dict(slide=n, kind="form", name=s["name"], template=s["template"], pptx=pptx, how=how,
                           status="CLEAN" if not faults else "NOT CLEAN", faults=faults))
    if plan.get("thank_you"):
        d_i += 1
        n += 1
        order.append((furn, d_i))
        report.append(dict(slide=n, kind="closing", title="Thank you", status="CLEAN"))
    if plan.get("disclaimer"):
        n += 1
        order.append((furn, d_i + 1))
        report.append(dict(slide=n, kind="disclaimer", title="Disclaimer", status="CLEAN"))
    count = assemble(order, out)

    # picture of every slide, one PDF, and the overview sheet
    r = subprocess.run([sys.executable, os.path.join(HERE, "render_check.py"), "--pptx", out, "--dpi", "80"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    png_dir = os.path.splitext(out)[0] + "_png"
    pngs = sorted(os.path.join(png_dir, f) for f in os.listdir(png_dir)) if os.path.isdir(png_dir) else []
    overview(pngs, os.path.splitext(out)[0] + "_overview.png")
    from balance import faults as balance_faults     # too empty or too full reads as a pasted template
    for x in report:
        if x["kind"] in ("form", "chart") and x["slide"] <= len(pngs):
            bad, m = balance_faults(pngs[x["slide"] - 1])
            x["balance"] = {k: round(v, 2) for k, v in m.items()}
            if bad:
                x.setdefault("faults", []).extend(bad)
                x["status"] = "NOT CLEAN"
    json.dump(dict(deck=out, slides=report, warnings=warn), open(os.path.splitext(out)[0] + "_report.json", "w",
              encoding="utf-8"), indent=1, ensure_ascii=False)

    print(f"deck {out}: {count} slides")
    print(f"  1  cover        {plan['title']}")
    for x in report:
        line = f"  {x['slide']:<2} {x['kind']:<12} {x.get('name') or x['title']}"
        if x["kind"] in ("form", "chart"):
            line += f"  ({x['template']}, {x['how']})"
        print(line, " ", x["status"])
        for f in x.get("faults", [])[:6]:
            print("       ", f)
    for w in warn:
        print(w)
    if pngs:
        print("pdf", os.path.splitext(out)[0] + ".pdf")
        print("overview", os.path.splitext(out)[0] + "_overview.png")
    else:
        print("NO PICTURES: PowerPoint or LibreOffice did not render.", (r.stdout or "")[-300:], (r.stderr or "")[-300:])
    bad = [x for x in report if x["status"] != "CLEAN"]
    print("DECK CLEAN" if not bad and not warn else f"DECK NOT CLEAN: {len(bad)} slide(s) to fix" + (", plus repeats" if warn else ""))


if __name__ == "__main__":
    main()
