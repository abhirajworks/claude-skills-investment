"""Read every template script in the library and write library/templates/facets.json: for each form, the main list it
draws, how many items that list takes, how many number slots it has, and which ideas the form carries. pick.py reads it.
Run again after any template is added or changed:  python facets.py
Nothing here is typed by hand: the counts come from CONTENT, ALT and STRESS in each build.py."""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "library", "templates")

IDEAS = {
    "compare": r"compar|versus|\bvs\b|before|after|then and now|side by side|from.to|against|peer|two (sides|worlds|columns)|contrast",
    "flow": r"\bstep|flow|process|chain|pipeline|funnel|stage|chevron|journey|sequence|walk",
    "time": r"timeline|\byear|\bera\b|roadmap|calendar|month|milestone|phase|history|over time|quarter",
    "hierarchy": r"\btree|\borg\b|level|layer|pyramid|holding|tier|stack|parent|reporting line|structure",
    "cycle": r"\bring|loop|flywheel|cycle|orbit|circle|wheel|reinforc",
    "matrix": r"matrix|grid|quadrant|heat|rating|harvey|score|rows and columns|\bcell|criteria",
    "numbers": r"number|kpi|\bstat|figure|value|bridge|waterfall|\bsum\b|metric|range|per share|multiple",
    "map": r"\bmap|region|geograph|\bhub|country|state|location|footprint",
    "parts": r"segment|share|\bmix\b|mosaic|split|parts|breakdown|portfolio|slice",
    "risk": r"risk|scenario|sensitiv|downside|mitigat|what could go wrong|stress",
    "people": r"team|people|role|management|founder|responsib|who does",
    "argument": r"thesis|reason|why|proof|evidence|claim|case for|pillars|drivers|causes|issue",
    "choice": r"option|choice|alternative|decision|route|path|trade.off",
    "system": r"system|ecosystem|network|platform|model|engine|how .* works|links|connect",
}


# forms whose job line uses none of the words above; set by reading the form
HAND = {
    "s7_d1p10": ["argument", "people"], "s7_d2p4": ["compare", "parts"], "s7_d2p29": ["risk", "matrix", "argument"],
    "s7_d4p13": ["flow"], "s7_d4p25": ["time", "flow"], "s7_d4p27": ["risk", "matrix"], "s7_d4p38": ["risk", "flow"],
    "s7_d5p4": ["parts"], "s7_d5p18": ["system", "argument"], "s7_d7p12": ["compare"], "s7_d7p16": ["argument", "flow"],
    "s7_d9p3": ["time", "flow"], "s7_d10p6": ["compare", "numbers", "time"], "ribbon_rows": ["numbers", "parts"],
}


def lists(o, path=""):
    """Every list of 2 or more dicts or strings, with its path."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield from lists(v, f"{path}.{k}" if path else str(k))
    elif isinstance(o, list):
        if len(o) >= 2 and all(isinstance(x, (dict, str, list)) for x in o):
            yield path, len(o)
        for i, v in enumerate(o):
            if isinstance(v, (dict, list)):
                yield from lists(v, f"{path}[]")


def numbers(o):
    """How many figures (not words) the content holds."""
    if isinstance(o, dict):
        return sum(numbers(v) for v in o.values())
    if isinstance(o, (list, tuple)):
        return sum(numbers(v) for v in o)
    return int(isinstance(o, float) or (isinstance(o, int) and not isinstance(o, bool)))


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from strings(v)
    elif isinstance(o, (list, tuple)):
        for v in o:
            yield from strings(v)


CODE = r'''
import json, sys, os, runpy
p = sys.argv[1]
sys.path.insert(0, p); os.chdir(p)
g = runpy.run_path(os.path.join(p, "build.py"), run_name="library_read")
out = {}
for k, v in g.items():
    if k.isupper() and isinstance(v, (dict, list)) and k.split("_")[0] in ("CONTENT", "ALT", "ALT2", "ALT3", "STRESS"):
        out[k] = v
if "placeholder" in g and callable(g["placeholder"]):
    for n in range(2, 9):
        try:
            out["N%d" % n] = g["placeholder"](n)
        except Exception:
            pass
sys.stdout.reconfigure(encoding="utf-8")
print("@@" + json.dumps(out, default=str))
'''


def main():
    rows = json.load(open(os.path.join(LIB, "templates.json"), encoding="utf-8"))
    facets, bad = {}, []

    def read(r):
        return subprocess.run([sys.executable, "-c", CODE, os.path.join(LIB, r["id"])], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", env=dict(os.environ, PYTHONPATH=os.path.join(HERE, "kits") + os.pathsep + os.environ.get("PYTHONPATH", "")))
    with ThreadPoolExecutor(8) as pool:
        runs = list(pool.map(read, rows))
    for r, run in zip(rows, runs):
        tid = r["id"]
        line = [x for x in run.stdout.splitlines() if x.startswith("@@")]
        if not line:
            bad.append(tid)
            print("CANNOT READ", tid, (run.stderr or "")[-200:].replace("\n", " "))
            continue
        sets = json.loads(line[0][2:])
        base = sets.get("CONTENT") or {}
        top = [(k, n) for k, n in lists(base) if "[]" not in k]
        main_key, main_n = max(top, key=lambda x: x[1]) if top else ("", 0)
        counts = set()
        for name, c in sets.items():
            for one in (c if isinstance(c, list) else [c]):
                if isinstance(one, dict):
                    for k, n in lists(one):
                        if k == main_key:
                            counts.add(n)
        if name and not counts and main_n:
            counts.add(main_n)
        txt = list(strings(base))
        page = r.get("drawn") == "page"               # a bank page carries sample figures, not XX
        text = " ".join(str(r.get(k) or "") for k in ("name", "job", "use_when")).lower()   # the job, not the geometry: form words like "stack" mislead
        ideas = [k for k, rx in IDEAS.items() if re.search(rx, text)]
        ideas = ideas or HAND.get(tid, [])
        facets[tid] = dict(
            main_list=main_key,
            items_shown=main_n,
            items_min=min(counts) if counts else main_n,
            items_max=max(counts) if counts else main_n,
            number_slots=sum(1 for t in txt if re.search(r"\d" if page else r"\bX{1,3}\b|XX", t)) + (numbers(base) if page else 0),
            words=sum(len(t.split()) for t in txt),
            top_keys=list(base.keys()),
            ideas=ideas,
        )
    json.dump(facets, open(os.path.join(LIB, "facets.json"), "w", encoding="utf-8"), indent=1)
    print("facets for", len(facets), "of", len(rows), "templates; could not read:", bad or "none")


if __name__ == "__main__":
    main()
