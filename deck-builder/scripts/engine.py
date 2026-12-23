"""Find or unpack the slide and chart engine, and run its tools.

  python engine.py path                      folder of the engine (unpacked once per version to the temp folder)
  python engine.py forms                     every slide form: id, what it is for, and the picture files to open
  python engine.py show <form>               the words and limits of one slide form, as JSON to fill
  python engine.py pick --job "..." --idea flow --items 4 --numbers few     short list of slide forms
  python engine.py ideas [word]              250 page designs to take ideas from: pictures, and the code file of each design
  python engine.py charts                    the list of chart forms, and the picture files to open
  python engine.py chart <N> <out.json>      write a JSON example for chart form N

The engine is a packed copy of presentation-slides and presentation-charts in a plain navy and grey look."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ZIP = os.path.join(os.path.dirname(HERE), "engine", "engine.zip")
# forms that draw a chart: each needs a callout
CHART_FORMS = {"horizontal_bridge", "value_creation_bridge", "capital_stack_returns", "dot_columns", "c_return", "es_bill", "es_profit", "es_share",
               "pg_bars", "pg_dots", "pg_flow", "pg_lines"}
# forms that draw "Next step" and "Main risk" boxes or a dark takeaway bar, which are not allowed
BANNED = {"capsules", "chevron_phases", "deliverable_cards", "quadrants", "s7_d2p4", "s7_d1p4", "s7_d1p5", "s7_d1p6", "s7_d1p10", "s7_d1p23", "s7_d3p6", "arc_stats", "dot_columns", "flow_map", "hub_fan", "issue_frame", "loop_callouts", "map_hubs", "nested_circles", "people_map",
          "rating_causes", "rating_rows", "ring_facts", "role_split", "segment_lanes", "split_page", "twin_stake", "venn_callouts", "wedge_grid"}
BRANDS = {"plain": "plaingold", "match": "plaingold"}


def root():
    tag = hashlib.sha256(open(ZIP, "rb").read()).hexdigest()[:10]
    base = os.path.join(os.environ.get("DECK_BUILDER_ENGINE") or tempfile.gettempdir(), f"deck_builder_engine_{tag}")
    if not os.path.isfile(os.path.join(base, "ready")):
        os.makedirs(base, exist_ok=True)
        with zipfile.ZipFile(ZIP) as z:
            z.extractall(base)
        open(os.path.join(base, "ready"), "w").close()
    return base


def tool(name):
    return os.path.join(root(), "presentation-slides", "tool", name)


def env(look="plain"):
    e = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1",
             PRESENTATION_CHARTS_GEN=os.path.join(root(), "presentation-charts", "scripts", "gen"))
    if BRANDS[look] == "plaingold":
        e["PLAIN_ACCENT"] = "navy"
    return e


def run(script, args, look="plain", capture=False):
    return subprocess.run([sys.executable, script] + args, env=env(look), text=True, encoding="utf-8",
                          errors="replace", capture_output=capture)


def new_forms():
    """The slide forms that pick.py does not know: id and first line of their notes."""
    lib = os.path.join(root(), "presentation-slides", "library", "templates")
    known = {x.get("id") for x in json.load(open(os.path.join(lib, "templates.json"), encoding="utf-8"))}
    out = []
    for d in sorted(os.listdir(lib)):
        b = os.path.join(lib, d, "build.py")
        if d not in known and os.path.isfile(b):
            doc = open(b, encoding="utf-8").read().split('"""')[1].split("\n")
            out.append((d, " ".join(doc[:2]).split("): ")[-1].strip()))
    return out


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return
    pics = os.path.join(root(), "presentation-slides", "library", "previews")
    if a[0] == "path":
        print(root())
    elif a[0] == "forms":
        lib = os.path.join(root(), "presentation-slides", "library", "templates", "templates.json")
        for x in json.load(open(lib, encoding="utf-8")):
            if x.get("id") in BANNED:
                continue
            print(f"{x.get('id'):<22}{str(x.get('job') or x.get('use') or '')[:110]}")
        print("\nForms made for long investor decks (pick does not list these):")
        for i, doc in new_forms():
            print(f"{i:<22}{doc[:110]}")
        print("\nOpen these pictures before you choose:")
        for f in sorted(os.listdir(pics)):
            if f.endswith((".png", ".jpg")):
                print(" ", os.path.join(pics, f))
    elif a[0] == "ideas":
        base = os.path.join(root(), "ideas")
        where = json.load(open(os.path.join(base, "pictures", "previews.json"), encoding="utf-8"))
        word = " ".join(a[1:]).lower()
        for i in sorted(os.listdir(os.path.join(base, "templates"))):
            b = os.path.join(base, "templates", i, "build.py")
            if not os.path.isfile(b):
                continue
            s = open(b, encoding="utf-8").read()
            doc = " ".join(s.split('"""')[1].split()) if '"""' in s else ""
            if word and word not in (i + " " + doc).lower():
                continue
            v = where.get(i, ["no picture", 0, 0])
            print(f"{i:<30}{v[0]} at {v[1]},{v[2]}  {doc[:150]}" + (f"\n    {b}" if word else ""))
        print("\nOpen these pictures:")
        for f in sorted(os.listdir(os.path.join(base, "pictures"))):
            if f.endswith(".jpg"):
                print(" ", os.path.join(base, "pictures", f))
    elif a[0] == "show":
        sys.exit(run(tool("fill.py"), ["--show"] + a[1:]).returncode)
    elif a[0] == "pick":
        print("Do not use these, they draw boxes that are not allowed:", ", ".join(sorted(BANNED)))
        at = a.index("--avoid") + 1 if "--avoid" in a else None
        b = a[1:at] + sorted(BANNED) + a[at:] if at else a[1:] + ["--avoid"] + sorted(BANNED)
        sys.exit(run(tool("pick.py"), b).returncode)
    elif a[0] in ("charts", "chart"):
        gen = env()["PRESENTATION_CHARTS_GEN"]
        r = run(os.path.join(gen, "extra_make.py"), ["--list"] if a[0] == "charts" else ["--form", a[1], "--out", os.path.abspath(a[2])])
        if a[0] == "charts":
            d = os.path.join(root(), "presentation-charts", "reference", "form_pictures")
            print("\nOpen these pictures before you choose:")
            for f in sorted(os.listdir(d)):
                print(" ", os.path.join(d, f))
        sys.exit(r.returncode)
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
