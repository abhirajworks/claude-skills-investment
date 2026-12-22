"""One PDF of the whole library: a cover, the contents by deck section, then one page per form.

  python library_pdf.py <out.pdf>                         previews from the library
  python library_pdf.py <out.pdf> --look page|form        only the bank pages, or only the light forms
  python library_pdf.py <out.pdf> <folder> "<Brand>"      pictures named <id>.png in <folder>, e.g. from brand_library.py"""
import json
import os
import sys
import textwrap

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import options  # noqa: E402  for its font finder
import peek  # noqa: E402

LIB = os.path.join(os.path.dirname(HERE), "library", "templates")
look = sys.argv.pop(sys.argv.index("--look") + 1) if "--look" in sys.argv else ""
if look:
    sys.argv.remove("--look")
out = sys.argv[1]
folder = sys.argv[2] if len(sys.argv) > 2 else None
brand = sys.argv[3] if len(sys.argv) > 3 else "Standard"
DARK, MAIN, LINE = (10, 26, 41), (31, 78, 121), (188, 205, 224)
INK, GREY = (31, 31, 31), (125, 130, 135)
W, H, M = 1700, 2200, 70
font = options.font


def pic(tid):
    return os.path.join(folder, tid + ".png") if folder else peek.preview(tid)


rows = [r for r in json.load(open(os.path.join(LIB, "templates.json"), encoding="utf-8")) if os.path.isfile(pic(r["id"]))
        and (not look or (r.get("drawn") == "page") == (look == "page"))]
bank = sum(r.get("drawn") == "page" for r in rows)
rows.sort(key=lambda r: ((r.get("section") or "zz").split(";")[0].strip(), r.get("name") or r["id"]))


def wrap(d, text, f, x, y, width, fill, lead=8):
    avg = d.textlength("abcdefghij", font=f) / 10 or 10
    for line in textwrap.wrap(text or "", max(20, int(width / avg))):
        d.text((x, y), line, font=f, fill=fill)
        y += f.size + lead
    return y


pages = []
p = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(p)
d.rectangle([0, 0, W, 320], fill=DARK)
d.text((M, 120), f"{brand} slide template library", font=font(64, True), fill="white")
y = wrap(d, f"{len(rows)} whole slide design forms, drawn as editable PowerPoint shapes "
            f"on the {brand} template.", font(28), M, 430, W - 2 * M, INK) + 24
if bank < len(rows):
    y = wrap(d, f"{len(rows) - bank} light forms: blank words, white ground, no shadows and no dark background boxes. "
                "They can be drawn in any brand.", font(28), M, y, W - 2 * M, INK) + 24
if bank:
    y = wrap(d, f"{bank} bank pages: whole pages in the look of a bank's sector report, with their own fades, soft shadows, covers "
                "and dividers. Their words and numbers are made up: the skill puts the deal's facts in.", font(28), M, y, W - 2 * M, INK)
pages.append(p)

items, cur = [], None
for i, r in enumerate(rows, 1):
    s = (r.get("section") or "").split(";")[0].strip() or "Other"
    if s != cur:
        cur = s
        items.append(("SEC", s))
    items.append(("ROW", f"{i:>3}.  {r.get('name') or r['id']}", r["id"]))
for k in range(0, len(items), 58):
    p = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(p)
    d.text((M, M), "Contents" + ("" if k == 0 else " (continued)"), font=font(40, True), fill=DARK)
    d.line([M, M + 62, W - M, M + 62], fill=MAIN, width=3)
    y = M + 100
    for it in items[k:k + 58]:
        if it[0] == "SEC":
            y += 14
            d.text((M, y), it[1].upper(), font=font(24, True), fill=MAIN)
            y += 38
        else:
            d.text((M + 30, y), it[1], font=font(22), fill=INK)
            d.text((W - M - 320, y), it[2], font=font(22), fill=GREY)
            y += 32
    pages.append(p)

for i, r in enumerate(rows, 1):
    p = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(p)
    d.text((M, M - 14), f"{i} of {len(rows)}", font=font(22), fill=GREY)
    d.text((W - M - d.textlength(r["id"], font=font(22)), M - 14), r["id"], font=font(22), fill=GREY)
    y = M + 36
    d.text((M, y), r.get("name") or r["id"], font=font(40, True), fill=DARK)
    d.text((M, y + 54), r.get("section") or "", font=font(22), fill=MAIN)
    y += 94
    d.line([M, y, W - M, y], fill=MAIN, width=3)
    y += 24
    im = Image.open(pic(r["id"])).convert("RGB")
    iw = W - 2 * M
    im = im.resize((iw, int(im.height * iw / im.width)))
    p.paste(im, (M, y))
    d.rectangle([M - 1, y - 1, M + iw, y + im.height], outline=LINE)
    y += im.height + 40
    job = (r.get("job") or "").strip()
    for head, key in (("What it is for", "job"), ("When to use it", "use_when"), ("The form", "form"), ("What it needs", "slots")):
        v = (r.get(key) or "").strip()
        if not v or (key == "use_when" and v.rstrip(".") == job.rstrip(".")):
            continue
        d.text((M, y), head, font=font(24, True), fill=MAIN)
        y = wrap(d, v, font(26), M, y + 34, W - 2 * M, INK) + 16
        if y > H - M - 60:
            break
    pages.append(p)

pages[0].save(out, save_all=True, append_images=pages[1:], resolution=150.0)
print(out, "| pages", len(pages), "| forms", len(rows), "| MB", round(os.path.getsize(out) / 1e6, 1))
