"""Draw a whole deck from one or more spec files.

Every slide uses the brand's template. Everything drawn is editable PowerPoint: native charts, native tables,
shapes and glued connectors. No pictures.

Usage:
  python build_slides.py --spec a.json [--spec b.json ...] --title "Deck title" [--subtitle "..."] [--out deck.pptx]

Each slide in a spec has: structure, title, tracker, source, plus that structure's fields.
Structures live in kit.py and in parts_*.py files. Each parts file defines STRUCTURES = {name: function}.
The last line printed is the saved path. A <deck>_gaps.txt file is written beside the deck.
"""
import argparse
import datetime as dt
import glob
import importlib
import json
import os
import shutil
import sys
import tempfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
from kit import STATE, SKILL, md, Presentation, set_title, tracker, source  # noqa: E402

STRUCTURES = {n: getattr(kit, n) for n in ('fact_bands', 'kpi_wall', 'chevron_results', 'zoom_column', 'statement_chart', 'proof_cards', 'kpi_strip_chart', 'bridge_notes', 'heat_verdict', 'scenario_panels', 'rising_stairs', 'option_columns', 'driver_tree', 'deal_structure', 'process_map')}
STRUCTURES["divider"] = kit.divider
for f in sorted(glob.glob(os.path.join(HERE, "parts_*.py"))):
    STRUCTURES.update(importlib.import_module(os.path.basename(f)[:-3]).STRUCTURES)


def clean(o):
    """House rule: no em dashes or tildes on a slide."""
    if isinstance(o, str):
        return o.replace("\u2014", ", ").replace("\u2013", " to ").replace("~", "about ")
    if isinstance(o, list):
        return [clean(x) for x in o]
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    return o


def build(spec, title, subtitle, out):
    key = os.environ.get("PRESENTATION_SLIDES_BRAND", "standard")        # a folder in vendor/presentations/brands
    bdir = os.path.join(kit.PRES, "brands", key)
    if not os.path.isfile(os.path.join(bdir, "template.potx")):          # an installed presentations skill may lack it
        bdir = os.path.join(HERE, "vendor", "presentations", "brands", key)
    brand = json.load(open(os.path.join(bdir, "brand.json"), encoding="utf-8"))
    potx = os.path.join(bdir, "template.potx")
    tmp = tempfile.mkdtemp(prefix="slides-")
    try:
        src = os.path.join(tmp, "template.pptx")
        md.prepare_template(potx, brand.get("theme_patch"), src, tuple(brand.get("full_colour_layout_files", {}).get("files", [])))
        prs = Presentation(src)
        md.remove_all_slides(prs)
        s = md.add_slide(prs, brand, "title")
        tph = md.placeholder(s, ph_type=3) or md.placeholder(s, ph_type=1)
        md.set_text(tph, title)
        sph = md.placeholder(s, ph_type=4) or md.placeholder(s, idx=1)
        md.set_text(sph, [x for x in (subtitle, dt.date.today().strftime("%d %B %Y").lstrip("0")) if x])
        mr = brand.get("title_text_max_right_emu")
        for ph in (tph, sph):
            if ph is not None and mr and ph.left + ph.width > mr:
                l, t, h = ph.left, ph.top, ph.height
                ph.left, ph.top, ph.height = l, t, h
                ph.width = mr - l
        STATE["slide"] = 1
        for item in spec:
            STATE["slide"] += 1
            kind = item["structure"]
            if kind not in STRUCTURES:
                md.die(f"structure '{kind}' is not built yet. Built: {', '.join(sorted(STRUCTURES))}")
            STATE["title"] = item.get("title", "")
            fn = STRUCTURES[kind]
            lay = getattr(fn, "layout", "title_only")
            s = md.add_slide(prs, brand, lay)
            if lay == "title_only":
                set_title(s, item.get("title", ""))
                if item.get("tracker"):
                    tracker(s, item["tracker"])
            fn(s, item)
            if lay == "title_only":
                if item.get("source"):
                    source(s, item["source"])
                elif not item.get("no_source"):
                    STATE["warn"].append(f"SOURCE slide {STATE['slide']}: no source line")
        prs.save(out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def report(out):
    prs = Presentation(out)
    tot = dict(charts=0, tables=0, connectors=0, pictures=0, shapes=0)
    for sl in prs.slides:
        for sh in sl.shapes:
            if sh.has_chart if hasattr(sh, "has_chart") else False:
                tot["charts"] += 1
            elif getattr(sh, "has_table", False) and sh.has_table:
                tot["tables"] += 1
            elif sh.shape_type == 13:
                tot["pictures"] += 1
            elif sh.shape_type == 9 or sh.element.tag.endswith("cxnSp"):
                tot["connectors"] += 1
            else:
                tot["shapes"] += 1
    print("native objects:", tot)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", required=True, action="append")
    ap.add_argument("--title", required=True)
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--out")
    a = ap.parse_args()
    spec = []
    for f in a.spec:
        spec += clean(json.load(open(f, encoding="utf-8-sig")))
    out = a.out
    if not out:
        d = os.path.join(md.workspace(), "presentation-slides", "output")
        os.makedirs(d, exist_ok=True)
        out = os.path.join(d, f"Deck_{md.safe_name(a.title)}_{dt.date.today():%Y-%m-%d}.pptx")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    build(spec, a.title, a.subtitle, out)
    gaps = os.path.splitext(out)[0] + "_gaps.txt"
    with open(gaps, "w", encoding="utf-8") as f:
        f.write("\n".join(STATE["gaps"]) or "No gaps.")
    report(out)
    for w in STATE["warn"]:
        print(w)
    print(f"gaps to confirm: {len(STATE['gaps'])} (see {gaps})")
    print(out)


if __name__ == "__main__":
    main()
