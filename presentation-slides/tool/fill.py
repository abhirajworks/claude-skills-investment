"""Fill one library template with deal content and get one finished slide.

  python fill.py --show <id>
      Print the slots of a template as JSON: every word the form holds. Copy it, change the words, save as content.json.

  python fill.py --template <id> --content content.json --work <deal work folder> --slide <short name>
                 [--tracker "Market"] [--no-render] [--logos <folder>]
      Copy the template out of the library, put the content in, build it, apply the house colours, check it,
      and make a picture. Writes <work>/<slide>__<id>.pptx and <work>/<slide>__<id>.png.

content.json holds only the keys you change. A key you leave out keeps its placeholder, and the check lists it.
A list replaces the whole list, so the number of items in your list is the number drawn.
The library copy is never touched.
"""
import argparse
import hashlib
import json
import os
import re
import runpy
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "library", "templates")
MORE = [p for p in os.environ.get("PRESENTATION_SLIDES_LIB", "").split(os.pathsep) if p]      # more folders of forms, searched after the library
SOFT = {"002E47": "0B5078", "005A84": "2A7CAB"}          # the house step lighter, as in every library form
PLACEHOLDER = re.compile(r"\bXX|goes here|add source|Action title states|Short (supporting )?line|TEMPLATE TEST|"
                         r"\b(heading|label|name|item|point|step|option|stage|group) (one|two|three|four|five|six)\b", re.I)

PATCH = '''
# ---- added by fill.py: put the deal content over the placeholders
import json as _json
_code = open(__file__, encoding="utf-8").read()
def _merge(base, new, path=""):
    for k, v in new.items():
        if k not in base and '"' + str(k) + '"' not in _code and " " + str(k) + "=" not in _code:      # an optional slot is named in the drawing code
            print("UNKNOWN KEY", path + k, "(not a slot of this template, ignored by the form)")
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _merge(base[k], v, path + k + ".")
        else:
            base[k] = v
_new = _json.load(open(r"%s", encoding="utf-8"))
try:
    from avkit import as_drawn as _as_drawn
    _new = _as_drawn(_new, *[v for k, v in list(globals().items()) if k in ("CONTENT", "ALT", "STRESS", "COVERS")])
except ImportError:
    pass
_merge(CONTENT, _new)
# ----
'''


def die(msg):
    print("STOP:", msg)
    sys.exit(1)


def folder(tid):
    """The folder of a form. The small upload copy of the skill keeps all scripts in one file (forms.json): there the form's
    script is written to a temp folder first."""
    p = next((d for d in (os.path.join(q, tid) for q in [LIB] + MORE) if os.path.isfile(os.path.join(d, "build.py"))), "")
    packed = os.path.join(LIB, "forms.json")
    if not p and os.path.isfile(packed):
        code = json.load(open(packed, encoding="utf-8")).get(tid)
        if code:
            import tempfile
            p = os.path.join(tempfile.gettempdir(), "slide_forms", hashlib.md5(code.encode("utf-8")).hexdigest()[:10], tid)
            os.makedirs(p, exist_ok=True)
            if not os.path.isfile(os.path.join(p, "build.py")):
                part = os.path.join(p, f"build.{os.getpid()}.part")
                open(part, "w", encoding="utf-8", newline="\n").write(code)
                os.replace(part, os.path.join(p, "build.py"))
    if not p:
        die(f"no template '{tid}' in the library. Run pick.py to see the ids.")
    return p


def load(tid):
    """Run build.py without building, and hand back its names (CONTENT, ALT, STRESS ...)."""
    p = folder(tid)
    sys.path.insert(0, os.path.join(HERE, "kits"))
    sys.path.insert(0, p)
    old = os.getcwd()
    os.chdir(p)
    try:
        return runpy.run_path(os.path.join(p, "build.py"), run_name="library_read")
    finally:
        os.chdir(old)


def show(tid):
    g = load(tid)
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(g["CONTENT"], indent=1, ensure_ascii=False, default=str))
    if g.get("NOTES"):
        print("", "LIMITS AND HOW TO FILL (from the form's own notes):", str(g["NOTES"]), sep="\n", file=sys.stderr)


def texts(o, path=""):
    if isinstance(o, str):
        yield path, o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from texts(v, f"{path}.{k}" if path else str(k))
    elif isinstance(o, (list, tuple)):
        for i, v in enumerate(o):
            yield from texts(v, f"{path}[{i}]")


def sample_left(sample, new, seen, path=""):
    """A page form carries a made-up sample story. Every slot the user did not fill still shows it: name those slots.
    sample: the form's CONTENT, new: the user's content, seen: all words on the finished slide, letters and digits only."""
    flat = lambda t: re.sub(r"[^a-z0-9]", "", str(t).lower())      # noqa: E731
    mine = "|".join(flat(t) for _, t in texts(new))
    out = []
    for k, v in sample.items():
        if k in new:
            if isinstance(v, dict) and isinstance(new[k], dict):
                out += sample_left(v, new[k], seen, path + k + ".")
            continue
        words = [t for _, t in texts(v) if len(flat(t)) > 3 and flat(t) in seen and flat(t) not in mine]
        nums = isinstance(v, (list, tuple)) and len(v) > 1 and all(isinstance(x, (int, float)) for x in v)
        if words or nums:
            out.append(f"SAMPLE LEFT in slot '{path}{k}': {(words[0] if words else str(v))[:60]}")
    return out


def finish(pptx, tracker, page=False):
    """House colours, drop the test cover, set the tracker, and list any placeholder still on the slide.
    page: a bank page has a sample story in place of blank words; sample_left() finds that, here only the source is asked for."""
    from pptx import Presentation
    from pptx.oxml.ns import qn
    from pptx.enum.shapes import MSO_SHAPE_TYPE as T
    prs = Presentation(pptx)
    ids = prs.slides._sldIdLst
    if len(ids) > 1:                                   # slide 1 is the "Template test" cover; the newer forms hold
        test = any(sh.has_text_frame and "template test" in sh.text_frame.text.lower() for sh in prs.slides[0].shapes)
        for x in [ids[0]] if test else list(ids)[1:]:   # the filled slide first and their own test slides after it
            prs.part.drop_rel(x.get(qn("r:id")))
            ids.remove(x)
    left = []
    small = []
    for s in prs.slides:
        for sp in s._element.iter(qn("p:spPr"), qn("p:grpSpPr")):
            for c in sp.iter(qn("a:srgbClr")):
                v = c.get("val").upper()
                if v in SOFT:
                    c.set("val", SOFT[v])

        def walk(shapes):
            for sh in shapes:
                if sh.shape_type == T.GROUP:
                    walk(sh.shapes)
                    continue
                if not sh.has_text_frame:
                    continue
                t = sh.text_frame.text.strip()
                if t == "TEMPLATE TEST":
                    r = sh.text_frame.paragraphs[0].runs
                    if r:
                        r[0].text = tracker.upper() if tracker else ""
                        t = r[0].text
                if t and (re.search(r"add source|goes here", t, re.I) if page else PLACEHOLDER.search(t)):
                    left.append(f"{sh.name}: {t[:70]}")
                if "—" in t or "~" in t:
                    left.append(f"{sh.name}: has an em dash or a tilde")
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if (r.font.size and r.font.size.pt < 11 and r.text.strip()
                                and not re.search(r"ource|Footer|tracker|Slide Number", sh.name)):
                            small.append(f"{sh.name}: {r.font.size.pt} pt")
        walk(s.shapes)
    prs.save(pptx)
    return left, sorted(set(small))


def row(tid):
    """The form's line in templates.json."""
    rows = json.load(open(os.path.join(LIB, "templates.json"), encoding="utf-8"))
    return next((x for x in rows if x["id"] == tid), {})


def is_page(code):
    """True for a bank page form: it draws its own title, foot, fades and page number, and carries a sample story."""
    return bool(re.search(r"^\s*(?:from|import) (?:avkit|av_\w+|_shared)\b", code, re.M))


def real_faults(faults, foot_words=()):
    """The checker's lines that still count on a style slide. A style sets its own title look and page, its body text goes down to
    9.5 pt in these wide fonts, and a source line, a foot note, a side note or a page number to 7 pt, as in the printed decks it
    follows."""
    out = []
    for f in faults:
        m = re.search(r"([\d.]+) pt\b", f)
        foot = re.search(r"ource|age number|eport name|[Nn]ote|onfidential|iscussion [Oo]nly|^SMALL TEXT: ('\d{1,3}'|'\(\d\)|'\*)", f) or any(w and w in f for w in foot_words)
        if m and float(m.group(1)) >= (6.9 if foot else 9.4) and ("SMALL" in f or re.search(r": [\d.]+ pt$", f)):
            continue
        if f.startswith(("NO TITLE RULE", "TITLE POSITION", "FRAME BANNED", "HEADER LABEL: ")):
            continue
        out.append(f)
    return out


def fill(a):
    src = folder(a.template)
    content = os.path.abspath(a.content)
    if not os.path.isfile(content):
        die(f"no content file at {content}")
    try:
        json.load(open(content, encoding="utf-8"))
    except Exception as e:
        die(f"content.json is not valid JSON: {e}")
    os.makedirs(a.work, exist_ok=True)
    stem = f"{a.slide}__{a.template}"
    dst = os.path.join(os.path.abspath(a.work), "_build", stem)
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("*.pptx", "*.pdf", "*.png", "__pycache__"))
    code = open(os.path.join(dst, "build.py"), encoding="utf-8").read()
    words_in = json.load(open(content, encoding="utf-8"))
    pic = words_in.get("photo")                 # a photo named by a short path is looked for beside the content file, then in the work folder
    if isinstance(pic, str) and pic and not os.path.isabs(pic):
        near = [q for q in (os.path.join(os.path.dirname(content), pic), os.path.join(os.path.abspath(a.work), pic)) if os.path.isfile(q)]
        if not near:
            die(f"no photo at {pic}")
        words_in["photo"] = near[0]
        content = os.path.join(dst, "_content.json")
        json.dump(words_in, open(content, "w", encoding="utf-8"), ensure_ascii=False)
    mark = 'if __name__ == "__main__":'
    if mark not in code and re.search(r"^make\(", code, re.M):  # the newer forms end with one make(...) line
        mark = re.findall(r"^make\(", code, re.M)[-1]
    if mark not in code:
        die("build.py has no main block; this template cannot be filled by script. Type over template.pptx instead.")
    head, tail = code.rsplit(mark, 1) if mark != "make(" else re.split(r"^make\((?![\s\S]*^make\()", code, maxsplit=1, flags=re.M)
    open(os.path.join(dst, "build.py"), "w", encoding="utf-8").write(head + PATCH % content + mark + tail)
    logo_dir = os.path.abspath(a.logos or os.path.join(a.work, "logos"))     # real logos of the firms on the slide (logos.py)
    env = dict(os.environ, PRESENTATION_SLIDES_ONE="1", LOGO_DIR=logo_dir if os.path.isdir(logo_dir) else "", PRESENTATION_SLIDES_TOOL=HERE, PRESENTATION_SLIDES_BRAND=a.brand, PYTHONPATH=os.path.join(HERE, "kits") + os.pathsep + os.path.dirname(src) + os.pathsep + os.environ.get("PYTHONPATH", ""))      # the copy in the work folder must find this tool folder
    r = subprocess.run([sys.executable, "build.py"], cwd=dst, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    out = (r.stdout or "") + (r.stderr or "")
    made = [f for f in os.listdir(dst) if f.endswith(".pptx") and not re.search(r"_(alt|stress)\.pptx$", f)]
    if r.returncode or not made:
        print(out[-3000:])
        die("the template did not build with this content. Most often a list has more or fewer items than the form takes, "
            "or a key is missing inside a list item. Run --show and match its shape.")
    final = os.path.join(os.path.abspath(a.work), stem + ".pptx")
    shutil.copyfile(os.path.join(dst, made[0]), final)
    newer = is_page(head)
    left, small = finish(final, a.tracker, newer)    # drawn with fades, soft shadows and dark strips on purpose: nothing to lighten
    if not newer:
        from lighten import lighten_pptx      # the user's rule: no heavy blue background boxes
        lighten_pptx(final)
    if not (newer and a.brand == "standard"):
        from rebrand import rebrand_pptx      # the forms are drawn in one house palette; move it to the brand's colours
        rebrand_pptx(final, a.brand)
    if os.path.isdir(logo_dir):               # a box that holds just a firm's name takes its logo, when one is on file
        from logos import apply as add_logos
        add_logos(final, logo_dir, final)
        for ln in dict.fromkeys(ln for ln in out.splitlines() if ln.startswith(("NO LOGO", "LOGO SMALL"))):
            print(" ", ln)
    # the script also builds its own test files; keep only the warnings about the deal's own words
    mine = [t for _, t in texts(json.load(open(content, encoding="utf-8")))]
    notes = []
    for ln in out.splitlines():
        if ln.startswith("UNKNOWN KEY") and ln not in notes:
            notes.append(ln)
        elif "FIT" in ln and ": " in ln and not ln.startswith("built "):
            snip = ln.rsplit(": ", 1)[-1].strip()
            if snip and any(t.startswith(snip) or snip in t for t in mine) and ln not in notes:
                notes.append(ln.strip())
    print("built", final)
    if newer:
        from pptx import Presentation as _Q
        on = " ".join(t.text or "" for t in _Q(final).slides[0]._element.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}t"))
        left += sample_left(json.loads(json.dumps(load(a.template)["CONTENT"], default=str)), json.load(open(content, encoding="utf-8")),
                            re.sub(r"[^a-z0-9]", "", on.lower()))
    # the geometry check on the shapes: text over text, text under 9 pt, text off the page (geocheck.py)
    from geocheck import check_slide
    from pptx import Presentation as _P
    _d = _P(final)
    for g in check_slide(_d.slides[0], _d.slide_width / 12700.0, _d.slide_height / 12700.0, chart=False):
        if g not in notes:
            notes.append(g)
    if newer:
        from geocheck import flatten, text_of
        low = [text_of(s["el"])[:30] for s in flatten(_d.slides[0].shapes._spTree) if s["y"] > 0.88 * _d.slide_height / 12700.0]
        notes, small = real_faults(notes, low), real_faults(small, low)
    png = None
    if not a.no_render:
        rr = subprocess.run([sys.executable, os.path.join(HERE, "render_check.py"), "--pptx", final, "--dpi", "150"],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
        p1 = os.path.join(os.path.splitext(final)[0] + "_png", "slide_01.png")
        if os.path.isfile(p1):
            png = os.path.splitext(final)[0] + ".png"
            shutil.copyfile(p1, png)
            print("picture", png)
            from balance import faults as balance_faults      # too empty or too full reads as a pasted template
            if not newer:
                notes.extend(balance_faults(png)[0])
            elif '"frame"' not in json.dumps(row(a.template)):      # a cover, divider, contents or closing page is meant to be bare
                notes.extend(x for x in balance_faults(png)[0] if not (x.startswith("SPARSE") and balance_faults(png)[1]["band"] < 0.20))
        else:
            print("NO PICTURE: PowerPoint did not render. Wait a minute and run again.", (rr.stderr or "")[-300:])
    report = dict(template=a.template, pptx=final, picture=png, fit_warnings=notes,
                  placeholders_left=left, text_under_11pt=small, page_form=newer)
    json.dump(report, open(os.path.splitext(final)[0] + "_report.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for n in notes:
        print(" ", n)
    if left:
        print(f"GAPS: {len(left)} placeholder(s) still on the slide. Fill them from the deal, or cut that item. Never invent.")
        for x in left[:25]:
            print("   ", x)
    if small:
        print("SMALL TEXT:", "; ".join(small[:10]))
    print("CLEAN" if not (left or small or notes) else "NOT CLEAN: fix the lines above and run again")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--show")
    ap.add_argument("--source", help="print the path of a form's build.py, to read it or to borrow a drawing part")
    ap.add_argument("--template")
    ap.add_argument("--content")
    ap.add_argument("--work")
    ap.add_argument("--slide", default="slide")
    ap.add_argument("--tracker", default="")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--logos", default="", help="folder of firm logos made by logos.py (default: <work>/logos)")
    ap.add_argument("--brand", default="standard", help="a brand folder in tool/vendor/presentations/brands (default: standard)")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if a.source:
        print(os.path.join(folder(a.source), "build.py"))
    elif a.show:
        show(a.show)
    elif a.template and a.content and a.work:
        fill(a)
    else:
        ap.print_help()
