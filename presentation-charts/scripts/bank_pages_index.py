"""Write types/bank_pages.md: the index of the whole bank pages (Avendus style) in the presentation-slides library.

  python scripts/bank_pages_index.py        run it again when a page is added to that library
"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(os.path.dirname(HERE), "presentation-slides", "library")
CHART = re.compile(r"\b(chart|columns?|bars?|line chart|donuts?|rings?|bubbles?|scatter|waterfall|dials?|area|harvey|axis|funnel|scale|pyramid|meters?)\b", re.I)


def main():
    pages = [t for t in json.load(open(os.path.join(LIB, "templates", "templates.json"), encoding="utf-8")) if t.get("drawn") == "page"]
    at = json.load(open(os.path.join(LIB, "previews", "previews.json"), encoding="utf-8"))
    frame = {"Cover", "Contents", "Divider", "Close"}
    groups = [("Pages with charts", [t for t in pages if t["section"] not in frame and CHART.search(t["form"])]),
              ("Pages with tables, lists and drawings", [t for t in pages if t["section"] not in frame and not CHART.search(t["form"])]),
              ("Covers, contents pages, dividers and the closing page", [t for t in pages if t["section"] in frame])]
    out = [f"# Bank pages: {len(pages)} whole pages in the Avendus style", "",
           "Use this list when one chart is not enough and the page must hold several linked proofs, as in a bank's sector report. The pages are in the",
           "`presentation-slides` skill, installed beside this one: `library/templates/<id>/build.py` is the code, `library/previews/<sheet>` the picture.", "",
           "1. Choose two or three by what they must show. **Open their pictures** before you decide. Never judge by the name.",
           "2. `python ../presentation-slides/tool/fill.py --show <id>` prints the words and numbers that the page needs. Fill all of them with real data.",
           "   The page carries a made-up sample story: no sample name or figure may stay.",
           "3. To draw a new page in this style, read the Avendus part of `../presentation-slides/STYLES.md` and start from `tool/kits/bank_kit.py`.",
           "4. For a whole deck use the `deck-builder` skill. It takes ideas from the same pages: `scripts/engine.py ideas <word>`.", ""]
    for name, ts in groups:
        out += [f"## {name} ({len(ts)})", "", "| id | use it to | what it draws | picture |", "|---|---|---|---|"]
        for t in ts:
            form = t["form"] if len(t["form"]) < 170 else t["form"][:170].rsplit(" ", 1)[0] + " ..."
            out.append("| " + " | ".join(x.replace("|", "/").strip() for x in (f"`{t['id']}`", t["job"], form, at.get(t["id"], ["none"])[0])) + " |")
        out.append("")
    open(os.path.join(HERE, "types", "bank_pages.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out))
    print(len(pages), "pages", [len(g[1]) for g in groups])


if __name__ == "__main__":
    main()
