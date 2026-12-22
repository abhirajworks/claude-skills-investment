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


FRAME_STYLES = ("photo",)    # the photo fills the page; panels, boxes, washes and half-photo styles are retired
FRAME_FAULTS = []             # photo faults found while drawing the frame pages (under 4K, no plain area)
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
        print(f"note: frame_style '{style}' is retired (a panel, box or wash on the photo breaks the deck rules); "
              f"using 'photo'")
        style = "photo"
    conf = plan.get("confidential", "Strictly private and confidential")
    INKD = "1E1C1F"                                  # near-black for words on a light photo
    LEFT = K.L                                       # one left edge for cover, openers and content slides

    def plain_side(path):
        """(side, text colour, busyness) of a photo as the slide crops it: the side (left or right half, middle
        rows) with the fewest edges takes the words; white on a dark area, near-black on a light one."""
        try:
            from PIL import Image, ImageFilter, ImageStat
            im = Image.open(path).convert("L")
            iw, ih = im.size
            box_r = 13.333 / 7.5
            if iw / ih > box_r:
                cw = ih * box_r
                im = im.crop((int((iw - cw) / 2), 0, int((iw + cw) / 2), ih))
            else:
                chh = iw / box_r
                top = (ih - chh) * 0.3
                im = im.crop((0, int(top), iw, int(top + chh)))
            im = im.resize((480, 270))
            edges = im.filter(ImageFilter.FIND_EDGES)
            out = {}
            for side, (x0, x1) in (("left", (0, 260)), ("right", (220, 480))):
                reg = (x0, 60, x1, 250)
                busy = ImageStat.Stat(edges.crop(reg)).mean[0]
                light = ImageStat.Stat(im.crop(reg)).mean[0]
                out[side] = (busy, light)
            side = min(out, key=lambda k: out[k][0])
            busy, light = out[side]
            return side, (INKD if light > 150 else WHITE), busy
        except Exception:
            return "left", WHITE, 0.0

    def need_4k(path):
        """a cover, opener or closing photo must be 3840 px or more on its long edge (never upscaled)."""
        try:
            from PIL import Image
            w_, h_ = Image.open(path).size
        except Exception:
            return
        if max(w_, h_) < 3840:
            FRAME_FAULTS.append(f"PHOTO UNDER 4K: {os.path.basename(path)} is {w_} x {h_} px; use a photo of 3840 px "
                                f"or more on its long edge")

    def frame_text(s, pic, blocks):
        """the words of a frame page on the photo's plainest side. blocks: [(text, pt, bold, serif, height)]."""
        side, col, busy = plain_side(pic) if pic else ("left", WHITE, 0.0)
        if pic and busy > 22:
            FRAME_FAULTS.append(f"PHOTO BUSY: {os.path.basename(pic)} has no plain area for the words "
                                f"(edge level {busy:.0f}); choose a photo with an empty side")
        w = 6.4
        x = LEFT if side == "left" else 13.333 - LEFT - w
        al = PP_ALIGN.LEFT if side == "left" else PP_ALIGN.RIGHT
        total = sum(q[4] for q in blocks)
        y = max(1.4, (7.5 - total) / 2 + 0.4)
        for text, pt, bold, serif, h in blocks:
            if text:
                words(s, x, y, w, h, text, pt, color=col, bold=bold, serif=serif, floor=pt, align=al,
                      anchor=MSO_ANCHOR.TOP)
            y += h
        return col

    def draw_cover(s, title, sub, closing=False):
        """The cover, or the closing page that mirrors it: the photo fills the slide, sharp, with no wash and no box;
        the title, subtitle, then the name and date together, on the photo's plainest side."""
        clear(s)
        pic = ph("closing" if closing and photos.get("closing") else "cover")
        if pic:
            need_4k(pic)
            picture(s, pic, 0, 0, 13.333, 7.5)
        else:
            K.shape(s, MSO_SHAPE.RECTANGLE, 0, 0, 13.333, 7.5, fill="FFFFFF")
        name_date = " | ".join(x for x in (plan.get("brand_line"), when) if x) if not closing else ""
        col = WHITE if pic else INKD
        blocks = [(title, 44, True, True, 1.7), (sub, 18, False, False, 0.9), (name_date, 13, True, False, 0.45)]
        if not closing:
            blocks.append((conf, 11, False, False, 0.4))
        if pic:
            frame_text(s, pic, blocks)
        else:
            y = 2.3
            for text, pt, bold, serif, h in blocks:
                if text:
                    words(s, LEFT, y, 8.5, h, text, pt, color=col, bold=bold, serif=serif, floor=pt)
                y += h

    if not plan.get("template_cover", TEMPLATE_COVER):
        draw_cover(slides[0], plan["title"], plan.get("subtitle", ""))
    i = 1

    # ---- contents: a white page, the sections in rows (number, name, answer); no photo strip, no labels
    if plan.get("agenda", True) and dividers:
        s = slides[i]
        i += 1
        clear(s)
        words(s, LEFT, 0.45, 8, 0.8, plan.get("agenda_title", "Contents"), 32, color=K.NAVY, serif=True, floor=32)
        K.shape(s, MSO_SHAPE.RECTANGLE, LEFT, 1.25, 13.333 - 2 * LEFT, 0.012, fill=K.LGREY)
        top, bottom = 1.55, 6.85
        row = (bottom - top) / max(1, len(sections))
        for k, (n, name, ans) in enumerate(sections):
            y = top + k * row
            if k:
                K.shape(s, MSO_SHAPE.RECTANGLE, LEFT, y, 13.333 - 2 * LEFT, 0.01, fill=K.LGREY)
            pt_n = 30 if row > 0.9 else 24
            words(s, LEFT, y + 0.08, 1.3, row - 0.12, n, pt_n, color=K.NAVY, serif=True, floor=pt_n)
            words(s, LEFT + 1.45, y + 0.16, 3.9, row - 0.2, name, 18, color=K.NAVY, bold=True, floor=18)
            if ans:
                words(s, LEFT + 5.6, y + 0.18, 13.333 - 2 * LEFT - 5.6, row - 0.22, ans, 13, color=K.INK, floor=13)

    # ---- dividers: the photo fills the slide; the big section number, the question and the answer on its
    # plainest side; no PART label (the number says it), no box, no running list
    for k, d in enumerate(dividers):
        s = slides[i]
        i += 1
        clear(s)
        n, name, ans = sections[k]
        pic = ph(d.get("photo"))
        q = d.get("question") or name
        stats = d.get("stats")
        if pic:
            need_4k(pic)
            picture(s, pic, 0, 0, 13.333, 7.5)
        else:
            K.shape(s, MSO_SHAPE.RECTANGLE, 0, 0, 13.333, 7.5, fill="FFFFFF")
        blocks = [(n or str(k + 1), 96, False, True, 1.6), (q, 30, False, True, 1.3), (ans, 17, False, False, 1.2)]
        if stats:
            blocks.append(("   ".join(f"{v} {lab}" for v, lab in stats), 15, True, False, 0.6))
        if pic:
            frame_text(s, pic, blocks)
        else:
            y = 1.5
            for text, pt, bold, serif, h in blocks:
                if text:
                    words(s, LEFT, y, 8.5, h, text, pt, color=K.NAVY if serif else INKD, bold=bold, serif=serif, floor=pt)
                y += h

    # ---- closing page: a thank-you page that mirrors the cover
    if plan.get("thank_you"):
        draw_cover(slides[i], plan.get("thank_you_text", "Thank you"), plan.get("contact", ""), closing=True)
        i += 1

    # ---- disclaimer: the big word on the left, a thin rule, the text in one column on the right
    if plan.get("disclaimer"):
        s = slides[i]
        clear(s)
        words(s, K.L, 2.9, 3.9, 1.2, "Disclaimer", 40, color=K.NAVY, serif=True, anchor=MSO_ANCHOR.MIDDLE, floor=40)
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


def frame_forms():
    """Ids of the library forms that are a cover, a contents page, a divider or a closing page."""
    rows = json.load(open(os.path.join(HERE, "..", "library", "templates", "templates.json"), encoding="utf-8"))
    return {r["id"] for r in rows if r.get("frame")}


def page_faults(faults, slide=None, height=540.0):
    """The checker's lines that count on a bank page. slide: to know which words stand at the foot."""
    from fill import real_faults
    from geocheck import flatten, text_of
    low = [text_of(s["el"])[:30] for s in flatten(slide.shapes._spTree) if s["y"] > 0.88 * height] if slide is not None else ()
    return real_faults(faults, low)


def fill_all(items, base, work, brand, force):
    """fill_one for many slides, four at a time. The order stays."""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        return list(ex.map(lambda it: fill_one(it, base, work, brand, force), items))


def fill_one(item, base, work, brand, force):
    content = item["content"] if os.path.isabs(item["content"]) else os.path.join(base, item["content"])
    if not os.path.isfile(content):
        die(f"no content file {content} for slide '{item.get('name')}'")
    stem = f"{item['name']}__{item['template']}"
    pptx = os.path.join(work, stem + ".pptx")
    stamp = os.path.join(work, "_build", stem + ".stamp")
    from fill import folder
    key = digest(content, item["template"], item.get("tracker", ""), brand, os.path.join(folder(item["template"]), "build.py"))
    lg = os.path.join(work, "logos", "logos.json")                      # new logos on file mean the slide is built again
    key += digest(lg) if os.path.isfile(lg) else ""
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
    P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
    bg = src_slide._element.find(f"{P}cSld/{P}bg")                       # a page colour of its own comes along
    if bg is not None:
        c = new._element.find(f"{P}cSld")
        for o in c.findall(f"{P}bg"):
            c.remove(o)
        c.insert(0, copy.deepcopy(bg))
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


def assemble(order, out, base=None):
    """base: the file that gives the deck its template. A library cover brings no brand template of its own, so the deck then starts
    from the brand's file and the cover is copied in like any other slide."""
    from pptx import Presentation
    first = order[0]
    if base and os.path.abspath(base) != os.path.abspath(first[0]):
        deck = Presentation(base)
        layouts, old = {l.name: l for l in deck.slide_layouts}, list(deck.slides._sldIdLst)
        cache = {}
        for path, idx in order:
            src = cache.setdefault(path, Presentation(path))
            copy_slide(deck, layouts, src.slides[idx])
        for sid in old:
            deck.part.drop_rel(sid.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"))
            deck.slides._sldIdLst.remove(sid)
        deck.save(out)
        return len(deck.slides)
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


def page_numbers(path, kinds):
    """Style decks: the number on each content page is the slide's own place in the deck."""
    from pptx import Presentation
    from pptx.oxml.ns import qn
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
    prs = Presentation(path)
    for i, (s, kind) in enumerate(zip(prs.slides, kinds), 1):
        if kind not in ("form", "chart", "page"):
            continue
        got = [sh for sh in s.shapes if sh.name == "Page number" and sh.has_text_frame and sh.text_frame.text.strip()]
        for sh in got:
            r = sh.text_frame.paragraphs[0].runs
            r[0].text = str(i)
        if not got and not any(f.get("type") == "slidenum" for f in s._element.iter(qn("a:fld"))):
            tb = s.shapes.add_textbox(Inches(12.70), Inches(7.12), Inches(.45), Inches(.2))
            tb.name = "Page number"
            tf = tb.text_frame
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            tf.paragraphs[0].alignment = 3                                      # right
            r = tb.text_frame.paragraphs[0].add_run()
            r.text, r.font.size = str(i), Pt(9)
            r.font.color.rgb = RGBColor.from_string("6B7280")
    prs.save(path)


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


def gen_dir():
    """presentation-charts/scripts/gen next to this skill (installed side by side), or PRESENTATION_CHARTS_GEN."""
    for p in (os.environ.get("PRESENTATION_CHARTS_GEN", ""),
              os.path.join(os.path.dirname(os.path.dirname(HERE)), "presentation-charts", "scripts", "gen")):
        if p and os.path.isfile(os.path.join(p, "extra_make.py")):
            return p
    die("presentation-charts is not installed next to presentation-slides; set PRESENTATION_CHARTS_GEN")


def brand_hex(brand):
    """main, accent, dark of the brand (its brand.json)."""
    from geocheck import brand_colours
    b = brand_colours(brand) or dict(main="1F4E79", accent="C8402F", dark="0A1A29")
    return b


def native_chart(s, it, brand, base, work, band):
    """Draw one chart form for this slide: extra_make.py draws it into the band (inches), in the brand's colours,
    and its shapes are copied onto the page one to one. Returns (left edge of a full-height side panel or None,
    faults)."""
    import io as _io
    from pptx import Presentation
    from pptx.oxml.ns import qn
    from pptx.util import Emu, Inches
    sp = it["spec"]
    if isinstance(sp, str):
        sp = sp if os.path.isabs(sp) else os.path.join(base, sp)
        if not os.path.isfile(sp):
            die(f"no chart spec {sp}")
        sp = json.load(open(sp, encoding="utf-8-sig"))
    if isinstance(sp, dict):
        sp = dict(sp)
        sp.pop("bleed", None)                         # a deck page has its title: no form covers the whole slide
        spec_path = os.path.join(work, "_build", f"spec_{it.get('name', 'chart')}.json")
        os.makedirs(os.path.dirname(spec_path), exist_ok=True)
        json.dump(sp, open(spec_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    outp = os.path.join(work, "_build", f"chart_{it.get('name', 'chart')}.pptx")
    os.makedirs(os.path.dirname(outp), exist_ok=True)
    b = brand_hex(brand)
    r = subprocess.run([sys.executable, os.path.join(gen_dir(), "extra_make.py"), spec_path, "--out", outp,
                        "--box", ",".join(str(v) for v in band), "--brand-colors", f"{b['main']},{b['accent']},{b['dark']}"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not os.path.isfile(outp):
        print((r.stdout or "")[-1500:], (r.stderr or "")[-1500:])
        die(f"chart '{it.get('name')}' did not draw from its spec {spec_path}")
    src = Presentation(outp)
    ss = src.slides[0]
    SW = src.slide_width
    panel_l = None
    for sh in ss.shapes:
        if sh.is_placeholder or not (sh.name or "").startswith("gen_"):
            continue                                  # the chart page's own title, subtitle and source give way
        if sh.height > src.slide_height * 0.8 and sh.left + sh.width >= SW * 0.97:
            panel_l = Emu(sh.left).inches if panel_l is None else min(panel_l, Emu(sh.left).inches)
        el = copy.deepcopy(sh._element)
        for blip in el.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}blip"):
            rid = blip.get(qn("r:embed"))
            if rid and rid in ss.part.rels:
                _, nr = s.part.get_or_add_image_part(_io.BytesIO(ss.part.rels[rid]._target.blob))
                blip.set(qn("r:embed"), nr)
        s.shapes._spTree.insert_element_before(el, "p:extLst")
    if panel_l is not None:                           # the title and tracker stop before the panel
        for shp in s.shapes:
            if not (shp.name or "").startswith("gen_") and shp.top < Inches(1.2) and shp.left < Inches(panel_l)                     and shp.left + shp.width > Inches(panel_l - 0.25):
                shp.width = Inches(panel_l - 0.25) - shp.left
    return panel_l, []


def lighten_panels(path):
    """No coloured panels or takeaway boxes on content slides (never-rules 13): a chart page's own panel, banner
    or statement box (5% of the slide or more, any fill that is not white) loses its fill and gets one thin grey rule
    along its top; the words on it turn dark, its rules and small icons grey. Bars, marks and every other shape stay
    exactly as drawn."""
    import re as _re
    from pptx import Presentation
    from pptx.oxml.ns import qn
    from pptx.util import Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_CONNECTOR
    from lxml import etree
    sys.path.insert(0, gen_dir())
    import chart_style as CS
    prs = Presentation(path)
    area = prs.slide_width * prs.slide_height
    for s in prs.slides:
        panels = []
        for sh in list(s.shapes):
            if not _re.match(r"gen_(fill|seg)_(panel|side|navy|kpanel|field|statement|banner|takeaway|sowhat|insight|"
                             r"bigchev|chevpanel|footer|takeway)(_\d+)?$", sh.name or "") or sh.width * sh.height < 0.05 * area:
                continue
            spPr = sh._element.spPr
            c = spPr.find(qn("a:solidFill") + "/" + qn("a:srgbClr"))
            if c is None:
                c = spPr.find(qn("a:gradFill") + "//" + qn("a:srgbClr"))
            if c is None or c.get("val").upper() in ("FFFFFF",):
                continue
            for tag in ("a:solidFill", "a:gradFill"):
                for old in spPr.findall(qn(tag)):
                    spPr.remove(old)
            geom = spPr.find(qn("a:prstGeom"))
            if geom is None:
                geom = spPr.find(qn("a:custGeom"))
            geom.addnext(etree.Element(qn("a:noFill")))
            ln = spPr.find(qn("a:ln"))
            if ln is not None:
                spPr.remove(ln)
            ln = etree.SubElement(spPr, qn("a:ln"))
            etree.SubElement(ln, qn("a:noFill"))
            r = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, sh.left, sh.top, sh.left + sh.width, sh.top)
            r.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
            r.line.width = Pt(0.75)
            r.name = "gen_line_prule"
            panels.append(sh)
        for p_ in panels:
            for sh in s.shapes:
                if sh is p_ or not (sh.name or "").startswith("gen_") or sh.name == "gen_line_prule":
                    continue
                cx, cy = sh.left + sh.width / 2, sh.top + sh.height / 2
                if not (p_.left <= cx <= p_.left + p_.width and p_.top <= cy <= p_.top + p_.height):
                    continue
                small = sh.width * sh.height < 0.02 * area
                for c in sh._element.iter(qn("a:srgbClr")):
                    holder = c.getparent().getparent().tag
                    if holder == qn("a:rPr"):                        # words drawn for the coloured panel
                        if CS.lum(c.get("val")) > 0.18:
                            c.set("val", "1E1C1F")
                    elif (holder == qn("a:ln") or small) and CS.lum(c.get("val")) > 0.6:
                        c.set("val", "595959")                      # its pale rules and small icons
    prs.save(path)


TITLE_TOP, TITLE_H, RULE_GAP = 0.28, 0.86, 0.05      # one title height on every content slide, a rule under it


def house_rules(path, kinds):
    """The deck-wide rules on the assembled file, slide by slide (kinds: 'cover', 'agenda', 'divider', 'form',
    'chart', 'closing', 'disclaimer' per slide):
    - every content slide's title sits at one height and one left edge, with one thin rule under it (no shadow);
    - no letter spacing anywhere; 'Rs' and currency signs stay with their numbers (a non-breaking space);
    - the source line sits on the page number's baseline, and a shape that would cover the page number stops
      above it."""
    import re as _re
    from pptx import Presentation
    from pptx.util import Inches, Emu
    from pptx.oxml.ns import qn
    from pptx.enum.shapes import MSO_SHAPE
    import kit as K
    prs = Presentation(path)
    for s, kind in zip(prs.slides, kinds):
        for r in s._element.iter(qn("a:rPr"), qn("a:defRPr"), qn("a:endParaRPr")):
            if r.get("spc"):
                del r.attrib["spc"]
        for t in s._element.iter(qn("a:t")):
            if t.text and _re.search(r"(Rs\.?|US\$|\$|€|£|₹) (?=\d)", t.text):
                t.text = _re.sub(r"(Rs\.?|US\$|\$|€|£|₹) (?=\d)", "\\1\u00a0", t.text)
        if kind not in ("form", "chart"):
            continue
        title = next((sh for sh in s.shapes if sh.is_placeholder and sh.placeholder_format.type == 1), None)
        if title is not None:
            right = title.left + title.width
            title.left, title.top, title.height = Inches(K.L), Inches(TITLE_TOP), Inches(TITLE_H)
            title.width = max(Inches(4), right - Inches(K.L))
            ry = Inches(TITLE_TOP + TITLE_H + RULE_GAP)
            for sh in list(s.shapes):                 # one title rule only: any other thin rule at that height goes
                if sh.is_placeholder or (sh.name or "") == "Title rule":
                    continue
                thin = sh.height <= Inches(0.04) and sh.width >= prs.slide_width * 0.4
                if thin and abs(sh.top - ry) <= Inches(0.3):
                    sh._element.getparent().remove(sh._element)
            for sh in [x for x in s.shapes if (x.name or "") == "Title rule"][1:]:
                sh._element.getparent().remove(sh._element)
            old = [x for x in s.shapes if (x.name or "") == "Title rule"]
            if old:                                   # the rule runs the full content width
                old[0].left, old[0].top, old[0].width = Inches(K.L), ry, prs.slide_width - 2 * Inches(K.L)
            if not old:
                ln = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(K.L), ry,
                                        prs.slide_width - 2 * Inches(K.L), Inches(0.012))
                ln.fill.solid()
                ln.fill.fore_color.rgb = K.rgb(K.LGREY)
                ln.line.fill.background()
                ln.shadow.inherit = False
                ln.name = "Title rule"
        num = next((sh for sh in s.shapes if sh.is_placeholder and sh.placeholder_format.type == 13), None)
        if num is None:
            for sh in s.slide_layout.placeholders:
                if sh.placeholder_format.type == 13:
                    num = sh
        if num is not None and num.top is not None:
            for sh in s.shapes:                       # the source line on the page number's baseline
                if sh.has_text_frame and sh.text_frame.text.strip().lower().startswith("source"):
                    sh.top, sh.height = num.top, num.height
            for sh in s.shapes:                       # nothing covers the page number
                if sh is num or sh.is_placeholder or not (sh.name or "").startswith(("gen_", "Photo")):
                    continue
                if sh.left < num.left + num.width and sh.left + sh.width > num.left and sh.top < num.top + num.height \
                        and sh.top + sh.height > num.top:
                    if sh.top < num.top:                 # a panel running down past it stops above it
                        sh.height = max(Emu(0), num.top - Inches(0.04) - sh.top)
                    else:                                # a line or mark inside its strip moves up above it
                        sh.top = num.top - Inches(0.04) - sh.height
    prs.save(path)


def chart_pages(plan, items, brand, out, base):
    """Chart slides: a chart page made by presentation-charts (a chart form copied from a consulting or bank deck,
    or a gallery chart) placed on the brand template at full size, as the designed page it already is. Its own
    title, subtitle and source are replaced by the deck's message title, tracker and source line; its chart,
    headings, notes and insight panels are kept as drawn. A part that runs the full height of the page (an insight
    panel) is trimmed to the content band so it stays clear of the template title and logo.
    Returns one list of faults per chart."""
    import re as _re
    import io as _io
    from pptx import Presentation
    from pptx.util import Inches, Emu, Pt
    from pptx.oxml.ns import qn
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import PP_ALIGN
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
        tmpl = [el for el in s.shapes._spTree.iterchildren()
                if el.tag in (qn("p:sp"), qn("p:pic"), qn("p:grpSp"), qn("p:graphicFrame"), qn("p:cxnSp"))]
        y1n = 6.35 if it.get("so_what") else 6.78
        if it.get("spec"):
            # drawn for this slide: the form is drawn by presentation-charts straight into the content band, on the
            # one type scale and bar rule, in the brand's colours, so nothing is scaled, slimmed or moved here
            panel_l, nf = native_chart(s, it, brand, base, os.path.dirname(os.path.dirname(out)), (0.29, 1.22, 13.12, y1n))
            faults += nf
            slimmed, band_r = [], Inches((panel_l - 0.3) if panel_l is not None else 13.12)
        else:
            path = it["chart"] if os.path.isabs(it["chart"]) else os.path.join(base, it["chart"])
            print(f"USE A SPEC: chart page '{os.path.basename(path)}' is an old \"chart\" entry, so it is a scaled "
                  f"copy that cannot pass the check; give this page a \"spec\" entry (the form's data) instead and "
                  f"it is drawn for this slide")
            if not os.path.isfile(path):
                die(f"no chart file {path}")
            src = Presentation(path)
            ss = src.slides[it.get("slide", 1) - 1]
            SW, SH = src.slide_width, src.slide_height
            keep = []
            has_head = any(_re.match(r"gen_text_(head|heading)", sh.name or "") for sh in ss.shapes)
            for sh in ss.shapes:
                nm = sh.name or ""
                if nm.startswith("gen_subtitle") and not has_head and sh.has_text_frame and sh.text_frame.text.strip():
                    keep.append(sh)                              # the unit line: "Share price, $" is information
                    continue
                if sh.is_placeholder or _re.match(r"gen_(title|subtitle|source)\b", nm):
                    continue
                top = Emu(sh.top).inches
                if sh.has_text_frame and sh.text_frame.text.strip().lower().startswith("source") and \
                        top > Emu(SH).inches - 0.8:
                    continue                                      # the chart's own source line: the slide has one
                if getattr(sh, "has_chart", False) and sh.has_chart:
                    faults.append("NATIVE CHART: a PowerPoint chart object, not drawn shapes; rebuild it with "
                                  "presentation-charts")
                    continue
                keep.append(sh)
            if it.get("no_legend"):                              # one series needs no legend
                keep = [sh for sh in keep if "_leg" not in (sh.name or "")]
            if not keep:
                die(f"chart file {path} has no chart shapes on slide {it.get('slide', 1)}")

            def bleed(sh):                                       # runs (almost) the full height of the page
                return sh.height > SH * 0.8
            # a full-height panel at the right edge (an insight panel) keeps its own layout: it bleeds to the right, top and
            # bottom edges of the slide as on the page it was copied from, its text keeps its place and size, and the
            # title stops before it. The rest of the chart is scaled into the content band to the panel's left.
            side = [sh for sh in keep if bleed(sh) and sh.left + sh.width >= SW * 0.97]
            panel_x = min(sh.left for sh in side) if side else None

            def inside(sh):
                return panel_x is not None and not bleed(sh) and sh.left >= panel_x - Inches(0.05)
            body = [sh for sh in keep if not bleed(sh) and not inside(sh)] or keep
            bx = min(sh.left for sh in body)
            bx1 = max(sh.left + sh.width for sh in body)
            by = min(sh.top for sh in body)
            by1 = max(sh.top + sh.height for sh in body)
            bw, bh = bx1 - bx, by1 - by
            # the content band of the template: under the title line, over the source line
            PW = Emu(prs.slide_width).inches
            x0, x1 = 0.29, 13.12
            panel_l = None
            if panel_x is not None:
                panel_l = PW - Emu(SW - panel_x).inches          # the panel keeps its width, flush to the right edge
                x1 = panel_l - 0.3
            y0 = 1.22
            y1 = 6.35 if it.get("so_what") else 6.78
            # width sets the scale; the height may stretch a little more, so a wide chart form also fills the band
            # (bars and lines stretch well; text keeps the width scale)
            f = min(Inches(x1 - x0) / bw, Inches(y1 - y0) / bh / 0.85, 1.15)
            subs = [sh for sh in body if (sh.name or "").startswith("gen_subtitle")]
            if subs and f < 0.9:                                  # the unit line would make the chart shrink: leave it out
                keep = [sh for sh in keep if sh not in subs]
                body = [sh for sh in body if sh not in subs] or keep
                bx = min(sh.left for sh in body)
                bx1 = max(sh.left + sh.width for sh in body)
                by = min(sh.top for sh in body)
                by1 = max(sh.top + sh.height for sh in body)
                bw, bh = bx1 - bx, by1 - by
                f = min(Inches(x1 - x0) / bw, Inches(y1 - y0) / bh / 0.85, 1.15)
            fy = min(Inches(y1 - y0) / bh, f * 1.35)
            if abs(f - 1) > 0.10 or abs(fy - 1) > 0.10:
                faults.append(f"SCALED COPY: this chart was drawn for another box and is scaled by {f:.2f} x {fy:.2f}; "
                              f"give its spec (\"spec\": \"chart.json\") so it is drawn for this slide")
            ox = Inches(x0) + (Inches(x1 - x0) - bw * f) / 2
            # a chart shorter than the band sits a little below the title, not against it, so the spare room is shared
            oy = Inches(y0) + max(0, Inches(y1 - y0) - bh * fy) * 0.4
            if panel_l is not None:                              # the title and tracker stop before the panel
                for shp in s.shapes:
                    if shp.left < Inches(panel_l) and shp.left + shp.width > Inches(panel_l - 0.25) and shp.top < Inches(1.2):
                        shp.width = Inches(panel_l - 0.25) - shp.left
            smallest = 99.0
            for sh in keep:
                if (sh.name or "").startswith("gen_subtitle"):
                    # the unit line, drawn as plain 12 pt grey text: a copy of the chart's placeholder would take the
                    # template's bulleted body style and print at 24 pt
                    ux = Emu(int(ox + (sh.left - bx) * f)).inches
                    uy = Emu(int(oy + (sh.top - by) * fy)).inches
                    uw = min(Emu(int(sh.width * f)).inches, Emu(int(band_r_ if False else Inches(x1))).inches - ux)
                    K.text(s, ux, uy, max(1.0, uw), 0.3, [(sh.text_frame.text.strip(), 1, False)], pt=12, color=K.GREY,
                           floor=10)
                    s.shapes[-1].name = "gen_text_unit"
                    continue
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
                if sh in side:                                    # the panel: flush right, full height
                    off.set("x", str(int(Inches(panel_l))))
                    off.set("y", "0")
                    ext.set("cx", str(int(Inches(PW - panel_l))))
                    ext.set("cy", str(int(prs.slide_height - Inches(0.5))))   # the footer strip stays free
                elif inside(sh):                                  # panel text and rules: same place and size in the panel
                    off.set("x", str(int(Inches(panel_l) + (sh.left - panel_x))))
                    off.set("y", str(int(sh.top * prs.slide_height / SH)))
                    s.shapes._spTree.insert_element_before(el, "p:extLst")
                    continue
                elif bleed(sh):                                   # another full-height part: trimmed to the band
                    off.set("x", str(int(ox + (sh.left - bx) * f)))
                    ext.set("cx", str(max(0, int(sh.width * f))))
                    off.set("y", str(int(Inches(y0 - 0.05))))
                    ext.set("cy", str(int(Inches(y1 - y0 + 0.1))))
                else:
                    off.set("x", str(int(ox + (sh.left - bx) * f)))
                    ext.set("cx", str(max(0, int(sh.width * f))))
                    off.set("y", str(int(oy + (sh.top - by) * fy)))
                    ext.set("cy", str(max(0, int(sh.height * fy))))
                for node in el.iter(qn("a:rPr"), qn("a:defRPr"), qn("a:endParaRPr")):
                    if node.get("sz"):
                        smallest = min(smallest, int(node.get("sz")) * f / 100)
                        node.set("sz", str(max(800, int(int(node.get("sz")) * f))))
                for blip in el.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}blip"):
                    rid = blip.get(qn("r:embed"))
                    if rid and rid in ss.part.rels:
                        _, nr = s.part.get_or_add_image_part(_io.BytesIO(ss.part.rels[rid]._target.blob))
                        blip.set(qn("r:embed"), nr)
                s.shapes._spTree.insert_element_before(el, "p:extLst")
            placed = []
            tset2 = set(id(e) for e in tmpl)
            for el in [e for e in s.shapes._spTree.iterchildren()
                       if id(e) not in tset2 and e.tag in (qn("p:sp"), qn("p:grpSp"), qn("p:cxnSp"))]:
                o_, e_ = el.find(".//" + qn("a:off")), el.find(".//" + qn("a:ext"))
                if o_ is None or e_ is None or int(e_.get("cy")) >= Inches(5):
                    continue
                txt = "".join(t_.text or "" for t_ in el.iter(qn("a:t"))).strip()
                placed.append((int(o_.get("y")), int(o_.get("y")) + int(e_.get("cy")), bool(txt), el, o_))
            if placed:
                placed.sort(key=lambda q: q[0])
                reach, best = placed[0][1], None
                for i, q in enumerate(placed[1:], 1):
                    gap = q[0] - reach
                    if gap > Inches(0.8) and all(r[2] or (r[1] - r[0]) < Inches(0.3) for r in placed[i:]):
                        best = (gap, q[0])
                        break
                    reach = max(reach, q[1])
                if best:
                    shift = best[0] - Inches(0.25)
                    for q in placed:
                        if q[0] >= best[1]:
                            q[4].set("y", str(q[0] - int(shift)))
                    for q in placed:                              # share the freed room above and below the chart
                        q[4].set("y", str(int(q[4].get("y")) + int(shift * 0.45)))
            lim = Inches(y0 - 0.05)
            tset = set(id(e) for e in tmpl)
            for el in list(s.shapes._spTree.iterchildren()):
                if id(el) in tset or el.tag not in (qn("p:sp"), qn("p:grpSp"), qn("p:cxnSp"), qn("p:graphicFrame")):
                    continue
                o_ = el.find(".//" + qn("a:off"))
                if o_ is not None and int(o_.get("y")) < lim:
                    nm = (el.find(".//" + qn("p:cNvPr")).get("name", "") if el.find(".//" + qn("p:cNvPr")) is not None else "")
                    if panel_l is not None and int(o_.get("x")) >= Inches(panel_l):
                        continue                                  # the panel and its text may run to the top edge
                    faults.append(f"OVER TITLE: '{nm}' starts above the title line; moved down")
                    o_.set("y", str(int(lim)))
            if smallest < 8 and f < 0.9:
                faults.append("SMALL LABELS: the chart had to shrink, so some labels were raised to 8 pt and may crowd. "
                              "Give the chart fewer categories")
            # ---- slim bars, strictly. Consulting chart pages use bars of at most 45% of their slot (0.2 to 0.75 in).
            # Only an upright bar series is slimmed: plain rectangles with no text, three or more columns of one width
            # (within 10%) with gaps between them. Bars that touch, differ in width, run sideways, form ranges or carry a
            # label wider than the new width are left as drawn. Only the geometry changes; fills and lines stay.
            cap_in = it.get("bar_max_in", 0.75)
            band_r = Inches((panel_l - 0.3) if panel_l is not None else 13.12)

            def _rect_bar(el):
                cn = el.find(".//" + qn("p:cNvPr"))
                nm = cn.get("name", "") if cn is not None else ""
                if el.tag != qn("p:sp") or not _re.match(r"gen_(seg|fill)_", nm) or \
                        _re.search(r"panel|leg|bg|back|badge|icon|brk|funnel|tri|cross|note|box|card|tag|plate", nm):
                    return None
                pg = el.find(".//" + qn("a:prstGeom"))
                if pg is None or pg.get("prst") != "rect":
                    return None
                if "".join(t_.text or "" for t_ in el.iter(qn("a:t"))).strip():
                    return None
                off, ext = el.find(".//" + qn("a:off")), el.find(".//" + qn("a:ext"))
                if off is None or ext is None:
                    return None
                x, y, w, h = int(off.get("x")), int(off.get("y")), int(ext.get("cx")), int(ext.get("cy"))
                if w <= 0 or (panel_l is not None and x >= Inches(panel_l)):
                    return None
                return dict(el=el, off=off, ext=ext, x=x, y=y, w=w, h=h)
            rects = [r for r in (_rect_bar(e) for e in list(s.shapes._spTree.iterchildren())) if r]
            columns = {}
            for r in rects:
                columns.setdefault((round(r["x"] / 9144), round(r["w"] / 9144)), []).append(r)
            # touching columns of one width (a clustered chart) merge into one unit, so the cluster is slimmed as a whole
            by_x = sorted(((k[0] * 9144, k[1] * 9144, v) for k, v in columns.items()), key=lambda q: q[0])
            units = []
            for c in by_x:
                if units:
                    u = units[-1]
                    last = u["members"][-1]
                    if abs(c[1] - last[1]) <= 0.1 * last[1] and 0 <= c[0] - (last[0] + last[1]) < 0.06 * last[1]:
                        u["members"].append(c)
                        continue
                units.append({"members": [c]})
            cols_ = []
            for u in units:
                m = u["members"]
                x_ = m[0][0]
                w_ = m[-1][0] + m[-1][1] - x_
                parts_ = [p for c in m for p in c[2]]
                for p in parts_:
                    p["unit_x"], p["unit_w"] = x_, w_
                cols_.append((x_, w_, parts_))
            cols_.sort(key=lambda q: q[1])
            clusters, cur = [], []
            for c in cols_:                                       # columns of one width, within 10%
                if cur and c[1] > cur[0][1] * 1.10:
                    clusters.append(cur)
                    cur = []
                cur.append(c)
            if cur:
                clusters.append(cur)
            texts = []
            for el in s.shapes._spTree.iterchildren():
                if "".join(t_.text or "" for t_ in el.iter(qn("a:t"))).strip():
                    o_, e_ = el.find(".//" + qn("a:off")), el.find(".//" + qn("a:ext"))
                    if o_ is not None and e_ is not None:
                        texts.append((int(o_.get("x")), int(o_.get("y")), int(e_.get("cx")), int(e_.get("cy"))))
            slimmed = []
            for cl in clusters:
                cl.sort(key=lambda q: q[0])
                if len(cl) < 2:
                    continue
                centres = [x + w / 2 for x, w, _ in cl]
                pitches = sorted(b - a_ for a_, b in zip(centres, centres[1:]))
                pitch = pitches[len(pitches) // 2]
                if pitch <= 0:
                    continue
                gaps = [cl[i + 1][0] - (cl[i][0] + cl[i][1]) for i in range(len(cl) - 1)]
                if min(gaps) < 0.03 * pitch:                      # bars that touch: a cost curve, a mekko
                    continue
                if max(abs(p - pitch) for p in pitches) > 0.25 * pitch:   # not an even series
                    continue
                if max(sum(p["h"] for p in parts) for _, _, parts in cl) < cl[0][1]:   # not upright
                    continue
                w0 = max(w for _, w, _ in cl)
                if w0 <= pitch * 0.6:                             # already slim
                    continue
                n_bars = max(len({round(p["x"] / 9144) for p in parts}) for _, _, parts in cl)
                cap = int(min(Inches(cap_in) if n_bars == 1 else Inches(0.6) * n_bars,
                              pitch * (0.45 if n_bars == 1 else 0.6)))
                label_in = any(tx < x + w and tx + tw > x and ty < max(p["y"] + p["h"] for p in parts)
                               and ty + th > min(p["y"] for p in parts) and tw > cap
                               and tx >= x - Inches(0.02) and tx + tw <= x + w + Inches(0.02)
                               for x, w, parts in cl for tx, ty, tw, th in texts)
                if label_in:                                      # a label inside a bar would be clipped
                    continue
                moves = []
                for x, w, parts in cl:
                    k_ = cap / w                                  # a cluster keeps its bars side by side, scaled together
                    nx = x + (w - cap) / 2
                    for p in parts:
                        new_x = nx + (p["x"] - x) * k_
                        new_w = p["w"] * k_
                        moves.append((p["x"], p["x"] + p["w"], (new_x + new_w / 2) - (p["x"] + p["w"] / 2)))
                        p["off"].set("x", str(int(new_x)))
                        p["ext"].set("cx", str(int(new_w)))
                    slimmed.append((int(nx), int(nx + cap), parts))
                # a value label centred on a bar moves with that bar
                for el in s.shapes._spTree.iterchildren():
                    cn_ = el.find(".//" + qn("p:cNvPr"))
                    if cn_ is None or not cn_.get("name", "").startswith("gen_text"):
                        continue                                  # chart labels only, never the template title
                    o_, e_ = el.find(".//" + qn("a:off")), el.find(".//" + qn("a:ext"))
                    if o_ is None or e_ is None:
                        continue
                    cx_ = int(o_.get("x")) + int(e_.get("cx")) / 2
                    for x0_, x1_, d_ in moves:
                        if x0_ <= cx_ <= x1_ and abs(cx_ - (x0_ + x1_) / 2) < (x1_ - x0_) * 0.2 and abs(d_) > 0:
                            o_.set("x", str(int(int(o_.get("x")) + d_)))
                            break
            if slimmed:                                           # re-join waterfall connectors to the new bar edges
                for el in s.shapes._spTree.iterchildren():
                    cn = el.find(".//" + qn("p:cNvPr"))
                    if cn is None or not _re.match(r"gen_line_conn", cn.get("name", "")):
                        continue
                    o_, e_ = el.find(".//" + qn("a:off")), el.find(".//" + qn("a:ext"))
                    mid = int(o_.get("x")) + int(e_.get("cx")) // 2
                    left = [b for b in slimmed if (b[0] + b[1]) // 2 < mid]
                    right = [b for b in slimmed if (b[0] + b[1]) // 2 > mid]
                    if left and right:
                        l_ = max(left, key=lambda b: b[1])[1]
                        r_ = min(right, key=lambda b: b[0])[0]
                        o_.set("x", str(l_))
                        e_.set("cx", str(max(0, r_ - l_)))
            # ---- type sizes. Raise the heading and the numbers only; category, axis and note labels keep their drawn
            # size (raising them made them collide). A heading wraps to the band instead of running off the page.
            heads = {}
            for el in list(s.shapes._spTree.iterchildren()):
                cn = el.find(".//" + qn("p:cNvPr"))
                if cn is not None and _re.match(r"gen_text_head(_\d+)?$", cn.get("name", "")):
                    o_, e_ = el.find(".//" + qn("a:off")), el.find(".//" + qn("a:ext"))
                    heads.setdefault(int(o_.get("y")) // 45720, []).append((int(o_.get("x")), int(e_.get("cx")), el))
            one_heading = len(heads) == 1
            for row in heads.values():                            # pieces of one heading line (bold words, then the unit)
                row.sort(key=lambda q: q[0])
                keep_el = row[0]
                for x_, w_, el in row[1:]:
                    if x_ - (keep_el[0] + keep_el[1]) > Inches(0.3):   # a separate column header: leave it alone
                        keep_el = (x_, w_, el)
                        continue
                    para = keep_el[2].find(".//" + qn("a:p"))
                    for k, r in enumerate(el.findall(".//" + qn("a:r"))):
                        if k == 0:
                            tt = r.find(qn("a:t"))
                            tt.text = " " + (tt.text or "").lstrip()
                        end = para.find(qn("a:endParaRPr"))
                        (end.addprevious(copy.deepcopy(r)) if end is not None else para.append(copy.deepcopy(r)))
                    el.getparent().remove(el)
            floors = {"tot": 13, "val": 13, "fval": 14, "badge": 14, "growth": 13}
            if one_heading:
                floors["head"] = 16
            for el in s.shapes._spTree.iterchildren():
                cn = el.find(".//" + qn("p:cNvPr"))
                m = _re.match(r"gen_text_([a-z]+)", cn.get("name", "") if cn is not None else "")
                if not m or m.group(1) not in floors:
                    continue
                for rpr in el.iter(qn("a:rPr"), qn("a:defRPr"), qn("a:endParaRPr")):
                    if rpr.get("sz") and int(rpr.get("sz")) < floors[m.group(1)] * 100:
                        rpr.set("sz", str(floors[m.group(1)] * 100))
                body = el.find(qn("p:txBody"))
                bp = body.find(qn("a:bodyPr")) if body is not None else None
                if m.group(1) == "head":
                    for rpr in el.iter(qn("a:rPr")):
                        rpr.set("b", "1")
                    o_, e_ = el.find(".//" + qn("a:off")), el.find(".//" + qn("a:ext"))
                    if bp is not None and o_ is not None:
                        e_.set("cx", str(max(int(e_.get("cx")), int(band_r) - int(o_.get("x")))))
                        bp.set("wrap", "square")
                elif bp is not None and m.group(1) in ("tot", "val", "fval", "growth"):
                    bp.set("wrap", "none")                        # a value grows sideways around its centre
        title_pt = it.get("title_pt", 26)
        for shp in s.shapes:
            if shp.is_placeholder and shp.placeholder_format.type == 1:
                shp.top, shp.height = Inches(0.28), Inches(0.86)
                for para in shp.text_frame.paragraphs:
                    for r in para.runs:
                        r.font.size = Pt(title_pt)
        # one blue on the page: a one-colour bar series takes the brand colour, as the title does. A chart with more
        # than one bar colour keeps its colours: its legend and its labels depend on them (library/color_theory.md).
        if it.get("brand_bars", True) and slimmed:
            fills = set()
            for _, _, parts in slimmed:
                for p in parts:
                    sf = p["el"].find(".//" + qn("p:spPr") + "/" + qn("a:solidFill") + "/" + qn("a:srgbClr"))
                    fills.add(sf.get("val") if sf is not None else None)
            if len(fills) == 1 and None not in fills:
                for _, _, parts in slimmed:
                    for p in parts:
                        p["el"].find(".//" + qn("p:spPr") + "/" + qn("a:solidFill") + "/" + qn("a:srgbClr")).set("val", K.BLUE)
        # a plan or forecast must not look like a result: the bars of the categories in "estimate" (counted from 0,
        # left to right) take a pale tint of their own colour
        est = set(it.get("estimate", []))
        if est:
            bars = []
            for el in s.shapes._spTree.iterchildren():
                cn = el.find(".//" + qn("p:cNvPr"))
                if cn is not None and _re.match(r"gen_seg_seg(_\d+)?$", cn.get("name", "")):
                    off = el.find(".//" + qn("a:off"))
                    bars.append((int(off.get("x")), el))
            xs = sorted({x for x, _ in bars})
            for x, el in bars:
                if xs.index(x) in est:
                    off, ext = el.find(".//" + qn("a:off")), el.find(".//" + qn("a:ext"))
                    tag = K.text(s, Emu(int(off.get("x"))).inches, Emu(int(off.get("y"))).inches + 0.08,
                                 Emu(int(ext.get("cx"))).inches, 0.3, [(it.get("estimate_label", "Plan"), 1, True)],
                                 pt=11, color=K.NAVY, align=PP_ALIGN.CENTER)
                    tag.name = "Estimate tag"
                    for c in el.iter(qn("a:srgbClr")):
                        v = c.get("val")
                        r_, g_, b_ = (int(v[i:i + 2], 16) for i in (0, 2, 4))
                        c.set("val", "%02X%02X%02X" % tuple(int(255 - (255 - q) * 0.4) for q in (r_, g_, b_)))
        # a gallery chart in plain colours can light the category the title talks about (library/color_theory.md)
        lit = set(it.get("highlight", []))
        acc = set(it.get("accent", []))
        if lit or acc:
            for el in s.shapes._spTree.iterchildren():
                cn = el.find(".//" + qn("p:cNvPr"))
                m = _re.match(r"gen_seg_s(\d+)_(\d+)", cn.get("name", "") if cn is not None else "")
                if not m:
                    continue
                cat = int(m.group(1))                         # presentation-charts names bars gen_seg_s<category>_<series>
                col = K.RED if cat in acc else (K.BLUE if (not lit or cat in lit) else it.get("rest_colour", "B8C2CC"))
                for c in el.iter(qn("a:srgbClr")):
                    if c.getparent().tag == qn("a:solidFill") and c.getparent().getparent().tag == qn("p:spPr"):
                        c.set("val", col)
        if panel_l is not None and not it.get("spec"):     # a drawn chart keeps its own panel layout
            # one grid across the page: the panel heading's rule sits on the chart heading's rule, the bullets follow
            # straight under it; the panel's loose top and bottom rules go
            def _named(prefix):
                out = []
                for el in s.shapes._spTree.iterchildren():
                    cn = el.find(".//" + qn("p:cNvPr"))
                    if cn is not None and _re.match(prefix + r"(_\d+)?$", cn.get("name", "")):
                        off = el.find(".//" + qn("a:off"))
                        out.append((int(off.get("y")), int(off.get("x")), el))
                return sorted(out, key=lambda q: q[0])
            chart_rule = [q for q in _named("gen_line_rule") if q[1] < Inches(panel_l)]
            prules = [q for q in _named("gen_line_prule") if q[1] >= Inches(panel_l)]
            if chart_rule and len(prules) >= 3:
                delta = chart_rule[0][0] - prules[1][0]
                for q in (prules[0], prules[-1]):
                    q[2].getparent().remove(q[2])
                for pref in ("gen_text_phead", "gen_text_pbul", "gen_fill_icon", "gen_line_icon"):
                    for y_, x_, el in _named(pref):
                        if x_ >= Inches(panel_l):
                            el.find(".//" + qn("a:off")).set("y", str(y_ + delta))
                prules[1][2].find(".//" + qn("a:off")).set("y", str(prules[1][0] + delta))
        for el in tmpl:                                       # title, tracker and source stay on top of the chart
            s.shapes._spTree.insert_element_before(el, "p:extLst")
        if panel_l is not None and plan.get("keep_logo", KEEP_LOGO):
            # the panel covers the template's logo: put the logo back on top, on a white plate
            for sh in list(s.slide_layout.slide_master.shapes) + list(s.slide_layout.shapes):
                if sh.shape_type == 13 and sh.height < Inches(1.0) and sh.width < Inches(4.0) \
                        and sh.left + sh.width > Inches(panel_l):
                    blob = sh.part.related_part(sh._element.blipFill.blip.rEmbed).blob
                    pad = Inches(0.12)
                    plate = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, sh.left - pad, sh.top - pad // 2,
                                               sh.width + 2 * pad, sh.height + pad)
                    plate.fill.solid()
                    plate.fill.fore_color.rgb = K.rgb("FFFFFF")
                    plate.line.fill.background()
                    plate.shadow.inherit = False
                    _, nr = s.part.get_or_add_image_part(_io.BytesIO(blob))
                    el = copy.deepcopy(sh._element)
                    el.blipFill.blip.set(qn("r:embed"), nr)
                    s.shapes._spTree.append(el)
        if it.get("so_what"):
            K.shape(s, MSO_SHAPE.RECTANGLE, 0.29, 6.42, 12.83, 0.015, fill=K.LGREY)
            K.text(s, 0.29, 6.47, 12.83, 0.4, [("So what: " + it["so_what"], 1, False)], pt=13, color=K.NAVY, floor=11)
            r = s.shapes[-1].text_frame.paragraphs[0].runs
            if r:
                r[0].font.bold = True
        allfaults.append(faults)
    prs.save(out)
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
    names = {"photo": "Full photo, sharp, the words on its plainest side"}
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

    charts = [s for s in slides if "chart" in s or "spec" in s]
    chartfile = os.path.join(work, "_build", "charts.pptx")
    chart_faults = chart_pages(plan, charts, a.brand, chartfile, base) if charts else []
    if charts:                                       # no large dark panels on content slides, then the brand
        lighten_panels(chartfile)                    # big dark panels go pale; bars, marks and charts stay as drawn
        from rebrand import rebrand_pptx
        rebrand_pptx(chartfile, a.brand)
    c_i = 0
    frames = frame_forms()                           # library forms that are covers, contents pages, dividers and closing pages
    order = [(furn, 0)]
    report = []
    cover = plan.get("cover")                        # a cover from the library: {"template": id, "content": file}
    if cover:
        cover_pptx, cover_rep, _ = fill_one(dict(cover, name=cover.get("name", "s00_cover")), base, work, a.brand, a.force)
        order = [(cover_pptx, 0)]
        FRAME_FAULTS.extend(cover_rep.get("placeholders_left", []) + cover_rep.get("fit_warnings", []))
    has_agenda = bool(plan.get("agenda", True) and dividers)
    d_i = 1 if has_agenda else 0
    n = 1
    done = iter(fill_all([s for s in slides if "template" in s], base, work, a.brand, a.force))      # every form slide at once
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
        if "chart" in s or "spec" in s:                      # a presentation-charts chart inside a designed slide
            c_i += 1
            order.append((chartfile, c_i))
            fl = chart_faults[c_i - 1]
            report.append(dict(slide=n, kind="chart", name=s.get("name") or os.path.basename(s.get("chart") or "spec"),
                               template="chart", how="drawn" if s.get("spec") else "copied",
                               band=(0.29, 1.22, 13.12, 6.35 if s.get("so_what") else 6.78),
                               status="CLEAN" if not fl else "NOT CLEAN", faults=fl))
            continue
        pptx, rep, how = next(done)
        order.append((pptx, 0))
        faults = rep.get("placeholders_left", []) + rep.get("text_under_11pt", []) + rep.get("fit_warnings", []) \
            + rep.get("fill_output", [])
        report.append(dict(slide=n, kind="form", name=s["name"], template=s["template"], pptx=pptx, how=how, page=rep.get("page_form", False),
                           frame=s["template"] in frames, status="CLEAN" if not faults else "NOT CLEAN", faults=faults))
    if plan.get("thank_you"):
        d_i += 1
        n += 1
        order.append((furn, d_i))
        report.append(dict(slide=n, kind="closing", title="Thank you", status="CLEAN"))
    if plan.get("disclaimer"):
        n += 1
        order.append((furn, d_i + 1))
        report.append(dict(slide=n, kind="disclaimer", title="Disclaimer", status="CLEAN"))
    count = assemble(order, out, furn)
    # a bank page form keeps its own title look, foot and page number, so the house rules on titles and rules pass it by
    kinds = ["frame" if cover else "cover"] + [("frame" if x.get("frame") else "page" if x.get("page") else x["kind"])
                                               for x in report if x["kind"] != "frame"]
    house_rules(out, kinds)
    page_numbers(out, kinds)

    # picture of every slide, one PDF, and the overview sheet
    r = subprocess.run([sys.executable, os.path.join(HERE, "render_check.py"), "--pptx", out, "--dpi", "80"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    png_dir = os.path.splitext(out)[0] + "_png"
    pngs = sorted(os.path.join(png_dir, f) for f in os.listdir(png_dir)) if os.path.isdir(png_dir) else []
    overview(pngs, os.path.splitext(out)[0] + "_overview.png")
    from balance import faults as balance_faults     # too empty or too full reads as a pasted template
    for x in report:
        if x["kind"] in ("form", "chart") and x["slide"] <= len(pngs):
            if x.get("frame"):
                continue
            bad, m = balance_faults(pngs[x["slide"] - 1], hue_limit=5 if x["kind"] == "chart" else None)
            if x.get("page"):
                bad = [b for b in bad if not (b.startswith("SPARSE") and m["band"] < 0.20)]
            if x["kind"] == "chart":                  # a chart's shape follows its data; geocheck judges its box use
                bad = [b for b in bad if not b.startswith(("EMPTY CORNER", "SPARSE"))]
            x["balance"] = {k: round(v, 2) for k, v in m.items()}
            if bad:
                x.setdefault("faults", []).extend(bad)
                x["status"] = "NOT CLEAN"
    # the geometry check: the shapes themselves (overlaps, lines on bars, type floor, bold values, brand colours,
    # bar caps, a chart that fills its box). A slide is CLEAN only when it finds nothing (geocheck.py)
    from geocheck import check_slide, brand_colours
    from pptx import Presentation as _P
    dk = _P(out)
    sw_, sh_ = dk.slide_width / 12700.0, dk.slide_height / 12700.0
    bc = brand_colours(a.brand)
    for x in report:
        if x["kind"] in ("form", "chart") and x["slide"] <= len(dk.slides):
            g = check_slide(dk.slides[x["slide"] - 1], sw_, sh_, tuple(x.get("band", (0.29, 1.22, 13.12, 6.78))),
                            bc if x["kind"] == "chart" else None, chart=x["kind"] == "chart")
            if x.get("page"):
                g = page_faults(g, dk.slides[x["slide"] - 1], sh_)
            if g:
                x.setdefault("faults", []).extend(g)
                x["status"] = "NOT CLEAN"
    from geocheck import house_faults               # the 'Never do these' rules a script can see, deck-wide
    hf = house_faults(_P(out), kinds)
    for x in report:
        if x["slide"] in hf:
            x.setdefault("faults", []).extend(hf[x["slide"]])
            x["status"] = "NOT CLEAN"
    if hf.get(1):
        FRAME_FAULTS.extend(hf[1])
    if FRAME_FAULTS:                                 # photo faults on the cover, openers or closing page
        report.insert(0, dict(slide=1, kind="frame", title="cover, openers, closing", status="NOT CLEAN",
                              faults=list(dict.fromkeys(FRAME_FAULTS))))
    json.dump(dict(deck=out, slides=report, warnings=warn), open(os.path.splitext(out)[0] + "_report.json", "w",
              encoding="utf-8"), indent=1, ensure_ascii=False)

    print(f"deck {out}: {count} slides")
    print(f"  1  cover        {plan['title']}")
    for x in report:
        line = f"  {x['slide']:<2} {x['kind']:<12} {x.get('name') or x['title']}"
        if x["kind"] in ("form", "chart"):
            line += f"  ({x['template']}, {x['how']})"
        print(line, " ", x["status"])
        for f in x.get("faults", []):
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
