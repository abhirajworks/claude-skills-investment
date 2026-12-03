"""Blank design template: the loops that drive a business and the loops that brake it, as a causal loop map.
Two or three loops sit side by side as one chain, and each pair of neighbouring loops meets at the one variable they share,
drawn as a navy disc. Every other variable is a plain word that sits on its loop. Curved arrows run from word to word, and
the sign at each arrow head says how the next variable moves when this one rises: plus for the same way, minus for the
opposite way. Two short strokes across an arrow mark an effect that comes late. The loop kind is never typed: it is worked
out from the signs (an odd count of minus signs makes a balancing loop), so the page cannot call a brake an engine. Each
loop holds its own mark (R or B with a turning arrow), an optional strength figure, its name and one line on what it
does. Neighbouring loops turn in
opposite directions, so the chain reads as one stroke through the shared discs. One loop, the one the page is about, is
lit in the one accent colour. A key on the top line, and a plain closing line under a thin rule end the page.
Form idea from system dynamics causal loop diagrams. No words, numbers or art copied.
All words live in CONTENT, and draw() holds layout only. Takes 2 or 3 loops of 3 to 5 variables each. Needs the shared kits (qkit, kit) from the tool's kits folder. All editable PowerPoint, no pictures."""
import bisect
import math

from qkit import (INK, L, MID, MIDDLE, NAVY, PP_ALIGN, R_, WHITE, arc_pts, bold_leads, box, curve, make, named, plain,
                  qn, rule, tidy_footer, write)
from kit import MSO_SHAPE, RED, STATE, _width, lines_needed  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
STORY = "Short line on what this loop does, how strong it is now and what sets the pace of it"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "key": ["a rise lifts the next one", "a rise lowers the next one", "the effect comes later"],
    "kinds": {"R": "Reinforcing loop", "B": "Balancing loop"},
    "loops": [
        {"name": "Loop name one", "line": STORY, "lit": True, "figure": "-6% a year",
         "path": ["Shared one", "Variable two", "Variable three", "Variable four"],
         "signs": ["+", "-", "-", "-"], "delay": [1]},
        {"name": "Loop name two", "line": STORY, "figure": "+14% a year",
         "path": ["Shared one", "Variable five", "Shared two", "Variable six"],
         "signs": ["+", "+", "+", "+"], "delay": []},
        {"name": "Loop name three", "line": STORY, "figure": "+9% a year",
         "path": ["Shared two", "Variable seven", "Variable eight", "Variable nine"],
         "signs": ["+", "+", "+", "+"], "delay": [2]},
    ],
    "close": "What it means | short line on which loop wins today, which one binds next, when the late effect lands and what to do first.",
}

ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    loops=[
        {"name": "Loop name one", "line": STORY + ", and a second clause to fill the room", "lit": True,
         "path": ["Shared one", "Variable two", "Variable three", "Variable four", "Variable five"],
         "signs": ["+", "-", "+", "-", "+"], "delay": []},
        {"name": "Loop name two", "line": STORY + ", and a second clause to fill the room",
         "path": ["Shared one", "Variable six", "Variable seven"],
         "signs": ["+", "-", "+"], "delay": [1]},
    ],
    close="What it means | short line on how the engine on the left meets the brake on the right, and the one move that keeps the engine ahead.",
)

LS = "A longer line on what this loop does, how strong it is now and why, with one number in it"
STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    key=["a rise in one lifts the next one", "a rise in one lowers the next one", "the effect comes some time later"],
    loops=[
        {"name": "Longer loop name one", "line": LS, "figure": "+1,240 a month",
         "path": ["Shared one, long", "Variable two longer", "Variable three longer", "Variable four longer",
                  "Variable five longer"],
         "signs": ["+", "-", "-", "-", "+"], "delay": [1, 3]},
        {"name": "Longer loop name two", "line": LS, "lit": True, "figure": "-380 a month",
         "path": ["Shared one, long", "Variable six longer", "Shared two, long", "Variable seven longer"],
         "signs": ["+", "+", "+", "+"], "delay": [1]},
        {"name": "Longer loop name three", "line": LS, "figure": "6 months late",
         "path": ["Shared two, long", "Variable eight longer", "Variable nine longer", "Variable ten longer",
                  "Variable eleven long"],
         "signs": ["+", "+", "-", "+", "+"], "delay": [0, 3]},
    ],
    close="What it means | a longer closing line on which loop wins today, which one binds next, when the late effects land, and the one move that matters most.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Key words 34 each. Variable 22, on two lines; a variable at the outer left
or right of the map gets a wider box, set in from the page edge. Shared variable 18, no word over 14 (the disc grows a
little for a long word, and the build prints a FIT line for a longer word or one too wide for the largest disc). Loop name 20 with three loops, 30 with two. Loop line 90. Strength figure 14, optional: set
'figure' on a loop (for example '+18% a year' or '6 months late') and it sits in 20 pt under the loop's mark. Fill it whenever the data gives the loop a size. Closing line 150, with 'Lead words | rest' to
bold the lead.
How to read it. Loops run left to right. 'path' lists a loop's variables in the order the effect runs, and the last one
leads back to the first. 'signs' gives one sign per arrow: the sign on the arrow from path[i] to path[i+1] (the last sign
closes the loop). Use + when a rise in one lifts the next, and - when a rise lowers it. 'delay' lists the arrows (by that
same number, from 0) whose effect comes late. They get two strokes. Neighbouring loops must share exactly one variable,
with the same words in both paths: it becomes the navy disc where they meet. Loops that are not neighbours share nothing.
Never type the loop kind. The page counts the minus signs (an odd count makes a balancing loop, B, an even count a
reinforcing one, R) and numbers them left to right. Set 'lit': true on the one loop the page is about. Light one only.
Takes 2 or 3 loops, each with 3 to 5 variables. The middle of three loops holds its two shared variables and 1 more on
each side at most, so put the loop with the most steps at an end. Loop size follows its count of variables, so a loop with
more steps is drawn a little larger. Size says nothing about strength. More will not fit: split the map over two pages."""

# ---------------------------------------------------------------- grid, inches
ACC = RED                              # the one accent colour; rebrand turns it into the brand accent
KEY_Y = 1.18                           # the key line
MAP_Y0, MAP_Y1 = 1.66, 5.92            # the band the loops and their words keep to
CY = (MAP_Y0 + MAP_Y1) / 2
RY = 1.80                              # loop half height
SIDE = 0.62                            # room left and right of the chain for a word on the outer edge of a loop
HUB_D, HUB_MAX = 1.40, 1.80            # a shared variable's disc, grown to fit its longest word
GAP = 0.06                             # clear space between an arrow end and a word
WORD_W, SIDE_W = 1.34, 1.60            # word wrap width on the top and bottom of a loop, and at the map's outer sides
MIN_ARC = 0.42                         # the shortest arrow that still shows its head and sign
MARK_D = 0.60                          # the loop mark
FIG_H = 0.42                           # the strength figure, 20 pt, under the mark
LINE_W, LIT_W = 1.25, 2.75             # arrow weights: plain loop, lit loop
RULE_Y, CLOSE_Y, CLOSE_H = 6.04, 6.10, 0.62
WORD_PT = 16
LH16, LH12 = WORD_PT * 1.2 / 72, 12 * 1.2 / 72


def warn(msg):
    STATE["warn"].append(f"FIT slide {STATE['slide']}: {msg}")


def wrap(t, pt, bold, width):
    """Lines as PowerPoint breaks them, so a word's real width is known."""
    out, cur = [], ""
    for w in str(t).split(" "):
        s = (cur + " " + w).strip()
        if _width(s, pt, bold) <= width or not cur:
            cur = s
        else:
            out.append(cur)
            cur = w
    out.append(cur)
    return out


def hub_d(v):
    """The smallest disc that holds a shared variable on two lines with no word broken."""
    if max(len(w) for w in v.split()) > 14:
        warn(f"shared variable '{v[:30]}' has a word over 14 characters")
    d = HUB_D
    while d <= HUB_MAX + 1e-6:
        lines = wrap(v, WORD_PT, True, d - 0.30)
        if len(lines) <= 2 and max(_width(t, WORD_PT, True) for t in lines) <= d - 0.30:
            return d, lines
        d += 0.05
    warn(f"shared variable '{v[:30]}' does not fit its disc; keep it to 18 characters, no word over 14")
    return HUB_MAX, wrap(v, WORD_PT, True, HUB_MAX - 0.30)


def kind(signs):
    return "B" if sum(1 for x in signs if x in ("-", "−")) % 2 else "R"


def sign_text(x):
    return "−" if x in ("-", "−") else "+"


# ---------------------------------------------------------------- geometry
def rect_hit(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def circ_rect_hit(c, r):
    cx, cy, rad = c
    nx, ny = min(max(cx, r[0]), r[2]), min(max(cy, r[1]), r[3])
    return (nx - cx) ** 2 + (ny - cy) ** 2 < rad * rad


def hit(a, b):
    """Overlap of two shapes: ('r', x0, y0, x1, y1) or ('c', cx, cy, r)."""
    if a[0] == "r" and b[0] == "r":
        return rect_hit(a[1:], b[1:])
    if a[0] == "c" and b[0] == "c":
        return math.hypot(a[1] - b[1], a[2] - b[2]) < a[3] + b[3]
    c, r = (a, b) if a[0] == "c" else (b, a)
    return circ_rect_hit(c[1:], r[1:])


def inside(p, sh, pad=GAP):
    if sh[0] == "c":
        return math.hypot(p[0] - sh[1], p[1] - sh[2]) < sh[3] + pad
    return sh[1] - pad < p[0] < sh[3] + pad and sh[2] - pad < p[1] < sh[4] + pad


def ring(cx, cy, rx, ry, t0, d, step=0.5):
    """Points round one loop from angle t0, clockwise on the page when d is 1, with the running length."""
    n = int(round(360 / step))
    pts = [(cx + rx * math.cos(math.radians(t0 + d * step * i)), cy + ry * math.sin(math.radians(t0 + d * step * i)))
           for i in range(n + 1)]
    run = [0.0]
    for a, b in zip(pts, pts[1:]):
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return pts, run


def at(run, length):
    return min(bisect.bisect_left(run, length), len(run) - 1)


def chain(c):
    """Centres, half widths and shared variables of the loops, left to right."""
    loops = c["loops"]
    n = len(loops)
    if not 2 <= n <= 3:
        warn(f"the map takes 2 or 3 loops, not {n}")
    room = (R_ - L - 2 * SIDE) / 2                     # the loops' half widths add up to this
    weights = [len(lp["path"]) + 3 for lp in loops]    # a loop with more variables gets a longer path
    rx = [min(room * w / sum(weights), 2.90) for w in weights]
    x = (L + R_) / 2 - sum(rx)
    centres = []
    for r in rx:
        centres.append(x + r)
        x += 2 * r
    shared = []
    for k in range(n - 1):
        both = [v for v in loops[k]["path"] if v in loops[k + 1]["path"]]
        if len(both) != 1:
            warn(f"loops {k + 1} and {k + 2} must share exactly one variable, not {len(both)}")
        shared.append(both[0] if both else None)
    for k in range(n):
        for j in range(k + 2, n):
            if set(loops[k]["path"]) & set(loops[j]["path"]):
                warn(f"loops {k + 1} and {j + 1} are not neighbours and cannot share a variable")
    return rx, centres, shared


def place(lp, k, n, rx, cx, shared, hubs):
    """Where each variable of loop k sits. The shared variables sit on the loop's left and right ends, and the others
    are spread so every arrow between them comes out the same length."""
    left = shared[k - 1] if k > 0 else None
    right = shared[k] if k < n - 1 else None
    path, m = lp["path"], len(lp["path"])
    start = path.index(left) if left in path else (path.index(right) if right in path else 0)
    order = [(start + i) % m for i in range(m)]         # path indices, starting at a shared variable
    d = 1 if k % 2 == 0 else -1                         # neighbours turn opposite ways, so the chain reads as one stroke
    t0 = 180 if left in path else 0
    pts, run = ring(cx, CY, rx, RY, t0, d)
    total = run[-1]
    last = len(pts) - 1
    if left in path and right in path:
        j = order.index(path.index(right))
        anchors = [(0, 0.0), (j, total / 2), (m, total)]
        if j - 1 > 1 or m - j - 1 > 1:
            warn(f"loop {k + 1} sits between two loops and takes 1 variable at most on each side")
    else:
        anchors = [(0, 0.0), (m, total)]
    lens = [total * i / m for i in range(m)] + [total]
    for a, b in zip(anchors, anchors[1:]):
        for i in range(a[0] + 1, b[0]):
            lens[i] = a[1] + (b[1] - a[1]) * (i - a[0]) / (b[0] - a[0])
    names = [path[i] for i in order]

    def shape(i):
        v = names[i % m]
        if v in hubs:
            return hubs[v], None
        x, y = pts[at(run, lens[i])]
        w, bh, sh, lines, x = word_shape(v, x, y, (x - cx) / rx)
        return sh, (x, y, bh, lines)

    def extent(i):
        sh, _ = shape(i)
        q = at(run, lens[i])
        f = q
        while f < last and inside(pts[f], sh):
            f += 1
        if i == 0:                                       # the start point is also the end of the ring
            b = last
            while b > 0 and inside(pts[b], sh):
                b -= 1
            back = run[last] - run[b]
        else:
            b = q
            while b > 0 and inside(pts[b], sh):
                b -= 1
            back = run[q] - run[b]
        return back, run[f] - run[q]

    gaps = []
    for _ in range(4):
        ext = [extent(i) for i in range(m)]
        gaps = []
        for a, b in zip(anchors, anchors[1:]):
            inner = range(a[0] + 1, b[0])
            used = ext[a[0] % m][1] + ext[b[0] % m][0] + sum(ext[i][0] + ext[i][1] for i in inner)
            gap = (b[1] - a[1] - used) / (len(inner) + 1)
            gaps.append(gap)
            pos = a[1] + ext[a[0] % m][1] + gap
            for i in inner:
                lens[i] = pos + ext[i][0]
                pos = lens[i] + ext[i][1] + gap
    if min(gaps) < MIN_ARC:
        warn(f"loop {k + 1} has too many or too long variables: its arrows are {min(gaps):.2f} in long")
    if not 3 <= m <= (4 if left in path and right in path else 5):
        warn(f"loop {k + 1} has {m} variables; it takes 3 to 5, or 3 to 4 between two loops")
    return order, [at(run, x) for x in lens[:m]], pts, run, d, [shape(i) for i in range(m)]


# ---------------------------------------------------------------- parts of the page
def word_shape(name, x, y, t_cos):
    """A word's box. At the map's outer left and right the box is wider and set in from the page edge, so the word keeps
    to two lines; its loop runs through it and the arrows stop at its edge."""
    w = SIDE_W if abs(t_cos) > 0.8 else WORD_W
    lines = wrap(name, WORD_PT, False, w - 0.04)
    if len(lines) > 2:
        warn(f"variable '{name[:30]}' needs {len(lines)} lines; keep it to 22 characters")
    tw = max(_width(s, WORD_PT, False) for s in lines)
    x = min(max(x, L + tw / 2 + 0.05), R_ - tw / 2 - 0.05)
    th = len(lines) * LH16
    box_h = len(lines) * (LH16 + 0.03) + 0.06            # one paragraph a line, as the fit rule counts it
    return w, box_h, ("r", x - tw / 2 - 0.03, y - th / 2 - 0.02, x + tw / 2 + 0.03, y + th / 2 + 0.02), lines, x


def loop_mark(s, cx, y, d, letter, color, name):
    """The loop's own mark: a turning arrow round its letter and number."""
    r = MARK_D / 2 - 0.04
    a0 = -70 if d == 1 else 250
    pts = arc_pts(cx, y + MARK_D / 2, r, a0, a0 + d * 290, n=40)
    arrow(s, pts, name + " arrow", color, 1.75, "sm")
    write(s, cx - MARK_D / 2, y + MARK_D / 2 - 0.18, MARK_D, 0.36, [(letter, 1, True)], name + " letter", pt=16,
          color=color, anchor=MIDDLE, align=PP_ALIGN.CENTER)


def arrow(s, pts, name, color, w, size):
    sh = curve(s, pts, name, color=color, w=w, head=True)
    te = sh._element.spPr.find(qn("a:ln")).find(qn("a:tailEnd"))
    te.set("w", size)
    te.set("len", size)
    return sh


def story_size(lp, w):
    name_h = len(wrap(lp["name"], 16, True, w - 0.04)) * (LH16 + 0.03) + 0.05
    line_h = lines_needed(lp["line"], 12, False, w - 0.04) * LH12 + 0.08
    fig_h = FIG_H if lp.get("figure") else 0.0
    return name_h, line_h, MARK_D + 0.04 + fig_h + 0.28 + name_h + 0.02 + line_h


def story_fit(lp, k, cx, rx, blocks):
    """The widest middle block that keeps clear of the loop's own words."""
    w = min(2 * (rx - HUB_D / 2 - 0.16), 3.10)
    while True:
        h = story_size(lp, w)[2]
        blk = ("r", cx - w / 2, CY - h / 2, cx + w / 2, CY + h / 2)
        if not any(hit(blk, o) for o in blocks) or w < 1.75:
            if w < 1.75:
                warn(f"the middle of loop {k + 1} touches a variable")
            return w, blk
        w -= 0.05


def story(s, c, lp, k, cx, w, label, lit):
    """Mark, kind, name and line, stacked in the loop's middle."""
    name_h, line_h, h = story_size(lp, w)
    y = CY - h / 2
    n = f"Loop {k + 1}"
    color = ACC if lit else NAVY
    fig = lp.get("figure", "")
    if fig and _width(fig, 20, False) + 0.10 > w:
        warn(f"the figure of loop {k + 1} is too wide for its middle; keep it to 14 characters")
    loop_mark(s, cx, y, 1 if k % 2 == 0 else -1, label, color, n + " mark")
    y += MARK_D + 0.04
    if fig:                                           # the strength figure, under the mark
        write(s, cx - w / 2, y, w, FIG_H, [(fig, 1, False)], n + " figure", pt=20, color=color, anchor=MIDDLE,
              align=PP_ALIGN.CENTER)
        y += FIG_H
    write(s, cx - w / 2, y, w, 0.28, [(c["kinds"][label[0]], 1, False)], n + " kind", pt=12, color=MID,
          anchor=MIDDLE, align=PP_ALIGN.CENTER)
    y += 0.28
    write(s, cx - w / 2, y, w, name_h, [(t, 1, True) for t in wrap(lp["name"], 16, True, w - 0.04)], n + " name",
          pt=16, color=color, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    y += name_h + 0.02
    write(s, cx - w / 2, y, w, line_h, [(lp["line"], 1, False)], n + " line", pt=12, color=INK,
          align=PP_ALIGN.CENTER)


def tangent(pts, i):
    a, b = pts[max(i - 2, 0)], pts[min(i + 2, len(pts) - 1)]
    dx, dy = b[0] - a[0], b[1] - a[1]
    m = math.hypot(dx, dy) or 1.0
    return dx / m, dy / m


def sign(s, pts, run, a, b, cx, text, blocks, name):
    """The sign near the arrow head: inside the loop if there is room, else outside."""
    for back in (0.30, 0.46, 0.62):
        q = at(run, run[b] - back)
        if q <= a:
            break
        x, y = pts[q]
        nx, ny = cx - x, CY - y
        m = math.hypot(nx, ny) or 1.0
        for side in (1, -1):
            px, py = x + side * nx / m * 0.22, y + side * ny / m * 0.22
            sh = ("r", px - 0.13, py - 0.16, px + 0.13, py + 0.16)
            if not any(hit(sh, o) for o in blocks):
                write(s, px - 0.15, py - 0.18, 0.30, 0.36, [(text, 1, True)], name, pt=16, color=NAVY,
                      anchor=MIDDLE, align=PP_ALIGN.CENTER)
                blocks.append(sh)
                return
    warn(f"no room for the sign of {name.lower()}")


def delay(s, pts, run, a, b, color, name):
    """Two short strokes across the arrow, before its middle so the sign keeps the head. Returns the room they take."""
    q = at(run, run[a] + 0.42 * (run[b] - run[a]))
    x, y = pts[q]
    tx, ty = tangent(pts, q)
    for i, off in enumerate((-0.05, 0.05)):
        px, py = x + tx * off, y + ty * off
        rule(s, px - ty * 0.14, py + tx * 0.14, px + ty * 0.14, py - tx * 0.14, f"{name} stroke {i + 1}", color=color,
             w=2.0)
    return ("r", x - 0.17, y - 0.17, x + 0.17, y + 0.17)


def key(s, c):
    """Plus, minus and the delay strokes, each with its words, on one line."""
    x, y = L, KEY_Y
    for i, words in enumerate(c["key"]):
        n = f"Key {i + 1}"
        if i < 2:
            write(s, x, y, 0.26, 0.36, [("+" if i == 0 else "−", 1, True)], n + " sign", pt=16, color=NAVY,
                  anchor=MIDDLE, align=PP_ALIGN.CENTER)
            x += 0.32
        else:
            rule(s, x, y + 0.18, x + 0.46, y + 0.18, n + " line", color=NAVY, w=LINE_W)
            for j, off in enumerate((0.18, 0.28)):
                rule(s, x + off, y + 0.06, x + off, y + 0.30, f"{n} stroke {j + 1}", color=NAVY, w=2.0)
            x += 0.58
        w = _width(words, 12, False) + 0.12
        write(s, x, y, w, 0.36, [(words, 1, False)], n + " words", pt=12, color=INK, anchor=MIDDLE)
        x += w + 0.42
    if x > R_:
        warn("the key runs past the right edge")


def loop_map(s, c):
    loops = c["loops"]
    n = len(loops)
    rx, centres, shared = chain(c)
    counts = {"R": 0, "B": 0}
    labels = []
    for lp in loops:
        if len(lp["signs"]) != len(lp["path"]):
            warn(f"loop '{lp['name'][:20]}' needs one sign per variable")
        kd = kind(lp["signs"])
        counts[kd] += 1
        labels.append(f"{kd}{counts[kd]}")

    # shapes first, so every arrow, sign and block can keep clear of them
    hubs = {}
    for k, v in enumerate(shared):
        if v:
            hubs[v] = ("c", centres[k] + rx[k], CY, hub_d(v)[0] / 2)
    plans, blocks = [], list(hubs.values())
    for k, lp in enumerate(loops):
        order, idx, pts, run, d, shapes = place(lp, k, n, rx[k], centres[k], shared, hubs)
        for sh, wb in shapes:
            if wb is None:
                continue
            v = lp["path"][order[shapes.index((sh, wb))]]
            if sh[1] < L - 0.02 or sh[3] > R_ + 0.02 or sh[2] < MAP_Y0 - 0.02 or sh[4] > MAP_Y1 + 0.02:
                warn(f"variable '{v[:30]}' runs off the map")
            if any(hit(sh, o) for o in blocks):
                warn(f"variable '{v[:30]}' touches its neighbour")
            blocks.append(sh)
        plans.append((order, idx, pts, run, d, shapes))

    # the middle of each loop: its mark, kind, name and line, as wide as its words allow
    mids = []
    for k, lp in enumerate(loops):
        w, blk = story_fit(lp, k, centres[k], rx[k], blocks)
        mids.append(w)
        blocks.append(blk)
    for k, lp in enumerate(loops):
        story(s, c, lp, k, centres[k], mids[k], labels[k], lp.get("lit", False))

    # arrows, signs and delay strokes
    for k, (lp, (order, idx, pts, run, d, shapes)) in enumerate(zip(loops, plans)):
        lit = lp.get("lit", False)
        color, w, head = (ACC, LIT_W, "med") if lit else (NAVY, LINE_W, "lg")
        m = len(order)
        for i in range(m):
            a, b = idx[i], idx[i + 1] if i + 1 < m else len(pts) - 1
            sa, sb = shapes[i][0], shapes[(i + 1) % m][0]
            while a < b and inside(pts[a], sa):
                a += 1
            while b > a and inside(pts[b], sb):
                b -= 1
            link = order[i]                                  # the arrow from path[link] to the next one
            nm = f"Loop {k + 1} arrow {link + 1}"
            if run[b] - run[a] < MIN_ARC:
                warn(f"{nm.lower()} is too short to show its head and sign")
                continue
            step = max(1, (b - a) // 60)
            line_pts = pts[a:b:step] + [pts[b]]
            arrow(s, line_pts, nm, color, w, head)
            if link in lp.get("delay", []):
                if run[b] - run[a] < 0.9:
                    warn(f"{nm.lower()} is too short for its delay strokes")
                blocks.append(delay(s, pts, run, a, b, NAVY, nm + " delay"))
            sign(s, pts, run, a, b, centres[k], sign_text(lp["signs"][link]), blocks, nm + " sign")

    # the words and the shared discs, on top. Each word is set line by line as measured, so its arrows end where it ends
    for k, (lp, (order, idx, pts, run, d, shapes)) in enumerate(zip(loops, plans)):
        for pi, (sh, wb) in zip(order, shapes):
            if wb is None:
                continue
            x, y, bh, lines = wb
            bw = max(_width(t, WORD_PT, False) for t in lines) + 0.30
            write(s, x - bw / 2, y - bh / 2, bw, bh, [(t, 1, False) for t in lines], f"Loop {k + 1} variable {pi + 1}",
                  pt=WORD_PT, color=INK, anchor=MIDDLE, align=PP_ALIGN.CENTER)
    for i, (v, (_, hx, hy, r)) in enumerate(hubs.items()):
        lines = hub_d(v)[1]                            # set line by line as measured, so no word breaks
        bh = len(lines) * (LH16 + 0.03) + 0.06
        named(box(s, hx - r, hy - r, 2 * r, 2 * r, fill=NAVY, kind=MSO_SHAPE.OVAL), f"Shared variable {i + 1} disc")
        write(s, hx - r + 0.10, hy - bh / 2, 2 * r - 0.20, bh, [(t, 1, True) for t in lines], f"Shared variable {i + 1}",
              pt=16, color=WHITE, anchor=MIDDLE, align=PP_ALIGN.CENTER)


def draw(slide, c):
    key(slide, c)
    loop_map(slide, c)
    rule(slide, L, RULE_Y, R_, RULE_Y, "Closing rule", color=MID, w=1.0)
    tb = write(slide, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=16, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])
    tidy_footer(slide)


if __name__ == "__main__":
    make("causal_loop_map", draw, CONTENT, "causal_loop_map.pptx", NOTES)
    make("causal_loop_map", draw, ALT, "causal_loop_map_alt.pptx", NOTES)
    make("causal_loop_map", draw, STRESS, "causal_loop_map_stress.pptx", NOTES)
