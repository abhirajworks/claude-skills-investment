"""One content page made of 2 to 4 linked exhibits. build.py calls it for every slide in the plan that has "exhibits".

  python page.py sample <kind> [<kind> ...] --out x.pptx    see exhibits with their example numbers, each in the place it fits
  python page.py fits <chart form number> [...]             see if chart forms of presentation-charts are clean in the main and side place

A slide of this kind in plan.json:
 {"name": "cash", "title": "...", "sub": "a second line that adds a new fact", "source": "Source: ...", "close": "**Ask this first.** One sentence that judges.",
  "split": 0.62, "exhibits": [
    {"at": "main",  "head": "One rupee, day by day", "unit": "FY26", "kind": "days", ...},
    {"at": "side",  "head": "Profit against cash", "unit": "Rs crore", "spec": "content/profit.json"},
    {"at": "strip", "kind": "numbers", "items": [...]}]}
Places: main and side (split = share of main), side_top and side_low, strip (under main), strip_full (under both), full, left and right (halves),
or [x, y, width, height] as shares of the body, 0 to 1.
Each exhibit is one of: "kind" (exhibits.py), "spec" (a chart form of presentation-charts, drawn for its place), or
"draw" (your own file: a function draw(p, x, y, w, h, d) with the kit of kit.py)."""
import argparse
import atexit
import colorsys
import copy
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys

from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.util import Inches

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine
import exhibits
import flow as F
import kit

GAP, STRIP = 0.45, 1.12


def places(ex, split, X, Y, W, H):
    """The box of every place on this page."""
    used = {e["at"] for e in ex if isinstance(e["at"], str)}
    low = next((e.get("h", STRIP) for e in ex if e["at"] in ("strip", "strip_full")), 0)
    mw = (W - GAP) * split
    sx, sw = X + mw + GAP, W - GAP - mw
    under = low + 0.2 if "strip" in used else 0
    both = low + 0.2 if "strip_full" in used else 0
    h = H - both
    top = next((e.get("h", 0) for e in ex if e["at"] == "side_top"), 0) or (h - 0.25) * 0.5
    half = (W - GAP) / 2
    return dict(main=(X, Y, mw, h - under), side=(sx, Y, sw, h), strip=(X, Y + H - low, mw, low), strip_full=(X, Y + H - low, W, low), full=(X, Y, W, h),
                side_top=(sx, Y, sw, top), side_low=(sx, Y + top + 0.25, sw, h - top - 0.25), left=(X, Y, half, h), right=(X + half + GAP, Y, half, h))


TOOL = {}
LOOP = """import io, json, sys, traceback, contextlib
sys.path.insert(0, sys.argv[1])
import extra_make
say = sys.stdout
for line in sys.stdin:
    b = io.StringIO()
    sys.argv = ["extra_make.py"] + json.loads(line)
    with contextlib.redirect_stdout(b), contextlib.redirect_stderr(b):
        try:
            extra_make.main(sys.argv[1:])
        except SystemExit as e:
            print(e.code or "")
        except Exception:
            traceback.print_exc()
    say.write(json.dumps(b.getvalue()) + "\\n")
    say.flush()
"""


def chart_tool(look, args):
    """The chart tool stays open between charts, because it needs some seconds to start."""
    if look not in TOOL or TOOL[look].poll() is not None:
        e = engine.env(look)
        TOOL[look] = subprocess.Popen([sys.executable, "-c", LOOP, e["PRESENTATION_CHARTS_GEN"]], env=e, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
        atexit.register(TOOL[look].kill)
    q = TOOL[look]
    q.stdin.write(json.dumps(args) + "\n")
    q.stdin.flush()
    ln = q.stdout.readline()
    return json.loads(ln) if ln.strip() else "the chart tool stopped"


LIT = {"plain": "1F6FB2", "match": "1F6FB2"}     # the one bright colour of each look


def calm(p, el):
    """The chart tool makes bright shades of the main colour. Turn each one into the main colour mixed with white, as light as before."""
    def light(c):
        return sum(k * (int(c[i:i + 2], 16) / 255) ** 2.2 for k, i in ((0.2126, 0), (0.7152, 2), (0.0722, 4)))
    keep = {p.main, p.lit, p.lit_ink}
    for c in el.iter(qn("a:srgbClr")):
        v = c.get("val").upper()
        r, g, b = (int(v[i:i + 2], 16) for i in (0, 2, 4))
        if v in keep or max(r, g, b) - min(r, g, b) < 24 or abs(colorsys.rgb_to_hls(r / 255, g / 255, b / 255)[0] - colorsys.rgb_to_hls(*(int(p.main[i:i + 2], 16) / 255 for i in (0, 2, 4)))[0]) > 0.09:
            continue
        c.set("val", min((kit.mix(p.main, "FFFFFF", k / 40) for k in range(40)), key=lambda m: abs(light(m) - light(v))))


def chart_form(p, x, y, w, h, spec, look, work, headed=False):
    """A chart form of presentation-charts, drawn at its final size inside this box. Nothing is scaled."""
    if isinstance(spec, str):
        spec = json.load(open(os.path.join(p.base, spec), encoding="utf-8-sig"))
    spec = {a: b for a, b in spec.items() if a not in ("title", "subtitle", "source", "bleed")}
    if w < 10:                               # the page has its own side exhibits, so the form's own side panel goes
        spec = {a: b for a, b in spec.items() if a not in ("insights", "side", "side_panel", "panel")}
    if headed:                               # the page writes the heading, the same way on every exhibit
        spec.pop("heading", None)
    boxes = ",".join(f"{v:.3f}" for v in (x, y, x + w, y + h))
    colours = f"{p.main},{p.lit},{kit.mix(p.main, '000000', 0.25)}"
    raw = json.dumps(spec, sort_keys=True, ensure_ascii=False)
    tag = hashlib.sha256((raw + boxes + colours).encode()).hexdigest()[:12]
    out = os.path.join(work, f"chart_{tag}.pptx")
    if not os.path.isfile(out):
        src = os.path.join(work, f"chart_{tag}.json")
        open(src, "w", encoding="utf-8").write(raw)
        said = chart_tool(look, [src, "--out", out, "--box", boxes, "--brand-colors", colours])
        if not os.path.isfile(out):
            p.fault("the chart form did not draw: " + said[-300:].replace("\n", " "))
            return
    ss = Presentation(out).slides[0]
    k = over = 0
    for sh in ss.shapes:
        if sh.is_placeholder or not (sh.name or "").startswith("gen_"):
            continue
        k += 1
        x0, y0, x1, y1 = (v / kit.IN for v in (sh.left, sh.top, sh.left + sh.width, sh.top + sh.height))
        ok = 0.2 if sh.has_text_frame and sh.text_frame.text.strip() else 0.12     # a text box is a little wider than its words
        if x0 < x - ok or x1 > x + w + ok or y0 < y - ok or y1 > y + h + ok:
            over = max(over, x - x0, x1 - x - w, y - y0, y1 - y - h)
        el = copy.deepcopy(sh._element)
        for blip in el.iter(qn("a:blip")):
            rid = blip.get(qn("r:embed"))
            if rid in ss.part.rels:
                blip.set(qn("r:embed"), p.s.part.get_or_add_image_part(io.BytesIO(ss.part.rels[rid]._target.blob))[1])
        calm(p, el)
        p.s.shapes._spTree.append(el)
    if over:
        p.fault(f"the chart form runs {over:.1f} in out of its place. Give it a bigger place or pick another form")
    if not k:
        p.fault("the chart form drew nothing")


def put(p, e, box, look, work):
    x, y, w, h = box
    if e.get("head"):
        t = f"**{e['head']}**" + (f"  {e['unit_words']}" if e.get("unit_words") else "")
        if p.wide(t, 14) > w:
            p.fault(f"the heading is wider than its place: {e['head']}")
        p.text(x, y, w, 0.27, t, 14, p.main, an="m", name="Exhibit heading", check=False)
        p.rule(x, y + 0.33, x + w, y + 0.33, name="Heading rule")
        y, h = y + 0.44, h - 0.44
    if e.get("spec"):
        chart_form(p, x, y, w, h, e["spec"], look, work, bool(e.get("head")))
    elif e.get("draw"):
        f = os.path.join(p.base, e["draw"])
        sp = importlib.util.spec_from_file_location("own_" + os.path.splitext(os.path.basename(f))[0], f)
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        m.draw(p, x, y, w, h, e)
    elif e.get("kind") in exhibits.KINDS:
        exhibits.KINDS[e["kind"]]["draw"](p, x, y, w, h, copy.deepcopy(e))
    else:
        F.stop(f"slide '{p.name}': an exhibit needs \"kind\" ({', '.join(exhibits.KINDS)}), \"spec\" or \"draw\"")


def build(prs, like, s_plan, k, look, work, base, lit=None, logos=None):
    """Draw the page. Returns the slide and its faults."""
    s = F.empty_slide(prs, like)
    L, ry, W = F.frame_of(prs, like)
    p = kit.Page(s, k, s_plan["name"], lit, logos, base)
    F.head(s, s_plan["title"], k, L, ry, W)
    if F.width(s_plan["title"], k["title"], 22, True) > W - 0.05:
        p.fault(f"the title takes two lines, cut it to about {int(len(s_plan['title']) * W / F.width(s_plan['title'], k['title'], 22, True))} letters")
    y = ry + 0.17
    if s_plan.get("sub"):
        p.text(L + 0.04, ry + 0.09, W - 0.04, 0.27, s_plan["sub"], 14, p.grey, an="m", name="Second line")
        y = ry + 0.52
    foot = next((sh for sh in like.shapes if sh.name == "Source line"), None)
    fy = foot.top / kit.IN if foot is not None else 7.0
    end = 6.85
    if s_plan.get("close"):
        n = p.rows(s_plan["close"], 14, W)
        if n > 2:
            p.fault("the closing line takes more than two lines")
        cy = 6.92 - max(n, 1) * 0.245
        p.rule(L, cy - 0.1, L + W, cy - 0.1, name="Closing rule")
        p.text(L + 0.04, cy, W - 0.04, n * 0.245, s_plan["close"], 14, p.ink, name="Closing line")
        end = cy - 0.22
    ex, L, W = s_plan["exhibits"], L + 0.04, W - 0.04          # the body lines up with the words of the title
    pl = places(ex, s_plan.get("split", 0.62), L, y, W, end - y)
    for e in ex:
        at = e["at"]
        if isinstance(at, str) and at not in pl:
            F.stop(f"slide '{p.name}': the place must be one of {', '.join(pl)} or four shares")
        if not isinstance(at, str) and (min(at) < 0 or at[0] + at[2] > 1.001 or at[1] + at[3] > 1.001):
            p.fault(f"the place {at} runs out of the body. It is [left, top, width, height] as shares, 0 to 1")
        box = pl[at] if isinstance(at, str) else (L + at[0] * W, y + at[1] * (end - y), at[2] * W, at[3] * (end - y))
        put(p, e, box, look, work)
    src = s_plan["source"]
    sw = W - 0.33 - (2.4 if look in ("plain", "match") else 0.9)
    n = p.rows(src, 9, sw)
    if n > 2:
        p.fault("the source line takes more than two lines. Move the detail to the notes")
    p.text(L + 0.29, fy if n == 1 else fy - 0.04, sw, 0.3, src, 9, p.grey, name="Source line", check=False)
    F.page_number(s, like, k, prs.slide_width / kit.IN)
    s.notes_slide.notes_text_frame.text = s_plan.get("notes", "")
    return s, p.faults


def blank(look):
    """A page of this look to draw on, for samples."""
    d = os.path.join(engine.root(), f"blank_{look}")
    f = os.path.join(d, "blank.pptx")
    if not os.path.isfile(f):
        os.makedirs(d, exist_ok=True)
        ex = os.path.join(d, "x.json")
        engine.run(os.path.join(engine.env()["PRESENTATION_CHARTS_GEN"], "extra_make.py"), ["--form", "37", "--out", ex], capture=True)
        sp = {a: b for a, b in json.load(open(ex, encoding="utf-8")).items() if a not in ("title", "subtitle", "source")}
        pl = os.path.join(d, "plan.json")
        json.dump(dict(title="Blank", subtitle="", brand_line="", confidential="", out=f, agenda=False, section_marker=False, template_cover=False,
                       slides=[dict(spec=sp, name="x", title="Blank page", source="Source: none", so_what="", notes="", tracker="", sub="")]),
                  open(pl, "w", encoding="utf-8"))
        engine.run(engine.tool("deck.py"), ["--plan", pl, "--brand", engine.BRANDS[look]], look, capture=True)
    if not os.path.isfile(f):
        F.stop("could not make a blank page of the look")
    return f


def example_page(kind, look="plain"):
    k = exhibits.KINDS[kind]
    at = {"strip": "strip_full", "side": "side", "full": "full", "main": "main"}[k["size"].split()[0]]
    return dict(name=kind, title=f"{kind}: {k['when']}"[:88], source="Source: example numbers, not real", exhibits=[dict(k["example"], at=at, head="Heading", unit_words="unit")])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", choices=["sample", "fits"])
    ap.add_argument("what", nargs="+")
    ap.add_argument("--out", default="sample.pptx")
    ap.add_argument("--look", default="plain")
    a = ap.parse_args()
    prs = Presentation(blank(a.look))
    like = list(prs.slides)[1]
    k = F.look_of(a.look)
    work = os.path.join(engine.root(), "samples")
    os.makedirs(work, exist_ok=True)
    if a.job == "sample":
        what = list(exhibits.KINDS) if a.what == ["all"] else a.what
        for x in what:
            _, faults = build(prs, like, example_page(x), k, a.look, work, ".", lit=LIT.get(a.look))
            print(x, faults or "CLEAN")
    else:
        for n in a.what:
            f = os.path.join(work, f"form{n}.json")
            chart_tool(a.look, ["--form", n, "--out", f])
            sp = json.load(open(f, encoding="utf-8"))
            for at in ("main", "side"):
                _, faults = build(prs, like, dict(name=n, title=f"Form {n} in the {at} place", source="Source: example numbers, not real",
                                                  exhibits=[dict(at=at, head="Heading", spec=sp)]), k, a.look, work, ".", lit=LIT.get(a.look))
                print(n, at, sorted(set(faults)) or "CLEAN", flush=True)
    F.drop(prs, F.order_slides(prs, list(prs.slides)[2:]))
    prs.save(a.out)
    print("saved", a.out)


if __name__ == "__main__":
    main()
