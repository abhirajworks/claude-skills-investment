"""Measures a deck against the anatomy standard and prints a score with each failure and its fix.

Usage:
  python check_deck.py --pdf deck.pdf [--out report.json]
  python check_deck.py --pptx deck.pptx [--out report.json]     (exports to PDF with PowerPoint first)

Score = checks passed / checks run, on content slides and on the deck as a whole.
Covers, dividers and the disclaimer are not scored as content slides.
This is a gate, not a judge of quality. Exit code 0 needs every deck check to pass and a score of --target or more (default 75, the level of good professional decks).
"""
import argparse
import json
import os
import re
import subprocess
import sys

import fitz

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import measure  # noqa: E402

STD = json.load(open(os.path.join(os.path.dirname(HERE), "library", "anatomy_standard.json"), encoding="utf-8"))
TRACKER = re.compile(r"^\s*0\s?[0-9]\s*[|│]?\s*[A-Z](\s?[A-Z&]){5,}", re.M)


def check_slide(m, text):
    res = []

    def band(key, rule, value):
        if value is None:
            res.append(dict(check=rule["label"], ok=False, value=None, want=[rule["low"], rule["high"]], fix=rule["fix"]))
        else:
            res.append(dict(check=rule["label"], ok=rule["low"] <= value <= rule["high"], value=round(value, 2), want=[rule["low"], rule["high"]], fix=rule["fix"]))
    for k, r in STD["slide"].items():
        band(k, r, m.get(k))
    if m.get("has_source"):
        band("size", STD["source"]["size"], m.get("source_size"))
        band("y", STD["source"]["from_bottom"], m.get("source_y_from_bottom"))
    r = STD["title_rule"]
    ok = bool(m.get("title_rule")) and r["gap_low"] <= m.get("title_rule_gap", -1) <= r["gap_high"] and r["width_low"] <= m.get("title_rule_w", 0) <= r["width_high"]
    res.append(dict(check=r["label"], ok=ok, value=[m.get("title_rule_gap"), m.get("title_rule_w")], want=[r["gap_high"], r["width_low"], r["width_high"]], fix=r["fix"]))
    return res


def check_deck(pages, texts):
    D = STD["deck"]
    res = []
    n = len(pages)
    alltext = "\n".join(texts)
    front = "\n".join(texts[:max(4, n // 3)])
    res.append(dict(check=D["agenda"]["label"], ok=bool(re.search(D["agenda"]["pattern"], "\n".join(texts[:4]), re.I)), fix=D["agenda"]["fix"]))
    res.append(dict(check=D["summary"]["label"], ok=bool(re.search(D["summary"]["pattern"], front, re.I)), fix=D["summary"]["fix"]))
    div = sum(1 for i, p in enumerate(pages) if 0 < i < n - 1 and p.get("words", 0) < 45 and not p.get("is_blank"))
    res.append(dict(check=D["dividers"]["label"], ok=div >= D["dividers"]["min"], value=div, fix=D["dividers"]["fix"]))
    tr = sum(1 for t in texts if TRACKER.search(t)) / max(1, n)
    res.append(dict(check=D["tracker"]["label"], ok=tr >= D["tracker"]["min_share"], value=round(tr, 2), fix=D["tracker"]["fix"]))
    res.append(dict(check=D["returns"]["label"], ok=bool(re.search(D["returns"]["pattern"], "\n".join(texts[n // 2:]), re.I)), fix=D["returns"]["fix"]))
    res.append(dict(check=D["ask"]["label"], ok=bool(re.search(D["ask"]["pattern"], "\n".join(texts[-4:]), re.I)), fix=D["ask"]["fix"]))
    res.append(dict(check=D["disclaimer"]["label"], ok=bool(re.search(D["disclaimer"]["pattern"], "\n".join(texts[-2:]), re.I)), fix=D["disclaimer"]["fix"]))
    pn = sum(1 for i, t in enumerate(texts) if re.search(rf"(^|\n)\s*{i + 1}\s*(\n|$)", t)) / max(1, n)
    res.append(dict(check=D["page_numbers"]["label"], ok=pn >= D["page_numbers"]["min_share"], value=round(pn, 2), fix=D["page_numbers"]["fix"]))
    return res


def run(pdf, target=75):
    fitz.TOOLS.mupdf_display_errors(False)
    d = fitz.open(pdf)
    pages, texts = [], []
    for i in range(len(d)):
        m = measure.page(d[i], i) or {"page": i, "words": 0}
        pages.append(m)
        texts.append(d[i].get_text())
    slides = []
    n = len(pages)
    for i, m in enumerate(pages):
        content = 0 < i and m.get("words", 0) >= 45 and not (i == n - 1 and re.search("disclaimer|confidential basis", texts[i], re.I))
        if content:
            slides.append(dict(slide=i + 1, checks=check_slide(m, texts[i])))
    deck = check_deck(pages, texts)
    # slides too thin to count as content still count against the deck
    thin = [i + 1 for i, m in enumerate(pages) if 0 < i < n - 1 and m.get("words", 0) < 45]
    total = sum(len(s["checks"]) for s in slides) + len(deck)
    passed = sum(c["ok"] for s in slides for c in s["checks"]) + sum(c["ok"] for c in deck)
    score = round(100 * passed / max(1, total), 1)
    return dict(pdf=pdf, slides_total=n, content_slides=len(slides), thin_slides=thin, score=score, passed=passed, total=total, deck=deck, slide_checks=slides, target=target)


def show(r):
    print(f"SCORE {r['score']}%  ({r['passed']} of {r['total']} checks)  content slides {r['content_slides']} of {r['slides_total']}")
    print("Deck checks:")
    for c in r["deck"]:
        print(("  pass  " if c["ok"] else "  FAIL  ") + c["check"] + (f" ({c.get('value')})" if "value" in c else ""))
    counts = {}
    for s in r["slide_checks"]:
        for c in s["checks"]:
            if not c["ok"]:
                counts.setdefault(c["check"], []).append(s["slide"])
    print("Slide checks that fail, most common first:")
    for k, v in sorted(counts.items(), key=lambda x: -len(x[1])):
        print(f"  {k}: {len(v)} slides {v[:12]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf")
    ap.add_argument("--pptx")
    ap.add_argument("--out")
    ap.add_argument("--target", type=float, default=75)
    a = ap.parse_args()
    pdf = a.pdf
    if a.pptx:
        pdf = os.path.splitext(os.path.abspath(a.pptx))[0] + ".pdf"
        subprocess.run(["powershell", "-NoProfile", "-File", os.path.join(HERE, "to_pdf.ps1"), "-Pptx", a.pptx, "-Pdf", pdf], check=True, capture_output=True)
    r = run(pdf, a.target)
    show(r)
    if a.out:
        json.dump(r, open(a.out, "w", encoding="utf-8"), indent=1)
    sys.exit(0 if r["score"] >= a.target and all(c["ok"] for c in r["deck"]) else 1)


if __name__ == "__main__":
    main()
