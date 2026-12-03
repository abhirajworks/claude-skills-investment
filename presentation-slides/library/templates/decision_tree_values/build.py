"""Blank design template: decision tree with values. The decision is a square at the left, each chance is a circle, and each end
of the tree carries its payoff on the right. Branches run as right-angled lines, each with its choice or outcome over the line and
its probability under it. The expected value of every chance and decision is worked out from the payoffs and probabilities, back
to the root, and printed over its node. At each decision the best branch carries on in the one bright colour, and the branches it
beats are cut with a double stroke. The root's value is the hero at the top left with the best choice in words. A closing line sits
under a rule at the foot. All words live in CONTENT; draw() holds layout only. Works for 2 to 4 levels and 3 to 9 ends. Needs qkit.py."""
from qkit import (BODY_PT, BOTTOM, HERO_PT, INK, L, MIDDLE, MSO_SHAPE, NAVY, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, group, lead_run, make, named, plain, rule, tidy_footer, write)
from kit import RED, STATE, _width, lines_needed  # noqa: E402

GREY = "A7B4BF"                    # branches the best path beats
SOFT = "56636D"


def end(label, payoff):
    return {"type": "end", "label": label, "payoff": payoff}


def chance(*branches):
    return {"type": "chance", "branches": [{"label": lb, "p": p, "node": nd} for lb, p, nd in branches]}


def decide(*branches):
    return {"type": "decision", "branches": [{"label": lb, "node": nd} for lb, nd in branches]}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "unit": {"pre": "Rs ", "post": " Cr"},
    "hero_words": "expected value of the best choice",
    "ev_word": "EV",
    "read": "Squares are choices and circles are chances. The value by each node is what that point is worth, worked back from the ends",
    "points": [
        "Finding heading | Short line says which outcome drives the answer and how far its probability can move before it changes",
        "Finding heading | Short line says what the losing choices are worth and what would make one of them win",
    ],
    "tree": decide(
        ("Choice one", chance(("Outcome one", 0.6, end("End label", 120)), ("Outcome two", 0.4, end("End label", 40)))),
        ("Choice two", chance(("Outcome one", 0.3, end("End label", 200)),
                              ("Outcome two", 0.7, decide(("Choice three", end("End label", 30)), ("Choice four", end("End label", 10)))))),
        ("Choice five", end("End label", 60)),
    ),
    "close": "What it means | Closing line says which choice to make, how much it is worth and which probability would change it",
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           tree=decide(("Choice one", chance(("Outcome one", 0.5, end("End label", 90)), ("Outcome two", 0.5, end("End label", 20)))),
                       ("Choice two", end("End label", 50))))
ALT2 = dict(CONTENT, tree=decide(
    ("Choice one", chance(("Outcome one", 0.5, chance(("Outcome three", 0.5, end("End label", 300)), ("Outcome four", 0.5, end("End label", 100)))),
                          ("Outcome two", 0.5, end("End label", -40)))),
    ("Choice two", chance(("Outcome one", 0.25, end("End label", 150)), ("Outcome two", 0.5, end("End label", 80)),
                          ("Outcome three", 0.25, end("End label", 20)))),
    ("Choice three", end("End label", 70))))

L1 = "A longer choice name"
STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              hero_words="expected value of the best of the three choices open today",
              tree=decide(
                  (L1, chance(("A longer outcome", 0.45, end("A longer end label here", 1250)), ("A longer outcome", 0.55, end("A longer end label here", 420)))),
                  (L1, chance(("A longer outcome", 0.35, end("A longer end label here", 2100)),
                              ("A longer outcome", 0.65, decide((L1, end("A longer end label here", 310)), (L1, end("A longer end label here", -150)))))),
                  (L1, chance(("A longer outcome", 0.5, end("A longer end label here", 900)), ("A longer outcome", 0.5, end("A longer end label here", 380)))),
              ),
              points=["A longer finding heading | A longer line says which outcome drives the answer, and how far its probability can move before it changes",
                      "A longer finding heading | A longer line says what the losing choices are worth, and what would have to happen for one of them to win"],
              close="What it means for the deal | A longer closing line says which choice to make, how much it is worth, and which probability would change it")

# a real case: build a second plant, buy a rival's line, or hold, with a follow-on choice after a slow market
CASE = dict(CONTENT, title="Buying the rival's line is worth Rs {a} Cr against Rs {b} Cr for a new plant, even in a slow market",
            hero_words="expected value of the best of three choices",
            tree=decide(
                ("Build a second plant", chance(("Demand grows", 0.55, end("Plant full by FY2028", 180)),
                                                ("Demand stalls", 0.45, decide(("Lease out spare lines", end("Half the cost back", 40)),
                                                                               ("Run below capacity", end("Losses for three years", -20)))))),
                ("Buy the rival's line", chance(("Customers stay", 0.7, end("Margin on the bought book", 150)),
                                                ("Customers leave", 0.3, end("Write down half the price", 60)))),
                ("Hold and wait", end("Current plan only", 70)),
            ),
            points=["Customers decide it | The bought line wins as long as at least 55% of the rival's customers stay after the deal",
                    "The plant is a bet on demand | It only pays if demand grows, and a slow market leaves spare lines to lease"],
            close="What it means | The bought line wins unless the chance that customers stay falls under about 55%, so test that in diligence")



def rhu(v, nd=0):
    """round half up, the same way for every value on the page (793.5 to 794, 936.5 to 937)"""
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(1).scaleb(-nd)
    r = Decimal(repr(v)).quantize(q, rounding=ROUND_HALF_UP)
    return int(r) if nd == 0 else float(r)


def _gap(tree):
    vals = []
    for b in tree["branches"][:2]:
        n_ = b["node"]
        if n_["type"] == "chance":
            vals.append(sum(x["p"] * (x["node"]["payoff"] if x["node"]["type"] == "end" else max(y["node"]["payoff"] for y in x["node"]["branches"]))
                            for x in n_["branches"]))
    return rhu(vals[1]), rhu(vals[0])


CASE["title"] = CASE["title"].format(a=_gap(CASE["tree"])[0], b=_gap(CASE["tree"])[1])
_BE = rhu(100 * (_gap(CASE["tree"])[1] - 60) / (150 - 60))      # the share of customers who must stay for the deal to beat the plant
CASE["points"] = [f"Customers decide it | The bought line wins as long as at least {_BE}% of the rival's customers stay after the deal",
                  CASE["points"][1]]
CASE["close"] = f"What it means | The bought line wins unless the share of customers who stay falls under {_BE}%, so test that in diligence"
NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Hero words 70. Reading line 130. Findings 2, each 130 with the lead words before
the bar in bold. Choice and outcome names 24. End label 26. Closing line 150, with
the lead words before the bar in bold.
tree: the root is a decision. A decision lists its choices, a chance lists its outcomes, each with p, its probability as a
number from 0 to 1. The probabilities under one chance must add to 1 (a FIT line says when they do not). An end has a label and
a payoff as a number. Every expected value, the best choice at each decision and the hero are worked out from these, never typed.
unit: the words before and after each money figure. 2 to 4 levels and 3 to 9 ends. Each node is one group: its marker, its value
and the branches into it."""

TX0 = L + 1.3                      # the root, its value to its left
TX1 = 8.9                          # where the ends begin
SZ = 0.26                          # node marker
BW = 0.8                           # the payoff bars, at the right edge
BX0 = R_ - BW


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.02) * pt * 1.2 / 72 + 0.08


def money(c, v):
    sign = "-" if v < 0 else ""
    a = abs(v)
    return sign + c["unit"]["pre"] + (f"{rhu(a):,}" if a >= 10 or a == int(a) else f"{rhu(a, 1):.1f}") + c["unit"]["post"]


def solve(nd):
    """expected value of a node, and the best branch at a decision"""
    if nd["type"] == "end":
        nd["ev"] = nd["payoff"]
    elif nd["type"] == "chance":
        ps = sum(b["p"] for b in nd["branches"])
        if abs(ps - 1) > 0.005:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: the probabilities of one chance add to {ps:.2f}, not 1; check them")
        nd["ev"] = sum(b["p"] * solve(b["node"]) for b in nd["branches"])
    else:
        vals = [solve(b["node"]) for b in nd["branches"]]
        nd["best"] = max(range(len(vals)), key=lambda i: vals[i])
        nd["ev"] = vals[nd["best"]]
    return nd["ev"]


def depth(nd):
    return 0 if nd["type"] == "end" else 1 + max(depth(b["node"]) for b in nd["branches"])


def leaves(nd):
    return [nd] if nd["type"] == "end" else [x for b in nd["branches"] for x in leaves(b["node"])]


def draw(s, c):
    root = c["tree"]
    solve(root)
    dep = depth(root)
    ends = leaves(root)
    # the hero: the root's value and the best choice
    gh = group(s, "Hero")
    hv = money(c, root["ev"])
    hw = _width(hv, HERO_PT, True) + 0.14
    write(gh, L, TOP - 0.04, hw, 0.62, [(hv, 1, True)], "Hero number", pt=HERO_PT, color=NAVY, anchor=MIDDLE)
    best_name = root["branches"][root["best"]]["label"]
    tb = write(gh, L + hw + 0.1, TOP - 0.02, R_ - L - hw - 0.1, 0.3, [(c["hero_words"] + ", ", 1, False)], "Hero words", color=INK)
    lead_run(tb, best_name.lower() if best_name[1:].islower() else best_name, NAVY)
    if tall(c["hero_words"] + ", " + best_name, BODY_PT, R_ - L - hw - 0.1) > 0.34:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the hero words run past one line; shorten them")
    # foot
    gf = group(s, "Closing")
    fh = tall(c["close"], BODY_PT, R_ - L)
    fy = BOTTOM - fh
    rule(gf, L, fy - 0.12, R_, fy - 0.12, "Closing rule", color=NAVY, w=1.0)
    tb = write(gf, L, fy, R_ - L, fh, [(plain(c["close"]), 1, False)], "Closing line", color=INK)
    bold_leads(tb, [c["close"]])
    rd = tall(c["read"], BODY_PT, R_ - L - hw - 0.1)
    write(gh, L + hw + 0.1, TOP + 0.3, R_ - L - hw - 0.1, rd, [(c["read"], 1, False)], "Reading line", color=SOFT)
    if rd > 0.34:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the reading line runs past one line; shorten it")
    # findings: one row over the closing rule, plain text with a bold lead and a short mark
    pts = c.get("points", [])
    fw = (R_ - L - 0.4 * (len(pts) - 1)) / max(len(pts), 1)
    ph = max([tall(t, BODY_PT, fw - 0.14) for t in pts] or [0])
    py = fy - 0.24 - ph
    for i, t in enumerate(pts):
        gp = group(s, f"Finding {i + 1}")
        x = L + i * (fw + 0.4)
        named(box(gp, x, py + 0.05, 0.035, ph - 0.1, fill=NAVY), f"Finding {i + 1} mark")
        tb = write(gp, x + 0.14, py, fw - 0.14, ph, [(plain(t), 1, False)], f"Finding {i + 1} text", color=INK)
        bold_leads(tb, [t])
    # rows: one per end, evenly down the page, and each node sits level with the middle of its ends
    y0, y1 = TOP + 1.12, (py if pts else fy) - 0.42
    gap = (y1 - y0) / max(len(ends) - 1, 1)
    if gap < 0.44:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: {len(ends)} ends need more height than the page has; cut the tree")
    for k, e in enumerate(ends):
        e["y"] = y0 + gap * k if len(ends) > 1 else (y0 + y1) / 2
    colw = (TX1 - TX0) / dep

    def place(nd, d):
        nd["x"] = TX0 + d * colw if nd["type"] != "end" else TX1
        if nd["type"] != "end":
            for b in nd["branches"]:
                place(b["node"], d + 1)
            ys = [b["node"]["y"] for b in nd["branches"]]
            nd["y"] = (min(ys) + max(ys)) / 2
    place(root, 0)
    count = [0]

    def paint(nd, on_best, role):
        g = group(s, role)
        x, y = nd["x"], nd["y"]
        lit = [j for j in range(len(nd["branches"])) if on_best and (nd["type"] == "chance" or nd.get("best") == j)]
        order = [j for j in range(len(nd["branches"])) if j not in lit] + lit     # grey first, so no grey stem covers the lit one
        for j in order:
            b = nd["branches"][j]
            ch = b["node"]
            best_here = on_best and (nd["type"] == "chance" or nd.get("best") == j)
            col, w = (RED, 2.25) if best_here else (GREY, 1.0)
            xm = x + SZ / 2 + 0.14
            cx = ch["x"] - (SZ / 2 + 0.04 if ch["type"] != "end" else 0.02)
            rule(g, x + SZ / 2, y, xm, y, f"{role} branch {j + 1} stem", color=col, w=w)
            rule(g, xm, y, xm, ch["y"], f"{role} branch {j + 1} drop", color=col, w=w)
            rule(g, xm, ch["y"], cx, ch["y"], f"{role} branch {j + 1} run", color=col, w=w)
            bw = cx - xm - 0.1
            lab = b["label"]
            if nd["type"] == "chance":
                lab = f"{lab}, {rhu(b['p'] * 100)}%"
            if _width(lab, BODY_PT, False) > bw:
                STATE["warn"].append(f"FIT slide {STATE['slide']}: the branch {lab} is longer than its line; shorten it")
            write(g, xm + 0.08, ch["y"] - 0.31, bw, 0.28, [(lab, 1, False)], f"{role} branch {j + 1} name",
                  color=NAVY if best_here else SOFT, anchor=MIDDLE)
            if nd["type"] == "decision" and not best_here:     # a branch the best choice beats: cut with a double stroke
                mx = cx - 0.35
                for dd in (0.0, 0.07):
                    rule(g, mx + dd - 0.04, ch["y"] + 0.08, mx + dd + 0.04, ch["y"] - 0.08, f"{role} branch {j + 1} cut {int(dd > 0) + 1}",
                         color=NAVY, w=1.25)
        # the node itself and its value
        if nd["type"] == "decision":
            named(box(g, x - SZ / 2, y - SZ / 2, SZ, SZ, fill=NAVY if on_best else GREY), f"{role} decision")
        else:
            named(box(g, x - SZ / 2, y - SZ / 2, SZ, SZ, fill=WHITE, line=NAVY if on_best else GREY, lw=1.75, kind=MSO_SHAPE.OVAL),
                  f"{role} chance")
        ev = f"{c['ev_word']} {money(c, nd['ev'])}"
        ew = _width(ev, BODY_PT, True) + 0.1
        if role == "Node":
            vx, vy, al = x - SZ / 2 - 0.08 - ew, y - 0.135, PP_ALIGN.RIGHT
        else:
            vx, vy, al = x + SZ / 2 - ew, y + SZ / 2 + 0.02, PP_ALIGN.RIGHT
        write(g, vx, vy, ew, 0.27, [(ev, 1, on_best)], f"{role} value", color=NAVY if on_best else SOFT, anchor=MIDDLE, align=al)
        for j, b in enumerate(nd["branches"]):
            ch = b["node"]
            child_best = on_best and (nd["type"] == "chance" or nd.get("best") == j)
            if ch["type"] == "end":
                count[0] += 1
                ge = group(s, f"End {count[0]}")
                pv = money(c, ch["payoff"])
                # a short bar to scale after each payoff, from one base, so the ends compare by eye
                v_ = ch["payoff"]
                if v_:
                    bl = BW * abs(v_) / span
                    bx = base if v_ > 0 else base - bl
                    named(box(ge, bx, ch["y"] - 0.06, bl, 0.12, fill=NAVY if child_best and v_ > 0 else GREY, line=None),
                          f"End {count[0]} payoff bar")
                tb = write(ge, TX1 + 0.06, ch["y"] - 0.14, BX0 - TX1 - 0.12, 0.28, [(pv, 1, child_best)], f"End {count[0]} payoff",
                           color=NAVY if child_best else SOFT, anchor=MIDDLE)
                lead_run(tb, ", " + ch["label"], INK if child_best else SOFT)
                if _width(pv, BODY_PT, True) + _width(", " + ch["label"], BODY_PT, False) > BX0 - TX1 - 0.16:
                    STATE["warn"].append(f"FIT slide {STATE['slide']}: the end {ch['label']} runs past the page; shorten it")
            else:
                paint(ch, child_best, f"{role} {j + 1}")
    pays = [e["payoff"] for e in ends]
    pos_, neg_ = max([v for v in pays if v > 0], default=0), max([-v for v in pays if v < 0], default=0)
    span = (pos_ + neg_) or 1
    base = BX0 + BW * neg_ / span                     # losses run left of the base, gains right
    paint(root, True, "Node")
    tidy_footer(s)


if __name__ == "__main__":
    make("decision_tree_values", draw, CONTENT, "decision_tree_values.pptx", NOTES)
    make("decision_tree_values", draw, [ALT, ALT2], "decision_tree_values_alt.pptx", NOTES)
    make("decision_tree_values", draw, [STRESS, CASE], "decision_tree_values_stress.pptx", NOTES)
