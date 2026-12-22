"""Shortlist library templates for one slide: one best fit and four alternatives that are truly different forms.

  python pick.py --job "show how ownership moves in the round" --idea compare flow --items 4 --numbers many
                 [--section Transaction] [--avoid id1 id2] [--top 10] [--json]

  --job      what the slide must make the reader see, in plain words
  --idea     one or more of: compare flow time hierarchy cycle matrix numbers map parts risk people argument choice system
  --items    how many things the data has (segments, steps, holders, reasons ...)
  --numbers  none | few | many : how many real figures the deal has for this slide
  --avoid    forms already used on the last slides, so the deck does not repeat itself
  --section  a deck section, or Cover, Contents, Divider or Close for the frame pages of a deck
  --look     page: only bank pages. form: only the lighter forms. Keep one look through a deck

This is a shortlist, not the verdict. Open the preview.png of each name it prints and judge by eye before you choose.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import peek  # noqa: E402
LIB = os.path.join(os.path.dirname(HERE), "library", "templates")
STOP = set("a an the of to in on for and or with by is are be it its this that each one two what how show shows see "
           "which from at as into than then their there where when who why not no all any can will has have slide page".split())
IDEAS = "compare flow time hierarchy cycle matrix numbers map parts risk people argument choice system".split()


def words(t):
    out = set()
    for w in re.findall(r"[a-z]+", (t or "").lower()):
        if w in STOP or len(w) < 3:
            continue
        out.add(re.sub(r"(ing|ed|es|s)$", "", w) if len(w) > 4 else w)
    return out


def score(r, f, a):
    why, s = [], 0.0
    want = set(a.idea or [])
    hit = want & set(f["ideas"])
    if hit:
        s += 4 * len(hit)
        why.append("idea: " + ", ".join(sorted(hit)))
    if want and not hit:
        s -= 3
    if a.section and a.section.lower() in (r.get("section") or "").lower():
        s += 2
        why.append("section fits")
    if a.items:
        lo, hi = f["items_min"], f["items_max"]
        if lo <= a.items <= hi:
            s += 3
            why.append(f"takes {lo} to {hi} items" if lo != hi else f"takes {lo} items")
        elif lo:
            gap = min(abs(a.items - lo), abs(a.items - hi))
            s -= 2 * gap
            why.append(f"WARNING takes {lo} to {hi} items, you have {a.items}")
    if a.numbers:
        n = f["number_slots"]
        if a.numbers == "none" and n > 3:
            s -= 4
            why.append(f"WARNING needs about {n} figures, you have none")
        elif a.numbers == "few" and n > 12:
            s -= 3
            why.append(f"WARNING needs about {n} figures")
        elif a.numbers == "many" and n >= 6:
            s += 2
            why.append(f"shows about {n} figures")
        elif a.numbers == "many" and n == 0:
            s -= 1
    j = words(a.job)
    text = words(" ".join(str(r.get(k) or "") for k in ("name", "job", "use_when")))
    both = j & text
    if both:
        s += min(6, 1.5 * len(both))
        why.append("words: " + ", ".join(sorted(both)[:5]))
    return s, why


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True)
    ap.add_argument("--idea", nargs="*", choices=IDEAS)
    ap.add_argument("--items", type=int)
    ap.add_argument("--numbers", choices=["none", "few", "many"])
    ap.add_argument("--section")
    ap.add_argument("--avoid", nargs="*", default=[])
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--look", choices=["page", "form"], help="page: only the bank pages (own title, fades, dense), form: only the lighter forms")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rows = json.load(open(os.path.join(LIB, "templates.json"), encoding="utf-8"))
    fac = json.load(open(os.path.join(LIB, "facets.json"), encoding="utf-8"))
    ranked = []
    for r in rows:
        if r["id"] in a.avoid or r["id"] not in fac:
            continue
        if r.get("frame") and r["frame"].lower() != (a.section or "").lower():      # covers, contents, dividers: only when asked for
            continue
        if a.look and a.look != r.get("drawn", "form"):
            continue
        s, why = score(r, fac[r["id"]], a)
        ranked.append((s, r, fac[r["id"]], why))
    ranked.sort(key=lambda x: -x[0])
    best = ranked[0]
    # four alternatives: each must bring a different idea mix from the ones already chosen, so the user gets real choice
    chosen = [best]
    pool = ranked[1:40]
    while len(chosen) < 5 and pool:
        def gain(c):
            ideas = set(c[2]["ideas"])
            same = max(len(ideas & set(k[2]["ideas"])) / max(1, len(ideas | set(k[2]["ideas"]))) for k in chosen)
            return c[0] - 5 * same
        nxt = max(pool, key=gain)
        chosen.append(nxt)
        pool.remove(nxt)
    rest = [x for x in ranked if x not in chosen][: max(0, a.top - 5)]

    def row(tag, x):
        s, r, f, why = x
        return dict(pick=tag, id=r["id"], name=r["name"], score=round(s, 1), why=why, job=r["job"],
                    form=r.get("form", ""), items=f"{f['items_min']} to {f['items_max']}", main_list=f["main_list"],
                    number_slots=f["number_slots"], ideas=f["ideas"],
                    preview=peek.preview(r["id"]))
    out = [row("BEST", chosen[0])] + [row(f"ALT {i}", c) for i, c in enumerate(chosen[1:], 1)] + [row("also", x) for x in rest]
    sys.stdout.reconfigure(encoding="utf-8")
    if a.json:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    for o in out:
        print(f"{o['pick']:<6} {o['id']:<22} {o['name']}   [{o['score']}]")
        print(f"       job:  {o['job']}")
        print(f"       fit:  {'; '.join(o['why']) or 'weak'}   | list '{o['main_list']}' {o['items']} items, {o['number_slots']} figure slots")
        print(f"       look: {o['preview']}")
    if best[0] < 6:
        print("\nWEAK FIT: no library form scores well. Read NEW_DESIGN.md and build a new form from the kits.")


if __name__ == "__main__":
    main()
