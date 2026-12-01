"""Fill one library template with deal content and get one finished slide.

  python fill.py --show <id>
      Print the slots of a template as JSON: every word the form holds. Copy it, change the words, save as content.json.

  python fill.py --template <id> --content content.json --work <deal work folder> --slide <short name>
                 [--tracker "Market"] [--no-render]
      Copy the template out of the library, put the content in, build it, apply the house colours, check it,
      and make a picture. Writes <work>/<slide>__<id>.pptx and <work>/<slide>__<id>.png.

content.json holds only the keys you change. A key you leave out keeps its placeholder, and the check lists it.
A list replaces the whole list, so the number of items in your list is the number drawn.
The library copy is never touched.
"""
import argparse
import json
import os
import re
import runpy
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "library", "templates")
SOFT = {"002E47": "0B5078", "005A84": "2A7CAB"}          # the house step lighter, as in every library form
PLACEHOLDER = re.compile(r"\bXX|goes here|add source|Action title states|Short (supporting )?line|TEMPLATE TEST|"
                         r"\b(heading|label|name|item|point|step|option|stage|group) (one|two|three|four|five|six)\b", re.I)

PATCH = '''
# ---- added by fill.py: put the deal content over the placeholders
import json as _json
def _merge(base, new, path=""):
    for k, v in new.items():
        if k not in base:
            print("UNKNOWN KEY", path + k, "(not a slot of this template, ignored by the form)")
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _merge(base[k], v, path + k + ".")
        else:
            base[k] = v
_merge(CONTENT, _json.load(open(r"%s", encoding="utf-8")))
# ----
'''


def die(msg):
    print("STOP:", msg)
    sys.exit(1)


def folder(tid):
    p = os.path.join(LIB, tid)
    if not os.path.isfile(os.path.join(p, "build.py")):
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


def finish(pptx, tracker):
    """House colours, drop the test cover, set the tracker, and list any placeholder still on the slide."""
    from pptx import Presentation
    from pptx.oxml.ns import qn
    from pptx.enum.shapes import MSO_SHAPE_TYPE as T
    prs = Presentation(pptx)
    ids = prs.slides._sldIdLst
    if len(ids) > 1:                                   # slide 1 is the "Template test" cover
        first = ids[0]
        prs.part.drop_rel(first.get(qn("r:id")))
        ids.remove(first)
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
                if t and PLACEHOLDER.search(t):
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
    mark = 'if __name__ == "__main__":'
    if mark not in code:
        die("build.py has no main block; this template cannot be filled by script. Type over template.pptx instead.")
    head, tail = code.rsplit(mark, 1)
    open(os.path.join(dst, "build.py"), "w", encoding="utf-8").write(head + PATCH % content + mark + tail)
    env = dict(os.environ, PRESENTATION_SLIDES_TOOL=HERE, PRESENTATION_SLIDES_BRAND=a.brand, PYTHONPATH=os.path.join(HERE, "kits") + os.pathsep + os.environ.get("PYTHONPATH", ""))      # the copy in the work folder must find this tool folder
    r = subprocess.run([sys.executable, "build.py"], cwd=dst, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    out = (r.stdout or "") + (r.stderr or "")
    made = [f for f in os.listdir(dst) if f.endswith(".pptx") and not re.search(r"_(alt|stress)\.pptx$", f)]
    if r.returncode or not made:
        print(out[-3000:])
        die("the template did not build with this content. Most often a list has more or fewer items than the form takes, "
            "or a key is missing inside a list item. Run --show and match its shape.")
    final = os.path.join(os.path.abspath(a.work), stem + ".pptx")
    shutil.copyfile(os.path.join(dst, made[0]), final)
    left, small = finish(final, a.tracker)
    from lighten import lighten_pptx          # the user's rule: no heavy blue background boxes
    lighten_pptx(final)
    from rebrand import rebrand_pptx          # the forms are drawn in one house palette; move it to the brand's colours
    rebrand_pptx(final, a.brand)
    # the script also builds its own test files; keep only the warnings about the deal's own words
    mine = [t for _, t in texts(json.load(open(content, encoding="utf-8")))]
    notes = []
    for ln in out.splitlines():
        if ln.startswith("UNKNOWN KEY") and ln not in notes:
            notes.append(ln)
        elif "FIT" in ln and ": " in ln:
            snip = ln.rsplit(": ", 1)[-1].strip()
            if snip and any(t.startswith(snip) or snip in t for t in mine) and ln not in notes:
                notes.append(ln.strip())
    print("built", final)
    # the geometry check on the shapes: text over text, text under 9 pt, text off the page (geocheck.py)
    from geocheck import check_slide
    from pptx import Presentation as _P
    _d = _P(final)
    for g in check_slide(_d.slides[0], _d.slide_width / 12700.0, _d.slide_height / 12700.0, chart=False):
        if g not in notes:
            notes.append(g)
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
            notes.extend(balance_faults(png)[0])
        else:
            print("NO PICTURE: PowerPoint did not render. Wait a minute and run again.", (rr.stderr or "")[-300:])
    report = dict(template=a.template, pptx=final, picture=png, fit_warnings=notes,
                  placeholders_left=left, text_under_11pt=small)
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
    ap.add_argument("--template")
    ap.add_argument("--content")
    ap.add_argument("--work")
    ap.add_argument("--slide", default="slide")
    ap.add_argument("--tracker", default="")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--brand", default="standard", help="a brand folder in tool/vendor/presentations/brands (default: standard)")
    a = ap.parse_args()
    if a.show:
        show(a.show)
    elif a.template and a.content and a.work:
        fill(a)
    else:
        ap.print_help()
