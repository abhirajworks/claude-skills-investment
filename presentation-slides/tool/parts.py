"""Write library/templates/parts.json: for each template, the drawing helpers its build.py defines (ring, capsule, wedge,
arrow ...) with the first line of what each does. When you build a new form, search this file for the part you need and
copy the helper out of that template's build.py. Run again after a template is added:  python parts.py"""
import ast
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "library", "templates")
SKIP = {"draw", "build", "spec", "stress", "placeholder", "main"}

names = {r["id"]: r["name"] for r in json.load(open(os.path.join(LIB, "templates.json"), encoding="utf-8"))}
out, total = {}, 0
for tid in sorted(names):
    p = os.path.join(LIB, tid, "build.py")
    try:
        tree = ast.parse(open(p, encoding="utf-8-sig").read())
    except Exception as e:
        print("cannot read", tid, e)
        continue
    parts = {}
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name not in SKIP and not n.name.startswith("_"):
            doc = (ast.get_docstring(n) or "").strip().split("\n")[0]
            parts[n.name] = doc or "(" + ", ".join(a.arg for a in n.args.args) + ")"
    if parts:
        out[tid] = dict(name=names[tid], parts=parts)
        total += len(parts)
json.dump(out, open(os.path.join(LIB, "parts.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("parts:", total, "helpers in", len(out), "templates")
