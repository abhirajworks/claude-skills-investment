"""Blank design template: horizons on a rising stair. One continuous stair line climbs from left to right; each tread carries its horizon's
icon and name, and under the tread a stepped block in a deepening tone holds the text and its actions, so a later horizon stands higher and
holds more. The last step is the hero: the widest and darkest, with the key number. The frame statement sits in the free corner over the low
steps, and each block ends in its time frame on one foot line. Form taken from a professional deck, and made richer.
All words live in CONTENT; draw() holds layout only. Takes 4 to 6 steps. Needs qkit.py in this folder. All editable PowerPoint, no pictures.
Each step is one named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PP_ALIGN, R_, TOP, WHITE,
                  bold_leads, box, bullets, curve, group, make, mark, named, plain, rule, tidy_footer, write)
from kit import Pt, lines_needed  # noqa: E402

H1, H2 = 20, 14
NAME_PT = 16
ICONS = ["presentation", "shield", "trending-up", "lightbulb", "atom", "rocket"]
WORDS = ["one", "two", "three", "four", "five", "six"]
TONES = ["E6F1F7", "B5D5E9", "79B0D3", "2A7CAB", "0B5078"]
STEPS = [["Protect", "Secure", "Steady", "Shield", "Guard", "Hold"], ["Fund", "Stretch", "Buffer", "Hedge", "Save", "Plan"],
         ["Restart", "Reopen", "Rehire", "Resupply", "Relaunch", "Resume"], ["Reshape", "Rethink", "Redesign", "Retool", "Rewire", "Reframe"],
         ["Shape", "Lead", "Lobby", "Partner", "Invest", "Reform"], ["Scale", "Grow", "Widen", "Extend", "Build", "Deepen"]]
ACT = "Lead | short action"


def step(k, n_act=None):
    return {"name": f"Horizon {WORDS[k]}", "icon": ICONS[k], "text": "What this horizon asks",
            "actions": [f"{STEPS[k][j % 6]} | a short step" for j in range((k + 2 if k < 4 else 4) if n_act is None else n_act)], "time": f"Time frame {k + 1}"}


def page(n, **kw):
    d = {"title": "Action title states the finding in one full sentence", "source": "Source: add source",
         "frame": {"label": "Section label", "heading": "Panel heading states the climb in one line",
                   "body": "Short supporting line goes here, to say how the horizons build on each other and why leaders work on all of them at once"},
         "hero": ("XX%", "Key measure"), "steps": [step(k) for k in range(n)]}
    d.update(kw)
    return d


CONTENT = page(5)
ALT = [page(4), page(6)]
for q_ in ALT[1]["steps"]:
    q_["text"] = "Short line on what this horizon asks of leaders"
    q_["actions"] = q_["actions"][:max(len(q_["actions"]) - 2, 1)]
STRESS = page(5, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
              hero=("Rs 1,250 Cr", "A longer key measure at the top of the climb"))
for q_ in STRESS["steps"]:
    q_.update(name="A longer horizon name", text="A longer line on it", time="A longer time frame",
              actions=["Lead | longer action"] * len(q_["actions"]))

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Frame label 24, heading 50, text 170. Horizon name 22. Step text 24, one line. Actions 20 each: put more on the higher steps, as each step holds one more than the last. Time frame 22. Key number 11, its line 20.
The last step is the hero: it takes the navy block and the key number. Tones deepen from left to right, so change a fill only to keep that order.
Start from the alt file for other counts: slide 2 has 4 steps, slide 3 has 6. The main file has 5. Each step is one group with its icon, name, block, text, actions and time frame."""

FIRST_Y = 4.90           # tread of the first step: it holds two actions, and each step up holds one more
LAST_Y = 3.06            # tread of the last step: one rise is one action line
HERO = 1.34
PAD = 0.14
PITCH = 6.0             # one gap between actions on every step
FOOT_H = 0.34


def ground(s):
    """A white page ground under the content, so the template's corner art stays out of the text."""
    named(box(s, 0, TOP - 0.02, 13.333, 7.2 - TOP, fill=WHITE), "Page ground")


def one_step(s, k, q, x, w, y, tone, hero, c):
    role = f"Step {k + 1}"
    g = group(s, role)
    dark = tone in ("2A7CAB", "0B5078")
    ink = WHITE if dark else INK
    named(box(g, x, y, w, BOTTOM - y, fill=tone), f"{role} block")
    isz = 0.36
    mark(g, q["icon"], x + PAD, y - 0.10 - isz, isz, NAVY, f"{role} icon", 2.0)
    write(g, x + PAD + isz + 0.10, y - 0.10 - isz - 0.02, w - PAD - isz - 0.12, isz + 0.04, [(q["name"], 1, True)], f"{role} name", pt=NAME_PT, color=NAVY, floor=H2, anchor=MIDDLE)
    tx, tw = x + PAD, w - 2 * PAD
    yy = y + 0.10
    if hero:
        a, b = c["hero"]
        yk = BOTTOM - PAD - 0.34 - 0.90                       # number, then its label left-aligned under it, at the block foot
        write(g, tx, yk, tw, 0.90, [(a, 1, True)], f"{role} key number", pt=48, color=WHITE, floor=20, anchor=MIDDLE)
        write(g, tx, yk + 0.88, tw, 0.34, [(b, 1, False)], f"{role} key line", pt=H2, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    th = lines_needed(q["text"], H2, False, tw - 0.04) * H2 * 1.2 / 72 + 0.1
    tb = write(g, tx, yy, tw, th, [(q["text"], 1, False)], f"{role} text", pt=H2, color=ink, floor=MIN_PT)
    for r in tb.text_frame.paragraphs[0].runs:
        r.font.bold = True
    yy += th + 0.06
    end = (yk - 0.12) if hero else (BOTTOM - PAD)
    tb = write(g, tx, yy, tw, end - yy + 0.12, [(plain(t), 1, False) for t in q["actions"]], f"{role} actions", pt=H2, color=ink, floor=MIN_PT)
    bullets(tb, "C9DDEA" if dark else ink)
    bold_leads(tb, q["actions"])
    for p in tb.text_frame.paragraphs:
        for r in p.runs:
            r.font.bold = False
    na = len(q["actions"])
    line = H2 * 1.2 / 72
    sa = (end - yy - na * line) / max(na, 1) * 72     # spread the actions down to the foot, one even pitch per step
    for p in tb.text_frame.paragraphs:
        p.space_after = Pt(PITCH)
    # the time frame rides above the step name, so each block holds only its sub-head and actions
    write(g, x + PAD, y - 0.10 - isz - 0.36, w - PAD, 0.32, [(q["time"], 1, False)], f"{role} time frame", pt=H2, color=BLUE, floor=MIN_PT, anchor=MIDDLE)


def draw(s, c):
    ground(s)
    qs = c["steps"][:6]
    n = len(qs)
    unit = (R_ - L) / (n - 1 + HERO)
    ws = [unit * (HERO if k == n - 1 else 1) for k in range(n)]
    xs = [L + sum(ws[:k]) for k in range(n)] + [R_]
    # one fixed rise per step: each step up holds one more action line; the hero takes what its number needs
    ln = H2 * 1.2 / 72 + PITCH / 72
    def need(k, q):
        tw = ws[k] - 2 * PAD
        th = lines_needed(q["text"], H2, True, tw - 0.04) * H2 * 1.2 / 72 + 0.1
        return 0.10 + th + 0.06 + len(q["actions"]) * ln + PAD + (0.12 + 0.34 + 0.90 if k == n - 1 else 0)
    ys = []
    for k, q in enumerate(qs):
        y = BOTTOM - need(0, qs[0]) - k * ln if k < n - 1 else ys[-1] - ln
        ys.append(min(y, BOTTOM - need(k, q), ys[-1] - 0.2 if ys else 9))
    tones = TONES[:n] if n >= 5 else TONES[5 - n:]
    if n == 6:
        tones = ["DCEBF4", "BBD8EA", "85B9D8", "4A8FBB", "2A7CAB", "0B5078"]
    for k, q in enumerate(qs):
        one_step(s, k, q, xs[k], ws[k], ys[k], tones[k], k == n - 1, c)
    # one continuous stair line along the treads
    pts = [(L, BOTTOM)]
    for k in range(n):
        pts += [(xs[k], ys[k]), (xs[k + 1], ys[k])]
    curve(s, pts[1:], "Stair line", color="062F49", w=1.75, head=False)
    f = c["frame"]
    g = group(s, "Frame")
    fw = xs[3] - L - 0.60                       # the free corner over steps one to three
    bh = lines_needed(f["body"], H2, False, fw - 0.04) * H2 * 1.2 / 72 + 0.1
    hh = lines_needed(f["heading"], H1, True, fw - 0.04) * H1 * 1.2 / 72 + 0.1
    y1 = ys[2] - 0.10 - 0.40 - 0.30             # a clear gap above the step three name
    y0 = max(TOP + 0.10, y1 - bh - 0.08 - hh - 0.54)
    y0 = TOP + 0.12
    write(g, L, y0, fw, 0.34, [(f["label"], 1, False)], "Frame label", pt=H2, color=BLUE, floor=MIN_PT, anchor=MIDDLE)
    rule(g, L, y0 + 0.38, L + 0.6, y0 + 0.38, "Frame label rule", color=BLUE, w=2.0)
    write(g, L, y0 + 0.50, fw, hh, [(f["heading"], 1, True)], "Frame heading", pt=H1, color=NAVY, floor=H2)
    write(g, L, y0 + 0.50 + hh + 0.08, fw, bh, [(f["body"], 1, False)], "Frame text", pt=H2, floor=MIN_PT)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d4p25", draw, CONTENT, "s7_d4p25.pptx", NOTES)
    make("s7_d4p25", draw, ALT, "s7_d4p25_alt.pptx", NOTES)
    make("s7_d4p25", draw, STRESS, "s7_d4p25_stress.pptx", NOTES)
