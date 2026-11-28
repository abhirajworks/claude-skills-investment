"""Script gate for a design template. Checks slide 2 against fixed rules; optionally measures a reference PDF page too.
Usage: python gate.py <id> [<ref_page>]   e.g. python gate.py hub_fan. Set GATE_REF_PDF to a PDF to compare words with a page.
Writes gate_<id>.json. Nothing here is a judgement call."""
import json, re, sys
import fitz
from pptx import Presentation
from pptx.util import Emu
from pptx.enum.shapes import MSO_SHAPE_TYPE as T
from pptx.enum.dml import MSO_FILL
sys.stdout.reconfigure(encoding="utf-8")
import os
PDF = os.environ.get("GATE_REF_PDF", "")
tid = sys.argv[1]
pno = int(sys.argv[2]) if len(sys.argv) > 2 and PDF else 0

def ref(p):
    pg = fitz.open(PDF)[p - 1]
    d = pg.get_text("dict"); sizes = {}; words = 0
    for b in d["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                w = len(s["text"].split())
                if w:
                    words += w; k = round(s["size"] * 960 / pg.rect.width * 13.333 / 13.333, 1); sizes[k] = sizes.get(k, 0) + w
    dr = pg.get_drawings()
    fills = {tuple(round(c, 2) for c in x["fill"]) for x in dr if x.get("fill")}
    return dict(words=words, font_sizes=len(sizes), drawings=len(dr), fill_colours=len(fills), images=len(pg.get_images()))

def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]

def ratio(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)

def fillhex(sh):
    try:
        f = sh.fill
        if f.type == MSO_FILL.SOLID:
            return str(f.fore_color.rgb)
        if f.type == MSO_FILL.GRADIENT:
            return [str(s.color.rgb) for s in f.gradient_stops]
    except Exception:
        return None
    return None

flat = []
def walk(shs):
    for sh in shs:
        if sh.shape_type == T.GROUP:
            flat.append(sh); walk(sh.shapes)
        else:
            flat.append(sh)
prs = Presentation(tid + ".pptx")
s = prs.slides[1]
walk(s.shapes)
W, H = prs.slide_width, prs.slide_height
pics = sum(1 for x in flat if x.shape_type == T.PICTURE)
off = [x.name for x in flat if x.left is not None and (x.left < -9525 or x.top < -9525 or x.left + x.width > W + 9525 or x.top + x.height > H + 9525)]
words = bold = 0; sizes = {}; low = []; small = []; texts = []
for i, sh in enumerate(flat):
    if not getattr(sh, "has_text_frame", False) or not sh.text_frame.text.strip():
        continue
    cx, cy = sh.left + sh.width / 2, sh.top + sh.height / 2
    own = fillhex(sh); bg = None
    if own:
        bg = own
    else:
        for u in reversed(flat[:i]):
            if u.shape_type != T.GROUP and u.left is not None and u.left <= cx <= u.left + u.width and u.top <= cy <= u.top + u.height:
                f = fillhex(u)
                if f:
                    bg = f; break
    bgs = bg if isinstance(bg, list) else [bg or "FFFFFF"]
    texts.append(sh)
    for p in sh.text_frame.paragraphs:
        for r in p.runs:
            w = len(r.text.split())
            if not w:
                continue
            words += w
            pt = r.font.size.pt if r.font.size else None
            sizes[pt] = sizes.get(pt, 0) + w
            if r.font.bold:
                bold += w
            src = r.text.startswith("Source") or r.text.isupper() and sh.top < H * .05 or (pt == 9 and sh.top > H * .9)
            if pt and pt < 11 and not src:
                small.append((pt, r.text[:30]))
            try:
                col = str(r.font.color.rgb)
            except Exception:
                col = None
            if col:
                worst = min(ratio(col, b) for b in bgs)
                need = 3 if (pt or 12) >= 18 or (r.font.bold and (pt or 12) >= 14) else 4.5
                if worst < need:
                    low.append((round(worst, 2), col, bgs[0], r.text[:30]))
names = sum(1 for x in flat if re.match(r"^(Freeform|Rectangle|Oval|TextBox|Rounded Rectangle|Straight|Connector|Group|Shape|AutoShape)\b", x.name or ""))
b = ref(pno) if pno else dict(words=150, font_sizes=None, drawings=None, fill_colours=None, images=None)
res = dict(id=tid, ref_page=pno, ref=b, ours=dict(words=words, font_sizes=len(sizes), size_list={str(k): v for k, v in sorted(sizes.items(), key=lambda x: x[0] or 0)}, bold_pct=round(100 * bold / max(words, 1), 1), shapes=len(flat), pictures=pics, default_named_shapes=names),
           checks={"no pictures": pics == 0, "nothing off the slide": not off, "text 11 pt or more": not small, "contrast 4.5:1 (3:1 large)": not low, "words at or above reference page": words >= b["words"], "font sizes 5 or fewer, plus one display number": len([k for k in sizes if not k or k < 48]) <= 5, "bold under 30%": 100 * bold / max(words, 1) < 30, "shapes named for an analyst": names == 0, "icon groups have a real box": not [x.name for x in flat if x.shape_type == T.GROUP and (not x.width or not x.height)]},
           detail=dict(off=off[:5], small=small[:6], low_contrast=sorted(low)[:8]))
json.dump(res, open(f"gate_{tid}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(tid, "ref p%d:" % pno, b)
print("  ours:", res["ours"])
for k, v in res["checks"].items():
    print("  ", "PASS" if v else "FAIL", k)
print("  detail:", {k: v for k, v in res["detail"].items() if v})
