"""Blank design template: a phased roadmap with key questions. Phases run left to right as a chain of arrows that darken as the
work moves on. Under each phase sit its workstreams: a strong head with its key questions hanging from a numbered stem. The last
phase branches: dashed arrows lead from its head to the outcomes, with the goal outcome as the hero, and a fallback below.
A dashed support band at the foot lines up what the adviser brings under each phase.
Form taken from a professional deck page, and made lighter and clearer. All words live in CONTENT; draw() holds layout only.
Takes 2 or 3 phases, 1 to 4 workstreams in total before the last phase, 2 to 4 questions each, 2 to 4 outcomes.
Needs qkit.py in this folder. All editable, no pictures. Each workstream, outcome and support item is one named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  box, curve, group, make, named, rule, tidy_footer, write)
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR

CTR = PP_ALIGN.CENTER
TONE = ["7FB0D2", "4E92BF", BLUE, NAVY]        # phases darken as the work moves on
Q = "Key question on what to settle at this step?"


QS = ["What are the key terms on offer?", "What do we need to judge the offer?", "What are the right next steps?", "Is now the right time to sell?",
      "Which groups must we bring along?", "How do markets look today?", "How strong is the forecast?", "How does the offer compare to holding?",
      "What other paths are open?", "What is our best negotiating stance?", "Which deal terms matter most?", "What timing and process suit us?"]


def ws(head, n=3, k=[0]):
    out = QS[k[0] % len(QS): k[0] % len(QS) + n]
    k[0] += n
    return {"head": head, "questions": (out + [Q] * n)[:n]}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "phases": [
        {"label": "Phase 1", "name": "Fact gathering", "streams": [ws("Understand the offer")]},
        {"label": "Phase 2", "name": "Evaluation of the offer and the alternatives", "streams": [ws("Context"), ws("Analysis"), ws("Response")]},
    ],
    "last": {"label": "Phase 3", "name": "Negotiation", "head": "Decision step",
             "goal": {"name": "Goal outcome", "text": "Short line on what success looks like"},
             "outcomes": ["Buyer withdraws", "Buyer turns hostile"],
             "fallback": {"name": "Fallback step if no deal", "text": "Short line on the next best path"}},
    "support": {"heading": "What the adviser brings at each phase",
                "items": [["Set up the process, timetable and team"], ["Review what diligence has found so far", "Test the main forecast assumptions", "Weigh the risks against the upside"], ["Lead the negotiation and its tactics", "Test whether the other paths hold up"]]},
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           phases=[{"label": "Phase 1", "name": "Fact gathering", "streams": [ws("Workstream one", 4)]},
                   {"label": "Phase 2", "name": "Phase name two", "streams": [ws("Workstream two", 4), ws("Workstream three", 4)]}],
           support={"heading": "What the adviser brings at each phase", "items": [["Support item one, with what it gives"], ["Support item two, with what it gives", "Support item three, with what it gives"], ["Support item four, with what it gives"]]})
ALT2 = dict(CONTENT, phases=[{"label": "Phase 1", "name": "Fact gathering", "streams": [ws("Workstream one", 2), ws("Workstream two", 2)]},
                             {"label": "Phase 2", "name": "Phase name two", "streams": [ws("Workstream three", 2), ws("Workstream four", 2)]}],
            last=dict(CONTENT["last"], outcomes=["Other outcome one", "Other outcome two", "Other outcome three"]),
            support={"heading": "What the adviser brings at each phase", "items": [["Support item one, with what it gives", "Support item two, with what it gives"], ["Support item three, with what it gives", "Support item four, with what it gives"], ["Support item five, with what it gives"]]})
ALT3 = dict(CONTENT, phases=[{"label": "Phase 1", "name": "Fact gathering", "streams": [ws("Understand the offer"), ws("Workstream two"), ws("Workstream three")]}],
            last=dict(CONTENT["last"], label="Phase 2"),
            support={"heading": "What the adviser brings at each phase", "items": [["Support item one, with what it gives", "Support item two, with what it gives", "Support item three, with what it gives"], ["Support item four, with what it gives", "Support item five, with what it gives"]]})

LQ = "A longer key question runs to two lines?"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "phases": [
        {"label": "Phase 1 of 3", "name": "A longer phase one", "streams": [{"head": "A longer workstream name", "questions": [LQ] * 3}]},
        {"label": "Phase 2 of 3", "name": "A longer phase name two runs across its workstreams", "streams": [{"head": "A longer workstream name", "questions": [LQ] * 3}] * 3},
    ],
    "last": {"label": "Phase 3 of 3", "name": "A longer phase name three", "head": "A longer decision step",
             "goal": {"name": "A longer goal outcome", "text": "A longer line on what success looks like"},
             "outcomes": ["A longer outcome one", "A longer outcome two"],
             "fallback": {"name": "A longer fallback step if no deal", "text": "A longer line on the next best path"}},
    "support": {"heading": "A longer heading on what the adviser brings at each phase of the roadmap",
                "items": [["A longer support item"], ["A longer support item"] * 3, ["A longer support item"] * 2]},
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Phase label 14, phase name 20 per workstream it spans (50 at most). Workstream head 26.
Questions: 3 a workstream at 45 each (two lines), or 4 at 35. Decision step 26. Goal outcome 24 and its line 45. Other outcomes 20 each.
Fallback 36 and its line 45. Support heading 70, support items 50 each.
Phases darken from left to right; the last phase branches by dashed arrows into the goal (navy, the hero) and the other outcomes,
with the fallback below. To change the number of phases or workstreams, start from the alt file: slide 2 has 1 and 2 workstreams
with 4 questions, slide 3 has 2 and 2 with 2 questions and 3 outcomes, slide 4 has one phase of 3 workstreams before the last.
Each workstream is one group with its head, stem, numbers and questions; copy or delete it and space the rest evenly."""

GUT = 0.18           # gutter between workstreams
PGAP = 0.30          # gap between phases
LAST_W = 4.05        # width of the last phase
HEAD_Y = TOP + 0.78
HEAD_H = 0.66
SUP_H = 1.08         # support band height


def phase_bar(s, k, label, name, x, w, tone, last):
    g = group(s, f"Phase {k + 1} head")
    write(g, x, TOP - 0.02, w, 0.3, [(label, 1, False)], f"Phase {k + 1} label", color=NAVY, floor=BODY_PT)
    sh = named(box(g, x, TOP + 0.3, w + (0 if last else 0.2), 0.4, fill=tone, kind=MSO_SHAPE.PENTAGON), f"Phase {k + 1} arrow")
    sh.adjustments[0] = 0.35
    write(g, x + 0.12, TOP + 0.3, w - 0.3, 0.4, [(name, 1, True)], f"Phase {k + 1} name", pt=H_PT, color=WHITE, floor=H_PT, anchor=MIDDLE)


def stream(s, k, st, x, w, tone, qbottom):
    role = f"Workstream {k + 1}"
    g = group(s, role)
    named(box(g, x, HEAD_Y + HEAD_H - 0.08, w, 0.08, fill=tone), f"{role} head base")
    write(g, x + 0.1, HEAD_Y, w - 0.2, HEAD_H - 0.06, [(st["head"], 1, True)], f"{role} head text", pt=H_PT, color=NAVY, floor=H_PT,
          anchor=MIDDLE, align=CTR)
    qs = st["questions"][:4]
    top = HEAD_Y + HEAD_H + 0.08
    step = (qbottom - top) / len(qs)
    first = top + 0.22
    pitch = min(0.8, (qbottom - first - step / 2) / max(1, len(qs) - 1))
    sx = x + 0.2
    rule(g, sx, HEAD_Y + HEAD_H, sx, first + (len(qs) - 1) * pitch, f"{role} stem", color=tone, w=2.0)
    for j, q in enumerate(qs):
        cy = first + j * pitch
        d = 0.3
        named(box(g, sx - d / 2, cy - d / 2, d, d, fill=WHITE, line=tone, lw=1.75, kind=MSO_SHAPE.OVAL, paras=[(str(j + 1), 1, True)],
                  pt=BODY_PT, color=NAVY, inset=0.0, floor=BODY_PT), f"{role} question {j + 1} number")
        write(g, sx + 0.26, cy - step / 2 + 0.03, x + w - sx - 0.26, step - 0.06, [(q, 1, False)], f"{role} question {j + 1}", color=NAVY if j == 0 else INK,
              floor=BODY_PT, anchor=MIDDLE)


def clear_art(slide):
    """A white field behind the content, under every other shape, so the template's pale art stays out of the content area."""
    sh = named(box(slide, 0, 0.98, 13.33, 6.52, fill=WHITE), "Content field")
    tree = slide.shapes._spTree
    tree.remove(sh._element)
    tree.insert(2, sh._element)


def draw(slide, c):
    clear_art(slide)
    phases = c["phases"][:2]
    last = c["last"]
    sup_top = BOTTOM - SUP_H
    qbottom = sup_top - 0.22
    nstreams = sum(len(p["streams"]) for p in phases)
    room = R_ - L - LAST_W - PGAP * len(phases) - GUT * (nstreams - len(phases))
    w = room / nstreams
    x = L
    tones = TONE[-(len(phases) + 1):]
    cols = []                        # x span of each phase, for the support band
    for k, p in enumerate(phases):
        n = len(p["streams"])
        pw = n * w + (n - 1) * GUT
        phase_bar(slide, k, p["label"], p["name"], x, pw, tones[k], False)
        cols.append((x, pw))
        x += pw + PGAP
    # workstreams, numbered across the page
    i = 0
    x = L
    for k, p in enumerate(phases):
        for st in p["streams"]:
            stream(slide, i, st, x, w, tones[k], qbottom)
            i += 1
            x += w + GUT
        x += PGAP - GUT
    # the last phase: head, branches, goal, other outcomes, fallback
    lx = R_ - LAST_W
    phase_bar(slide, len(phases), last["label"], last["name"], lx, LAST_W, tones[-1], True)
    cols.append((lx, LAST_W))
    g = group(slide, "Decision")
    hw = 1.55
    hd = named(box(g, lx, HEAD_Y, hw, 1.3, fill="7FB0D2", kind=MSO_SHAPE.ROUNDED_RECTANGLE), "Decision head")
    hd.adjustments[0] = 0.12
    write(g, lx + 0.08, HEAD_Y, hw - 0.16, 1.3, [(last["head"], 1, True)], "Decision head text", pt=H_PT, color=NAVY, floor=H_PT,
          anchor=MIDDLE, align=CTR)
    ox = lx + hw + 0.42
    ow = R_ - ox
    # goal: the hero
    gg = group(slide, "Goal outcome")
    gh = 1.3
    gy = HEAD_Y
    named(box(gg, ox, gy, ow, gh, fill=NAVY, kind=MSO_SHAPE.ROUNDED_RECTANGLE), "Goal outcome shape").adjustments[0] = 0.12
    write(gg, ox + 0.12, gy, ow - 0.24, gh, [(last["goal"]["name"], 22 / BODY_PT, True), (last["goal"]["text"], 1, False)], "Goal outcome text",
          pt=BODY_PT, color=WHITE, floor=BODY_PT, anchor=MIDDLE)
    curve(gg, [(lx + hw + 0.02, HEAD_Y + 0.65), (ox - 0.04, HEAD_Y + 0.65)], "Goal outcome arrow", color=NAVY, w=2.0)
    gg.shapes[-1].line.dash_style = 4
    # spine down from the head to the fallback
    fb_h = 0.95
    fb_y = qbottom - fb_h
    spx = lx + hw / 2
    sp = curve(g, [(spx, HEAD_Y + 1.3), (spx, fb_y - 0.04)], "Decision spine", color=NAVY, w=1.75)
    sp.line.dash_style = 4
    outs = last["outcomes"][:4]
    top = gy + gh + 0.1
    oh = 0.4
    ostep = (fb_y - 0.2 - top) / max(1, len(outs))
    for j, o in enumerate(outs):
        og = group(slide, f"Outcome {j + 1}")
        oy = top + j * ostep + (ostep - oh) / 2
        write(og, ox + 0.02, oy, ow - 0.04, oh, [(o, 1, False)], f"Outcome {j + 1} text", pt=BODY_PT, color=NAVY, floor=BODY_PT, anchor=MIDDLE)
        a = curve(og, [(spx, oy + oh / 2), (ox - 0.04, oy + oh / 2)], f"Outcome {j + 1} arrow", color=NAVY, w=1.5)
        a.line.dash_style = 4
    fg = group(slide, "Fallback")
    named(box(fg, lx, fb_y, LAST_W, fb_h, fill=PALE, kind=MSO_SHAPE.ROUNDED_RECTANGLE), "Fallback shape").adjustments[0] = 0.12
    write(fg, lx + 0.18, fb_y, LAST_W - 0.36, fb_h, [(last["fallback"]["name"], 1, True), (last["fallback"]["text"], BODY_PT / H_PT, False)],
          "Fallback text", pt=H_PT, color=NAVY, floor=H_PT, anchor=MIDDLE, align=CTR)
    # support band
    sg = group(slide, "Support band")
    named(box(sg, L, sup_top, R_ - L, SUP_H, line=NAVY, lw=1.25, dash=True, kind=MSO_SHAPE.ROUNDED_RECTANGLE), "Support band frame").adjustments[0] = 0.08
    hw2 = min(R_ - L - 1, 0.3 + len(c["support"]["heading"]) * 0.085)
    write(sg, (L + R_) / 2 - hw2 / 2, sup_top - 0.17, hw2, 0.34, [(c["support"]["heading"], 1, True)], "Support band heading", color=NAVY,
          floor=BODY_PT, align=CTR, anchor=MIDDLE).fill.solid()
    sg.shapes[-1].fill.fore_color.rgb = __import__("pptx").dml.color.RGBColor(255, 255, 255)
    for k, (cx, cw) in enumerate(cols):
        items = c["support"]["items"][k] if k < len(c["support"]["items"]) else []
        if not items:
            continue
        n = len(items)
        iw = (cw - (n - 1) * GUT) / n
        for j, it in enumerate(items):
            ix = cx + j * (iw + GUT)
            ig = group(sg, f"Support {k + 1}.{j + 1}")
            rule(ig, ix + 0.1, sup_top + 0.36, ix + 0.1, BOTTOM - 0.16, f"Support {k + 1}.{j + 1} mark", color=tones[k], w=3.0)
            write(ig, ix + 0.24, sup_top + 0.3, iw - 0.3, SUP_H - 0.42, [(it, 1, False)], f"Support {k + 1}.{j + 1} text", color=INK,
                  floor=BODY_PT, anchor=MIDDLE)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d10p60", draw, CONTENT, "s7_d10p60.pptx", NOTES)
    make("s7_d10p60", draw, [ALT, ALT2, ALT3], "s7_d10p60_alt.pptx", NOTES)
    make("s7_d10p60", draw, STRESS, "s7_d10p60_stress.pptx", NOTES)
