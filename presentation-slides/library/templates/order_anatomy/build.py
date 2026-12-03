"""Blank design template: anatomy of one order. The price of one average order stands as one tall bar, cut into the layers of cost
that eat it from the top down, until the layer left at the foot is profit, which is lit. Brackets on the left gather the layers into
groups with their share of the price, and the hero is the share of the group the title is about, set on its own bracket. On the
right each layer is called out level with its slice where it has room: its name, value and a short note on one running line. Up to two layers carry a finding in place of their note, marked by a short bar. Shares, group shares and the hero are
worked out from the values. A closing line sits under a rule at the foot. All words live in CONTENT; draw() holds layout only.
Works for 4 to 8 layers and 2 to 4 groups. Needs qkit.py (tool/kits). All editable PowerPoint, no pictures."""
from qkit import (BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MIDDLE, NAVY, PP_ALIGN, R_, TOP, WHITE,
                  arc_pts, bold_leads, box, curve, group, lead_run, make, named, plain, poly, rule, tidy_footer, write)
from kit import STATE, _width, lines_needed  # noqa: E402

TINTS = ["DCE8F1", "C2D7E7", "A9C6DD", "93B8D4"]     # one tint per cost group, light to darker
LEAD = "9AAEBB"
SOFT = "56636D"


def layer(name, value, note="Short note on what drives this cost today"):
    return {"name": name, "value": value, "note": note}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "price": 400,
    "unit": {"pre": "Rs ", "post": ""},
    "price_label": "price of one average order",
    "layers": [
        layer("Cost layer one", 152),
        layer("Cost layer two", 52),
        layer("Cost layer three", 16),
        layer("Cost layer four", 44),
        layer("Cost layer five", 24),
        layer("Cost layer six", 68),
        layer("Profit", 44, "Short note on what is left and where it goes"),
    ],
    "groups": [
        {"name": "Group name one", "first": 0, "last": 2},
        {"name": "Group name two", "first": 3, "last": 4},
        {"name": "Group name three", "first": 5, "last": 5},
    ],
    "hero_group": 0,
    "share_words": "of the price",
    "hero_line": "Hero line says why this group's share is the number that matters",
    "points": [
        {"at": 0, "text": "Finding heading | Short line says which layer moves profit most and by how much"},
        {"at": 5, "text": "Finding heading | Short line says how this layer compares with the best peer"},
    ],
    "close": "What it means | Closing line says which cost to work on first and what it adds to profit",
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           layers=[layer(nm, v, "Short note on what drives this layer, how it moved over the year and what would move it next")
                   for nm, v in (("Cost layer one", 184), ("Cost layer two", 72), ("Cost layer three", 88), ("Profit", 56))],
           groups=[{"name": "Group name one", "first": 0, "last": 1}, {"name": "Group name two", "first": 2, "last": 2}],
           points=[{"at": 2, "text": "Finding heading | Short line says which layer moves profit most and by how much"}])
ALT2 = dict(CONTENT, layers=CONTENT["layers"][:6] + [layer("Cost layer seven", 12), layer("Profit", 32)],
            groups=CONTENT["groups"][:2] + [{"name": "Group name three", "first": 5, "last": 5},
                                            {"name": "Group name four", "first": 6, "last": 6}], hero_group=2)

STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              price=4000, price_label="price of one average order, before tax",
              layers=[dict(x, name="A longer layer name", value=x["value"] * 10, note="A longer note on what drives this cost each year and why")
                      for x in ALT2["layers"]],
              groups=[dict(g, name="A longer group name") for g in ALT2["groups"]], hero_group=0,
              hero_line="A longer hero line says why this group's share is the number that matters most here",
              points=[{"at": 0, "text": "A longer finding heading | A longer line says which layer moves profit most"},
                      {"at": 3, "text": "A longer finding heading | A longer line says how it compares with the best peer"}],
              close="What it means for us | A longer closing line says which cost to work on first, what it adds to profit and by when")

# the critic's round 1 case: a 25 kg drum at Rs 9,850, 8 layers from Rs 4,334 down to Rs 296, 3 groups plus profit (52, 15, 13, 20%)
CRIT = dict(CONTENT, title="Raw material takes 52% of the price of a 25 kg drum, so dye prices set the profit",
            price=9850, price_label="price of one 25 kg drum, before tax",
            layers=[layer("Dye intermediates", 4334, "Bought on 30 day contracts from two suppliers"),
                    layer("Packaging drums", 788, "Steel drums, reused twice on average"),
                    layer("Power and steam", 690, "Coal boiler, price fixed until FY2026"),
                    layer("Plant labour", 492, "Three shifts at one plant"),
                    layer("Effluent treatment", 296, "Zero discharge plant run in house"),
                    layer("Freight to mill", 845, "Road freight paid by the company"),
                    layer("Sales commission", 436, "Paid to agents on each order"),
                    layer("Profit", 1970, "Before tax and head office cost")],
            groups=[{"name": "Raw material", "first": 0, "last": 1}, {"name": "Plant cost", "first": 2, "last": 4},
                    {"name": "Getting to the mill", "first": 5, "last": 6}],
            hero_group=0, hero_line="of the price goes on dye and drums before the plant adds anything",
            points=[{"at": 0, "text": "One input sets the margin | A 10% rise in dye prices takes Rs 433 off each drum"},
                    {"at": 5, "text": "Freight is the next lever | Rail from FY2026 would save about a third"}],
            close="What it means | The deal should test the dye supply contracts first, then the freight plan")

REPEAT = dict(CRIT, points=[{"at": 0, "text": "Dye intermediates | A 10% rise in dye prices takes Rs 433 off each drum"},
                             {"at": 4, "text": "Effluent treatment a 3% sliver, but the permit decides the plant"}])

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Price label 44. Layer name 22. Layer note 70: it follows the name and value on one line where they fit, else runs to a second line. Group name 20. Share words 20.
Hero line 90. Finding 90, with the lead words before the bar set in bold. Closing line 150, with the lead words before the bar bold.
price is the price of one order as a number, unit the words before and after each money figure. layers: 4 to 8, from the top of
the bar down, each with its value as a number; the last one is profit and is lit. The values should add to the price (a FIT line
says when they are more than half a percent off). Every share, group share and the hero are worked out from the values. groups:
2 to 4 brackets on the left, each over a run of cost layers (first and last are layer numbers, 0 is the top). hero_group is the
group the title is about: its share is the hero, set on its bracket with the hero line. points: up to 2 findings, each on the layer
named by at, in place of that layer's note. A finding never repeats the layer's name: a lead that names it is dropped. A slice too thin for its share inside shows it on its callout's lead line.
Each layer is one group: its slice, its share and its callout with the leader."""

BX0, BX1 = 3.35, 5.15               # the bar
CX = 5.95                           # callouts
CW = R_ - CX


def tall(t, pt, w, bold=False):
    return lines_needed(t, pt, bold, w - 0.02) * pt * 1.2 / 72 + 0.08


def spread(want, h, lo, hi, gap):
    n = len(want)
    y = list(want)
    for i in range(n):
        y[i] = max(y[i], lo if i == 0 else y[i - 1] + h[i - 1] + gap)
    if y[-1] + h[-1] > hi:
        y[-1] = hi - h[-1]
        for i in range(n - 2, -1, -1):
            y[i] = min(y[i], y[i + 1] - h[i] - gap)
    return y


def slice_pts(y0, y1, top, bottom):
    """a slice of the bar; the top slice has round upper corners, the foot slice round lower ones"""
    r = 0.14
    pts = []
    if top:
        pts += arc_pts(BX0 + r, y0 + r, r, 180, 270, 8) + arc_pts(BX1 - r, y0 + r, r, 270, 360, 8)
    else:
        pts += [(BX0, y0), (BX1, y0)]
    if bottom:
        pts += arc_pts(BX1 - r, y1 - r, r, 0, 90, 8) + arc_pts(BX0 + r, y1 - r, r, 90, 180, 8)
    else:
        pts += [(BX1, y1), (BX0, y1)]
    return pts


def money(c, v):
    return c["unit"]["pre"] + f"{v:,.0f}" + c["unit"]["post"]


def pct(v, tot):
    p = 100 * v / tot
    return f"{p:.0f}%" if p >= 9.95 else f"{p:.1f}%".replace(".0%", "%")


def close(s, c):
    g = group(s, "Closing")
    h = tall(plain(c["close"]), BODY_PT, R_ - L)
    y = BOTTOM - h
    rule(g, L, y - 0.1, R_, y - 0.1, "Closing rule", color=NAVY, w=1.0)
    tb = write(g, L, y, R_ - L, h, [(plain(c["close"]), 1, False)], "Closing line", color=INK)
    bold_leads(tb, [c["close"]])
    return y - 0.1


def draw(s, c):
    ly = c["layers"]
    n = len(ly)
    price = c["price"]
    tot = sum(x["value"] for x in ly)
    if abs(tot - price) > 0.005 * price:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the layers add to {tot:,.0f}, not the price {price:,.0f}; check the values")
    yb = close(s, c)
    # the price, one line over the bar
    gp = group(s, "Price")
    pv = money(c, price)
    pw = _width(pv, H_PT, True) + _width(", " + c["price_label"], BODY_PT, False) + 0.2
    px = max(L, (BX0 + BX1) / 2 - pw / 2)
    tb = write(gp, px, TOP, pw, 0.34, [(pv, 1, True)], "Price and label", pt=H_PT, color=NAVY, anchor=MIDDLE)
    lead_run(tb, ", " + c["price_label"], INK)
    y0, y1 = TOP + 0.5, yb - 0.16
    gap = 0.035
    room = y1 - y0 - gap * (n - 1)
    cuts, y = [], y0
    for x in ly:
        h = x["value"] / tot * room
        cuts.append((y, y + h))
        y += h + gap
    tint = {}
    for k, g in enumerate(c["groups"]):
        for j in range(g["first"], g["last"] + 1):
            tint[j] = TINTS[k % len(TINTS)]
    finding = {}
    for p in c.get("points", []):
        t, nm = p["text"], ly[p["at"]]["name"]
        lead_, _, rest_ = t.partition("|")
        kw = {x.strip(",.").lower() for x in nm.split() if len(x.strip(",.")) > 3}      # the layer's main words
        shared = rest_ and kw & {x.strip(",.").lower() for x in lead_.split()}
        if nm.lower() in lead_.lower() or plain(t).lower().startswith(nm.lower()) or shared:
            # the lead line already names the layer, so a finding that opens with the name loses it and its bold lead
            body = plain(t)
            if body.lower().startswith(nm.lower()):
                body = body[len(nm):].lstrip(" ,.:")
                body = body[:1].upper() + body[1:]
            elif rest_:
                body = rest_.strip()
            t = body
        finding[p["at"]] = t
    # callouts: the lead line sits level with its slice where the room allows, the thin ones spread around it
    need, lines = [], []
    for i, x in enumerate(ly):
        share = pct(x["value"], price)
        inside = cuts[i][1] - cuts[i][0] >= 0.26
        rest = ", " + money(c, x["value"]) + ("" if inside else ", " + share)
        lines.append((rest, inside, share))
        if i in finding:
            fh = tall(plain(finding[i]), BODY_PT, CW - 0.16)
            if fh > 0.32:
                STATE["warn"].append(f"FIT slide {STATE['slide']}: the finding on {x['name']} runs past one line; shorten it")
            need.append(0.27 + fh - 0.04)
        else:
            need.append(tall(x["name"] + rest + ". " + x["note"], BODY_PT, CW, True))
            if need[-1] > 0.56:
                STATE["warn"].append(f"FIT slide {STATE['slide']}: the callout of {x['name']} runs past two lines; shorten the note")
    want = [(a + b) / 2 - 0.135 for (a, b) in cuts]          # the first line sits level with the slice
    tops = spread(want, need, y0 - 0.02, y1 + 0.02, 0.05)
    if tops[0] < y0 - 0.03:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the layer callouts need more height than the bar; shorten the notes")
    for i, (x, (a, b)) in enumerate(zip(ly, cuts)):
        role = f"Layer {i + 1}"
        g = group(s, role)
        last = i == n - 1
        fill = NAVY if last else tint.get(i, TINTS[0])
        poly(g, slice_pts(a, b, i == 0, last), fill, f"{role} slice")
        rest, inside, share = lines[i]
        if inside:
            write(g, BX0 + 0.1, (a + b) / 2 - 0.14, BX1 - BX0 - 0.2, 0.28, [(share, 1, last)], f"{role} share inside",
                  color=WHITE if last else INK, anchor=MIDDLE, align=PP_ALIGN.CENTER)
        ty = tops[i]
        ym = (a + b) / 2
        yc = ty + 0.135
        col = NAVY if last or i in finding else LEAD
        if abs(yc - ym) < 0.02:
            rule(g, BX1 + 0.06, ym, CX - 0.08, ym, f"{role} leader", color=col, w=0.75)
        else:
            curve(g, [(BX1 + 0.06, ym), (BX1 + 0.22, ym), (CX - 0.26, yc), (CX - 0.08, yc)], f"{role} leader", color=col, w=0.75,
                  head=False)
        if i in finding:
            tb = write(g, CX, ty, CW, 0.27, [(x["name"], 1, True)], f"{role} name and value", color=NAVY, anchor=MIDDLE)
            lead_run(tb, rest, INK)
            bh = need[i] - 0.23
            named(box(g, CX, ty + 0.27, 0.035, bh - 0.06, fill=NAVY), f"{role} finding mark")
            fb = write(g, CX + 0.16, ty + 0.23, CW - 0.16, bh, [(plain(finding[i]), 1, False)], f"{role} finding", color=INK)
            bold_leads(fb, [finding[i]])
        else:
            tb = write(g, CX, ty, CW, need[i], [(x["name"], 1, True)], f"{role} callout", color=NAVY)
            lead_run(tb, rest + ". ", INK)
            lead_run(tb, x["note"], SOFT)
    # group brackets on the left with their shares; the hero group carries the hero on its own bracket
    gs = c["groups"]
    gw = BX0 - 0.3 - L
    hl_h = tall(c["hero_line"], BODY_PT, gw)
    gh = []
    for k, gd in enumerate(gs):
        nm_h = tall(gd["name"], BODY_PT, gw)
        gh.append(nm_h + (0.62 + hl_h if k == c["hero_group"] else 0.24))
    gwant = [(cuts[gd["first"]][0] + cuts[gd["last"]][1]) / 2 - h / 2 for gd, h in zip(gs, gh)]
    gtop = spread(gwant, gh, y0, y1, 0.08)
    if gtop[0] < y0 - 0.02:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the group names need more height than the bar; shorten them")
    for k, gdef in enumerate(gs):
        gg = group(s, f"Cost group {k + 1}")
        a, b = cuts[gdef["first"]][0] + 0.03, cuts[gdef["last"]][1] - 0.03
        xb = BX0 - 0.16
        rule(gg, xb, a, xb, b, f"Cost group {k + 1} bracket", color=NAVY, w=1.0)
        rule(gg, xb, a, xb + 0.08, a, f"Cost group {k + 1} bracket top", color=NAVY, w=1.0)
        rule(gg, xb, b, xb + 0.08, b, f"Cost group {k + 1} bracket foot", color=NAVY, w=1.0)
        val = sum(ly[j]["value"] for j in range(gdef["first"], gdef["last"] + 1))
        gy = gtop[k]
        nm_h = tall(gdef["name"], BODY_PT, gw)
        hero = k == c["hero_group"]
        write(gg, L, gy, gw, nm_h, [(gdef["name"], 1, hero)], f"Cost group {k + 1} name", color=NAVY, align=PP_ALIGN.RIGHT)
        if hero:
            write(gg, L, gy + nm_h - 0.06, gw, 0.62, [(pct(val, price), 1, True)], "Hero number", pt=HERO_PT, color=NAVY,
                  align=PP_ALIGN.RIGHT, anchor=MIDDLE)
            write(gg, L, gy + nm_h + 0.56, gw, hl_h, [(c["hero_line"], 1, False)],
                  "Hero line", color=INK, align=PP_ALIGN.RIGHT)
        else:
            write(gg, L, gy + nm_h - 0.06, gw, 0.28, [(pct(val, price) + " " + c["share_words"], 1, False)], f"Cost group {k + 1} share",
                  color=INK, align=PP_ALIGN.RIGHT)
    tidy_footer(s)


if __name__ == "__main__":
    make("order_anatomy", draw, CONTENT, "order_anatomy.pptx", NOTES)
    make("order_anatomy", draw, [ALT, ALT2], "order_anatomy_alt.pptx", NOTES)
    make("order_anatomy", draw, [STRESS, CRIT, REPEAT], "order_anatomy_stress.pptx", NOTES)
