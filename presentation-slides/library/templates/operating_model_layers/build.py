"""Blank design template: an operating model as stacked layers, each with what it can do and the team that owns it.
The layers are drawn as pale slabs seen a little from above, resting one on another, so the page reads as a stack: the
layer the customer sees on top, the foundation at the foot. Each slab is one object: its name and purpose sit at its left
end, its capabilities run along its face as white tags, and an optional figure (for example cost a year) sits at its
right end, with a navy strip along the slab's front edge drawn to that figure's length. Owners hang on brackets at the
right: one bracket per team, spanning every layer the team owns, so a team that owns two layers shows at a glance.
The one layer the page is about (the one the deal changes) stays pale and takes the accent on its name, a heavy front edge, its strip
and bracket. A plain closing line under a thin
rule ends the page. No column heads.
Form idea from technology architecture and operating model pages. No words, numbers or art copied.
All words live in CONTENT, and draw() holds layout only. Takes 3 to 5 layers with 2 to 5 tags each.
Needs the shared kits (qkit, kit) from the tool's kits folder. All editable PowerPoint, no pictures."""
import re

from qkit import (INK, L, MID, MIDDLE, NAVY, PALE, PALEST, PP_ALIGN, R_, WHITE, bold_leads, box, make, named, plain, poly,
                  rule, tidy_footer, write)
from kit import MSO_SHAPE, RED, STATE, _width, lines_needed  # noqa: E402  qkit puts the tool folder on the path

# ---------------------------------------------------------------- words
PURPOSE = "Short line on what this layer does"
ROLE = "Short line on the team's role"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "measure": "cost a year",
    "layers": [
        {"name": "Layer one", "purpose": PURPOSE, "tags": ["Capability one", "Capability two", "Capability three", "Capability four"],
         "value": 14, "figure": "Rs 14 Cr", "owner": "Team one", "role": ROLE},
        {"name": "Layer two", "purpose": PURPOSE, "tags": ["Capability five", "Capability six", "Capability seven"],
         "value": 9, "figure": "Rs 9 Cr", "owner": "Team two", "role": ROLE},
        {"name": "Layer three", "purpose": PURPOSE, "tags": ["Capability eight", "Capability nine", "Capability ten"],
         "value": 22, "figure": "Rs 22 Cr", "owner": "Team three", "role": ROLE, "lit": True},
        {"name": "Layer four", "purpose": PURPOSE, "tags": ["Capability eleven", "Capability twelve", "Capability thirteen"],
         "value": 17, "figure": "Rs 17 Cr", "owner": "Team four", "role": ROLE},
        {"name": "Layer five", "purpose": PURPOSE, "tags": ["Capability fourteen", "Capability fifteen"],
         "value": 31, "figure": "Rs 31 Cr", "owner": "Team four", "role": ROLE},
    ],
    "close": "What it means | layer three is where the deal adds the most, and team four carries the two foundation layers alone.",
}

PURPOSE2 = "Short line on what this layer does, for whom and how well it runs today"
ALT = dict(
    CONTENT,
    title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
    measure="",
    layers=[
        {"name": "Layer one", "purpose": PURPOSE2,
         "tags": ["Capability one", "Capability two", "Capability three", "Capability four", "Capability five"],
         "owner": "Team one", "role": ROLE, "lit": True},
        {"name": "Layer two", "purpose": PURPOSE2, "tags": ["Capability six", "Capability seven"],
         "owner": "Team two", "role": ROLE},
        {"name": "Layer three", "purpose": PURPOSE2, "tags": ["Capability eight", "Capability nine", "Capability ten"],
         "owner": "Team two", "role": ROLE},
    ],
    close="What it means | the top layer is where customers feel the change, and team two runs both layers under it.",
)

LP = "A longer line on what the layer does"
LR = "A longer line on the role of the team"
T3 = ["Long tag name 01", "Long tag name 02", "Long tag name 03"]
STRESS = dict(
    CONTENT,
    title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
    source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    measure="cost a year, Cr",
    layers=[
        {"name": "Layer one, longer", "purpose": LP, "tags": T3, "value": 1400, "figure": "Rs 1,400 Cr",
         "owner": "Team one, a longer name", "role": LR},
        {"name": "Layer two, longer", "purpose": LP, "tags": T3, "value": 950, "figure": "Rs 950 Cr",
         "owner": "Team two, a longer name", "role": LR},
        {"name": "Layer three, longer", "purpose": LP,
         "tags": ["Long tag name 07", "Long tag name 08", "Long tag name 09", "Long tag name 10", "Long tag name 11"],
         "value": 2200, "figure": "Rs 2,200 Cr", "owner": "Team three, longer", "role": LR, "lit": True},
        {"name": "Layer four, longer", "purpose": LP, "tags": T3, "value": 1700, "figure": "Rs 1,700 Cr",
         "owner": "Team four, a longer name", "role": LR},
        {"name": "Layer five, longer", "purpose": LP, "tags": T3, "value": 3100, "figure": "Rs 3,100 Cr",
         "owner": "Team four, a longer name", "role": LR},
    ],
    close="What it means | layer three is where the deal adds the most, and team four carries the two foundation layers alone today.",
)

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Layer name 20. Purpose 38 on one line at five layers, 75 over two lines at
three or four. Tag 18, up to 5 tags a layer. At five layers a layer's tags take one row (about 4 tags of 14 or 5 of 12),
and one or two layers may run to a second row. At five layers with a measure, 4 tags a layer at most. At three or four layers every layer may take two rows.
Figure 12, for example 'Rs 22 Cr', and 'measure' 16, the words set once under the top figure (for example 'cost a year').
Owner 24, role 36. Closing line 150 over two lines, with 'Lead words | rest' to bold the lead.
How to read it. List the layers from the top (what the customer sees) to the foot (the foundation). Each slab holds its
name and purpose at the left end and its capabilities as tags along its face. Give every layer a 'figure' (for example 'Rs 22 Cr') to show
a measure: the strip is drawn from the number in it (a typed 'value' must agree, or the build prints a FIT line), and the figure sits at the slab's right end and a navy strip along the front edge is
drawn to its length, the largest value running the full slab. Leave both out on every layer to drop the measure.
Owners sit on brackets at the right. Give two or more neighbouring layers the same owner and one bracket spans them all,
with the role of the first. Set 'lit': true on the one layer the page is about: its slab stays pale, with no outline, and its name, a heavy
front edge, its strip and its bracket take the accent colour. Light one only. 3 to 5 layers. The slabs grow to fit their tags, and the build prints a FIT line when the
stack runs past the closing rule."""

# ---------------------------------------------------------------- grid, inches
ACC = RED
STACK_Y0, STACK_Y1 = 1.20, 5.92            # top of the first slab's top face to the foot of the last slab
X0, X1 = L, 9.86                           # a slab's front face
DX, DH = 0.24, 0.10                        # the depth: how far the back edge sits right and up
GAP, GAP_MAX, H_MAX = 0.10, 0.30, 1.10
PAD = 0.05                                 # room above and below the words on a slab
LAB_X, LAB_W = X0 + 0.18, 2.75             # name and purpose at the slab's left end
TAG_X = LAB_X + LAB_W + 0.18
TAG_H, TAG_GAP, ROW_GAP = 0.32, 0.10, 0.06
VAL_W = 1.15                               # the figure at the slab's right end
STRIP = 0.07
BR_X = X1 + DX + 0.22                      # the owner brackets
OWN_X = BR_X + 0.14
NAME_H = 0.34
RULE_Y, CLOSE_Y, CLOSE_H = 6.04, 6.10, 0.62


def mix(a, b, t):
    return "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02X}" for i in (0, 2, 4))


def warn(msg):
    STATE["warn"].append(f"FIT slide {STATE['slide']}: {msg}")


def has_measure(ls):
    return all("figure" in ly for ly in ls)


def amount(v):
    """The one number parser: the number in a figure or a value, commas only in groups of three. None if there is none."""
    m = re.search(r"(?<![\d,.])[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?![\d,.])", str(v))
    return float(m.group(0).replace(",", "")) if m else None


def bold_number(tb):
    """Only the number of a figure in bold; any unit words around it stay regular, so the page keeps its bold light."""
    p = tb.text_frame.paragraphs[0]
    r = p.runs[0]
    t = r.text
    m = re.search(r"(?<![\d,.])[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:\s?%)?(?![\d,.])", t)
    if not m or (m.start() == 0 and m.end() == len(t)):
        return tb
    font = __import__("kit").FONT
    size, color = r.font.size, r.font.color.rgb
    parts = [(t[:m.start()], False), (m.group(0), True), (t[m.end():], False)]
    parts = [q for q in parts if q[0]]
    r.text, r.font.bold = parts[0]
    for txt, b in parts[1:]:
        r2 = p.add_run()
        r2.text = txt
        r2.font.name, r2.font.size, r2.font.bold = font, size, b
        r2.font.color.rgb = color
    return tb


def check_values(ls):
    """Each strip is drawn from the number in its figure. A typed 'value' must agree with it, or the build prints FIT."""
    for ly in ls:
        f = amount(ly.get("figure", ""))
        if f is None:
            warn(f"the figure '{ly.get('figure')}' of {ly['name']} has no plain number to draw its strip from")
            f = 0.0
        if "value" in ly and amount(ly["value"]) != f:
            warn(f"the value {ly['value']} of {ly['name']} does not match its figure '{ly['figure']}'")
        ly["value"] = f


def rows_of(tags, width):
    """Lay the tags out in rows that fit the face."""
    rows, cur, used = [], [], 0.0
    for t in tags:
        w = _width(t, 12, False) + 0.26
        if cur and used + TAG_GAP + w > width:
            rows.append(cur)
            cur, used = [], 0.0
        cur.append((t, w))
        used += (TAG_GAP if len(cur) > 1 else 0) + w
    return rows + [cur] if cur else rows


def purpose_h(ly):
    return lines_needed(ly["purpose"], 12, False, LAB_W - 0.08) * 0.20 + 0.07


def needs(ly, tag_w, first, measure):
    """The height a layer's slab needs for its words, tags and figure."""
    lab = NAME_H + purpose_h(ly)
    rows = rows_of(ly["tags"], tag_w)
    tags = len(rows) * TAG_H + (len(rows) - 1) * ROW_GAP
    fig = (NAME_H + 0.27) if (first and measure) else NAME_H
    return max(lab, tags, fig) + 2 * PAD, rows


def owner_h(role):
    return 0.30 + lines_needed(role, 12, False, R_ - OWN_X - 0.08) * 0.20 + 0.07


def slab(s, n, y, h, fill, top, side):
    """One layer as one object: its front face, its lighter top face and its deeper side face."""
    poly(s, [(X0, y), (X1, y), (X1, y + h), (X0, y + h)], fill, n + " slab")
    poly(s, [(X0, y), (X0 + DX, y - DH), (X1 + DX, y - DH), (X1, y)], top, n + " slab top")
    poly(s, [(X1, y), (X1 + DX, y - DH), (X1 + DX, y + h - DH), (X1, y + h)], side, n + " slab side")


def layer(s, c, ly, i, y, h, rows, colours, measure, vmax):
    n = f"Layer {i + 1}"
    lit = ly.get("lit", False)
    fill, top, side = colours                         # the lit slab stays pale: only its edge, strip and bracket are lit
    slab(s, n, y, h, fill, top, side)
    # the measure along the front edge, or a plain navy edge
    if measure:
        named(box(s, X0, y + h - STRIP, (X1 - X0) * max(ly["value"], 0) / vmax, STRIP, fill=ACC if lit else NAVY),
              n + " measure strip")
    else:
        rule(s, X0, y + h, X1, y + h, n + " front edge", color=ACC if lit else NAVY, w=4.0 if lit else 1.25)
    # name and purpose at the left end
    ph = purpose_h(ly)
    ty = y + (h - NAME_H - ph) / 2
    write(s, LAB_X, ty, LAB_W, NAME_H, [(ly["name"], 1, True)], n + " name", pt=16, color=ACC if lit else NAVY)
    write(s, LAB_X, ty + NAME_H - 0.02, LAB_W, ph, [(ly["purpose"], 1, False)], n + " purpose", pt=12, color=INK)
    # tags along the face
    ty = y + (h - (len(rows) * TAG_H + (len(rows) - 1) * ROW_GAP)) / 2
    k = 0
    for row in rows:
        tx = TAG_X
        for t, w in row:
            k += 1
            named(box(s, tx, ty, w, TAG_H, fill=WHITE, line=ACC if lit else PALE, lw=0.75,
                      kind=MSO_SHAPE.ROUNDED_RECTANGLE, paras=[(t, 1, False)], pt=12, color=INK, floor=12, inset=0.04),
                  f"{n} tag {k}")
            tx += w + TAG_GAP
        ty += TAG_H + ROW_GAP
    # the figure at the right end
    if measure:
        fx = X1 - 0.14 - VAL_W
        word = c.get("measure", "") if i == 0 else ""
        fh = NAME_H + (0.27 if word else 0)
        fy = y + (h - fh) / 2
        bold_number(write(s, fx, fy, VAL_W, NAME_H, [(ly["figure"], 1, True)], n + " figure", pt=16, color=NAVY,
                          align=PP_ALIGN.RIGHT))
        if word:
            write(s, fx - 0.40, fy + NAME_H - 0.04, VAL_W + 0.40, 0.27, [(word, 1, False)], n + " measure", pt=12,
                  color=INK, align=PP_ALIGN.RIGHT)


def owners(s, ls, ys, hs):
    """One bracket per team, spanning every neighbouring layer that team owns."""
    groups = []
    for i, ly in enumerate(ls):
        if groups and ly["owner"].strip() == ls[groups[-1][0]]["owner"].strip():
            groups[-1].append(i)
        else:
            groups.append([i])
    for g, idx in enumerate(groups):
        a, b = idx[0], idx[-1]
        lit = any(ls[i].get("lit") for i in idx)
        yt, yb = ys[a] + 0.02, ys[b] + hs[b] - 0.02
        col, w = (ACC, 2.0) if lit else (MID, 1.25)
        m = f"Owner {g + 1}"
        rule(s, BR_X, yt, BR_X, yb, m + " bracket", color=col, w=w)
        rule(s, BR_X - 0.10, yt, BR_X, yt, m + " bracket top", color=col, w=w)
        rule(s, BR_X - 0.10, yb, BR_X, yb, m + " bracket foot", color=col, w=w)
        role = ls[a]["role"]
        oh = owner_h(role)
        oy = (yt + yb) / 2 - oh / 2
        if oh > yb - yt + GAP + 0.04:
            warn(f"the owner and role of {ls[a]['name']} are too long for the layers they own")
        write(s, OWN_X, oy, R_ - OWN_X, 0.30, [(ls[a]["owner"], 1, True)], m, pt=12, color=NAVY)
        write(s, OWN_X, oy + 0.28, R_ - OWN_X, oh - 0.28, [(role, 1, False)], m + " role", pt=12, color=INK)


def draw(slide, c):
    ls = c["layers"]
    n = len(ls)
    if not 3 <= n <= 5:
        warn("the stack takes 3 to 5 layers")
    if sum(1 for ly in ls if ly.get("lit")) > 1:
        warn("light one layer only")
    measure = has_measure(ls)
    if measure:
        check_values(ls)
    vmax = max((ly["value"] for ly in ls), default=1) if measure else 1
    tag_w = (X1 - 0.14 - (VAL_W + 0.12 if measure else 0)) - TAG_X
    got = [needs(ly, tag_w, i == 0, measure) for i, ly in enumerate(ls)]
    for ly, (_, rows) in zip(ls, got):
        if len(ly["tags"]) > 5 or len(rows) > 2:
            warn(f"{ly['name']} takes 5 tags at most, on two rows")
    avail = STACK_Y1 - STACK_Y0 - n * DH - (n - 1) * GAP
    spare = avail - sum(h for h, _ in got)
    if spare < -0.005:
        warn("the layers need more room than the page has (fewer tags, shorter purposes or fewer layers)")
    hs = [min(h + max(spare, 0) / n, max(h, H_MAX)) for h, _ in got]
    left = STACK_Y1 - STACK_Y0 - n * DH - sum(hs)
    gap = GAP if n < 2 else min(GAP_MAX, max(GAP, left / (n - 1)))
    fills = [mix(PALEST, PALE, 0.70 * i / max(n - 1, 1)) for i in range(n)]
    ys, y = [], STACK_Y0 + DH
    for i, ly in enumerate(ls):
        ys.append(y)
        layer(slide, c, ly, i, y, hs[i], got[i][1], (fills[i], mix(fills[i], WHITE, 0.55), mix(fills[i], MID, 0.30)),
              measure, vmax)
        y += hs[i] + DH + gap
    owners(slide, ls, ys, hs)

    rule(slide, L, RULE_Y, R_, RULE_Y, "Closing rule", color=MID, w=1.0)
    tb = write(slide, L, CLOSE_Y, R_ - L, CLOSE_H, [(plain(c["close"]), 1, False)], "Closing line", pt=16, color=NAVY,
               anchor=MIDDLE)
    bold_leads(tb, [c["close"]])
    tidy_footer(slide)


if __name__ == "__main__":
    make("operating_model_layers", draw, CONTENT, "operating_model_layers.pptx", NOTES)
    make("operating_model_layers", draw, ALT, "operating_model_layers_alt.pptx", NOTES)
    make("operating_model_layers", draw, STRESS, "operating_model_layers_stress.pptx", NOTES)
