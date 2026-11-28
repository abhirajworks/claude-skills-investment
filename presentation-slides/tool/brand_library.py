"""Build every library form, blank, in another brand, to look at or to hand out.

  python brand_library.py standard <out folder>

Writes <out>/<id>.pptx (one slide, placeholder words) and <out>/<id>.png for all forms. The library itself is not
changed: forms are drawn once, and fill.py --brand <name> gives any form in any brand."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "library", "templates")
brand, out = sys.argv[1], os.path.abspath(sys.argv[2])
os.makedirs(out, exist_ok=True)
empty = os.path.join(out, "_empty.json")
open(empty, "w").write("{}")
rows = json.load(open(os.path.join(LIB, "templates.json"), encoding="utf-8"))
bad, lines = [], []
for i, r in enumerate(rows, 1):
    t = r["id"]
    run = subprocess.run([sys.executable, os.path.join(HERE, "fill.py"), "--template", t, "--content", empty, "--work", out,
                          "--slide", "x", "--no-render", "--brand", brand], capture_output=True, text=True, encoding="utf-8", errors="replace")
    src = os.path.join(out, f"x__{t}.pptx")
    if not os.path.isfile(src):
        bad.append(t)
        print("FAILED", t, (run.stdout or "")[-200:], flush=True)
        continue
    dst = os.path.join(out, t + ".pptx")
    os.replace(src, dst)
    rep = os.path.join(out, f"x__{t}_report.json")
    if os.path.isfile(rep):
        os.remove(rep)
    lines.append(dst + "|" + os.path.join(out, t + ".png"))
    if i % 10 == 0:
        print("built", i, "of", len(rows), flush=True)
os.remove(empty)
lst = os.path.join(out, "_snap.txt")
open(lst, "w").write("\n".join(lines))
if sys.platform == "win32":
    r = subprocess.run(["powershell", "-NoProfile", "-File", os.path.join(HERE, "snap.ps1"), "-List", lst, "-Slide", "1", "-Width", "2000"],
                       capture_output=True, text=True)
    print(r.stdout.strip()[-200:], flush=True)
os.remove(lst)
print("DONE built", len(lines), "failed", bad, flush=True)
