"""Build a whole deck, or one part of it, from plan.json.

  python build.py --example > plan.json      an example plan to change
  python build.py --plan plan.json --titles  only print the title story and the page numbers (show this to the user first)
  python build.py --plan plan.json --part 2  one part: its photo page and its slides, with the right page numbers
  python build.py --plan plan.json           the whole deck

It writes the .pptx, a .pdf, a picture of every page, one overview picture and <deck>_questions.md."""
import argparse
import colorsys
import json
import os
import re
import sys

from pptx import Presentation
from pptx.oxml.ns import qn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine
import exhibits as X
import flow as F
import page as P

EXAMPLE = {
    "title": "Deck title", "subtitle": "One short plain line", "name": "Your name", "date": "",
    "look": "plain", "out": "out/Deck.pptx",
    "cover": {"photo": "photos/cover.jpg", "alt": "What the cover photo shows"},
    "authors": [],
    "before": [{"template": "es_case", "content": "content/summary.json", "name": "summary", "toc": "Executive summary",
                "notes": "Questions people may ask\nQ: ... A: ..."}],
    "sections": [
        {"question": "First question the reader has?", "short": "Short name", "photo": "photos/one.jpg",
         "alt": "What the photo shows", "slides": [
             {"name": "cash", "toc": "Where the cash goes", "title": "Profit doubled in two years, but the cash stayed in stock and unpaid bills",
              "sub": "A second line that adds a new fact to the title", "source": "Source: ...", "close": "**Ask this first.** One plain sentence that judges the numbers.",
              "split": 0.62, "exhibits": [
                  dict(X.KINDS["days"]["example"], at="main", head="One rupee, followed day by day", unit_words="FY26"),
                  {"at": "side", "head": "Profit against cash", "unit_words": "Rs crore", "spec": "content/profit.json  (a chart form of presentation-charts)"},
                  dict(X.KINDS["numbers"]["example"], at="strip")],
              "why_this_chart": "The ruler in days shows why the cash is gone. The columns prove it. The numbers say how fast it got worse.",
              "notes": "Questions people may ask\nQ: ... A: ..."},
             {"spec": "content/sales.json", "name": "sales", "toc": "How sales grew",
              "title": "Sales grew 5% in the quarter because the referral programme brought new customers",
              "source": "Source: ...", "so_what": "One plain sentence that says what the numbers mean.",
              "callouts": [{"text": "New referral programme started in September", "at": [6.1, 1.9], "w": 2.2, "to": [7.4, 2.6],
                            "reason": "Company board pack, October 2026, page 4"}],
              "why_this_chart": "A line of columns shows the jump in Q4.",
              "notes": "Questions people may ask\nQ: ... A: ..."}]},
        {"question": "Second question?", "short": "Short name", "photo": "photos/two.jpg", "alt": "...", "slides": []}],
    "after": [{"template": "c_gates", "content": "content/decision.json", "name": "decision", "toc": "What to do now", "notes": ""}],
    "appendix": [],
    "sources": [{"name": "Report name, year", "url": "https://...", "paid_by": "who paid", "used_for": "Sales and prices"}],
    "not_found": ["What we looked for and did not find"],
    "thanks": {"photo": "photos/end.jpg", "alt": "What the photo shows", "text": "Thank you", "sub": "Your name"},
    "highlight": "1F6FB2", "logos": {"Company name": "logos/company.png"},
    "company_names": ["Names that must not be in a title"], "names_in_titles_ok": False, "section_bars": False,
    "facts": [{"fact": "Sales in Q4", "value": "30 million", "owner": "sales", "also_on": ["summary"], "source": "where it is from",
               "time": "up 5% on the last quarter and 12% on last year", "outside": "the industry grew 5% (source)",
               "how": "how we worked it out, or 'given'"}],
}


def pages(plan):
    """Every page of the finished deck in order: (page, kind, id, title for the list)."""
    out = [("cover", "", plan["title"])]
    if plan.get("authors"):
        out.append(("authors", "", "Who made this deck"))
    out.append(("contents", "", "Contents"))
    out += [("slide", s["name"], s) for s in plan.get("before", [])]
    for n, sec in enumerate(plan["sections"], 1):
        out.append(("opener", f"section{n}", sec["question"]))
        out += [("slide", s["name"], s) for s in sec["slides"]]
    out += [("slide", s["name"], s) for s in plan.get("after", []) + plan.get("appendix", [])]
    if plan.get("sources"):
        out.append(("sources", "sources", "Sources"))
    if plan.get("thanks"):
        out.append(("thanks", "", plan["thanks"].get("text", "Thank you")))
    return [(i,) + x for i, x in enumerate(out, 1)]


def title_of(s, base):
    if s.get("title"):
        return s["title"]
    p = os.path.join(base, s.get("content", ""))
    return json.load(open(p, encoding="utf-8-sig")).get("title", "") if os.path.isfile(p) else "(no title yet)"


def check_plan(plan, base):
    ids = [x[2] for x in pages(plan) if x[1] == "slide"]
    twice = {i for i in ids if ids.count(i) > 1}
    if twice:
        F.stop(f"two slides have the same name: {', '.join(twice)}")
    drawn = not any(s.get("exhibits") or s.get("template") or s.get("spec") or s.get("content") for s in every(plan))
    if not (1 if drawn else 2) <= len(plan["sections"]) <= 10:       # a short deck that studio.py draws may have one part
        F.stop("a deck needs 2 to 10 sections")
    forms = [s["template"] for s in every(plan) if s.get("template")]
    bad = sorted(set(forms) & engine.BANNED)
    if bad:
        F.stop(f"these forms draw boxes that are not allowed: {', '.join(bad)}. Pick others.")
    mains = []
    for s in every(plan):
        for e in s.get("exhibits", []):
            if e.get("at") in ("main", "full"):
                k = e.get("kind") or e.get("draw")
                if not k and e.get("spec"):
                    sp = e["spec"] if isinstance(e["spec"], dict) else json.load(open(os.path.join(base, e["spec"]), encoding="utf-8-sig"))
                    k = "chart form " + str(sp.get("type"))
                mains.append((k, s["name"]))
    for k in sorted({k for k, _ in mains if [m for m, _ in mains].count(k) > 1}):
        print(f"LOOKALIKE: {k} is the main exhibit on {', '.join(n for m, n in mains if m == k)}. Use another exhibit for one of them.")
    for f in sorted({f for f in forms if forms.count(f) > 1}):
        print(f"LOOKALIKE: slide form {f} is used {forms.count(f)} times. Use another form.")
    pics = [d.get("photo") for d in plan["sections"] + [plan.get("cover") or {}, plan.get("thanks") or {}] if d.get("photo")]
    for f in sorted({f for f in pics if pics.count(f) > 1}):
        print(f"SAME PHOTO: {f} is used {pics.count(f)} times. Each part needs its own photo.")


def every(plan):
    return plan.get("before", []) + [s for x in plan["sections"] for s in x["slides"]] + plan.get("after", []) + plan.get("appendix", [])


def fill_tokens(prs, page_of, slide_of):
    """{p:name} on a slide becomes the page number of that slide. A short 'p. 9' also becomes a link."""
    for s in prs.slides:
        for sh, p in F.every_paragraph(s):
            t = "".join(r.text for r in p.runs)
            if "{p:" not in t:
                continue

            def f(m):
                if m.group(1) not in page_of:
                    F.stop(f"{{p:{m.group(1)}}} points to a slide that is not in the plan")
                return str(page_of[m.group(1)])
            first = re.search(r"\{p:([^}]+)\}", t).group(1)
            F.rewrite(p, re.sub(r"\{p:([^}]+)\}", f, t))
            if sh.has_text_frame and len(sh.text_frame.text) < 14 and first in slide_of:
                F.go_to(sh, slide_of[first])


def recolour(prs, look):
    """The plain navy look takes the main colour and the fonts of the deck to match."""
    main = look["main"].upper()
    h2, l2, s2 = colorsys.rgb_to_hls(*(int(main[i:i + 2], 16) / 255 for i in (0, 2, 4)))
    dark = "%02X%02X%02X" % tuple(round(int(main[i:i + 2], 16) * 0.75) for i in (0, 2, 4))
    fonts = {"Georgia": look.get("title"), "Arial": look.get("body")}
    parts = list(prs.slides) + list(prs.slide_masters) + [l for m in prs.slide_masters for l in m.slide_layouts]
    for p in parts:
        for c in p._element.iter(qn("a:srgbClr")):
            v = c.get("val").upper()
            if v in ("0F2650", "0A1A38"):
                c.set("val", main if v == "0F2650" else dark)
                continue
            h, l, s = colorsys.rgb_to_hls(*(int(v[i:i + 2], 16) / 255 for i in (0, 2, 4)))
            if 205 <= h * 360 <= 232 and s > 0.2:
                c.set("val", "%02X%02X%02X" % tuple(round(x * 255) for x in colorsys.hls_to_rgb(h2, l, min(s, max(s2, 0.05)))))
        for tag in ("a:latin", "a:cs", "a:ea"):
            for e in p._element.iter(qn(tag)):
                if fonts.get(e.get("typeface")):
                    e.set("typeface", fonts[e.get("typeface")])


def cover_spots(plan):
    """Where the cover words go: the plainest height on the left. The name goes to the foot only if the foot is plain too."""
    c = plan["cover"]
    im, _ = F.cropped(c["photo"], 0.375)     # the engine keeps a little more of the top
    tl = plan["title"].split("\n")
    w = min(7.0, max(F.width(t, "Georgia", 56) for t in tl) + 0.2)

    def fine(x, y, ww, h):
        r = F.region(im, x, y, ww, h)
        k = max(F.contrast((255, 255, 255), r["light"]), F.contrast((0x1E, 0x1C, 0x1F), r["dark"]))
        return r["edges"] <= 0.06 and k >= 4.5
    who = F.width("  |  ".join(x for x in (plan.get("name"), plan.get("date") or "September 2026") if x), "Arial", 14, True) + 0.1
    for top in ([c["top"]] if "top" in c else [0.75, 1.75, 2.75, 3.6]):
        if fine(0.29, top, w, 2.75) and fine(0.29, 6.6, who, 0.5):
            return dict(cover_top=top, cover_foot=True)
        if fine(0.29, top, w, 3.15):
            return dict(cover_top=top, cover_foot=False)
    F.stop(f"{os.path.basename(c['photo'])} has no plain area on the left for the title. Pick another cover photo.")


def questions(plan, base, path, page_of):
    out = [f"# Questions people may ask: {plan['title']}\n"]
    if plan.get("facts"):
        out += ["## Every key number\n", "| Page | Number | Source | How we got it | Against the past | Against others |", "|---|---|---|---|---|---|"]
        out += [f"| {page_of.get(f.get('owner'), '?')} | {f['fact']}: {f['value']} | {f.get('source', '')} | {f.get('how', '')} | "
                f"{f.get('time', '')} | {f.get('outside', '')} |" for f in plan["facts"]]
    for s in every(plan):
        out += [f"\n## Page {page_of[s['name']]}: {title_of(s, base)}\n", s.get("notes") or "No questions written yet."]
    open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan")
    ap.add_argument("--part", type=int)
    ap.add_argument("--titles", action="store_true")
    ap.add_argument("--example", action="store_true")
    ap.add_argument("--force", action="store_true", help="draw every slide again")
    a = ap.parse_args()
    if a.example:
        print(json.dumps(EXAMPLE, indent=1))
        return
    if not a.plan:
        ap.print_help()
        return
    base = os.path.dirname(os.path.abspath(a.plan))
    plan = json.load(open(a.plan, encoding="utf-8-sig"))
    look = plan.get("look", "plain")
    if look not in engine.BRANDS:
        F.stop(f"look must be one of {', '.join(engine.BRANDS)}")
    check_plan(plan, base)
    plist = pages(plan)
    page_of = {x[2]: x[0] for x in plist if x[2]}
    if a.titles:
        for n, kind, _, t in plist:
            print(f"{n:>3}  {'' if kind == 'slide' else kind.upper() + ': '}{title_of(t, base) if kind == 'slide' else t}")
        return
    match = None
    if look == "match":
        match = json.load(open(os.path.join(base, plan["match"]), encoding="utf-8-sig"))
    k = F.look_of(look, match)
    for d in plan["sections"] + [plan.get("cover") or {}, plan.get("thanks") or {}] + plan.get("authors", []):
        if d.get("photo"):
            d["photo"] = os.path.join(base, d["photo"])
    part = a.part
    if part and not 1 <= part <= len(plan["sections"]):
        F.stop(f"there is no part {part}")
    todo = plan["sections"][part - 1]["slides"] if part else every(plan)
    out = os.path.abspath(os.path.join(base, plan.get("out") or "out/Deck.pptx"))
    if part:
        out = f"{os.path.splitext(out)[0]}_part{part}.pptx"
    work = os.path.join(os.path.dirname(out), "work" + (f"_part{part}" if part else ""))
    os.makedirs(work, exist_ok=True)

    # 1. the slides themselves, drawn and checked by the engine
    keep = ("template", "content", "spec", "name", "title", "source", "so_what", "notes", "tracker", "sub")
    slides = []
    for s in todo:
        if s.get("exhibits"):                # page.py draws these below
            continue
        e = {x: s[x] for x in keep if x in s}
        e.setdefault("tracker", "")
        for x in ("content", "spec"):
            if isinstance(e.get(x), str):
                e[x] = os.path.join(base, e[x])
        if e.get("spec"):                    # the slide has its own title and source line, so the chart must not draw them again
            sp = json.load(open(e["spec"], encoding="utf-8-sig")) if isinstance(e["spec"], str) else e["spec"]
            if not (e.get("title") and e.get("source")):
                F.stop(f"the chart slide '{e['name']}' needs a title and a source in the plan")
            sp = {x: v for x, v in sp.items() if x not in ("title", "subtitle", "source")}
            lit = None
            e["spec"] = json.loads(json.dumps(sp).replace("B8912F", lit)) if lit else sp
        slides.append(e)
    spare = not slides
    if spare:                                # the engine needs one page to show us the frame of the look. It is taken out later
        slides = json.load(open(os.path.join(os.path.dirname(P.blank(look)), "plan.json"), encoding="utf-8"))["slides"]
    own_cover = look in ("plain", "match")
    ep = dict(title=plan["title"], subtitle=plan.get("subtitle", ""), brand_line=plan.get("name", ""), confidential=plan.get("confidential", ""),
              out=os.path.join(work, "body.pptx"), agenda=False, section_marker=False, template_cover=not own_cover, slides=slides)
    if plan.get("date"):
        ep["date"] = plan["date"]
    if not own_cover:
        ep["date"] = "  |  ".join(x for x in (plan.get("name"), plan.get("date")) if x)
        print(f"cover: the {look} template has its own fixed cover, so the cover photo in the plan is not used. Tell the user.")
    if own_cover and (plan.get("cover") or {}).get("photo"):
        ep.update(photos={"cover": plan["cover"]["photo"]}, cover_design="plain", **cover_spots(plan))
    json.dump(ep, open(os.path.join(work, "engine_plan.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    r = engine.run(engine.tool("deck.py"), ["--plan", os.path.join(work, "engine_plan.json"), "--brand", engine.BRANDS[look]] +
                   (["--force"] if a.force else []), look, capture=True)
    said = {w.lower() for s in todo for c in s.get("callouts", []) for w in re.findall(r"\w+", c["text"])}
    for ln in r.stdout[-6000:].split("\n"):   # the engine has not seen the callouts, which are drawn later
        m = re.search(r"TITLE WORD NOT ON SLIDE: '([^']+)'", ln)
        print(ln + ("   (it is in a callout: fine)" if m and m.group(1).lower() in said else ""))
    if r.returncode or not os.path.isfile(ep["out"]):
        F.stop("the engine did not build the slides:\n" + r.stderr[-1500:])

    # 2. the flow pages around them
    prs = Presentation(ep["out"])
    body = list(prs.slides)
    cover, body = body[0], body[1:]
    like = body[0]
    slide_of = {} if spare else dict(zip([s["name"] for s in todo if not s.get("exhibits")], body))
    lit = plan.get("highlight") or P.LIT.get(look)
    bad = 0
    for s in todo:
        if s.get("exhibits"):
            slide_of[s["name"]], faults = P.build(prs, like, s, k, look, work, base, lit, plan.get("logos"))
            bad += len(faults)
            print(f"  page {page_of[s['name']]:<3} {s['name']:<14} {len(s['exhibits'])} exhibits  {'CLEAN' if not faults else 'NOT CLEAN'}")
            for x in dict.fromkeys(faults):
                print(f"        FAULT: {x}")
    body = [slide_of[s["name"]] for s in todo]
    L = F.frame_of(prs, like)[0]
    right = prs.slide_width / F.IN - L
    secs, bars = plan["sections"], bool(plan.get("section_bars"))
    if own_cover:
        for sh in cover.shapes:
            if sh.shape_type == 13:
                sh._element.nvPicPr.cNvPr.set("descr", (plan.get("cover") or {}).get("alt") or F.stop('the cover needs "alt"'))
    opens = {}
    for n, d in enumerate(secs):
        if part and n != part - 1:
            continue
        opens[n] = slide_of[f"section{n + 1}"] = F.opener(prs, like, secs, n, k, L, bars)
        for s in d["slides"]:
            F.corner(slide_of[s["name"]], secs, n, k, right, d["short"], bars)
    if part:
        want = [opens[part - 1]] + body
        prs.part._element.set("firstSlideNum", str(page_of[f"section{part}"]))
    else:
        src = F.sources(prs, like, k, plan["sources"], plan.get("not_found", [])) if plan.get("sources") else None

        def row(s):
            return (s.get("toc") or title_of(s, base), page_of[s["name"]], slide_of[s["name"]])
        tail = [row(s) for s in plan.get("after", []) + plan.get("appendix", [])]
        if src is not None:
            tail.append(("Sources", page_of["sources"], src))
        toc = F.contents(prs, like, k, [row(s) for s in plan.get("before", [])],
                         [dict(question=d["question"], page=page_of[f"section{n + 1}"], slide=opens[n], pages=[row(s) for s in d["slides"]])
                          for n, d in enumerate(secs)], tail)
        want = [cover] + ([F.authors(prs, like, k, plan["authors"])] if plan.get("authors") else []) + [toc]
        want += [slide_of[s["name"]] for s in plan.get("before", [])]
        for n, d in enumerate(secs):
            want += [opens[n]] + [slide_of[s["name"]] for s in d["slides"]]
        want += [slide_of[s["name"]] for s in plan.get("after", []) + plan.get("appendix", [])]
        want += [src] if src is not None else []
        if plan.get("thanks"):
            want.append(F.thanks(prs, like, k, plan["thanks"], L))
    for s in todo:
        for c in s.get("callouts", []):
            F.callout(slide_of[s["name"]], c, k)
    for s in body:
        F.join_notes(s)
    if look not in engine.BRANDS:        # the chart tool writes Arial: give its words the letters of the look
        for s in body:
            for t in ("a:latin", "a:cs", "a:ea"):
                for e in s._element.iter(qn(t)):
                    if e.get("typeface") == "Arial":
                        e.set("typeface", k["body"])
    for s in body:
        F.clear_number(s, k, prs.slide_width / F.IN)
    fill_tokens(prs, page_of, slide_of)
    if look == "match":
        recolour(prs, match)
    foot = "  |  ".join(x for x in (plan.get("name"), plan.get("date")) if x) or " "
    for x in list(prs.slides) + list(prs.slide_masters) + [l for m in prs.slide_masters for l in m.slide_layouts]:
        for t in x._element.iter(qn("a:t")):
            if t.text and "DECKFOOTER" in t.text:
                t.text = t.text.replace("DECKFOOTER", foot)
    F.drop(prs, F.order_slides(prs, want))
    c = prs.core_properties
    c.author = c.last_modified_by = plan.get("name", "")
    c.title = plan["title"].replace("\n", " ")
    prs.save(out)
    if not part and len(want) != len(plist):
        F.stop(f"the deck has {len(want)} pages but the plan says {len(plist)}")
    questions(plan, base, os.path.splitext(out)[0] + "_questions.md", page_of)
    print(f"saved {out}: {len(want)} pages")
    import pictures
    pictures.deck(out)
    if bad:
        print(f"{bad} FAULTS on the exhibit pages, see the list above. Cut words or give the exhibit a bigger place.")
    print("Now run check.py on it, then look at every page picture yourself.")


if __name__ == "__main__":
    main()
