"""Draw a first draft of a slide from a PDF page. No model needed: the script reads the page's own shapes and text.

  python trace_page.py page.pdf --pages 3,7-9 --out draft.pptx
  python trace_page.py mine.pdf --pages all --out draft.pptx --keep-text      only for a file the user owns

Writes one slide per page with editable shapes, and draft_notes.txt: the grid, sizes, colours, fades and what is left to do.
Read the notes first; they replace most looks at the page.
Form only: words become sample words, digits become 0, and photos, logos and icons become empty named slots.
Some simple icons and firm marks still come through as shapes: look for them, above all in the corners, and delete them.
It is a start, not a finished form: fades are matched to a two colour fade, and nothing takes new data yet.
"""
import argparse
import collections
import os
import re
import statistics
import sys

import fitz
import numpy as np
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt
from lxml import etree

SW, SH = 12192000, 6858000
WORDS = "point name with one short line of text that shows the main idea and why it counts for this part".split()
MAX_SHAPES = 700


def page_list(text, count):
    if text == "all":
        return list(range(1, count + 1))
    out = []
    for p in text.split(","):
        a, _, b = p.partition("-")
        out += range(int(a), int(b or a) + 1)
    bad = [p for p in out if not 1 <= p <= count]
    if bad:
        raise SystemExit(f"ERROR: the file has {count} pages, so these do not exist: {bad}")
    return out


def sample(text, n=[0]):
    """Neutral words of the same length, so the box still shows how much text the form takes."""
    if not re.search(r"[^\W\d_]", text):
        return re.sub(r"\d", "0", text)
    out, size = [], len(text.strip())
    while len(" ".join(out)) < size - 2:
        out.append(WORDS[n[0] % len(WORDS)])
        n[0] += 1
    t = " ".join(out)[:max(size, 2)].rstrip()
    return t[:1].upper() + t[1:] if text.strip()[:1].isupper() else t


def rgb(c):
    return RGBColor(*[int(max(0, min(255, round(v)))) for v in c])


def hexa(c):
    return "%02X%02X%02X" % tuple(int(max(0, min(255, round(v)))) for v in c)


class Tracer:
    def __init__(self, page, slide, keep, font):
        self.p, self.s, self.keep, self.font = page, slide, keep, font
        r = page.rect
        self.k = min(SW / r.width, SH / r.height)
        self.ox, self.oy = (SW - r.width * self.k) / 2 - r.x0 * self.k, (SH - r.height * self.k) / 2 - r.y0 * self.k
        self.z = 900 / r.width
        x = page.get_pixmap(matrix=fitz.Matrix(self.z, self.z), alpha=False)
        self.im = np.frombuffer(x.samples, np.uint8).reshape(x.height, x.width, 3).astype(float)
        self.n, self.todo, self.fades, self.slots = 0, [], [], []
        self.sizes, self.fills = collections.Counter(), collections.Counter()
        self.xs, self.ys = collections.Counter(), collections.Counter()
        self.words = [fitz.Rect(w[:4]) for w in page.get_text("words")]
        slide.shapes.turbo_add_enabled = True

    def X(self, v):
        return int(v * self.k + self.ox)

    def Y(self, v):
        return int(v * self.k + self.oy)

    def inch(self, r):
        return "x %.2f y %.2f w %.2f h %.2f" % (self.X(r.x0) / 914400, self.Y(r.y0) / 914400, r.width * self.k / 914400,
                                                r.height * self.k / 914400)

    def crop(self, r):
        r = (r & self.p.rect) - (self.p.rect.x0, self.p.rect.y0, self.p.rect.x0, self.p.rect.y0)
        a = self.im[int(r.y0 * self.z):max(int(r.y0 * self.z) + 1, int(r.y1 * self.z)),
                    int(r.x0 * self.z):max(int(r.x0 * self.z) + 1, int(r.x1 * self.z))]
        return a if a.size else None

    def box(self, r, kind=MSO_SHAPE.RECTANGLE, name=None):
        sh = self.s.shapes.add_shape(kind, self.X(r.x0), self.Y(r.y0), max(1, int(r.width * self.k)), max(1, int(r.height * self.k)))
        sh.shadow.inherit = False
        sh.line.fill.background()
        if name:
            sh.name = name
        self.n += 1
        return sh

    # areas the page paints with a fade or a picture
    def painted(self, r, is_image):
        r = r & self.p.rect
        if r.is_empty or r.width * self.k < 30000 or r.height * self.k < 30000:
            return
        a = self.crop(r)
        if a is None:
            return
        col, row = np.median(a, axis=0), np.median(a, axis=1)
        hor = np.ptp(col, axis=0).max() >= np.ptp(row, axis=0).max()
        line = col if hor else row
        m = max(1, len(line) // 12)
        c0, c1 = np.median(line[:m], axis=0), np.median(line[-m:], axis=0)
        model = c0 + (c1 - c0) * np.linspace(0, 1, len(line))[:, None]
        full = model[None, :, :] if hor else model[:, None, :]
        miss = np.abs(a - full).max(axis=2)
        plain = np.median(miss) < 14 and (miss < 24).mean() > (.62 if is_image else .5)
        area = r.get_area() / self.p.rect.get_area()
        if is_image and r.height * self.k < 600000 and sum((q & r).get_area() for q in self.words) > .45 * r.get_area():
            return                                                                      # a glow behind live text
        if area > .3 and (miss < 22).mean() < .93:                                      # would hide what lies under it
            if is_image and area < .9:
                self.slot(r, "Photo slot") if (np.median(a.reshape(-1, 3), axis=0) < 236).any() else None
            self.todo.append(f"large picture or fade at {self.inch(r)}: look at the page")
            return
        if plain:
            if min(c0.min(), c1.min()) > 250:
                return
            sh = self.box(r, name="Fade" if np.abs(c1 - c0).max() > 8 else "Fill")
            if np.abs(c1 - c0).max() > 8:
                sh.fill.gradient()
                sh.fill.gradient_angle = 0 if hor else 270
                st = sh.fill.gradient_stops
                st[0].color.rgb, st[1].color.rgb = rgb(c0), rgb(c1)
                st[0].position, st[1].position = 0, 1
                self.fades.append(f"{self.inch(r)}: {hexa(c0)} to {hexa(c1)}, {'left to right' if hor else 'top to bottom'}")
            else:
                sh.fill.solid()
                sh.fill.fore_color.rgb = rgb((c0 + c1) / 2)
        elif is_image:
            self.slot(r, "Photo slot" if area > .06 else "Logo or icon slot")
        else:
            sh = self.box(r, name="Fill to check")
            sh.fill.solid()
            sh.fill.fore_color.rgb = rgb(np.median(a.reshape(-1, 3), axis=0))
            self.todo.append(f"a fade in more than two colours at {self.inch(r)}")

    def slot(self, r, name):
        sh = self.box(r, name=name)
        sh.fill.solid()
        sh.fill.fore_color.rgb = RGBColor(0xE9, 0xED, 0xF1)
        sh.line.color.rgb = RGBColor(0xB4, 0xBE, 0xC8)
        sh.line.width = Pt(.75)
        sh.line.dash_style = MSO_LINE.DASH
        self.slots.append(f"{name}: {self.inch(r)}")

    # small detailed drawings that lie together are icons or logos: art is never copied
    def art(self, draws):
        wide = self.p.rect.width
        lim = wide * .1

        def drawn(d):
            big, n = max(d["rect"].width, d["rect"].height), len(d["items"])
            curves = sum(q[0] == "c" for q in d["items"])
            letters = n >= 40 and curves > .25 * n and d.get("fill") and d["rect"].width < .35 * wide and d["rect"].height < .15 * wide
            return letters or (big < lim and n >= 9) or (big < .025 * wide and n >= 5)

        cand = [(i, fitz.Rect(d["rect"]), len(d["items"])) for i, d in enumerate(draws) if drawn(d)]
        groups = []
        for i, r, n in cand:
            near = r + (-2, -2, 2, 2)
            hit = [g for g in groups if g[0].intersects(near)]
            g = [fitz.Rect(r), {i}, n]
            for h in hit:
                g = [g[0] | h[0], g[1] | h[1], g[2] + h[2]]
                groups.remove(h)
            groups.append(g)
        return [g for g in groups if g[2] >= 14 and g[0].width < .4 * wide and g[0].height < lim * 1.6]

    def path(self, d):
        fill, line, r = d.get("fill"), d.get("color"), d["rect"]
        if fill is None and line is None:
            return
        if fill is not None and line is None and min(fill) > .985 and r.get_area() > .9 * self.p.rect.get_area():
            return
        it = d["items"]
        if len(it) == 1 and it[0][0] == "re":
            sh = self.box(it[0][1])
        else:
            subs, cur = [], []
            for q in it:
                if q[0] == "l":
                    seg = [q[1], q[2]]
                elif q[0] == "c":
                    b = q[1:]
                    seg = [fitz.Point(*[(1 - t) ** 3 * b[0][j] + 3 * (1 - t) ** 2 * t * b[1][j] + 3 * (1 - t) * t * t * b[2][j]
                                        + t ** 3 * b[3][j] for j in (0, 1)]) for t in np.linspace(0, 1, 9)]
                elif q[0] == "re":
                    v = q[1]
                    seg = [v.tl, v.tr, v.br, v.bl, v.tl]
                else:
                    v = q[1]
                    seg = [v.ul, v.ur, v.lr, v.ll, v.ul]
                if cur and q[0] not in ("re", "qu") and abs(cur[-1] - seg[0]) < .05:
                    cur += seg[1:]
                else:
                    if cur:
                        subs.append(cur)
                    cur = list(seg)
            subs.append(cur)
            pt = lambda v: (self.X(v.x), self.Y(v.y))
            fb = self.s.shapes.build_freeform(*pt(subs[0][0]), 1.0)
            for m, c in enumerate(subs):
                if m:
                    fb.move_to(*pt(c[0]))
                fb.add_line_segments([pt(v) for v in c[1:]], close=fill is not None or bool(d.get("closePath")))
            sh = fb.convert_to_shape()
            sh.shadow.inherit = False
            self.n += 1
        if fill is None:
            sh.fill.background()
        else:
            sh.fill.solid()
            sh.fill.fore_color.rgb = rgb([v * 255 for v in fill])
            self.fills[hexa([v * 255 for v in fill])] += r.get_area()
            op = d.get("fill_opacity")
            if op is not None and op < .99:
                etree.SubElement(sh.fill._xPr.find(".//" + qn("a:srgbClr")), qn("a:alpha")).set("val", str(int(op * 100000)))
        if line is None:
            sh.line.fill.background()
        else:
            sh.line.color.rgb = rgb([v * 255 for v in line])
            sh.line.width = Pt(max(.25, (d.get("width") or .5) * self.k / 12700))
            if re.search(r"\d", (d.get("dashes") or "").split("]")[0]):
                sh.line.dash_style = MSO_LINE.DASH
        if r.width * self.k > 600000 or r.height * self.k > 400000:
            for v in (r.x0, r.x1):
                self.xs[round(self.X(v) / 914400, 1)] += 1
            for v in (r.y0, r.y1):
                self.ys[round(self.Y(v) / 914400, 1)] += 1

    def colour(self, sp):
        v = sp["color"]
        c = np.array([v >> 16, v >> 8 & 255, v & 255], float)
        a = self.crop(fitz.Rect(sp["bbox"]))
        if a is None:
            return c
        q = a.reshape(-1, 3)
        bg = np.median(q, axis=0)
        if np.abs(c - bg).max() < 70 or np.abs(q - c).max(axis=1).min() > 60:      # the stored colour is not what the eye sees
            return q[np.abs(q - bg).sum(axis=1).argmax()]
        return c

    def text(self):
        lines = []
        for b in self.p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                sp = [x for x in l["spans"] if x["text"].strip()]
                if sp:
                    r = fitz.Rect(sp[0]["bbox"])
                    for x in sp:
                        r |= fitz.Rect(x["bbox"])
                    lines.append({"r": r, "sp": sp, "size": max(x["size"] for x in sp), "up": abs(l["dir"][1]) > .7, "dir": l["dir"]})
        groups = []
        for l in lines:
            g = groups[-1] if groups else None
            if g and not l["up"] and not g[-1]["up"]:
                a, b = g[-1]["r"], l["r"]
                near = -.3 * l["size"] < b.y0 - a.y1 < .7 * l["size"] and b.y0 > a.y0 + .5 * l["size"]
                same = abs(l["size"] - g[-1]["size"]) < .6
                lined = min(abs(a.x0 - b.x0), abs(a.x1 - b.x1), abs((a.x0 + a.x1 - b.x0 - b.x1) / 2)) < 2.5
                if near and same and lined and not re.match(r"\s*[\u2022\u25aa\u25cf\u2013-]", l["sp"][0]["text"]):
                    g.append(l)
                    continue
            groups.append([l])
        for g in groups:
            r = fitz.Rect(g[0]["r"])
            for l in g:
                r |= l["r"]
            up = g[0]["up"]
            w, h = r.width * self.k, r.height * self.k
            if up:
                cx, cy = self.X(r.x0) + w / 2, self.Y(r.y0) + h / 2
                tb = self.s.shapes.add_textbox(int(cx - h / 2), int(cy - w / 2), int(h), int(w))
                tb.rotation = 270 if g[0]["dir"][1] < 0 else 90
            else:
                tb = self.s.shapes.add_textbox(self.X(r.x0), self.Y(r.y0), int(w * 1.03), int(h))
            self.n += 1
            tf = tb.text_frame
            tf.word_wrap = len(g) > 1
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            tf.vertical_anchor = MSO_ANCHOR.TOP
            p = tf.paragraphs[0]
            if len(g) > 1:
                sd = [statistics.pstdev(f(l["r"]) for l in g) for f in (lambda q: q.x0, lambda q: q.x0 + q.x1, lambda q: q.x1)]
                p.alignment = (PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT)[sd.index(min(sd))]
            runs = []
            for l in g:
                for x in l["sp"]:
                    t = re.sub(r"[\x00-\x1f\ufffd]", "", x["text"])
                    bold = bool(re.search(r"bold|semi|heavy|black", x["font"], re.I)) or bool(x["flags"] & 16)
                    c = self.colour(x)
                    if runs and runs[-1][2] == bold and np.abs(runs[-1][3] - c).max() < 40 and abs(runs[-1][1] - x["size"]) < .6:
                        runs[-1][0] += (" " if x is l["sp"][0] and not runs[-1][0].endswith(" ") else "") + t
                    else:
                        runs.append([(" " if runs and x is l["sp"][0] else "") + t, x["size"], bold, c])
            for t, size, bold, c in runs:
                ru = p.add_run()
                ru.text = t if self.keep else (" " if t[:1] == " " else "") + sample(t) + (" " if t[-1:] == " " else "")
                pt = round(size * self.k / 12700, 1)
                ru.font.size, ru.font.bold, ru.font.name = Pt(max(1, pt)), bold, self.font
                ru.font.color.rgb = rgb(c)
                self.sizes[(round(pt * 2) / 2, bold)] += len(t)

    def run(self):
        draws = self.p.get_drawings()
        art = self.art(draws)
        inside = [g[0] for g in art]
        skip = set().union(*[g[1] for g in art]) if art else set()
        jobs = [(d.get("seqno", 0), 1, d) for i, d in enumerate(draws)
                if i not in skip and not any(r.contains(d["rect"]) for r in inside)]
        seen = set()
        for i, e in enumerate(self.p.get_bboxlog()):
            key = (e[0], tuple(round(v) for v in e[1]))
            if e[0] in ("fill-shade", "fill-image", "fill-imgmask") and key not in seen:
                seen.add(key)
                jobs.append((i, 0, (fitz.Rect(e[1]), e[0] != "fill-shade")))
        jobs.sort(key=lambda j: j[:2])
        if len(jobs) > MAX_SHAPES:
            self.todo.append(f"{len(jobs) - MAX_SHAPES} of {len(jobs)} shapes left out, the smallest first (often a map or a dense picture)")
            size = lambda j: j[2][0].get_area() if j[1] == 0 else j[2]["rect"].width + j[2]["rect"].height + 1e6 * (j[2]["rect"].get_area() > 400)
            keep = set(id(j) for j in sorted(jobs, key=size, reverse=True)[:MAX_SHAPES])
            jobs = [j for j in jobs if id(j) in keep]
        bad = 0
        for _, kind, d in jobs:
            try:
                self.path(d) if kind else self.painted(*d)
            except (ValueError, IndexError, ZeroDivisionError, AttributeError):
                bad += 1
        if bad:
            self.todo.append(f"{bad} shapes could not be drawn")
        for r in inside:
            self.slot(r, "Icon slot" if r.width < 2.2 * r.height else "Logo slot")
        self.text()
        if not self.sizes:
            self.todo.append("no live text on the page: the words are part of a picture")

    def notes(self, no):
        edge = lambda c: ", ".join(f"{v:.1f}" for v in sorted(k for k, n in c.most_common(10) if n > 1)) or "none found"
        out = [f"PAGE {no}  ({self.n} shapes)", f"  edges used most, inches: x {edge(self.xs)} | y {edge(self.ys)}",
               "  text sizes: " + ", ".join(f"{s:g} pt{' bold' if b else ''}" for (s, b), _ in self.sizes.most_common(6)),
               "  main fills: " + ", ".join(k for k, _ in self.fills.most_common(6))]
        for name, xs in (("fades", self.fades), ("empty slots", self.slots), ("do by hand", self.todo)):
            if xs:
                out.append(f"  {name} ({len(xs)}):")
                out += ["    " + x for x in xs[:8]] + (["    ..."] if len(xs) > 8 else [])
        return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--pages", required=True, help="for example 3,7-9 or all")
    ap.add_argument("--out", required=True)
    ap.add_argument("--keep-text", action="store_true", help="keep the real words; only for a file the user owns")
    ap.add_argument("--font", default="Calibri")
    a = ap.parse_args()
    doc = fitz.open(a.pdf)
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(SW), Emu(SH)
    notes = []
    for no in page_list(a.pages, len(doc)):
        t = Tracer(doc[no - 1], prs.slides.add_slide(prs.slide_layouts[6]), a.keep_text, a.font)
        t.run()
        notes.append(t.notes(no))
        print(f"page {no}: {t.n} shapes, {len(t.fades)} fades, {len(t.slots)} slots, {len(t.todo)} things to do by hand")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    prs.save(a.out)
    path = os.path.splitext(a.out)[0] + "_notes.txt"
    open(path, "w", encoding="utf-8").write("\n\n".join(notes) + "\n")
    print("wrote", a.out, "and", path)


if __name__ == "__main__":
    sys.exit(main())
