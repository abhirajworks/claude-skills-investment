"""Check a finished deck.   python check.py deck.pptx [--plan plan.json]

FAULT = fix it. LOOK = open the page picture and decide. A clean result does not replace looking at every page.
It reads deck.pdf beside the deck (pictures.py makes it)."""
import argparse
import collections
import datetime
import json
import os
import re
import sys

import fitz
from PIL import Image
from pptx import Presentation
from pptx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine as E
import flow as F

LABELS = ["what the numbers say", "why it matters", "so what", "takeaway", "takeaways", "key takeaway", "key takeaways", "key insight",
          "key insights", "next step", "next steps", "main risk", "main risks", "at a glance", "the bottom line", "bottom line",
          "what it means", "in summary", "key message", "why this matters", "what this means", "our take", "food for thought"]
MARKS = [("\u2014", "em dash"), ("~", "tilde"), (";", "semicolon")]
YEAR = datetime.date.today().year
NEVER = [(r"we welcome your questions|happy to (take|answer) (any |your )?questions", "a stock closing phrase"),            # references/never-again.md
         (r"\b(earlier|previous|old|first|last) (draft|version) of (this|the) (deck|page|slide)|\bwe (corrected|fixed) (this|the)\b|\bas you asked\b"
          r"|\bthe (critic|checker) (said|found|asked)", "it tells how the deck was made")]
ASK = [(r"\b(usually|mostly|typically|often|largely|always|in most cases)\b", "does a source say this word? Give the count, or cut it"),
       (r"\b(the|our) only (forecast|source|number|figure|report|count|study)\b|\bin no (report|source)\b|\bno one (has|makes|sells|knows)\b",
        "a claim that nothing else exists. Say where you looked"),
       (r"\bdear(er|est)?\b(?! (sir|madam))|\bbrains?\b", "an odd word. Say costly, or name the part")]
VAGUE = re.compile(r"\b(industry (estimates|sources|data)|market (estimates|sources)|various sources|company (data|sources)|press reports|media reports|"
                   r"publicly available)\b", re.I)
SURE = re.compile(r"\b(should|could|may|might|plans?|planned|expects?|expected|forecasts?|targets?|aims?|if|would|likely|estimates?|from|until|before|due|set to|"
                  r"wants?|goal)\b", re.I)
SUM = re.compile(r"(?<![\w.,])(\d[\d,]*(?:\.\d+)?%?(?:\s*[+x\u00d7*/\u00f7\u2212-]\s*\d[\d,]*(?:\.\d+)?%?)+)\s*=\s*(?:about |INR |USD |Rs )?(\d[\d,]*(?:\.\d+)?)(%?)(?![\w,]|\.\d)")
FAULTS, LOOKS = collections.defaultdict(list), collections.defaultdict(list)


def size_of(sh, p, r):
    if r.font.size:
        return r.font.size.pt
    if p.font.size:
        return p.font.size.pt
    ls = p._p.getparent().find(qn("a:lstStyle"))
    d = ls.find(qn("a:lvl1pPr") + "/" + qn("a:defRPr")) if ls is not None else None
    return int(d.get("sz")) / 100 if d is not None and d.get("sz") else None


def title_shape(s):
    best = None
    for sh in F.every_shape(s.shapes):
        if not sh.has_text_frame or not sh.text_frame.text.strip():
            continue
        if (sh.is_placeholder and sh.placeholder_format.type in (1, 3)) or sh.name == "Title":
            return sh
        z = max((size_of(sh, p, r) or 0 for p in sh.text_frame.paragraphs for r in p.runs), default=0)
        if sh.top is not None and sh.top / F.IN < 2.2 and len(sh.text_frame.text) > 8 and (best is None or z > best[0]):
            best = (z, sh)
    return best[1] if best else None


def sums(t):
    """Sums written out in words, such as 18,600 / 40,000 = 47%. Returns those that are wrong, with the right value."""
    out = []
    for m in SUM.finditer(t):
        n = re.split(r"\s*([+x\u00d7*/\u00f7\u2212-])\s*", m.group(1))
        v = [float(q.rstrip("%").replace(",", "")) / (100 if q.endswith("%") and set(n[1::2]) & set("x\u00d7*") else 1) for q in n[0::2]]
        i, ops = 0, list(n[1::2])
        try:
            while i < len(ops):                            # times and divide come before plus and minus
                if ops[i] in "x\u00d7*/\u00f7":
                    v[i:i + 2] = [v[i] * v[i + 1] if ops[i] in "x\u00d7*" else v[i] / v[i + 1]]
                    ops.pop(i)
                else:
                    i += 1
        except ZeroDivisionError:
            continue
        got = v[0] + sum(b if o == "+" else -b for o, b in zip(ops, v[1:]))
        said, dec = float(m.group(2).replace(",", "")), len(m.group(2).partition(".")[2])
        tries = [got, got * 100] if m.group(3) else [got]
        step = 10 ** -dec if dec or said < 100 or said % 10 else 10 ** (len(m.group(2).replace(",", "")) - len(m.group(2).replace(",", "").rstrip("0")))
        if all(abs(q - said) > .5 * step * 1.02 + abs(q) * .004 for q in tries):
            out.append(f"{m.group(0)} (it gives {min(tries, key=lambda q: abs(q - said)):,.{max(dec, 1)}f})")
    return out


def never(n, body, note, src, title, firms, has):
    """The bans of references/never-again.md that a script can see."""
    for rx, why in NEVER:
        for where, t in (("page", body), ("notes", note)):
            m = re.search(rx, t, re.I)
            if m:
                FAULTS[n].append(f"{why}, in the {where}: {t[max(0, m.start() - 20):m.end() + 25].strip()}")
    for rx, why in ASK:
        m = [x.group(0) for x in re.finditer(rx, body, re.I)]
        if m:
            LOOKS[n].append(f"'{', '.join(dict.fromkeys(m))}': {why}")
    m = VAGUE.search(src)
    if m:
        LOOKS[n].append(f"vague source '{m.group(0)}'. Name it, and say if you read it second hand")
    ys = [int(y) for y in re.findall(r"\b(20\d\d)\b", title)]
    if any(y > YEAR for y in ys) and not SURE.search(title):
        FAULTS[n].append(f"the title gives the future as a fact. Say should, plans to, or if: {title[:70]}")
    if re.match(r"(it|this|that|they|these|those)\b", title, re.I):
        LOOKS[n].append(f"the title opens with a word that points to nothing on this page: {title[:60]}")
    if re.search(r"\b(today|now|last year|this year|currently)\b", body, re.I) and not re.search(r"\b(19|20)\d\d\b|\bFY\s?\d\d", body + " " + src):
        LOOKS[n].append("'today', 'now' or 'last year', but no year on the page")
    for t in sums(src + " \n " + body + " \n " + note):
        FAULTS[n].append(f"a sum is wrong: {t}")
    if has:
        gone = [f for f in firms if f not in has and re.search(rf"(?<!\w){re.escape(f)}(?!\w)", body, re.I)]
        if gone:
            LOOKS[n].append(f"named with no logo, beside others that have one: {', '.join(gone)}")


def shadows(prs, s):
    """Shadows on lines and on bare words. A shadow under a solid thing or a drawing is allowed."""
    fx = []
    for r in prs.slide_masters[0].part.rels.values():
        if r.reltype.endswith("/theme"):
            from lxml import etree
            fx = [bool(e.findall(".//" + qn("a:outerShdw")) or e.findall(".//" + qn("a:innerShdw")) or e.findall(".//" + qn("a:glow")))
                  for e in etree.fromstring(r.target_part.blob).iter(qn("a:effectStyle"))]
    out = []
    for sh in F.every_shape(s.shapes):
        x = sh._element
        pr = x.find(qn("p:spPr"))
        solid = pr is not None and any(pr.find(qn(q)) is not None for q in ("a:solidFill", "a:gradFill", "a:blipFill", "a:pattFill"))
        if sh.shape_type in (6, 13) or (solid and min(sh.width or 0, sh.height or 0) > 0.03 * F.IN):
            continue
        if sh.shape_type != 6 and any(x.find(".//" + qn(t)) is not None for t in ("a:outerShdw", "a:innerShdw", "a:glow", "a:reflection")):
            out.append(sh.name)
            continue
        ref = x.find(qn("p:style") + "/" + qn("a:effectRef"))
        pr = x.find(qn("p:spPr"))
        if ref is not None and int(ref.get("idx", 0)) and pr is not None and pr.find(qn("a:effectLst")) is None \
                and int(ref.get("idx")) <= len(fx) and fx[int(ref.get("idx")) - 1]:
            out.append(sh.name)
    return out


def busy_photo(n, s, W, H):
    """Words on a full page photo must sit on a plain area. The photo itself is measured, without the words."""
    import io
    pic = next(x for x in s.shapes if x.shape_type == 13 and x.width >= W * 0.98)
    im = Image.open(io.BytesIO(pic.image.blob)).convert("RGB")
    w, h = im.size
    im = im.crop((int(w * pic.crop_left), int(h * pic.crop_top), int(w * (1 - pic.crop_right)), int(h * (1 - pic.crop_bottom))))
    for x in s.shapes:
        if not x.has_text_frame or not x.text_frame.text.strip():
            continue
        y = x.top / F.IN + x.text_frame.margin_top / F.IN
        for p in x.text_frame.paragraphs:
            t = "".join(r.text for r in p.runs)
            z = max((size_of(x, p, r) or 14 for r in p.runs), default=14)
            fn = next((r.font.name for r in p.runs if r.font.name), "Arial")
            ww = x.width / F.IN
            k = F.lines(t, fn, z, ww)
            r = F.region(im, x.left / F.IN, y, min(ww, F.width(t, fn, z) + 0.1), k * z * 1.2 / 72)
            y += k * z * 1.2 / 72
            col = next((tuple(q.font.color.rgb) for q in p.runs if q.font.color and q.font.color.type is not None and q.font.color.rgb), None)
            low = min(F.contrast(col, r["light"]), F.contrast(col, r["dark"])) if col else 9
            if t.strip() and ((r["edges"] > 0.08 and not t.strip().isdigit()) or low < 3):      # a page number keeps its fixed place: only its contrast counts
                FAULTS[n].append(f"words on a busy or badly matched part of the photo: {t[:50]}")


def page_text_faults(n, pg, fixed=(), numbered=True, title="", photo=False):
    """Text on text, text off the page, and text that is hard to read, measured on the PDF page."""
    ls = []
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for sp in l["spans"]:
                if sp["text"].strip() and abs(l["dir"][0]) > 0.99 and sp.get("alpha", 255):      # a link writes a second, unseen copy of its words
                    if sp["text"].strip() in fixed:      # the template's own footer: not ours to judge
                        continue
                    r, z = fitz.Rect(sp["bbox"]), sp["size"]
                    base = sp["origin"][1]
                    ls.append((fitz.Rect(r.x0, base - 0.72 * z, r.x1, base + 0.18 * z), sp))
    W, H = pg.rect.width, pg.rect.height
    if numbered and not any(sp["text"].strip() == str(n) and r.y0 > H * 0.88 for r, sp in ls):
        FAULTS[n].append(f"the page does not show its number, {n}")
    rows = {round(r.y1 / 8) for r, sp in ls if len(title) > 25 and sp["size"] >= 18 and r.y0 < H * 0.18 and sp["text"].strip() and sp["text"].strip() in title}
    if len(rows) > 1:
        FAULTS[n].append(f"the title takes two lines. Cut it: {title[:70]}")
    weak = collections.defaultdict(list)
    for r, sp in ls:
        if r.x0 < -1 or r.x1 > W + 1 or r.y1 > H + 1 or r.y0 < -1:
            FAULTS[n].append(f"text runs off the page: {sp['text'][:50]}")
    for i in range(len(ls)):
        for j in range(i + 1, len(ls)):
            a, b = ls[i][0], ls[j][0]
            x = a & b
            if not x.is_empty and x.width > 1.5 and x.height > 0.3 * min(a.height, b.height):
                FAULTS[n].append(f"text on text: '{ls[i][1]['text'].strip()[:35]}' and '{ls[j][1]['text'].strip()[:35]}'")
    px = pg.get_pixmap(dpi=144)
    im = Image.frombytes("RGB", (px.width, px.height), px.samples)
    if not photo and numbered:
        g = im.convert("L").resize((160, 90)).histogram()
        if sum(g[:75]) > .2 * 160 * 90:
            LOOKS[n].append(f"{sum(g[:75]) / 144:.0f}% of the page is very dark. Use light fills")
    for r, sp in ls:
        r = r * 2
        c = sp["color"]
        ink = (c >> 16 & 255, c >> 8 & 255, c & 255)
        box = im.crop((max(0, int(r.x0) - 3), max(0, int(r.y0) - 3), min(px.width, int(r.x1) + 4), min(px.height, int(r.y1) + 4)))
        if box.width < 2 or box.height < 2:
            continue
        cols = box.quantize(6).convert("RGB").getcolors(100000)
        gap = [sum(abs(v[i] - ink[i]) for i in range(3)) for _, v in cols]      # the soft rims of the letters lie near the ink. They are not the ground
        far = [q for q, g in zip(cols, gap) if g > max(40, .35 * max(gap))] or cols
        back = max(far)[1]
        if photo:                                      # a photo has many colours: take the middle one round the words
            w_, h_ = box.size
            rim = sorted((box.getpixel((x, y)) for x in range(w_) for y in (0, h_ - 1)), key=sum)
            back = rim[len(rim) // 2]
        need = 3 if sp["size"] >= 18 else 4.5
        k = F.contrast(ink, back)
        if k < need - 0.05:
            weak[f"{k:.1f} (needs {need})"].append(sp["text"].strip()[:30])
    for k, t in weak.items():
        (FAULTS if float(k.split()[0]) < 3 else LOOKS)[n].append(f"hard to read, contrast {k}: " + ", ".join(dict.fromkeys(t[:6])))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck")
    ap.add_argument("--plan")
    a = ap.parse_args()
    prs = Presentation(a.deck)
    plan = json.load(open(a.plan, encoding="utf-8-sig")) if a.plan else {}
    first = int(prs.part._element.get("firstSlideNum", 1))
    slides = list(prs.slides)
    front = 0 if any(x.name == "Title rule" for x in slides[0].shapes) else 1        # a deck of content pages only has no cover
    page_by_part = {s.part: i for i, s in enumerate(slides, first)}
    W, H = prs.slide_width, prs.slide_height
    names = [x.lower() for x in plan.get("company_names", [])] if not plan.get("names_in_titles_ok") else []
    seen, texts, refs, photos = collections.defaultdict(set), {}, [], set()
    titles, content, logos = {}, [], collections.defaultdict(set)
    print("TITLES IN ORDER. Read them as one story: each must follow from the one before (because, so, but).")
    for n, s in enumerate(slides, first):
        full = [x for x in F.every_shape(s.shapes) if x.shape_type == 13 and x.width >= W * 0.98 and x.height >= H * 0.98]
        t = title_shape(s)
        tt = re.sub(r"\s+", " ", t.text_frame.text) if t is not None else ""
        kind = "photo" if full else ("contents" if tt.strip().lower() in ("contents", "agenda") else "page")
        if kind == "photo":
            tt = " / ".join(x.text_frame.text.replace("\n", " ") for x in s.shapes if x.has_text_frame and x.text_frame.text.strip()
                            and not x.text_frame.text.strip().isdigit())[:110]
        print(f"{n:>4} {'[photo] ' if full else ''}{tt}")
        words, src, said_by = [], False, []
        for sh, p in F.every_paragraph(s):
            x = "".join(r.text for r in p.runs).strip()
            if not x:
                continue
            is_src = F.is_source(sh, x)
            src = src or is_src
            (said_by if is_src else words).append(x)
            for m, name in MARKS:
                if m in x:
                    FAULTS[n].append(f"{name} in: {x[:60]}")
            if x.lower().strip(" :.") in LABELS or any(re.match(re.escape(l) + r"\s*([:|\u2013\u2014.]|-\s)", x.lower()) for l in LABELS):
                FAULTS[n].append(f"template label: {x[:50]}")
            if "{p:" in x or re.search(r"\b(lorem|to confirm|tbd|xx+%?)\b", x, re.I):
                FAULTS[n].append(f"not finished: {x[:60]}")
            if sh.name == "Exhibit heading" and re.search(r"^(why|how|what|who|where|when|which)\b|\?$", x, re.I):
                FAULTS[n].append(f"the heading of a chart asks or promises. Write the answer that the chart gives: {x[:60]}")
            z = [size_of(sh, p, r) for r in p.runs if r.text.strip()]
            z = min([v for v in z if v], default=None)
            small_ok = is_src or sh.is_placeholder or sh.name in ("Page number", "Source detail", "Section name", "Firm") or re.search("wordmark|tracker|marker|footer", sh.name.lower())
            if z and z < 11 and not small_ok and kind != "photo":
                FAULTS[n].append(f"{z:g} pt text is too small: {x[:50]}")
            elif z and z < 11.5 and len(x) > 70 and not small_ok and sh is not t:
                LOOKS[n].append(f"a sentence at {z:g} pt, a sentence should be 11.5 or more: {x[:50]}")
            if x.strip() != tt and not is_src and not F.OTHER.search(x):
                for m in F.REF.finditer(x):
                    for v in re.findall(r"\d+", m.group(3) + m.group(4)):
                        refs.append((n, int(v), x[:60]))
        if kind == "photo":
            photos.add(n)
            busy_photo(n, s, W, H)
        if kind == "page" and n > front:
            titles[n] = tt
        body = " ".join(words)
        texts[n] = body
        for m in [re.search(NEVER[0][0], body, re.I)]:                # on photo pages too: the thank you page is where it stands
            if m and kind != "page":
                FAULTS[n].append(f"{NEVER[0][1]}: {m.group(0)}")
        flow_page = kind != "page" or any(sh.name in ("Source name", "Author name") for sh in s.shapes) or tt.lower().startswith("sources")
        if not flow_page and n > front:
            content.append(n)
            for x in F.every_shape(s.shapes):
                if x.shape_type == 13 and x.name.startswith("Logo "):
                    logos[x.name[5:]].add(n)
            for m in set(re.findall(r"\d[\d,]*\.\d+%?|\b\d{2,}%|\b\d{1,3}(?:,\d{2,3})+\b", body)):
                seen[m].add(n)
            if re.search(r"\d+(\.\d+)?%|\d,\d{3}|\d\.\d", body) and not src:
                FAULTS[n].append("numbers on the page but no source line")
            firms = plan.get("company_names", [])
            never(n, body, s.notes_slide.notes_text_frame.text if s.has_notes_slide else "", " ".join(said_by), tt, firms, [f for f in firms if n in logos.get(f, ())])
            if tt:
                for x in names:
                    if x in tt.lower():
                        FAULTS[n].append(f"company name in the title: {x}")
            else:
                FAULTS[n].append("no title")
            note = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
            if not re.search(r"\?", note) and tt.strip().lower() != "thank you":
                FAULTS[n].append("no questions and answers in the speaker notes")
            g = [x for x in s.shapes if x.name.startswith("gen_")]
            if g:
                gw = (max(x.left + x.width for x in g) - min(x.left for x in g)) / W
                if gw > 0.93:
                    LOOKS[n].append("the chart form fills the full width. Check that the chart itself is under 60% and notes sit beside it")
        for sh in F.every_shape(s.shapes):
            if sh.shape_type == 1 and sh._element.spPr.find(qn("a:prstGeom")) is not None and "ound" in sh._element.spPr.find(qn("a:prstGeom")).get("prst") \
                    and sh.has_text_frame and sh.text_frame.text.strip() and kind != "photo":
                LOOKS[n].append(f"rounded box with words, a pill box is not allowed: {sh.text_frame.text.strip()[:40]}")
            if sh.shape_type == 13:
                alt = sh._element.nvPicPr.cNvPr.get("descr") or ""
                if not alt.strip() or re.search(r"\.(jpe?g|png|gif)$", alt.strip(), re.I):
                    FAULTS[n].append(f"picture '{sh.name}' has no plain description (alt text)")
                iw, ih = sh.image.size
                vw, vh = iw * (1 - sh.crop_left - sh.crop_right), ih * (1 - sh.crop_top - sh.crop_bottom)
                if sh.width and sh.height and abs((vw / vh) / (sh.width / sh.height) - 1) > 0.02:
                    FAULTS[n].append(f"picture '{sh.name}' is stretched")
                if sh in full and max(iw, ih) < 3840:
                    FAULTS[n].append(f"full page photo is only {iw} x {ih} pixels")
            try:
                goal = sh.click_action.target_slide if sh.shape_type != 6 else None
            except Exception:
                goal = None
            if goal is not None and sh.has_text_frame:
                m = re.findall(r"\d+", sh.text_frame.text)
                if len(m) == 1 and re.fullmatch(r"\D{0,6}\d+", sh.text_frame.text.strip()) and page_by_part.get(goal.part) != int(m[0]):
                    FAULTS[n].append(f"link says {sh.text_frame.text} but goes to page {page_by_part.get(goal.part)}")
        for x in shadows(prs, s)[:3]:
            FAULTS[n].append(f"shadow on a line or on bare words: '{x}'")
    last = first + len(slides) - 1
    for n, v, x in refs:
        if first == 1 and not 1 <= v <= last:
            FAULTS[n].append(f"points to page {v}, but the deck has {last} pages: {x}")
    for m, ps in sorted(seen.items()):
        if len(ps) > 2:
            LOOKS[min(ps)].append(f"number {m} is on pages {sorted(ps)}. A fact may show on its own page and in the summary only")
    if not plan.get("names_in_titles_ok"):       # in a deck about which company to pick, the names are the story
        for x in plan.get("company_names", []):
            ps = [n for n in content if re.search(rf"(?<!\w){re.escape(x)}(?!\w)", texts[n], re.I) or n in logos.get(x, ())]
            if len(ps) > len(content) / 2:
                LOOKS[0].append(f"{x} is on {len(ps)} of {len(content)} content pages {ps}. If the deck is not about this company, use more examples")

    if plan.get("facts"):
        import build
        page_of = {x[2]: x[0] for x in build.pages(plan) if x[2]}
        same = lambda t: re.sub(r"\W+", " ", t).strip().lower()
        for s in build.every(plan):            # the deck itself knows best where a page is: a drawn deck may have other frame pages
            hit = [n for n, t in titles.items() if s.get("title") and same(t) == same(s["title"])]
            if len(hit) == 1:
                page_of[s["name"]] = hit[0]

        def on(v, t):
            return re.search(r"(?<![\d.,])" + re.escape(v.lower()) + r"(?![\d]|[.,]\d)", t.lower().replace("\u00a0", " ")) is not None
        for f in plan["facts"]:
            o = page_of.get(f.get("owner"))
            if o is None:
                FAULTS[0].append(f"fact '{f['fact']}' has no owner slide in the plan")
                continue
            for key, why in (("source", "no source"), ("how", "no word on how we got it"), ("time", "no comparison with the past"),
                             ("outside", "no comparison with others")):
                if not str(f.get(key, "")).strip():
                    FAULTS[o].append(f"fact '{f['fact']}': {why}. If there is none, write 'none found' and say so in the notes")
            if o in texts and not on(f["value"], texts[o]):
                FAULTS[o].append(f"fact '{f['fact']}': the value {f['value']} is not on its owner page")
            ok = {o} | {page_of.get(x) for x in f.get("also_on", [])}
            extra = [p for p, t in texts.items() if p not in ok and on(f["value"], t)]
            if extra and re.search(r"\d.*[\d%]|\d{2}", f["value"]):
                LOOKS[extra[0]].append(f"fact '{f['fact']}' ({f['value']}) also shows on pages {extra}. Its owner is page {o}")
        strips = []
        for s in build.every(plan):
            n = page_of[s["name"]]
            if n not in texts:
                continue
            ex = s.get("exhibits")
            if ex and len(ex) < 2:
                FAULTS[n].append("only one exhibit on the page. Add one that explains it or tests it")
            if ex and not s.get("close"):
                LOOKS[n].append("no closing line. Say in one sentence what a careful reader should think or ask")
            if ex and not s.get("sub"):
                LOOKS[n].append("no second line under the title. Add one new fact there")
            if ex and any(e.get("kind") == "numbers" for e in ex):
                strips.append(n)
            if s.get("spec") and not s.get("alone_ok"):
                FAULTS[n].append('one chart alone on the page. Make it an "exhibits" page, or give the reason in "alone_ok"')
            if (s.get("spec") or s.get("template") in E.CHART_FORMS) and not s.get("callouts") and not s.get("callouts_in_form"):
                FAULTS[page_of[s["name"]]].append("the chart has no callout. Add 1 to 3, or name the ones the form draws in \"callouts_in_form\"")
        pages_x = sum(1 for s in build.every(plan) if s.get("exhibits"))
        if pages_x > 2 and len(strips) > pages_x / 2:
            LOOKS[strips[0]].append(f"a strip of numbers on {len(strips)} of {pages_x} pages {strips}. Keep it only where each number changes the reader's view")
    elif a.plan:
        FAULTS[0].append('the plan has no "facts" list, so repeats and number context were not checked')

    bans = set(re.findall(r"^\| ([ABCD]\d+) \|", open(os.path.join(os.path.dirname(HERE), "references", "never-again.md"), encoding="utf-8").read(), re.M))
    log = os.path.join(os.path.dirname(os.path.abspath(a.deck)), "never_again.md")
    seen_bans = set(re.findall(r"\b([ABCD]\d+)\b", open(log, encoding="utf-8").read())) if os.path.isfile(log) else set()
    if bans - seen_bans:
        gone = sorted(bans - seen_bans, key=lambda q: (q[0], int(q[1:])))
        FAULTS[0].append(f"never_again.md beside the deck has no line for {len(gone)} of {len(bans)} bans: {', '.join(gone[:12])}{' ...' if len(gone) > 12 else ''}. "
                         "Look for each one on the pages and write what you found")
    pdf = os.path.splitext(a.deck)[0] + ".pdf"
    if os.path.isfile(pdf):
        d = fitz.open(pdf)
        if os.path.getmtime(pdf) < os.path.getmtime(a.deck):
            FAULTS[0].append("the PDF is older than the deck, so overlaps were judged on old pages. Run pictures.py deck again")
        if len(d) != len(slides):
            FAULTS[0].append("the PDF is older than the deck: run pictures.py again")
        for i, pg in enumerate(d, first):
            sl = slides[i - first]
            fixed = {l.strip() for o in (sl.slide_layout, sl.slide_layout.slide_master) for x in o.shapes if x.has_text_frame and not x.is_placeholder
                     for l in x.text_frame.text.split("\n") if l.strip()}
            page_text_faults(i, pg, fixed, i > front, titles.get(i, ""), i in photos)
    else:
        FAULTS[0].append("no PDF beside the deck, so overlaps and contrast were not checked. Run pictures.py deck first")
    for name, box in (("FAULT", FAULTS), ("LOOK", LOOKS)):
        print(f"\n{name}: {sum(len(v) for v in box.values())}")
        for n in sorted(box):
            for x in dict.fromkeys(box[n]):
                print(f"  page {n}: {x}" if n else f"  deck: {x}")
    print("\nNOT checked by this script: if a fact is true, if a callout reason is in its source, if the pages look good. "
          "A separate checker must do that.")
    sys.exit(1 if FAULTS else 0)


if __name__ == "__main__":
    main()
