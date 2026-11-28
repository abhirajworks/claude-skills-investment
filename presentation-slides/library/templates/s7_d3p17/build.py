"""Blank design template: a two-layer staircase that climbs to one hero step. Each step is one move between two stages; the stage names
sit on the ticks of the baseline, so a step reads as 'from this stage to the next'. Every step stacks two layers on one level line, and
each block is only as tall as its actions, so the height of a step is real content. Tones deepen step by step, and the last step is the
widest and darkest, so the eye climbs to it. Items marked with a plus are new. The frame statement sits in the free corner above the low
steps, and each key entry stands level with its layer. Form taken from a professional deck, and made richer.
All words live in CONTENT; draw() holds layout only. Takes 2 to 4 steps. Needs qkit.py in this folder.
All editable PowerPoint, no pictures. Each step is one named group with its icon, heading, layers and items."""
from qkit import (BODY_PT, BOTTOM, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PP_ALIGN, R_, TOP, WHITE, BLUE,
                  bold_leads, box, group, make, mark, named, plain, rule, tidy_footer, write)
from kit import lines_needed  # noqa: E402

UP = "Skills | short line goes here"
LO = "Data | short line goes here"
NEW = "Tools | short line goes here"
UPT = ["for the whole board", "with outside partners", "across all teams", "every single quarter", "in every market", "at each launch"]
LOT = ["all in one place", "every single day", "split by channel", "from end to end", "in near real time", "for each customer"]
UPW = [["Sponsor", "Partner", "Comply", "Budget", "Hire"], ["Co-locate", "Upskill", "Use data", "Coach", "Share"],
       ["Insource", "Team up", "Test fast", "Reward", "Lead"], ["Scale", "Spread", "Embed", "Govern", "Renew"]]
LOW = [["Audit data", "Tag sites", "Clean data", "Map flows", "Secure"], ["Set KPIs", "Join data", "Automate", "Build base", "Model"],
       ["Attribute", "Link signals", "Tie KPIs", "Single view", "Predict"], ["Optimise", "Personalise", "Integrate", "Monitor", "Evolve"]]
ICONS = ["brick-wall", "network", "hand-coins", "rocket"]
WORDS = ["one", "two", "three", "four"]


def step(k, nu, nl):
    return {"heading": ["Build the base", "Connect the data", "Lead the market", "Stay ahead"][k], "icon": ICONS[k],
            "upper": [(f"{UPW[k % 4][j % 5]} | {UPT[(k + j) % 6]}", j == nu - 1) for j in range(nu)],
            "lower": [(f"{LOW[k % 4][j % 5]} | {LOT[(k + j) % 6]}", j == nl - 1) for j in range(nl)]}


def page(ups, nl, **kw):
    n = len(ups)
    d = {"title": "Action title states the finding in one full sentence", "source": "Source: add source",
         "frame": {"label": "Maturity path", "heading": "Climb from basics to leadership",
                   "body": "Short line on how a business climbs each step, which layer moves first and what it gains"},
         "result": {"value": "Rs XX Cr", "line": "What the top of the climb is worth"},
         "stages": [f"Stage {w}" for w in ("one", "two", "three", "four", "five")][:n + 1],
         "layers": ["Upper layer actions", "Lower layer actions"],
         "new_label": "New action",
         "steps": [step(k, u, nl + 1) for k, u in enumerate(ups)]}
    d.update(kw)
    return d


CONTENT = page([2, 3, 4], 2)
ALT = [page([3, 5], 3), page([1, 2, 3, 4], 3)]
LONGI = "A longer action | short line goes here, on two lines"
STRESS = page([2, 3, 4], 3, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
              stages=["A longer stage", "A longer stage", "A longer stage", "A longer stage"],
              layers=["Upper layer: a longer name for this kind", "Lower layer: a longer name for this kind"],
              frame={"label": "A longer section label", "heading": "A longer panel heading states the path",
                     "body": "A longer supporting line goes here, to say how a business climbs each step and which layer moves first"})
for st in STRESS["steps"]:
    st["heading"] = "A longer step heading"
    st["upper"] = [(LONGI, j == len(st["upper"]) - 1) for j in range(len(st["upper"]))]
    st["lower"] = [(LONGI, j == 2) for j in range(3)]

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Frame label 24, heading 60, text 130. Layer key 40 each. New key 30.
Stage names 14; there is one more stage name than steps, as each step is the move from one stage to the next. Result number 11, result line 40.
Step heading 24. Items: 40 each with 3 steps, 30 with 4, 55 with 2; up to 5 items in a layer. Bold lead words: write 'Lead words | the rest'.
New items: mark True in CONTENT; they take a plus sign in place of the tick, as the key says.
Each block is as tall as its items, so add items to a later step to make it climb; the layer line stays level. Put the fewest actions on the first step.
Tones deepen step by step; the lower layer is always one tone darker than the upper. The last step is the widest: it is the hero.
Start from the alt file for other counts: slide 2 has 2 steps, slide 3 has 4. The main file has 3. Each step is one group."""

X0 = L + 2.46            # staircase starts
XR = R_ + 0.04           # staircase ends on the right margin
BASE = BOTTOM - 0.42     # baseline under the steps
ITEM_PT = 14
HEAD_PT = 20
ITEM_GAP = 0.10
PADY = 0.14
MK = 0.26                # item marker
HERO = 1.0               # all steps share one width: the last one leads by tone and height
UP_T = ["2E7AA6", "226D9C", "175E8C", "0B5078"]
LO_T = ["0B5078", "094665", "073A57", "062F49"]


def item_h(t, w):
    return lines_needed(plain(t), ITEM_PT, False, w - 0.08) * ITEM_PT * 1.2 / 72 + 0.05


def layer_h(items, w):
    return 2 * PADY + sum(item_h(t, w) for t, _ in items) + ITEM_GAP * (len(items) - 1)


def items(g, role, its, x, y, w):
    for j, (t, new) in enumerate(its):
        h = item_h(t, w)
        mark(g, "circle-plus" if new else "check", x, y + 0.01, MK, WHITE, f"{role} item {j + 1} marker", 2.0)
        tb = write(g, x + MK + 0.1, y, w, h + 0.05, [(plain(t), 1, False)], f"{role} item {j + 1}", pt=ITEM_PT, color=WHITE, floor=MIN_PT)
        bold_leads(tb, [t])
        y += h + ITEM_GAP


def ground(s):
    """A white page ground under the content, so the template's corner art stays out of the steps and text."""
    named(box(s, 0, TOP - 0.02, 13.333, 7.2 - TOP, fill=WHITE), "Page ground")


def draw(s, c):
    ground(s)
    sts = c["steps"][:4]
    n = len(sts)
    unit = (XR - X0) / (n - 1 + HERO)
    ws = [unit * (HERO if k == n - 1 else 1) for k in range(n)]
    xs = [X0 + sum(ws[:k]) for k in range(n + 1)]
    iw = [w - 0.36 - MK - 0.1 for w in ws]
    ups = [layer_h(st["upper"], iw[k]) for k, st in enumerate(sts)]
    low = max(layer_h(st["lower"], iw[k]) for k, st in enumerate(sts))
    level = BASE - low
    off = 1 if n == 2 else 0
    up_t, lo_t = UP_T[off:off + n], LO_T[off:off + n]
    for k, st in enumerate(sts):
        role = f"Step {k + 1}"
        hero = k == n - 1
        g = group(s, role)
        x, w = xs[k], ws[k]
        top = level - ups[k]
        named(box(g, x, top, w - 0.04, ups[k], fill=up_t[k]), f"{role} upper layer")
        named(box(g, x, level, w - 0.04, low, fill=lo_t[k]), f"{role} lower layer")
        items(g, f"{role} upper", st["upper"], x + 0.16, top + PADY, iw[k])
        items(g, f"{role} lower", st["lower"], x + 0.16, level + PADY, iw[k])
        # icon disc and heading stand tight on the step: one unit
        d = 0.56
        dy = top - 0.08 - d
        named(box(g, x + 0.16, dy, d, d, fill=up_t[k], kind=MSO_SHAPE.OVAL), f"{role} icon disc")
        mark(g, st["icon"], x + 0.16 + d * 0.2, dy + d * 0.2, d * 0.6, WHITE, f"{role} icon", 1.6)
        tb = write(g, x + 0.16 + d + 0.12, dy, w - d - 0.36, d, [(st["heading"], 1, False)], f"{role} heading", pt=HEAD_PT,
                   color=NAVY, floor=14, anchor=MIDDLE)
        for r in tb.text_frame.paragraphs[0].runs:
            r.font.italic = True
    # the climb lands on a result, above the last step
    r = c["result"]
    g = group(s, "Result")
    d = 0.56
    hx, hy = xs[n - 1], level - ups[-1] - 0.08 - d
    ry = max(hy - 0.90, TOP + 0.02)
    write(g, hx, ry - 0.02, 1.95, 0.64, [(r["value"], 1, True)], "Result number", pt=32, color=NAVY, floor=20, anchor=MIDDLE)
    write(g, hx + 1.96, ry, xs[n] - hx - 2.0, 0.6, [(r["line"], 1, False)], "Result line", pt=ITEM_PT, floor=MIN_PT, anchor=MIDDLE)
    rule(g, hx, ry + 0.66, xs[n] - 0.04, ry + 0.66, "Result rule", color=NAVY, w=2.0)
    # one label under each block: a step is the move from one stage to the next
    g = group(s, "Stage scale")
    rule(g, X0, BASE, xs[n] - 0.04, BASE, "Stage baseline", color=INK, w=1.0)
    names = c["stages"][:n + 1]
    for k in range(n + 1):
        x = xs[k] if k < n else xs[n] - 0.04
        rule(g, x, BASE, x, BASE + 0.1, f"Stage {k + 1} tick", color=INK, w=1.0)
    for k in range(n):
        tb = write(g, xs[k], BASE + 0.08, ws[k] - 0.04, 0.36, [(f"{names[k]} to {names[k + 1].lower()}", 1, False)], f"Step {k + 1} stages", pt=ITEM_PT, color=BLUE,
                   floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.CENTER)
        for rr in tb.text_frame.paragraphs[0].runs:
            rr.font.italic = True
    # frame in the free corner above the low steps
    f = c["frame"]
    g = group(s, "Frame")
    fw = 3.92
    write(g, L, TOP + 0.02, fw, 0.34, [(f["label"], 1, True)], "Frame label", pt=ITEM_PT, color=BLUE, floor=MIN_PT, anchor=MIDDLE)
    rule(g, L, TOP + 0.38, L + 0.6, TOP + 0.38, "Frame label rule", color=BLUE, w=2.0)
    hh = lines_needed(f["heading"], HEAD_PT, True, fw - 0.04) * HEAD_PT * 1.2 / 72 + 0.1
    write(g, L, TOP + 0.46, fw, hh, [(f["heading"], 1, True)], "Frame heading", pt=HEAD_PT, color=NAVY, floor=14)
    write(g, L, TOP + 0.5 + hh, fw, 0.8, [(f["body"], 1, False)], "Frame text", pt=ITEM_PT, floor=MIN_PT)
    # the key: one right-aligned column beside the first step
    g = group(s, "Key")
    sw = 0.26
    kx = X0 - 0.22 - sw
    ya = level - ups[0] / 2
    for j, (lab, col, yc) in enumerate(zip(c["layers"], (up_t[0], lo_t[0]), (ya, (ya + level + low - 0.26) / 2))):
        named(box(g, kx, yc - sw / 2, sw, sw, fill=col), f"Key layer {j + 1} swatch")
        write(g, L, yc - 0.34, kx - L - 0.12, 0.68, [(lab, 1, False)], f"Key layer {j + 1}", pt=ITEM_PT, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
    y = 2 * ((ya + level + low - 0.26) / 2) - ya
    mark(g, "circle-plus", kx, y - sw / 2, sw, NAVY, "Key new marker", 2.0)
    write(g, L, y - 0.2, kx - L - 0.12, 0.4, [(c["new_label"], 1, False)], "Key new", pt=ITEM_PT, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d3p17", draw, CONTENT, "s7_d3p17.pptx", NOTES)
    make("s7_d3p17", draw, ALT, "s7_d3p17_alt.pptx", NOTES)
    make("s7_d3p17", draw, STRESS, "s7_d3p17_stress.pptx", NOTES)
