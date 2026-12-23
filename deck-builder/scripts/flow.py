"""The flow pages of a deck: contents, section photo pages, corner marks, sources, authors, thank you, page numbers.

As a tool, it adds the flow to a FINISHED deck and touches nothing else but page numbers:
  python flow.py --deck old.pptx --plan flow.json --out new.pptx
flow.json: {"sections": [{"question": "...", "short": "...", "photo": "a.jpg", "alt": "...", "first_page": 5, "last_page": 8}],
            "corner": true (section names at the top right), "section_bars": false (true: small bars too), "contents_page": 3, "closing":{"photo": "z.jpg", "alt": "...", "text": "Thank you", "sub": "..."},
            "look": "plain", "fixed_numbers": ["text of a line that holds a page number that must not move"],
            "move_numbers": ["text of a source line whose page numbers mean THIS deck"]}
Page numbers in the file are the OLD ones. It prints every "p. 9" or "pages 8 to 14" that it moved: read that list."""
import argparse
import copy
import json
import os
import re
import sys

from PIL import Image, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine

IN = 914400
NUMWORD = r"(?:p\.|pp\.|page|pages|Page|Pages|slide|slides)"
REF = re.compile(rf"\b({NUMWORD})(\s|\u00a0)(\d+)((?:\s?(?:,|to|and|-|\u2013)\s?\d+)*)")


def stop(msg):
    raise SystemExit("STOP: " + msg)


# ------------------------------------------------------------------ look
def look_of(name, match=None):
    """Fonts and colours for the flow pages."""
    if name in ("plain", "match"):
        k = dict(title="Georgia", body="Arial", main="0F2650", ink="1C1E21", grey="5F6B73", line="D5D8DC", off="C3C8CE")
        if name == "match":
            if not match:
                stop('look "match" needs "match": the look.json that look.py made')
            k.update({a: match[a] for a in ("title", "body", "main") if match.get(a)})
        return k
    p = os.path.join(engine.root(), "presentation-slides", "tool", "vendor", "presentations", "brands", name, "brand.json")
    b = json.load(open(p, encoding="utf-8"))
    return dict(title=b["fonts"]["title"], body=b["fonts"]["body"], main=b["primary"]["base"], ink="1C1E21",
                grey="5F6B73", line="D5D8DC", off="C3C8CE")


def rgb(h):
    return RGBColor.from_string(h)


FONT_FILES = {("georgia", 0): "georgia.ttf", ("georgia", 1): "georgiab.ttf", ("arial", 0): "arial.ttf",
              ("arial", 1): "arialbd.ttf", ("calibri", 0): "calibri.ttf", ("calibri", 1): "calibrib.ttf"}


def width(text, font, pt, bold=False):
    """Width of one line in inches. Uses the real font when the PC has it, else a safe guess."""
    f = FONT_FILES.get((font.lower().split()[0], int(bold)))
    for d in (os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts"), "/usr/share/fonts/truetype/msttcorefonts"):
        try:
            return ImageFont.truetype(os.path.join(d, f or ("arialbd.ttf" if bold else "arial.ttf")), 100).getlength(text) / 100 * pt / 72
        except OSError:
            pass
    return len(text) * pt * 0.55 / 72


def lines(text, font, pt, w, bold=False):
    n, cur = 1, ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if width(t, font, pt, bold) > w * 0.98 and cur:
            n, cur = n + 1, word
        else:
            cur = t
    return n


# ------------------------------------------------------------------ small drawing parts
def text(s, x, y, w, h, t, pt, colour, font, bold=False, name="Flow text", align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    b = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    b.name = name
    f = b.text_frame
    f.word_wrap = True
    f.margin_left = f.margin_right = f.margin_top = f.margin_bottom = 0
    f.vertical_anchor = anchor
    for i, ln in enumerate(t.split("\n")):
        p = f.paragraphs[0] if i == 0 else f.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = ln
        r.font.name, r.font.size, r.font.bold, r.font.color.rgb = font, Pt(pt), bold, rgb(colour)
    return b


def block(s, x, y, w, h, colour, name):
    b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    b.name = name
    b.fill.solid()
    b.fill.fore_color.rgb = rgb(colour)
    b.line.fill.background()
    st = b._element.find(qn("p:style"))
    if st is not None:                       # the theme style can carry a shadow
        b._element.remove(st)
    return b


def go_to(shape, slide):
    shape.click_action.target_slide = slide


def empty_slide(prs, like):
    s = prs.slides.add_slide(like.slide_layout)
    for sh in list(s.placeholders):
        sh._element.getparent().remove(sh._element)
    return s


def frame_of(prs, like):
    """Left edge, width and height of the title rule on a normal page, so flow pages line up with it."""
    for sh in like.shapes:
        if sh.name == "Title rule":
            return sh.left / IN, sh.top / IN, sh.width / IN
    return 0.45, 1.19, prs.slide_width / IN - 0.9


def page_number(s, like, k, W):
    """The page number of a normal page, copied, so it sits at the same place."""
    for src in (like.shapes, like.slide_layout.placeholders):
        for sh in src:
            if (sh.is_placeholder and sh.placeholder_format.type == 13) or sh.name == "Page number":
                e = copy.deepcopy(sh._element)
                s.shapes._spTree.append(e)
                return
    b = text(s, W - 0.95, 7.0, 0.5, 0.22, "", 11, k["grey"], k["body"], name="Page number", align=PP_ALIGN.RIGHT)
    slide_field(b)


def slide_field(b):
    """The words of a box become the live page number."""
    p = b.text_frame.paragraphs[0]._p
    fld = p.makeelement(qn("a:fld"), {"id": "{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}", "type": "slidenum"})
    r = p.find(qn("a:r"))
    fld.append(copy.deepcopy(r.find(qn("a:rPr"))))
    t = fld.makeelement(qn("a:t"), {})
    t.text = "0"
    fld.append(t)
    p.replace(r, fld)


def head(s, title, k, L, ry, w):
    text(s, L + 0.04, ry - 0.56, w - 0.04, 0.5, title, 22, k["main"], k["title"], bold=True, name="Title", anchor=MSO_ANCHOR.BOTTOM)
    block(s, L, ry, w, 0.012, k["main"], "Title rule")


# ------------------------------------------------------------------ photos
def lum(c):
    v = [x / 255 for x in c]
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(a, b):
    a, b = sorted((lum(a), lum(b)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def cropped(path, crop=0.5):
    """The part of the photo that a 16:9 page shows, and the crop shares (left, right, top, bottom)."""
    if not os.path.isfile(path):
        stop(f"no photo at {path}")
    im = Image.open(path).convert("RGB")
    w, h = im.size
    if max(w, h) < 3840:
        stop(f"{os.path.basename(path)} is {w} x {h} pixels. A full page photo needs 3840 or more on its long edge. Pick another photo.")
    if w / h > 16 / 9:
        cut = 1 - h * 16 / 9 / w
        share = (cut * crop, cut * (1 - crop), 0, 0)
    else:
        cut = 1 - w * 9 / 16 / h
        share = (0, 0, cut * crop, cut * (1 - crop))
    seen = im.crop((round(w * share[0]), round(h * share[2]), round(w * (1 - share[1])), round(h * (1 - share[3]))))
    if seen.width < 3000:
        print(f"note: {os.path.basename(path)} shows only {seen.width} pixels across after the crop. A wide photo is sharper.")
    return seen, share


def region(im, x, y, w, h, W=13.333, H=7.5):
    s = im.resize((640, 360), Image.BOX)
    b = s.crop((int(x / W * 640), int(y / H * 360), max(int(x / W * 640) + 2, int((x + w) / W * 640)), int((y + h) / H * 360)))
    px = list(b.get_flattened_data() if hasattr(b, "get_flattened_data") else b.getdata())
    px.sort(key=lum)
    g = b.convert("L")
    gw, gh = g.size
    v = g.load()
    steps = [abs(v[i, j] - v[i + 1, j]) for i in range(gw - 1) for j in range(gh)] + \
            [abs(v[i, j] - v[i, j + 1]) for i in range(gw) for j in range(gh - 1)]
    edges = sum(1 for z in steps if z > 14) / max(1, len(steps))
    dark, light = px[int(len(px) * 0.03)], px[int(len(px) * 0.97)]
    mean = tuple(sum(c[i] for c in px) // len(px) for i in range(3))
    return dict(dark=dark, light=light, mean=mean, edges=edges)


def place(im, w, h, L, want=None, rows=None):
    """The plainest corner of the photo for the words, and the ink that reads there.
    rows: the real place of each line of words in the block (x, y, width, height), so empty space beside a short line is not judged.
    want: 'top-left', 'bottom-left', 'top-right', 'bottom-right', 'middle-left', 'middle-right'."""
    spots = {"top-left": (L, 0.45), "bottom-left": (L, 7.05 - h), "middle-left": (L, (7.5 - h) / 2),
             "top-right": (13.333 - L - w, 0.45), "bottom-right": (13.333 - L - w, 7.05 - h),
             "middle-right": (13.333 - L - w, (7.5 - h) / 2)}
    if want and want not in spots:
        stop(f"place must be one of {', '.join(spots)}")
    best = None
    for n, (name, (x, y)) in enumerate(spots.items()):
        if want and name != want:
            continue
        rs = [region(im, x + a, y + b, c, d) for a, b, c, d in rows or [(0, 0, w, h)]]
        r = dict(edges=max(q["edges"] for q in rs), light=max((q["light"] for q in rs), key=lum), dark=min((q["dark"] for q in rs), key=lum))
        for ink, worst in (((255, 255, 255), r["light"]), ((0x12, 0x1A, 0x26), r["dark"])):
            c = contrast(ink, worst)
            if c >= 4 and r["edges"] <= 0.06:       # the words are 18 pt or more, where 3 is the accepted floor
                score = r["edges"] * 100 + n * 2 - min(c, 9) * 0.1
                if best is None or score < best[0]:
                    best = (score, x, y, ink, worst, name, c)
    if best is None:
        return None
    _, x, y, ink, worst, name, c = best

    def blend(need):
        for a in range(35, 101, 5):
            m = tuple(round(ink[i] * a / 100 + worst[i] * (100 - a) / 100) for i in range(3))
            if contrast(m, worst) >= need:
                return "%02X%02X%02X" % m
        return "%02X%02X%02X" % ink
    return dict(x=x, y=y, ink="%02X%02X%02X" % ink, dim=blend(4.5), off=blend(2.0), where=name, contrast=c)


def photo_page(prs, s, path, alt, crop, name):
    im, share = cropped(path, crop)
    pic = s.shapes.add_picture(path, 0, 0, prs.slide_width, prs.slide_height)
    pic.crop_left, pic.crop_right, pic.crop_top, pic.crop_bottom = share
    pic.name = name
    if not alt or re.search(r"\.(jpe?g|png)$", alt):
        stop(f'{os.path.basename(path)} needs "alt": one plain line on what the photo shows')
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return im


def photo_number(prs, s, im, k):
    """Photo pages count too. A reader who sees 3 and then 5 thinks that a page is lost, so the number stands on the photo as well."""
    W = prs.slide_width / IN
    a, b = im.size
    c = im.convert("RGB").crop((int(a * .945), int(b * .925), int(a * .97), int(b * .965))).resize((1, 1)).getpixel((0, 0))
    ink = "FFFFFF" if contrast(c, (255, 255, 255)) >= contrast(c, (20, 30, 45)) else "141E2D"
    t = text(s, W - 0.95, 7.0, 0.5, 0.22, "", 11, ink, k["body"], bold=True, name="Page number", align=PP_ALIGN.RIGHT)
    slide_field(t)


def opener(prs, like, secs, n, k, L, bars=False):
    """Full photo. All section names are on it, the next one is lit. bars: one small bar for each section above the names."""
    s = empty_slide(prs, like)
    d = secs[n]
    im = photo_page(prs, s, d["photo"], d.get("alt"), d.get("crop", 0.5), "Section photo")
    lit, dim = 30, 18 if len(secs) <= 6 else 16
    w = d.get("width", 0)
    if not w:
        w = 0.55 + max(max(width(q["question"], k["title"], dim) for q in secs), min(width(d["question"], k["title"], lit), 9.0)) + 0.25
    hs = [0.55 * lines(q["question"], k["title"], lit, w - 0.55) + 0.12 if i == n else
          0.31 * lines(q["question"], k["title"], dim, w - 0.55) + 0.12 for i, q in enumerate(secs)]
    top = 0.32 if bars else 0                # the room that the bars take above the names
    rows, yy = [(0, 0, w * 0.5, 0.08)] if bars else [], top
    for i, q in enumerate(secs):
        pt = lit if i == n else dim
        rows.append((0, yy, min(w, 0.6 + width(q["question"], k["title"], pt)), hs[i] - 0.1))
        yy += hs[i]
    spot = place(im, w, top + sum(hs), L, d.get("place"), rows)
    if spot is None:
        stop(f"{os.path.basename(d['photo'])} has no plain area for the words. Pick a photo with empty space, or try "
             f'another "crop" (0 to 1) or "place".')
    x, y = spot["x"], spot["y"]
    bw = min(0.9, (w - 0.1 * (len(secs) - 1)) / len(secs))
    for i in range(len(secs) if bars else 0):
        block(s, x + i * (bw + 0.1), y, bw, 0.07, spot["ink"] if i == n else spot["off"], "Section bar")
    y += top
    for i, q in enumerate(secs):
        pt, c = (lit, spot["ink"]) if i == n else (dim, spot["dim"])
        text(s, x, y, 0.5, hs[i] - 0.08, str(i + 1), pt, c, k["title"], name="Section number")
        text(s, x + 0.55, y, w - 0.55, hs[i] - 0.08, q["question"], pt, c, k["title"], name="Section text")
        y += hs[i]
    photo_number(prs, s, im, k)
    print(f"section {n + 1}: words at the {spot['where']}, contrast {spot['contrast']:.1f}")
    return s


def logo_left(s):
    """Left edge of a logo at the top right of the page, in inches, or None."""
    for o in (s, s.slide_layout, s.slide_layout.slide_master):
        for x in o.shapes:
            if x.shape_type == 13 and x.top / IN < 0.8 and x.left / IN > 8 and 0.3 < x.width / IN < 4 and x.height / IN < 1.2:
                return x.left / IN
    return None


def join_notes(s):
    """The chart tool draws the bold and the plain words of one line as two boxes. One box keeps them together in every font."""
    row = {}
    for x in list(s.shapes):
        if x.has_text_frame and re.search(r"_(pbul|ptitle)(_\d+)?$", x.name) and len(x.text_frame.paragraphs) == 1 and x.text_frame.paragraphs[0].runs:
            row.setdefault(round(x.top / IN, 2), []).append(x)
    for xs in row.values():
        xs.sort(key=lambda x: x.left)
        a = xs[0]
        for b in xs[1:]:
            r = a.text_frame.paragraphs[0].runs
            end = a.left / IN + sum(width(q.text, "Arial", q.font.size.pt if q.font.size else 14, bool(q.font.bold)) for q in r)
            if -0.05 <= b.left / IN - end <= 0.12:
                q = b.text_frame.paragraphs[0].runs
                q[0].text = " " + q[0].text.lstrip()
                r[-1].text = r[-1].text.rstrip()
                at = r[-1]._r
                for z in q:
                    at.addnext(z._r)
                    at = z._r
                a.width = b.left + b.width - a.left
                b._element.getparent().remove(b._element)
            else:
                a = b


def clear_number(s, k, W):
    """Every page has its number, and the source line never runs into it."""
    if not any(x.name == "Page number" or (x.is_placeholder and x.placeholder_format.type == 13) for x in s.shapes):
        page_number(s, s, k, W)
        for x in s.shapes:
            if is_source(x, x.text_frame.text if x.has_text_frame else ""):
                x.width = min(x.width, Inches(W - 1.1) - x.left)
    for x in s.shapes:
        if x.has_text_frame and not x.is_placeholder and is_source(x, x.text_frame.text) and x.top / IN > 6.8 and x.left / IN < 0.62:
            d = Inches(0.66) - x.left
            x.left, x.width = x.left + d, x.width - d


def corner(s, secs, n, k, right, short, bars=False):
    """The short name of the section at the top right, left of a logo. bars: one small bar for each section beside it, the current one lit."""
    bw, gap = 0.22, 0.05
    if logo_left(s):
        right = min(right, logo_left(s) - 0.2)
    if bars:
        x0 = right - len(secs) * bw - (len(secs) - 1) * gap
        for i in range(len(secs)):
            block(s, x0 + i * (bw + gap), 0.2, bw, 0.05, k["main"] if i == n else k["off"], "Section marker bar")
        right = x0 - 0.12
    text(s, right - 5.0, 0.115, 5.0, 0.22, short, 12, k["grey"], k["body"], name="Section marker text",
         align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)


def callout(s, c, k):
    """A short sentence beside a point of the chart, with a thin line to it. at: left and top of the words, to: the point (inches)."""
    if not c.get("reason"):
        stop(f'the callout "{c["text"][:40]}" needs "reason": the source that gives this reason')
    (x, y), w = c["at"], c.get("w", 2.4)
    h = 0.225 * lines(c["text"], k["body"], 14, w, True) + 0.02
    text(s, x, y, w, h, c["text"], 14, k["main"], k["body"], True, "Callout text")
    if c.get("to"):
        tx, ty = c["to"]
        sx = x - 0.05 if tx < x else x + w + 0.05 if tx > x + w else tx
        sy = y + h + 0.04 if ty > y + h else y - 0.04 if ty < y else y + h / 2
        ln = s.shapes.add_connector(1, Inches(sx), Inches(sy), Inches(tx), Inches(ty))
        ln.name = "Callout line"
        ln.line.color.rgb, ln.line.width = rgb(k["main"]), Pt(1)
        st = ln._element.find(qn("p:style"))
        if st is not None:
            ln._element.remove(st)


def contents(prs, like, k, top, secs, tail):
    """top, tail: [(name, page, slide)] outside the sections. secs: [{question, page, slide, pages: [(name, page, slide)]}]."""
    s = empty_slide(prs, like)
    L, ry, w = frame_of(prs, like)
    head(s, "Contents", k, L, ry, w)

    def row(x, y, ww, name, page, slide, bold=False):
        lw = ww - 0.55
        if width(name, k["body"], 14, bold) > lw:
            stop(f"contents name too long, cut it to about {int(len(name) * lw / width(name, k['body'], 14, bold))} characters: {name}")
        a = text(s, x, y, lw, 0.3, name, 14, k["ink"], k["body"], bold, "Contents line")
        b = text(s, x + ww - 0.5, y, 0.5, 0.3, str(page), 14, k["main"], k["body"], True, "Contents page", PP_ALIGN.RIGHT)
        go_to(a, slide)
        go_to(b, slide)
        block(s, x, y + 0.33, ww, 0.01, k["line"], "Contents rule")

    y = ry + 0.24
    for t in top:
        row(L, y, w, *t, bold=True)
        y += 0.46
    per = len(tail) if len(tail) <= 3 else (len(tail) + 1) // 2      # more than three end pages go in two columns
    foot = 6.85 - 0.46 * per
    n = len(secs)
    if n <= 4 and max(len(q["pages"]) for q in secs) <= max(4, int((foot - y - 1.75) / 0.42)):
        gap = 0.4
        cw = (w - gap * (n - 1)) / n
        y += 0.2
        qn_ = max(lines(q["question"], k["title"], 18, cw, True) for q in secs)
        for i, q in enumerate(secs):
            x = L + i * (cw + gap)
            text(s, x, y, 0.8, 0.6, str(i + 1), 34, k["main"], k["title"], name="Contents number")
            b = text(s, x, y + 0.66, cw, 0.3 * qn_, q["question"], 18, k["ink"], k["title"], True, "Contents section")
            go_to(b, q["slide"])
            yy = y + 0.66 + 0.31 * qn_ + 0.2
            step = min(0.5, (foot - 0.15 - yy) / max(len(z["pages"]) for z in secs))
            for t in q["pages"]:
                row(x, yy, cw, *t)
                yy += step
    else:
        step = min(0.72, (foot - 0.15 - y) / n)
        if step < 0.4:
            stop("too many sections for one contents page. Join some of them.")
        for i, q in enumerate(secs):
            yy = y + i * step + (step - 0.34) / 2
            text(s, L, yy - 0.05, 0.6, 0.4, str(i + 1), 20, k["main"], k["title"], name="Contents number")
            row(L + 0.65, yy, w - 0.65, q["question"], q["page"], q["slide"])
    tw = w if per == len(tail) else (w - 0.4) / 2
    for i, t in enumerate(tail):
        row(L + i // per * (tw + 0.4), foot + 0.02 + i % per * 0.46, tw, *t, bold=True)
    page_number(s, like, k, prs.slide_width / IN)
    return s


def web_link(shape, url):
    if not re.match(r"https?://", url):
        stop(f"a source link must start with http: {url}")
    r = shape.text_frame.paragraphs[0].runs[0]
    c = str(r.font.color.rgb)
    r.hyperlink.address = url
    r.font.color.rgb = rgb(c)


def sources(prs, like, k, items, missing):
    """items: [{name, url, paid_by, used_for}]. missing: what we looked for and did not find."""
    s = empty_slide(prs, like)
    L, ry, w = frame_of(prs, like)
    head(s, "Sources, who paid for them, and what we could not find" if missing else "Sources and who paid for them", k, L, ry, w)
    two = len(items) > 7
    cw = (w - 0.5) / 2 if two or missing else w
    per = (len(items) + 1) // 2 if two else len(items)
    y0, y1 = ry + 0.24, (5.55 if two and missing else 6.85)
    step = min(0.72, (y1 - y0) / max(1, per))
    if step < 0.5:
        stop("too many sources for one page. Put the rest on a second list, or join the ones from one place.")
    for i, it in enumerate(items):
        x, y = L + (i // per) * (cw + 0.5), y0 + (i % per) * step
        a = text(s, x, y, cw, 0.25, it["name"], 14, k["main"], k["body"], True, "Source name")
        if width(it["name"], k["body"], 14, True) > cw:
            stop(f"source name too long for one line: {it['name']}")
        if it.get("url"):
            web_link(a, it["url"])
        sub = ". ".join(z for z in (it.get("used_for", ""), "Paid for by " + it["paid_by"] if it.get("paid_by") else "") if z)
        text(s, x, y + 0.24, cw, 0.22, sub, 12, k["grey"], k["body"], name="Source detail")
        if width(sub, k["body"], 12) > cw:
            stop(f"source detail too long for one line: {sub}")
    if missing:
        x, y = (L, 5.7) if two else (L + cw + 0.5, y0)
        ww = w if two else cw
        text(s, x, y, ww, 0.28, "We looked for these and did not find them", 14, k["ink"], k["body"], True, "Missing head")
        y += 0.32
        for m in missing:
            n = lines(m, k["body"], 14, ww)
            text(s, x, y, ww, 0.24 * n, m, 14, k["ink"], k["body"], name="Missing line")
            y += 0.24 * n + 0.08
        if y > 6.95:
            stop("the list of things not found is too long for the page")
    page_number(s, like, k, prs.slide_width / IN)
    return s


def authors(prs, like, k, people, title="Who made this deck"):
    """People only: photo, name and role."""
    s = empty_slide(prs, like)
    L, ry, w = frame_of(prs, like)
    head(s, title, k, L, ry, w)
    n = len(people)
    if n > 5:
        stop("five people at most on the authors page")
    cw = min(2.6, (w - 0.5 * (n - 1)) / n)
    for i, p in enumerate(people):
        x = L + i * (cw + 0.5)
        im = Image.open(p["photo"])
        pic = s.shapes.add_picture(p["photo"], Inches(x), Inches(ry + 0.5), Inches(cw), Inches(cw * 1.2))
        want, have = 1 / 1.2, im.width / im.height
        if have > want:
            pic.crop_left = pic.crop_right = (1 - want / have) / 2
        else:
            pic.crop_bottom = 1 - have / want
        pic.name = "Author photo"
        pic._element.nvPicPr.cNvPr.set("descr", f"Portrait of {p['name']}")
        y = ry + 0.5 + cw * 1.2 + 0.18
        text(s, x, y, cw, 0.34, p["name"], 18, k["ink"], k["title"], True, "Author name")
        text(s, x, y + 0.38, cw, 0.6, p["role"], 14, k["grey"], k["body"], name="Author role")
    page_number(s, like, k, prs.slide_width / IN)
    return s


def thanks(prs, like, k, d, L):
    s = empty_slide(prs, like)
    im = photo_page(prs, s, d["photo"], d.get("alt"), d.get("crop", 0.5), "Closing photo")
    t, sub = d.get("text", "Thank you"), d.get("sub", "")
    w = min(8.5, max(width(z, k["title"], 48) for z in t.split("\n")) + 0.3)
    w = max(w, min(8.5, max([width(z, k["body"], 18) for z in sub.split("\n")]) + 0.2))
    h1 = 0.8 * len(t.split("\n"))
    h = 0.3 + h1 + (0.15 + 0.34 * len(sub.split("\n")) if sub else 0)
    spot = place(im, w, h, L, d.get("place"))
    if spot is None:
        stop(f"{os.path.basename(d['photo'])} has no plain area for the words. Pick another photo, crop or place.")
    x, y = spot["x"], spot["y"]
    block(s, x, y, 0.9, 0.06, spot["ink"], "Closing bar")
    text(s, x, y + 0.24, w, h1, t, 48, spot["ink"], k["title"], name="Closing words")
    if sub:
        text(s, x, y + 0.39 + h1, w, h - 0.45 - h1, sub, 18, spot["ink"], k["body"], name="Closing line")
    photo_number(prs, s, im, k)
    print(f"thank you page: words at the {spot['where']}, contrast {spot['contrast']:.1f}")
    return s


# ------------------------------------------------------------------ order and page numbers
def order_slides(prs, wanted):
    ids = prs.slides._sldIdLst
    by = {prs.part.related_part(e.rId): e for e in list(ids)}
    for e in list(ids):
        ids.remove(e)
    for s in wanted:
        ids.append(by.pop(s.part))
    return list(by.values())


def drop(prs, elements):
    for e in elements:
        prs.part.drop_rel(e.rId)


def every_shape(shapes):
    for sh in shapes:
        yield sh
        if sh.shape_type == 6:
            yield from every_shape(sh.shapes)


def every_paragraph(slide):
    for sh in every_shape(slide.shapes):
        if sh.has_text_frame:
            for p in sh.text_frame.paragraphs:
                yield sh, p
        elif getattr(sh, "has_table", False) and sh.has_table:
            for row in sh.table.rows:
                for c in row.cells:
                    for p in c.text_frame.paragraphs:
                        yield sh, p


def rewrite(p, new):
    """Change a paragraph's words run by run: only the runs that hold the change are touched."""
    runs = p.runs
    old = "".join(r.text for r in runs)
    a = 0
    while a < min(len(old), len(new)) and old[a] == new[a]:
        a += 1
    b = 0
    while b < min(len(old), len(new)) - a and old[-1 - b] == new[-1 - b]:
        b += 1
    pos, put = 0, False
    mid, lo, hi = new[a:len(new) - b], a, len(old) - b
    for r in runs:
        s, e = pos, pos + len(r.text)
        pos = e
        if e < lo or s > hi or (e == lo and hi > lo and r is not runs[-1]):
            continue
        t = r.text
        r.text = t[:max(0, lo - s)] + ("" if put else mid) + t[max(0, min(len(t), hi - s)):]
        put = True


OTHER = re.compile(r"prospectus|report|filing|annual|book|paper|survey|document|transcript|presentation|pdf|study|draft|\bsource", re.I)


def is_source(sh, t):
    return sh.name.startswith("Source") or bool(re.match(r"\s*(sources?|notes?)\b\s*[:.]", t, re.I))


def move_refs(slide, page, new, contents_page=None, fixed=(), sure=()):
    """Page numbers written as words. Returns what was changed."""
    done, H = [], 7.5
    for sh, p in every_paragraph(slide):
        t = "".join(r.text for r in p.runs)
        if not t.strip() or any(f and f in t for f in fixed):
            continue
        alone = t.strip().isdigit()
        foot = sh.top is not None and sh.top / IN > H * 0.9
        if alone and ((foot and int(t) == page) or (page == contents_page and int(t) in new and ("page" in sh.name.lower() or sh.left / IN > 2))):
            if new[int(t)] != int(t):
                rewrite(p, t.replace(t.strip(), str(new[int(t)])))
                done.append((page, t.strip(), str(new[int(t)])))
            continue

        def f(m):
            tail = re.sub(r"\d+", lambda d: str(new.get(int(d.group()), int(d.group()))), m.group(4))
            return m.group(1) + m.group(2) + str(new.get(int(m.group(3)), int(m.group(3)))) + tail
        n = REF.sub(f, t)
        if n != t and (is_source(sh, t) or OTHER.search(t)) and not any(f and f in t for f in sure):   # "page 38" may be in another report
            done.append((page, "NOT MOVED, it may be a page of another document. Check it: " + t.strip()[:70], ""))
        elif n != t:
            rewrite(p, n)
            done.append((page, t.strip()[:70], n.strip()[:70]))
    return done


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for a in ("--deck", "--plan", "--out"):
        ap.add_argument(a, required=True)
    a = ap.parse_args()
    if os.path.abspath(a.deck) == os.path.abspath(a.out):
        stop("write to a new file. The old deck stays as it is.")
    base = os.path.dirname(os.path.abspath(a.plan))
    plan = json.load(open(a.plan, encoding="utf-8-sig"))
    secs = plan["sections"]
    prs = Presentation(a.deck)
    if abs(prs.slide_width / prs.slide_height - 16 / 9) > 0.01 or abs(prs.slide_width / IN - 13.333) > 0.05:
        stop("this tool needs a 13.33 x 7.5 inch deck")
    old = list(prs.slides)
    k = look_of(plan.get("look", "plain"), plan.get("match_look"))
    k.update(plan.get("fonts_and_colours", {}))
    for d in secs + ([plan["closing"]] if plan.get("closing") else []):
        d["photo"] = os.path.join(base, d["photo"])
    firsts = [d["first_page"] for d in secs]
    if firsts != sorted(set(firsts)) or firsts[0] < 2 or max(d["last_page"] for d in secs) > len(old):
        stop("section pages are not in order, or are outside the deck")
    new = {o: o + sum(o >= f for f in firsts) for o in range(1, len(old) + 1)}
    like = old[firsts[0] - 1]
    L = plan.get("left", frame_of(prs, like)[0])
    moved = []
    cp = plan.get("contents_page", "find")
    if cp == "find":
        cp = [i for i, s in enumerate(old, 1) if any(x.has_text_frame and re.fullmatch(
            r"\s*(table of )?(contents|agenda|index|what is in this deck)\s*", x.text_frame.text, re.I) for x in every_shape(s.shapes))]
        if len(cp) != 1:
            stop('I cannot tell which page is the contents page. Put "contents_page": 3 (its page number) in the plan, or null if there is none.')
        cp = cp[0]
        print(f"contents page: {cp}")
    for i, s in enumerate(old, 1):
        moved += move_refs(s, i, new, cp, plan.get("fixed_numbers", ()), plan.get("move_numbers", ()))
        if s.has_notes_slide:
            for p in s.notes_slide.notes_text_frame.paragraphs:
                t = "".join(r.text for r in p.runs)
                if any(new.get(int(v), int(v)) != int(v) for m in REF.finditer(t) for v in re.findall(r"\d+", m.group())):
                    moved.append((i, "NOT MOVED, in the speaker notes. Change it by hand if it means this deck: " + t[:70], ""))
    bars = bool(plan.get("section_bars"))
    opens = [opener(prs, like, secs, n, k, L, bars) for n in range(len(secs))]
    if plan.get("corner"):
        for n, d in enumerate(secs):
            for pg in range(d["first_page"], d["last_page"] + 1):
                corner(old[pg - 1], secs, n, k, prs.slide_width / IN - L, d["short"], bars)
    want = []
    for i, s in enumerate(old, 1):
        if i in firsts:
            want.append(opens[firsts.index(i)])
        want.append(s)
    if plan.get("closing"):
        want.append(thanks(prs, like, k, plan["closing"], L))
    order_slides(prs, want)
    prs.save(a.out)
    print(f"saved {a.out}: {len(want)} pages")
    print("page numbers moved (old page, old words, new words). Read each one:")
    for m in moved:
        print("  ", m)
    print("old to new pages:", ", ".join(f"{o}>{n}" for o, n in new.items() if o != n))


if __name__ == "__main__":
    main()
