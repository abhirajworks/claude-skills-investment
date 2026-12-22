"""Real logos of the firms a slide talks about. The library holds none: they live in the deck's own work folder.

  python logos.py find "Firm name" ["Firm two" ...] [--site firm.com]    look only: where a logo is, how big, which firm. Downloads nothing
  python logos.py get "Firm name" --pick 1 --to <work>/logos [--site firm.com]    after the user says yes: save one, trimmed, with its source
  python logos.py add "Firm name" file.png --to <work>/logos [--also "Short name"]   use a file the user gave
  python logos.py sheet <work>/logos                                      one picture of every logo with its name, for the user to check
  python logos.py apply deck.pptx --logos <work>/logos [--out new.pptx]    put logos into a finished deck wherever a box holds just the firm's name

In a form: `place(slide, "Firm name", x, y, w, h)` in inches. It draws the logo inside the box and returns True. With no logo on
file it draws nothing, prints NO LOGO, and returns False, so the form draws its name plate. Folder: LOGO_DIR, set by fill.py.

A logo keeps its own colours and shape: it is never stretched, cropped, recoloured or redrawn. Logos in a row get the same
optical size, so a wide one and a square one weigh the same. A logo that would vanish on its ground gets a small plate.
"""
import csv
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "logo-finder/1.0"}
DROP = r"\b(ltd|limited|pvt|private|inc|llp|llc|plc|corp|corporation|company|co|group|the)\b"
_seen = {}


def slug(name):
    t = re.sub(r"[^a-z0-9 ]", " ", re.sub(r"['.]", "", name.lower().replace("&", " and ")))
    return "-".join(re.sub(DROP, " ", t).split()) or "-".join(t.split())


def _book(folder):
    try:
        return json.load(open(os.path.join(folder, "logos.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def path_of(name, folder=None):
    """The logo file for a firm, or None."""
    folder = folder or os.environ.get("LOGO_DIR", "")
    if not folder or not name.strip():
        return None
    k = slug(name)
    for key, d in _book(folder).items():
        if k == key or k in [slug(a) for a in d.get("also", [])]:
            p = os.path.join(folder, d["file"])
            return p if os.path.isfile(p) else None
    return None


# ---- drawing ---------------------------------------------------------------------------------------------
def _tone(p):
    """(pixel size, how light the logo is from 0 to 1)."""
    if p not in _seen:
        import numpy as np
        from PIL import Image
        im = Image.open(p).convert("RGBA")
        a = np.asarray(im).astype(float)
        m = a[..., 3] > 128
        _seen[p] = (im.size, float((a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114)[m].mean() / 255) if m.any() else .5)
    return _seen[p]


def needs_plate(p, ground):
    """The colour of the plate a logo needs to be seen on this ground, or None."""
    light = _tone(p)[1]
    gl = sum(int(ground[i:i + 2], 16) * k for i, k in ((0, .299), (2, .587), (4, .114))) / 255
    return "0B2A4A" if light > .80 and gl > .55 else "FFFFFF" if light < .62 and gl < .50 else None


def place(s, name, x, y, w, h, align="c", ground="FFFFFF", folder=None, fill=.36, say=True):
    """Draw the firm's logo inside the box x, y, w, h (inches). ground is the colour behind it. True when a logo was drawn."""
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches
    p = path_of(name, folder)
    if not p:
        if say and os.environ.get("LOGO_DIR"):
            print(f"NO LOGO for {name}: a name plate is drawn")
        return False
    pw, ph = _tone(p)[0]
    r = pw / ph
    hh = min(h, w / r, (fill * w * h / r) ** .5)                    # the same area for every logo, inside its box
    plate = needs_plate(p, ground)
    if plate:
        hh *= .78
    ww = hh * r
    if ww * hh < .045:                                              # a speck nobody can read: the name says more
        if say or os.environ.get("LOGO_DIR") is not None:
            print(f"LOGO TOO SMALL for its box: {name} stays as words")
        return False
    lx = x + {"c": (w - ww) / 2, "l": 0, "r": w - ww}[align]
    ly = y + (h - hh) / 2
    if plate:
        pad = max(hh * .20, min(.07, h * .12))
        lx += {"c": 0, "l": pad, "r": -pad}[align]
        b = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(lx - pad), Inches(ly - pad), Inches(ww + 2 * pad), Inches(hh + 2 * pad))
        b.adjustments[0] = .12
        b.fill.solid()
        b.fill.fore_color.rgb = RGBColor.from_string(plate)
        b.line.fill.background()
        b.shadow.inherit = False
        b.name = "Logo plate"
    pic = s.shapes.add_picture(p, Inches(lx), Inches(ly), Inches(ww), Inches(hh))
    pic.name = "Logo: " + name
    pic._element.nvPicPr.cNvPr.set("descr", name + " logo")
    if pw / ww < 150:
        print(f"LOGO SMALL {name}: {pw} px over {ww:.1f} in looks soft, find a larger file")
    return True


# ---- getting a file ready --------------------------------------------------------------------------------
def clean(data, kind=""):
    """Bytes to a trimmed picture with a clear ground. SVG is drawn large first."""
    from PIL import Image, ImageDraw
    if kind == "svg" or data.lstrip()[:5] in (b"<?xml", b"<svg "):
        import fitz
        pg = fitz.open(stream=data, filetype="svg")[0]
        data = pg.get_pixmap(matrix=fitz.Matrix(*[1600 / max(pg.rect.width, 1)] * 2), alpha=True).tobytes("png")
    im = Image.open(io.BytesIO(data))
    if getattr(im, "n_frames", 1) > 1:                             # an icon file holds many sizes: take the largest
        try:
            im.size = max(im.info.get("sizes", [im.size]))
        except Exception:
            pass
    im = im.convert("RGBA")
    if im.getextrema()[3][0] > 250:                                # no clear ground: take a plain white one out, from the edge inwards
        rgb = Image.new("RGB", (im.width + 4, im.height + 4), "white")
        rgb.paste(im.convert("RGB"), (2, 2))
        if all(min(rgb.getpixel(q)) > 240 for q in ((3, 3), (im.width, 3), (3, im.height), (im.width, im.height))):
            ImageDraw.floodfill(rgb, (0, 0), (255, 0, 254), thresh=30)
            import numpy as np
            q, a = np.asarray(rgb)[2:-2, 2:-2], np.array(im)
            a[(q == (255, 0, 254)).all(-1)] = (255, 255, 255, 0)
            im = Image.fromarray(a, "RGBA")
    box = im.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()
    if not box:
        raise SystemExit("STOP: the picture is empty")
    return im.crop(box)


def save(name, im, folder, source, licence="", also=()):
    os.makedirs(folder, exist_ok=True)
    k = slug(name)
    f = os.path.join(folder, k + ".png")
    im.save(f)
    b = _book(folder)
    b[k] = dict(name=name, file=k + ".png", also=list(also), source=source)
    json.dump(b, open(os.path.join(folder, "logos.json"), "w", encoding="utf-8"), indent=1)
    log = os.path.join(folder, "credits.tsv")
    new = not os.path.exists(log)
    with open(log, "a", newline="", encoding="utf-8") as h:
        t = csv.writer(h, delimiter="\t")
        if new:
            t.writerow(["firm", "file", "source", "licence", "note"])
        t.writerow([name, k + ".png", source, licence, "trade mark of its owner"])
    print(f"saved {f} {im.width} x {im.height} px" + ("  SMALL: under 500 px wide, look for a larger one" if im.width < 500 and im.height < 400 else ""))


# ---- looking for a logo ----------------------------------------------------------------------------------
def _get(url, tries=3):
    for k in range(tries):
        try:
            time.sleep(.6)
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25).read()
        except Exception as e:
            if getattr(e, "code", 0) in (429, 503) and k < tries - 1:
                time.sleep(min(int(e.headers.get("Retry-After") or 8), 30))
                continue
            print("  could not read", url.split("?")[0], "-", e)
            return b""


def _api(host, **p):
    d = _get(f"https://{host}/w/api.php?" + urllib.parse.urlencode(dict(p, format="json")))
    return json.loads(d) if d else {}


def candidates(name, site=""):
    """Every logo found for a firm, best first. Reads details only. Wikidata knows which firm a logo belongs to."""
    out, guess, what = [], "", "from the site you gave"
    ids = [e["id"] for e in _api("www.wikidata.org", action="wbsearchentities", search=name, language="en", limit=5).get("search", [])]
    if ids:
        ents = _api("www.wikidata.org", action="wbgetentities", ids="|".join(ids), props="labels|descriptions|claims", languages="en").get("entities", {})
        for i in ids:
            e = ents.get(i, {})
            c = e.get("claims", {})
            val = lambda pid: [q["mainsnak"]["datavalue"]["value"] for q in sorted(c.get(pid, []), key=lambda q: q.get("rank") != "preferred")  # noqa: E731
                               if q["mainsnak"].get("datavalue") and q.get("rank") != "deprecated" and not q.get("qualifiers", {}).get("P582")]
            web = (val("P856") or [""])[0]
            for f in val("P154")[:2]:
                r = _api("commons.wikimedia.org", action="query", titles="File:" + f, prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth=1280,
                         iiextmetadatafilter="LicenseShortName")
                inf = (list(r.get("query", {}).get("pages", {}).values()) or [{}])[0].get("imageinfo")
                if inf:
                    n = inf[0]
                    out.append(dict(firm=e.get("labels", {}).get("en", {}).get("value", name), what=e.get("descriptions", {}).get("en", {}).get("value", ""), web=web,
                                    file=f, url=n["thumburl"] if n["mime"] != "image/png" or n["width"] > 1600 else n["url"], page=n["descriptionurl"], w=n["width"], h=n["height"],
                                    kb=round(n["size"] / 1024), vector="svg" in n["mime"], licence=n.get("extmetadata", {}).get("LicenseShortName", {}).get("value", "")))
            if web and not guess:
                guess, what = web, "own site of: " + e.get("labels", {}).get("en", {}).get("value", name) + ", " + e.get("descriptions", {}).get("en", {}).get("value", "")
    site = site or ("" if out else guess)
    if site:                                                       # the firm's own home page, when no logo is on record
        base = site if site.startswith("http") else "https://" + site
        html = _get(base, 1).decode("utf-8", "ignore")
        tags = re.findall(r"<(?:img|link|meta)\b[^>]*>", html, re.I)
        urls = []
        for t in tags:
            u = re.search(r"""(?:src|href|content)=["']([^"']+\.(?:svg|png|webp|jpe?g)(?:\?[^"']*)?)["']""", t, re.I)
            if u and re.search(r"logo|apple-touch-icon|og:image", t, re.I):
                urls.append((0 if "logo" in u.group(1).lower() and ".svg" in u.group(1).lower() else 1 if "logo" in t.lower() else 2, urllib.parse.urljoin(base, u.group(1))))
        for _, u in sorted(dict.fromkeys(urls))[:4]:
            out.append(dict(firm=name, what=what, web=base, file=os.path.basename(urllib.parse.urlparse(u).path), url=u, page=base, w=0, h=0, kb=0,
                            vector=".svg" in u.lower(), licence="site of the firm"))
    return out


def find(names, site=""):
    for n in names:
        c = candidates(n, site)
        print(f"\n{n}" + ("" if c else ": NO LOGO FOUND. Ask the user for the file, or keep the name plate"))
        for i, d in enumerate(c, 1):
            size = ("drawing, any size" if d["vector"] else f"{d['w']} x {d['h']} px") if d["w"] or d["vector"] else "size not known"
            print(f"  {i}. {d['firm']} ({d['what']}) {d['web']}\n     {d['file']}, {size}, {d['kb'] or '?'} KB, {d['licence']}\n     {d['page']}")
    print("\nNothing was downloaded. Check that each one is the right firm, show the list to the user, and get a yes before `get`.")


def get(name, pick, folder, site="", also=()):
    c = candidates(name, site)
    if not 1 <= pick <= len(c):
        raise SystemExit(f"STOP: no logo number {pick} for {name}")
    d = c[pick - 1]
    save(name, clean(_get(d["url"]), "svg" if d["url"].lower().split("?")[0].endswith(".svg") else ""), folder, d["page"], d["licence"], also)


def sheet(folder):
    from PIL import Image, ImageDraw
    b = _book(folder)
    cw, ch, n = 300, 200, 4
    im = Image.new("RGB", (cw * n, ch * max(1, -(-len(b) // n))), "white")
    d = ImageDraw.Draw(im)
    for i, v in enumerate(b.values()):
        x, y = i % n * cw, i // n * ch
        lg = Image.open(os.path.join(folder, v["file"])).convert("RGBA")
        light = _tone(os.path.join(folder, v["file"]))[1] > .8
        d.rectangle((x + 6, y + 6, x + cw - 6, y + ch - 36), fill="#0B2A4A" if light else "white", outline="#D0D2D5")
        lg.thumbnail((cw - 50, ch - 80), Image.LANCZOS)
        im.paste(lg, (x + (cw - lg.width) // 2, y + (ch - 30 - lg.height) // 2), lg)
        d.text((x + 10, y + ch - 30), v["name"], fill="#1E2227", font_size=16)
    f = os.path.join(folder, "logos_sheet.png")
    im.save(f)
    print(f)


def apply(deck, folder, out=""):
    """A finished deck: where a box holds just a firm's name and the logo is on file, the logo takes its place."""
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.dml import MSO_FILL
    from pptx.util import Pt
    E = 914400
    prs = Presentation(deck)
    n = 0
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    for k, s in enumerate(prs.slides, 1):
        flat = []

        def walk(shapes):                                           # groups drawn at their own scale only
            for q in shapes:
                if q.shape_type == 6:
                    f = q._element.grpSpPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}xfrm")
                    if f is not None and f.chOff.x == f.off.x and f.chOff.y == f.off.y and f.chExt.cx == f.ext.cx and f.chExt.cy == f.ext.cy:
                        walk(q.shapes)
                else:
                    flat.append(q)
        walk(s.shapes)
        ttl = s.shapes.title._element if s.shapes.title is not None else None
        for i, x in enumerate(flat):
            if x._element is ttl or not x.has_text_frame or not x.text_frame.text.strip() or not path_of(x.text_frame.text, folder):
                continue
            t = x.text_frame.text.strip()
            g = "FFFFFF"
            for q in flat[:i + 1]:                                  # the topmost plain fill behind the name
                try:
                    if q.left <= x.left + x.width // 2 <= q.left + q.width and q.top <= x.top + x.height // 2 <= q.top + q.height and q.fill.type == MSO_FILL.SOLID:
                        g = str(q.fill.fore_color.rgb)
                except Exception:
                    pass
            if x.width < .5 * E or x.height < .16 * E:
                print(f"slide {k}: the box for {t} is too small for a logo, kept as words")
                continue
            m, tf, p0 = .04, x.text_frame, x.text_frame.paragraphs[0]
            al = {PP_ALIGN.CENTER: "c", PP_ALIGN.RIGHT: "r"}.get(p0.alignment, "l")
            pt = next((r.font.size.pt for r in p0.runs if r.font.size), 12)
            bh = x.height / E
            h = min(bh - 2 * m, max(.34, pt * 3 / 72))               # about as tall as two lines of the name it replaces
            top = x.top / E + {MSO_ANCHOR.MIDDLE: (bh - h) / 2, MSO_ANCHOR.BOTTOM: bh - h - m}.get(tf.vertical_anchor, m)
            own = None
            try:                                                    # a dark box of its own turns white with its colour as the edge
                if x.fill.type == MSO_FILL.SOLID and needs_plate(path_of(t, folder), g) == "FFFFFF":
                    own = str(x.fill.fore_color.rgb)
            except Exception:
                pass
            if own:
                g = "FFFFFF"
            if place(s, t, x.left / E + m, top, x.width / E - 2 * m, h, al, ground=g, folder=folder, say=False):
                x.text_frame.clear()
                if own:
                    x.fill.solid()
                    x.fill.fore_color.rgb = RGBColor.from_string("FFFFFF")
                    x.line.color.rgb, x.line.width = RGBColor.from_string(own), Pt(1.5)
                n += 1
    f = out or os.path.splitext(deck)[0] + "_logos.pptx"
    prs.save(f)
    print(f"{n} logos placed in {f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]

    def opt(k, d=""):
        if k in a:
            i = a.index(k)
            v = a[i + 1]
            del a[i:i + 2]
            return v
        return d
    site, to, pick, also, lg, out = opt("--site"), opt("--to", "logos"), int(opt("--pick", "1")), opt("--also"), opt("--logos", "logos"), opt("--out")
    also = [z.strip() for z in also.split(",") if z.strip()]
    if len(a) < 2:
        print(__doc__)
    elif a[0] == "find":
        find(a[1:], site)
    elif a[0] == "get":
        get(a[1], pick, to, site, also)
    elif a[0] == "add":
        save(a[1], clean(open(a[2], "rb").read(), "svg" if a[2].lower().endswith(".svg") else ""), to, "file from the user", "", also)
    elif a[0] == "sheet":
        sheet(a[1])
    elif a[0] == "apply":
        apply(a[1], lg, out)
