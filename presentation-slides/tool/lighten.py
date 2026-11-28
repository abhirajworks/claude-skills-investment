"""Take the blue out of background boxes only. The user's rule (2026-11-10): shapes, rings, arrows, charts and
small marks stay exactly as drawn. Only a plain rectangle or rounded rectangle filled dark blue that works as a
background (a panel, a field, a card, 2.5 square inches or more) changes: a whole field goes to a very pale tint,
a card goes to white with a thin blue outline. Text and icon lines on those boxes are recoloured to read.

  python lighten.py file.pptx [more.pptx ...]      changes the files in place"""
import re
import sys

from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor

NAVY, BLUE, PALE, PALEST, WHITE = "0B5078", "2A7CAB", "C9E2F0", "EEF5FA", "FFFFFF"
RULE = "A9CDE2"
TEXT_BLUE = "1F6A96"                  # blue text that reads on white and on the pale tint (5:1)                       # a separator line that used to be white on dark
FIELD, BIG = 15.0, 3.0                # square inches; the slide is 100


def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def bluish(h):
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return b >= r + 30 and b >= g


BOXES = ("rect", "roundRect", "snip1Rect", "snip2SameRect", "round1Rect", "round2SameRect")
CARD, FIELD_AREA = 2.5, 15.0


PANEL_NAME = re.compile(r"(panel|field|column|card|ground|backdrop)( shape)?$", re.I)


def is_box(sh):
    """A background box: a plain rectangle, a freeform drawn as a rectangle, or a shape named as a panel or field.
    Rings, arrows, chevrons, wedges, blades, waves and every chart part are not boxes and are never touched."""
    sp = sh._element.find(qn("p:spPr"))
    if sp is None:
        return False
    g = sp.find(qn("a:prstGeom"))
    if g is not None and g.get("prst") in BOXES:
        return True
    if PANEL_NAME.search(sh.name or ""):
        return True
    pts = [(e.get("x"), e.get("y")) for e in sp.iter(qn("a:pt"))]
    return bool(pts) and len({x for x, _ in pts}) == 2 and len({y for _, y in pts}) == 2


def new_fill(h, area, gradient=False):
    """Only called for background boxes. Strong blue goes; light blue and every other colour stays."""
    h = h.upper()
    if gradient or not bluish(h) or lum(h) >= .3 or area < CARD:
        return h
    return PALEST if area >= FIELD_AREA else WHITE


def area(sh):
    try:
        return (Emu(sh.width).inches * Emu(sh.height).inches)
    except Exception:
        return 0


def flat(shapes, out, icon=False):
    for sh in shapes:
        ic = icon or "icon" in (sh.name or "").lower()
        if sh.shape_type == 6:         # group
            flat(sh.shapes, out, ic)
        else:
            out.append((sh, ic))
    return out


def fill_of(sh):
    """The solid colour of a shape, or the mean of its gradient stops, or None."""
    sp = sh._element.find(qn("p:spPr"))
    if sp is None:
        return None
    s = sp.find(qn("a:solidFill"))
    if s is not None:
        c = s.find(qn("a:srgbClr"))
        return c.get("val").upper() if c is not None else None
    g = sp.find(qn("a:gradFill"))
    if g is not None:
        vals = [c.get("val") for c in g.iter(qn("a:srgbClr"))]
        if vals:
            rgb = [sum(int(v[i:i + 2], 16) for v in vals) // len(vals) for i in (0, 2, 4)]
            return "".join(f"{x:02X}" for x in rgb)
    return None


def lighten_slide(slide):
    items = flat(slide.shapes, [])
    changed = 0
    # 1. fills
    for sh, _ in items:
        sp = sh._element.find(qn("p:spPr"))
        if sp is None or getattr(sh, "is_placeholder", False):
            continue
        if not is_box(sh):
            continue
        a = area(sh)
        s = sp.find(qn("a:solidFill"))
        if s is not None:
            for c in s.iter(qn("a:srgbClr")):
                v = new_fill(c.get("val"), a)
                if v != c.get("val").upper():
                    c.set("val", v)
                    changed += 1
                    if v == WHITE:
                        sh.line.color.rgb = RGBColor.from_string(RULE)
                        sh.line.width = Pt(0.75)

    def under(i):
        sh = items[i][0]
        try:
            cx, cy = sh.left + sh.width // 2, sh.top + sh.height // 2
        except Exception:
            return WHITE
        for u, _ in reversed(items[:i]):
            f = fill_of(u)
            try:
                if f and u.left <= cx <= u.left + u.width and u.top <= cy <= u.top + u.height:
                    return f
            except Exception:
                continue
        return WHITE

    # 2. text and lines that now sit on a light ground
    for i, (sh, icon) in enumerate(items):
        own = fill_of(sh)
        ground = own or under(i)
        if lum(ground) < .45:
            continue                   # still on a dark ground; leave it
        for c in sh._element.iter(qn("a:srgbClr")):
            par = c.getparent()
            gp = par.getparent() if par is not None else None
            if gp is None:
                continue
            tag = gp.tag
            v = c.get("val").upper()
            if tag in (qn("a:rPr"), qn("a:defRPr"), qn("a:endParaRPr")):
                if lum(v) > .6:
                    c.set("val", NAVY)
                    changed += 1
                elif lum(v) > .15 and bluish(v):
                    c.set("val", TEXT_BLUE)
                    changed += 1
            elif tag == qn("a:ln"):
                if lum(v) > .8 and own is None:
                    c.set("val", NAVY if icon else RULE)
                    changed += 1
    return changed


SHADOW_TAGS = ("outerShdw", "innerShdw", "prstShdw")
AFTER_EFFECT = ("scene3d", "sp3d", "extLst")
RISK_RED = "B3261E"          # dark enough for text on white (6.5 to 1)


def no_shadows(slide):
    """Ban every shadow. The theme gives every shape a drop shadow unless it says otherwise, so say it on all of them:
    an empty effect list, the theme effect reference set to none, and no shadow element left anywhere, text included."""
    root = slide._element
    for tag in SHADOW_TAGS:
        for e in list(root.iter(qn("a:" + tag))):
            e.getparent().remove(e)
    for el in root.iter(qn("p:sp"), qn("p:cxnSp"), qn("p:pic"), qn("p:grpSp"), qn("p:graphicFrame")):
        sp = el.find(qn("p:grpSpPr")) if el.tag == qn("p:grpSp") else el.find(qn("p:spPr"))
        if sp is not None and sp.find(qn("a:effectLst")) is None:
            eff = sp.makeelement(qn("a:effectLst"), {})
            nxt = next((c for c in sp if c.tag in [qn("a:" + t) for t in AFTER_EFFECT]), None)
            if nxt is not None:
                nxt.addprevious(eff)
            else:
                sp.append(eff)
        st = el.find(qn("p:style"))
        if st is not None:
            ref = st.find(qn("a:effectRef"))
            if ref is not None:
                ref.set("idx", "0")


TAKEAWAY = re.compile(r"^(Next step|Main risk|So what|At stake) (band|heading)$")


def _walk(shapes):
    for sh in shapes:
        yield sh
        if sh.shape_type == 6:
            yield from _walk(sh.shapes)


def plain_takeaways(slide):
    """The boxed pair at the foot (Next step, Main risk; or So what; or At stake) becomes plain text:
    no fill, no pill, a thin rule above, a thin divider between the two. The words are not touched."""
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_CONNECTOR
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Pt
    bands = {}
    for sh in _walk(slide.shapes):
        m = TAKEAWAY.match(sh.name or "")
        if not m:
            continue
        sh.fill.background()
        sh.line.fill.background()
        if m.group(2) == "band":
            bands[m.group(1)] = sh
        elif sh.has_text_frame:
            col = RISK_RED if m.group(1) == "Main risk" else NAVY
            for para in sh.text_frame.paragraphs:
                para.alignment = PP_ALIGN.LEFT
                for r in para.runs:
                    r.font.color.rgb = RGBColor.from_string(col)
            sh.text_frame.margin_left = 0
    if not bands:
        return 0

    def rule(x1, y1, x2, y2, name):
        c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
        c.line.color.rgb = RGBColor.from_string(RULE)
        c.line.width = Pt(0.75)
        c.name = name
        return c
    left = min(b.left for b in bands.values())
    right = max(b.left + b.width for b in bands.values())
    top = min(b.top for b in bands.values())
    bottom = max(b.top + b.height for b in bands.values())
    rule(left, top - Emu(45720), right, top - Emu(45720), "Takeaway rule")
    if len(bands) == 2:
        a_, b_ = sorted(bands.values(), key=lambda x: x.left)
        mid = (a_.left + a_.width + b_.left) // 2
        rule(mid, top + Emu(36000), mid, bottom - Emu(36000), "Takeaway divider")
    return len(bands)


def lighten_pptx(path):
    prs = Presentation(path)
    n = sum(lighten_slide(s) for s in prs.slides)
    for s in prs.slides:
        plain_takeaways(s)
        no_shadows(s)
    prs.save(path)
    return n


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p, lighten_pptx(p))
