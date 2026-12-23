"""The linked exhibits. Each one shows a relation that a plain chart hides. page.py calls draw(p, x, y, w, h, d).

  python exhibits.py               every exhibit: what it shows and when to use it
  python exhibits.py show <kind>   an example to fill, as JSON

Sums, shares and yearly rates are worked out here from your numbers, so they cannot be wrong on the page."""
import json
import math
import sys

KINDS = {}


def exhibit(what, when, size, example):
    def wrap(f):
        KINDS[f.__name__] = dict(draw=f, what=what, when=when, size=size, example=example)
        return f
    return wrap


def rate(a, b, years):
    return ((b / a) ** (1 / years) - 1) * 100


def scale(lo, hi, a, b):
    return lambda v: a + (v - lo) / (hi - lo) * (b - a)


def ticks(d, lo, hi):
    st = d.get("step") or (hi - lo) / 4
    out, v = [], lo
    while v <= hi + 1e-9:
        out.append(round(v, 6))
        v += st
    return out


@exhibit("Bands from buyers to makers (or any from and to). The risky or main bands are lit.",
         "Who depends on whom, where money or goods go", "main", {
             "kind": "flow", "left": [{"name": "Buyer A", "to": {"Maker X": 150}, "lit": True}, {"name": "Buyer B", "to": {"Maker X": 55, "Maker Y": 156}},
                                      {"name": "All others", "to": {"Maker X": 160, "Maker Y": 165}}],
             "right": ["Maker X", "Maker Y"], "decimals": 0})
def flow(p, x, y, w, h, d):
    dec = d.get("decimals", 0)
    left = d["left"]
    total = sum(sum(a["to"].values()) for a in left)
    n = len(left)
    gl = min(0.16, 0.5 / n)
    gr = min(0.45, 0.9 / max(1, len(d["right"])))
    sc = min((h - gl * (n - 1)) / total, (h - gr * (len(d["right"]) - 1)) / total)
    lw = d.get("left_w", 1.75)
    rw = d.get("right_w", 1.45)
    x0, x1 = x + lw + 0.72, x + w - rw - 0.3
    tot = {m: sum(a["to"].get(m, 0) for a in left) for m in d["right"]}
    top, ry = y, {}
    used = total * sc + gr * (len(d["right"]) - 1)
    top += (h - used) / 2
    for m in d["right"]:
        ry[m] = top
        top += tot[m] * sc + gr
    into = dict(ry)
    yy = y + (h - total * sc - gl * (n - 1)) / 2
    bands = []
    for a in left:
        t = sum(a["to"].values())
        s0 = yy
        for m in d["right"]:
            v = a["to"].get(m, 0)
            if v:
                bands.append((a, m, v, s0, into[m]))
                s0 += v * sc
                into[m] += v * sc
        a["_y"], a["_t"] = yy, t
        yy += t * sc + gl
    for a, m, v, s0, r0 in sorted(bands, key=lambda b: bool(b[0].get("lit"))):
        p.ribbon(x0 + 0.16, s0, s0 + v * sc, x1, r0, r0 + v * sc, p.tint if a.get("lit") else p.pale)
    for a in left:
        hh = a["_t"] * sc
        lh = max(hh, 0.24)
        ty = a["_y"] + hh / 2 - lh / 2
        p.box(x0, a["_y"], 0.16, hh, p.lit if a.get("lit") else p.soft, name="From")
        p.who(a["name"], x, ty, lw, min(lh, 0.62) if p.logos.get(a["name"]) else lh, pt=13, bold=bool(a.get("lit")), c=p.main if a.get("lit") else p.ink)
        p.text(x0 - 0.72, ty, 0.62, lh, num_(a["_t"], dec), 13, p.main, True, "r", "m")
    for a, m, v, s0, r0 in bands:
        if a.get("lit") and v * sc > 0.19:
            p.text(x1 - 0.72, r0, 0.64, v * sc, f"{v / tot[m] * 100:.0f}%", 14 if v * sc > 0.26 else 12, p.main, True, "r", "m", check=False)
    for m in d["right"]:
        hh = tot[m] * sc
        p.box(x1, ry[m], 0.18, hh, p.main, name="To")
        c = ry[m] + hh / 2
        p.who(m, x1 + 0.3, c - 0.46, rw, 0.5, pt=13)
        p.text(x1 + 0.3, c + 0.06, rw, 0.36, num_(tot[m], dec), 18, p.main, True, serif=True, an="m")


def num_(v, dec=None):
    from kit import num
    return num(v, dec)


@exhibit("A ruler in days: goods wait in stock, the customer pays late, the supplier waits. The gap must be funded.",
         "Cash stuck in the business, why growth eats cash", "main", {
             "kind": "days", "step": 30, "rows": [{"name": "Maker X", "stock": 116, "customer": 61, "supplier": 85, "note": ""},
                                                  {"name": "Maker Y", "stock": 60, "customer": 47, "supplier": 27, "note": "Half the stock, but pays suppliers sooner"}],
             "words": {"stock": "In stock", "customer": "Customer pays", "supplier": "Supplier waits", "gap": "to fund itself"}})
def days(p, x, y, w, h, d):
    rows, st = d["rows"], d.get("step", 30)
    wd = {"stock": "In stock", "customer": "Customer pays", "supplier": "Supplier waits", "gap": "to fund itself", "spare": "of other people's money"}
    wd.update(d.get("words", {}))
    top = max(max(r["stock"] + r["customer"], r["supplier"]) for r in rows)
    top = d.get("max") or math.ceil(top / st) * st
    lw = d.get("name_w", 1.35)
    X = scale(0, top, x + lw, x + w - 0.1)
    for v in range(0, int(top) + 1, st):
        p.rule(X(v), y + 0.26, X(v), y + h, p.pale)
        p.text(X(v) - 0.4, y, 0.8, 0.22, f"Day {v}" if v == 0 else str(v), 12, p.grey, al="c")
    step = (h - 0.34) / len(rows)
    bh = min(0.4, step * 0.3)

    def words(x0, x1, yy, hh, a, n, fill, unit=" days"):
        t = f"{a}: **{n}**{unit}"
        for z in (t, f"{a}: **{n}**", f"**{n}**{unit}", f"**{n}**"):
            if p.wide(z, 13) < x1 - x0 - 0.14:
                p.text(x0 + 0.08, yy, x1 - x0 - 0.1, hh, z, 13, p.on(fill), an="m")
                return
    for i, r in enumerate(rows):
        yy = y + 0.34 + i * step + max(0, (step - bh * 2.55) / 2)
        a, c, s = r["stock"], r["customer"], r["supplier"]
        p.who(r["name"], x, yy, lw - 0.15, bh * 2.4)
        p.box(X(0), yy, X(a) - X(0) - 0.01, bh, p.mid, name="In stock")
        words(X(0), X(a), yy, bh, wd["stock"], num_(a), p.mid)
        p.box(X(a) + 0.01, yy, X(a + c) - X(a) - 0.01, bh, p.soft, name="Customer pays")
        words(X(a), X(a + c), yy, bh, wd["customer"], num_(c), p.soft)
        y2 = yy + bh + 0.06
        p.box(X(0), y2, X(s) - X(0), bh, "FFFFFF", p.mid, 1.25, "dash", "Supplier waits")
        words(X(0), X(s), y2, bh, wd["supplier"], num_(s), "FFFFFF")
        g = a + c - s
        fill = p.lit if g > 0 else p.pale
        a0, a1 = sorted((X(s), X(a + c)))
        if abs(g) >= 1:
            p.box(a0 + 0.02, y2, a1 - a0 - 0.02, bh * 1.4, fill, name="Gap")
        t = f"**{num_(abs(g))} days** " + (wd["gap"] if g > 0 else wd["spare"])
        if p.wide(t, 14) < a1 - a0 - 0.16:
            p.text(a0 + 0.06, y2, a1 - a0 - 0.12, bh * 1.4, t, 14, p.on(fill), al="c", an="m")
        else:
            p.text(a1 + 0.1, y2, x + w - a1 - 0.1, bh * 1.4, t, 14, p.lit_ink if g > 0 else p.main, an="m")
        if r.get("note"):
            nx = X(a + c) + 0.12
            p.text(nx, yy - 0.02, x + w - nx, bh + 0.06, r["note"], 12, p.grey, an="m")


@exhibit("Two lines with the gap shaded: bright when the first is above the second, grey when below. The numbers open in PowerPoint.",
         "Price against cost, plan against result, us against the market, over time", "main", {
             "kind": "gap_lines", "x": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"], "min": 0, "max": 12, "first": {"name": "Price paid", "values": [4, 5, 7, 9, 10, 9]},
             "second": {"name": "Price charged", "values": [4, 4, 5, 7, 9, 10]}, "above": "Bright: pays more than it charges", "below": "Grey: charges more than it pays",
             "marks": [{"i": 3, "line": "first", "text": "9 in April"}], "labels_at": {"0": "Jan", "5": "Jun"}})
def gap_lines(p, x, y, w, h, d):
    n = len(d["x"])
    lo, hi = d["min"], d["max"]
    a, b = d["first"], d["second"]
    ph = h - 0.3
    def X(i):
        return x + w * (i + 0.5) / n

    def Y(v):
        return y + ph * (1 - (v - lo) / (hi - lo))
    va, vb = a["values"], b["values"]
    run = [(0.0, va[0], vb[0])]                              # the shaded gap, cut where the lines cross
    for i in range(1, n):
        g0, g1 = va[i - 1] - vb[i - 1], va[i] - vb[i]
        if g0 * g1 < 0:
            f = g0 / (g0 - g1)
            v = va[i - 1] + f * (va[i] - va[i - 1])
            run.append((i - 1 + f, v, v))
        run.append((float(i), va[i], vb[i]))
    part = [run[0]]
    for q in run[1:]:
        part.append(q)
        if abs(q[1] - q[2]) < 1e-9 or q is run[-1]:
            top = max(part, key=lambda z: abs(z[1] - z[2]))
            if abs(top[1] - top[2]) > 1e-9:
                p.shape([(X(i), Y(m)) for i, m, _ in part] + [(X(i), Y(m)) for i, _, m in reversed(part)], p.tint if top[1] > top[2] else p.pale, name="Gap")
            part = [q]
    p.chart("LINE", x, y, w, ph, d["x"], [(b["name"], vb), (a["name"], va)], [p.mid, p.main], lo, hi)
    for i, t in (d.get("labels_at") or {str(i): t for i, t in enumerate(d["x"])}).items():
        p.text(min(max(X(int(i)) - 0.6, x), x + w - 1.2), y + ph + 0.05, 1.2, 0.24, t, 12, p.grey, al="c")
    yy = y
    for t, c in ((d.get("above"), p.lit_ink), (d.get("below"), p.grey)):
        if t:
            p.text(x + 0.08, yy, d.get("key_w", w * 0.5), 0.26, t, 13, c, True)
            yy += 0.27
    for m in d.get("marks", []):
        v = d[m["line"]]["values"][m["i"]]
        up = m.get("up", m["line"] == "first")
        mw = m.get("w", min(2.2, p.wide(m["text"], 13, True) + 0.1))
        mh = p.high(m["text"], 13, mw, True)
        gap = m.get("gap", 0.14)
        ty = Y(v) - gap - mh if up else Y(v) + gap
        tx = min(max(X(m["i"]) - mw / 2, x), x + w - mw)
        p.dot(X(m["i"]), Y(v), 0.055, p.main if m["line"] == "first" else p.soft, "FFFFFF", 1)
        if gap > 0.25:
            p.rule(X(m["i"]), Y(v) + (-0.07 if up else 0.07), X(m["i"]), ty + (mh + 0.02 if up else -0.02), p.mid)
        p.text(tx, ty, mw, mh, m["text"], 13, p.main, True, "c")


@exhibit("Open dot to full dot for each name, in groups, with a second measure as bars beside.",
         "How level and rank changed between two dates, and what it earned", "full", {
             "kind": "dots", "a": "FY25", "b": "FY26", "min": 0, "max": 20, "step": 5, "side_head": "Return on equity, %",
             "groups": [{"name": "Makers", "rows": [{"name": "Maker X", "a": 9.5, "b": 10.9, "side": 42.9, "lit": True}, {"name": "Maker Y", "a": 10.4, "b": 8.7, "side": 20.4}]},
                        {"name": "Builders", "rows": [{"name": "Builder A", "a": 7.4, "b": 6.8, "side": 5.6}]}]})
def dots(p, x, y, w, h, d):
    gs = d["groups"]
    side = any("side" in r for g in gs for r in g["rows"])
    sw = d.get("side_w", w * 0.28) if side else 0
    gw = 1.15 if any(g.get("name") for g in gs) else 0
    nw = d.get("name_w", 1.6)
    x0, x1 = x + gw + nw + 0.6, x + w - sw - 0.7
    lo, hi = d["min"], d["max"]
    X = scale(lo, hi, x0, x1)
    n = sum(len(g["rows"]) for g in gs)
    y0 = y + 0.62
    gap = 0.08
    rh = (h - 0.62 - gap * (len(gs) - 1)) / n
    dec = d.get("decimals", 1)
    p.dot(x0 + 0.06, y + 0.12, 0.07, "FFFFFF", p.mid)
    p.text(x0 + 0.2, y, 1.1, 0.24, d["a"], 13, p.ink, an="m")
    p.dot(x0 + 1.36, y + 0.12, 0.09, p.mid, p.mid)
    p.text(x0 + 1.52, y, 1.3, 0.24, d["b"], 13, p.ink, an="m")
    if side:
        p.text(x + w - sw, y, sw, 0.24, d.get("side_head", ""), 13, p.main, True, an="m")
        smax = max(r.get("side") or 0 for g in gs for r in g["rows"]) or 1
    tk = ticks(d, lo, hi)
    yy = y0
    for g in gs:
        gh = rh * len(g["rows"])
        p.box(x, yy, w, gh, "F5F7F8", name="Group field")
        lit = any(r.get("lit") for r in g["rows"])
        p.box(x, yy, 0.05, gh, p.lit if lit else p.soft, name="Group edge")
        if gw:
            p.text(x + 0.16, yy, gw - 0.2, gh, g.get("name", ""), 13, p.main, True, an="m")
        yy += gh + gap
    for v in tk:
        p.rule(X(v), y0, X(v), yy - gap, p.line, 0.5, "dot")
        p.text(X(v) - 0.4, y + 0.36, 0.8, 0.22, num_(v), 12, p.grey, al="c")
    yy = y0
    for g in gs:
        for r in g["rows"]:
            m = yy + rh / 2
            c = p.lit if r.get("lit") else p.mid
            p.who(r["name"], x + gw + 0.05, yy + 0.03, nw, rh - 0.06, pt=13, bold=bool(r.get("lit")), c=p.main)
            a, b = r.get("a"), r["b"]
            right = a is None or b >= a
            if a is not None:
                if abs(X(a) - X(b)) > 0.2:
                    p.rule(X(a), m, X(b), m, c, 3)
                p.dot(X(a), m, 0.07, "FFFFFF", c)
                p.text(X(a) - 0.62 if right else X(a) + 0.13, m - 0.13, 0.5, 0.26, num_(a, dec), 12, p.grey, al="r" if right else "l", an="m")
            p.dot(X(b), m, 0.1, c, c)
            p.text(X(b) + 0.16 if right else X(b) - 0.71, m - 0.14, 0.55, 0.28, num_(b, dec), 14, p.main, True, "l" if right else "r", "m")
            if side:
                sx = x + w - sw
                if r.get("side") is None:
                    p.text(sx, m - 0.14, sw - 0.1, 0.28, "Not public", 12, p.grey, an="m")
                else:
                    bw = max(0.02, r["side"] / smax * (sw - 0.75))
                    p.box(sx, m - min(0.13, rh * 0.3), bw, min(0.26, rh * 0.6), p.lit if r.get("lit") else p.soft, name="Second measure")
                    p.text(sx + bw + 0.07, m - 0.14, 0.6, 0.28, num_(r["side"], d.get("side_decimals", 1)), 13, p.main, True, an="m")
            yy += rh
        yy += gap


@exhibit("Paths that open like a fan from one start. Known paths are full lines, needed ones are dashed. Yearly rates are worked out.",
         "What growth can earn, or how fast it must grow to reach a goal", "main", {
             "kind": "fan", "start": {"label": "FY26", "value": 100}, "end": "FY31", "years": 5, "unit": "", "paths": [
                 {"name": "Our target", "end": 250, "needed": True, "lit": True}, {"name": "Pace of the last 3 years", "end": 180}, {"name": "Pace of the industry", "end": 140}]})
def fan(p, x, y, w, h, d):
    v0, n = d["start"]["value"], d["years"]
    ps = sorted(d["paths"], key=lambda a: -a["end"])
    hi = max(v0, ps[0]["end"]) * 1.04
    lo = d.get("min", 0)
    rw = d.get("right_w", 2.6)
    x0, x1 = x + 0.95, x + w - rw
    Y = scale(lo, hi, y + h - 0.34, y + 0.12)
    p.rule(x0, Y(lo), x1, Y(lo), p.soft, 1)
    for i in range(n + 1):
        xx = x0 + (x1 - x0) * i / n
        p.rule(xx, Y(lo), xx, Y(lo) + 0.05, p.soft)
    lasty = -9
    dec = d.get("decimals", 0)
    unit = d.get("unit", "")
    for a in reversed(ps):
        c = p.lit if a.get("lit") else p.soft
        pts = [(x0 + (x1 - x0) * i / 24, Y(v0 * (a["end"] / v0) ** (i / 24))) for i in range(25)]
        p.path(pts, c, 3 if a.get("lit") else 2.25, "dash" if a.get("needed") else None, "Growth path")
    for a in ps:
        yy = max(Y(a["end"]) - 0.25, lasty)
        c = p.lit_ink if a.get("lit") else p.main
        p.dot(x1, Y(a["end"]), 0.07, p.lit if a.get("lit") else p.soft, "FFFFFF", 1)
        t = f"**{num_(a['end'], dec)}{unit}**  {a['name']}"
        th = p.high(t, 14, rw - 0.16)
        p.text(x1 + 0.16, yy, rw - 0.16, th, t, 14, c)
        r = rate(v0, a["end"], n)
        t = f"needs {r:.0f}% a year" if a.get("needed") else f"{r:.0f}% a year"
        p.text(x1 + 0.16, yy + th, rw - 0.16, 0.24, t, 13, p.grey, an="m")
        lasty = yy + th + 0.34
        if lasty > y + h + 0.1:
            p.fault("the fan has more path labels than its height allows")
    p.dot(x0, Y(v0), 0.09, p.main, p.main)
    p.text(x, Y(v0) - 0.18, 0.8, 0.36, num_(v0, dec) + unit, 18, p.main, True, "r", "m", True)
    p.text(x0 - 0.6, y + h - 0.26, 1.2, 0.25, d["start"]["label"], 13, p.main, True, "c")
    p.text(x1 - 0.6, y + h - 0.26, 1.2, 0.25, d["end"], 13, p.main, True, "c")


@exhibit("One start, two futures: the sure part grows in full colour, the hoped part is a dashed wedge on top.",
         "Market size, where part of the forecast depends on something not proven", "main", {
             "kind": "fork", "years": 4, "start": {"label": "FY26", "parts": [{"name": "Us", "value": 360, "lit": True}, {"name": "Everyone else", "value": 3120}]},
             "end": {"label": "FY30 forecast", "sure": 5010, "hoped": 8350}, "sure_words": "More units, same parts", "hoped_words": "More units, more parts in each",
             "sure_side": "Sold today", "hoped_side": "Not sold yet"})
def fork(p, x, y, w, h, d):
    parts, e, n = d["start"]["parts"], d["end"], d["years"]
    v0 = sum(a["value"] for a in parts)
    base, bw = y + h - 0.3, d.get("bar_w", 1.15)
    sc = (h - 0.72) / e["hoped"]
    sw = d.get("side_w", 1.35)
    xl, xr = x + d.get("left_w", 1.0) + bw, x + w - sw - bw

    def curve(b):
        return [(xl + (xr - xl) * i / 24, base - v0 * (b / v0) ** (i / 24) * sc) for i in range(25)]
    up, mid = curve(e["hoped"]), curve(e["sure"])
    p.shape(up + mid[::-1], p.tint, name="Hoped wedge")
    p.shape(mid + [(xr, base), (xl, base)], p.pale, name="Sure path")
    p.path(mid, p.main, 2.25)
    p.path(up, p.lit, 2.25, "dash")
    yy = base
    for a in parts:
        hh = a["value"] * sc
        c = p.lit if a.get("lit") else p.soft
        p.box(xl - bw, yy - hh, bw, hh - 0.012, c, name="Start part")
        if hh > 0.42:
            p.text(xl - bw + 0.05, yy - hh, bw - 0.1, hh, a["name"], 13, p.on(c), True, "c", "m")
        else:
            p.text(x, yy - hh / 2 - 0.13, xl - bw - x - 0.08, 0.26, a["name"], 12, p.main, True, "r", "m")
        yy -= hh
    p.text(xl - bw - 0.3, yy - 0.42, bw + 0.6, 0.38, num_(v0), 20, p.main, True, "c", "b", True)
    ys, yh = base - e["sure"] * sc, base - e["hoped"] * sc
    p.box(xr, ys, bw, base - ys, p.main, name="End, sure")
    p.box(xr, yh, bw, ys - yh - 0.02, "FFFFFF", p.lit, 1.5, "dash", "End, hoped")
    p.text(xr, ys, bw, base - ys, num_(e["sure"]), 18, "FFFFFF", True, "c", "m")
    p.text(xr, yh, bw, ys - yh, "+" + num_(e["hoped"] - e["sure"]), 18, p.lit_ink, True, "c", "m")
    p.text(xr - 0.3, yh - 0.42, bw + 0.6, 0.38, num_(e["hoped"]), 20, p.main, True, "c", "b", True)
    p.text(xr + bw + 0.12, ys, sw - 0.12, base - ys, d["sure_side"], 13, p.ink, an="m")
    p.text(xr + bw + 0.12, yh, sw - 0.12, ys - yh, d["hoped_side"], 13, p.lit_ink, an="m")
    mx = xl + (xr - xl) * 0.52
    cw = min(2.6, (xr - xl) * 0.8)
    ym = base - v0 * (e["sure"] / v0) ** 0.5 * sc
    p.text(mx - cw / 2, ym + 0.14, cw, 0.7, [f"**{rate(v0, e['sure'], n):.1f}% a year**", d["sure_words"]], 13, p.main, al="c")
    tx, tw = xl + (xr - xl) * 0.5 - 0.12, min(2.2, xl + (xr - xl) * 0.5 - 0.12 - x)
    yt = base - v0 * (e["hoped"] / v0) ** 0.5 * sc
    p.text(tx - tw, yt - 0.9, tw, 0.9, [f"**{rate(v0, e['hoped'], n):.1f}% a year**", d["hoped_words"]], 13, p.lit_ink, al="r", an="b")
    p.rule(xl - bw, base, xr + bw, base, p.mid, 1)
    p.text(xl - bw - 0.3, base + 0.06, bw + 0.6, 0.25, d["start"]["label"], 13, p.main, True, "c")
    p.text(xr - 0.3, base + 0.06, bw + 0.6, 0.25, e["label"], 13, p.main, True, "c")


@exhibit("Each name runs along a line through the tests. A pass lets the line go on, a fail stops it, an unknown is dashed.",
         "Which company passes the tests that matter, and what is still not known", "main or full", {
             "kind": "tests", "cols": ["Own technology", "Two big customers", "Cash before growth"],
             "rows": [{"name": "Maker X", "marks": ["yes", "yes", "no"], "end": "Fix cash first", "lit": True}, {"name": "Maker Y", "marks": ["yes", "unknown", "yes"], "end": "Ask for orders"}],
             "notes": [["", "", "92 days"], ["", "Not public", ""]]})
def tests(p, x, y, w, h, d):
    cols, rows = d["cols"], d["rows"]
    nw, ew = d.get("name_w", 1.5), d.get("end_w", 1.9)
    x0, x1 = x + nw + 0.1, x + w - ew - 0.15
    cw = (x1 - x0) / len(cols)
    hh = max(p.high(c, 13, cw - 0.2, True) for c in cols) + 0.1
    for j, c in enumerate(cols):
        p.text(x0 + j * cw + 0.1, y, cw - 0.2, hh - 0.08, c, 13, p.main, True, "c", "b")
    rh = (h - hh) / len(rows)
    for i, r in enumerate(rows):
        yy = y + hh + i * rh
        m = yy + rh * (0.4 if d.get("notes") else 0.5)
        if i:
            p.rule(x, yy, x + w, yy, p.line, 0.5)
        c = p.lit if r.get("lit") else p.mid
        p.who(r["name"], x, m - min(0.3, rh / 2 - 0.04), nw - 0.1, min(0.6, rh - 0.08), pt=14)
        px, open_ = x0, True
        for j, k in enumerate(r["marks"]):
            cx = x0 + (j + 0.5) * cw
            p.rule(px, m, cx, m, c if open_ else p.soft, 4.5 if open_ else 1.5, None if open_ else "dash", name="Path")
            px = cx
            if k != "yes":                   # a test that failed or that nobody can answer yet: the way ends here
                open_ = False
        p.rule(px, m, x1, m, c if open_ else p.soft, 4.5 if open_ else 1.5, None if open_ else "dash", head=open_, name="Path")
        for j, k in enumerate(r["marks"]):
            cx = x0 + (j + 0.5) * cw
            if k == "yes":
                p.dot(cx, m, 0.15, "FFFFFF", c, 2.5, name="Pass")
                p.path([(cx - 0.07, m), (cx - 0.015, m + 0.055), (cx + 0.08, m - 0.06)], c, 2, name="Pass mark")
            elif k == "no":
                p.box(cx - 0.05, m - 0.21, 0.1, 0.42, p.ink, name="Fail")
            else:
                p.dot(cx, m, 0.15, "FFFFFF", p.mid, 1.5, "dash", "Not known")
                p.text(cx - 0.15, m - 0.15, 0.3, 0.3, "?", 13, p.mid, True, "c", "m")
            t = (d.get("notes") or [[""] * len(cols)] * len(rows))[i][j]
            if t:
                p.text(cx - cw / 2 + 0.08, m + 0.24, cw - 0.16, yy + rh - m - 0.25, t, 12, p.grey, al="c")
        p.text(x1 + 0.15, yy + 0.04, ew, (m - yy) * 2 - 0.08, r.get("end", ""), 14, p.lit_ink if r.get("lit") else p.ink, bool(r.get("lit")), an="m")


@exhibit("Rules, orders or deals on a line of time, with a line for today. Bars show how long each one lasts.",
         "What changes when, and what is still to come", "main or full", {
             "kind": "timeline", "start": 2020, "end": 2030, "step": 2, "today": 2026.9, "items": [
                 {"from": 2020.3, "to": 2026.2, "text": "First scheme", "note": "Pays 4 to 6% of extra sales"},
                 {"from": 2026.5, "to": 2030, "text": "Second scheme", "note": "Pays more for local parts", "lit": True}]})
def timeline(p, x, y, w, h, d):
    lo, hi = d["start"], d["end"]
    X = scale(lo, hi, x + 0.1, x + w - 0.1)
    rows = d["items"]
    foot = 0.26 if d.get("today") else 0     # the word Today stands under its line, so it never hides a year
    rh = (h - 0.36 - foot) / len(rows)
    for v in ticks(d, lo, hi):
        p.rule(X(v), y + 0.28, X(v), y + h - foot, p.pale)
        p.text(X(v) - 0.4, y, 0.8, 0.22, str(int(v)), 12, p.grey, al="c")
    if d.get("today"):
        p.rule(X(d["today"]), y + 0.28, X(d["today"]), y + h - foot, p.ink, 1.5, name="Today")
    bh = min(0.3, rh * 0.34)
    for i, r in enumerate(rows):
        yy = y + 0.36 + i * rh
        a, b = X(r["from"]), X(min(r.get("to", r["from"]), hi))
        c = p.lit if r.get("lit") else p.mid if r["from"] <= d.get("today", hi) else p.soft
        if b - a < 0.12:
            p.dot(a, yy + bh / 2, bh * 0.42, c, c, name="Event")
            b = a + 0.12
        else:
            p.box(a, yy, b - a, bh, c, name="Period")
        t, note = r["text"], r.get("note", "")
        need = max(p.wide(t, 14, True), 0) + 0.1
        tw = max(need, min(4.6, p.wide(note, 12) + 0.1 if note else 0))
        tx = a if a + tw <= x + w else max(x, x + w - tw)
        nh = p.high(note, 12, tw) if note else 0
        if d.get("today") and tx < X(d["today"]) < tx + max(p.wide(t, 14, True), p.wide(note, 12) if nh < 0.25 else tw):
            p.box(tx, yy + bh + 0.02, tw, 0.27 + nh, "FFFFFF", name="Words back")
        p.text(tx, yy + bh + 0.03, tw, 0.25, t, 14, p.lit_ink if r.get("lit") else p.main, True)
        if note:
            p.text(tx, yy + bh + 0.28, tw, max(nh, rh - bh - 0.3), note, 12, p.ink, check=False)
            if nh > rh - bh - 0.26:
                p.fault(f"timeline note too long: {note[:50]}")
    if d.get("today"):
        p.text(min(max(X(d["today"]) - 0.4, x), x + w - 0.8), y + h - foot + 0.02, 0.8, 0.24, "Today", 12, p.ink, True, "c")


@exhibit("Rows of small marks. One mark is a fixed amount. Outlined marks show what is still missing.",
         "A share or a count that people should feel, such as done against target", "side or main", {
             "kind": "marks", "per": 2, "mark_words": "1 mark = 2 homes", "rows": [{"name": "Done", "value": 32, "of": 60, "lit": True, "note": "53% of the plan"}]})
def marks(p, x, y, w, h, d):
    rows, per = d["rows"], d["per"]
    p.text(x, y, w, 0.24, d["mark_words"], 12, p.grey)
    rh = (h - 0.32) / len(rows)
    nw = d.get("name_w", 0)
    most = max(math.ceil((r.get("of") or r["value"]) / per - 1e-9) for r in rows)
    aw = w - nw
    head = 0 if nw else 0.3
    foot = 0.28 if any(r.get("note") for r in rows) else 0.04
    best = 1
    for c in range(1, most + 1):
        z = min(aw / c, (rh - head - foot - 0.06) / math.ceil(most / c))
        if z > min(aw / best, (rh - head - foot - 0.06) / math.ceil(most / best)):
            best = c
    z = min(aw / best, (rh - head - foot - 0.06) / math.ceil(most / best), 0.42)
    for i, r in enumerate(rows):
        yy = y + 0.32 + i * rh
        c = p.lit if r.get("lit") else p.mid
        if nw:
            p.who(r["name"], x, yy, nw - 0.1, max(z * 1.5, 0.4))
        else:
            p.text(x, yy, w, 0.27, r["name"], 13, p.main, True)
        full, tot = r["value"] / per, math.ceil((r.get("of") or r["value"]) / per - 1e-9)
        for j in range(tot):
            cx, cy = x + nw + (j % best + 0.5) * z, yy + head + (j // best + 0.5) * z
            q = z * 0.39
            if j + 1 <= full + 1e-9:
                p.dot(cx, cy, q, c, c, name="Mark")
            else:
                p.dot(cx, cy, q, "FFFFFF", p.soft, 1, name="Mark to come")
                if full - j > 0.12:                     # a part of a mark
                    f = full - j
                    pts = [(cx, cy)] + [(cx + q * math.sin(2 * math.pi * f * t / 16), cy - q * math.cos(2 * math.pi * f * t / 16)) for t in range(17)]
                    p.shape(pts, c, name="Part of a mark")
        if r.get("note"):
            p.text(x + nw, yy + head + math.ceil(tot / best) * z + 0.03, w - nw, 0.25, r["note"], 13, p.lit_ink if r.get("lit") else p.ink)


@exhibit("A line with gates. Above each gate is what must be true to go on, below it is what stops us.",
         "A decision with tests in order. Use it for the conclusion", "full or main", {
             "kind": "gates", "go": "Go on if", "stop": "Stop if", "steps": [
                 {"name": "Look at the books", "go": "Stock and sales match in all 12 quarters", "stop": "The two still differ by more than 5%"},
                 {"name": "Call the customers", "go": "Three of the five largest will sign for two years", "stop": "The largest plans to make the part itself"}], "end": "Agree the price"})
def gates(p, x, y, w, h, d):
    st = d["steps"]
    hw = 0.95
    ew = d.get("end_w", 1.5)
    cw = (w - hw - ew) / len(st)
    up = max(p.high(s["go"], 14, cw - 0.35) for s in st) + 0.62
    dn = max(p.high(s["stop"], 14, cw - 0.35) for s in st) + 0.62
    if up + dn > h + 0.02:
        p.fault(f"the gates need {up + dn:.2f} in and have {h:.2f}")
    m = y + up + max(0, h - up - dn) / 2
    y, h = m - up, up + dn
    p.rule(x + hw, m, x + w - ew + 0.02, m, p.main, 5, head=False, name="Path")
    p.shape([(x + w - ew, m - 0.16), (x + w - ew + 0.24, m), (x + w - ew, m + 0.16)], p.main, name="Path end")
    p.text(x + w - ew + 0.32, m - 0.45, ew - 0.32, 0.9, d["end"], 15, p.main, True, an="m")
    p.text(x, y, hw - 0.1, up - 0.5, d.get("go", "Go on if"), 14, p.lit_ink, True, an="b")
    p.text(x, m + 0.5, hw - 0.1, dn - 0.5, d.get("stop", "Stop if"), 14, p.grey, True)
    for i, s in enumerate(st):
        cx = x + hw + i * cw
        p.rule(cx + 0.02, y + 0.05, cx + 0.02, m - 0.22, p.lit, 1.5)
        p.rule(cx + 0.02, m + 0.22, cx + 0.02, y + h - 0.05, p.soft, 1.5, "dash")
        p.number(cx + 0.02, m, i + 1, 0.2)
        nw = min(cw - 0.35, p.wide(s["name"], 14, True) + 0.18)
        p.box(cx + 0.3, m - 0.16, nw, 0.32, "FFFFFF", name="Gate name back")
        p.text(cx + 0.38, m - 0.16, cw - 0.5, 0.32, s["name"], 14, p.main, True, an="m")
        p.text(cx + 0.16, y, cw - 0.35, up - 0.5, s["go"], 14, p.ink, an="b")
        p.text(cx + 0.16, m + 0.5, cw - 0.35, dn - 0.5, s["stop"], 14, p.ink)


@exhibit("Native columns, side by side or stacked, with minus values, a lit point, a benchmark line and growth worked out.",
         "A few values over time, or two measures side by side", "side or main", {
             "kind": "columns", "cats": ["FY24", "FY25", "FY26"], "series": [{"name": "Profit", "values": [100, 119, 241]}, {"name": "Cash", "values": [40, -46, -75], "lit": True}],
             "stacked": False, "growth": {"series": 0, "years": 2}, "line": {"name": "", "value": None}, "logos_under": False})
def columns(p, x, y, w, h, d):
    ss, cats = d["series"], d["cats"]
    st = d.get("stacked")
    dec = d.get("decimals", 0 if all(abs(v - round(v)) < 1e-9 for s in ss for v in s["values"]) else 1)
    unit = d.get("unit", "")
    n = len(cats)
    key = len(ss) > 1
    top = y + (0.34 if key else 0.05)
    gr = d.get("growth")
    if gr:
        top += 0.42
    foot = 0.5 if d.get("logos_under") else max(p.high(c, 12, w / n - 0.06) for c in cats) + 0.08
    ph = y + h - foot - top
    if st:
        hi, lo = max(sum(max(0, s["values"][i]) for s in ss) for i in range(n)), 0
    else:
        hi, lo = max(0, max(max(s["values"]) for s in ss)), min(0, min(min(s["values"]) for s in ss))
    ln = d.get("line") or {}
    if ln.get("value") is not None:
        hi = max(hi, ln["value"])
    pad = (hi - lo) * 0.3 / ph
    hi, lo = hi + pad, lo - (pad if lo < 0 else 0)
    greys = [p.soft, p.mid, p.pale, p.main]
    cols, gi = [], 0
    for s in ss:
        if s.get("lit"):
            cols.append(p.lit)
        else:
            cols.append(p.main if len(ss) == 1 and not d.get("lit_points") else greys[gi % 4])
            gi += 1
    rw = d.get("line_w", 0) if ln.get("value") is not None else 0
    gap = d.get("gap", 45)
    ch = p.chart("COLUMN_STACKED" if st else "COLUMN_CLUSTERED", x, top, w - rw, ph, cats, [(s["name"], s["values"]) for s in ss], cols, lo, hi, gap=gap, overlap=100 if st else 0)
    for i in d.get("lit_points", []):
        p.paint_point(ch, 0, i, p.lit)

    def Y(v):
        return top + ph * (1 - (v - lo) / (hi - lo))
    slot = (w - rw) / n
    k = 1 if st else len(ss)
    bw = slot / (k + gap / 100)
    for i in range(n):
        x0 = x + slot * i + (slot - bw * k) / 2
        acc = 0
        for j, s in enumerate(ss):
            v = s["values"][i]
            if st:
                hh = v / (hi - lo) * ph
                if hh > 0.22:
                    p.text(x0, Y(acc + v), bw, hh, num_(v, dec), 12, p.on(cols[j]), True, "c", "m", check=False)
                acc += v
            else:
                yy = Y(v) - 0.27 if v >= 0 else Y(v) + 0.02
                p.text(x0 + j * bw - 0.2, yy, bw + 0.4, 0.25, num_(v, dec) + unit, 13, p.lit_ink if (s.get("lit") or i in d.get("lit_points", [])) else p.main, True, "c", "m")
        if st:
            p.text(x0 - 0.2, Y(acc) - 0.28, bw + 0.4, 0.26, num_(acc, dec) + unit, 14, p.main, True, "c", "m")
        if d.get("logos_under"):
            p.who(cats[i], x + slot * i + 0.08, y + h - foot + 0.08, slot - 0.16, foot - 0.1, "c")
        else:
            p.text(x + slot * i + 0.03, y + h - foot + 0.06, slot - 0.06, foot - 0.06, cats[i], 12, p.ink, al="c")
    if key:
        kx = x
        for s, c in zip(ss, cols):
            p.box(kx, y + 0.05, 0.14, 0.14, c, name="Key")
            tw = p.wide(s["name"], 12) + 0.08
            p.text(kx + 0.2, y, tw, 0.24, s["name"], 12, p.ink, an="m")
            kx += tw + 0.42
        if kx - 0.4 > x + w:
            p.fault("the key of the columns is wider than the exhibit")
    if ln.get("value") is not None:
        p.rule(x, Y(ln["value"]), x + w - rw, Y(ln["value"]), p.ink, 1.25, "dash", name="Benchmark")
        p.text(x + w - rw + 0.06, Y(ln["value"]) - 0.3, rw - 0.06, 0.6, ln["name"], 12, p.ink, True, an="m")
    if gr:
        s = ss[gr["series"]]["values"]
        r = rate(s[0], s[-1], gr["years"])
        yy = top - 0.24
        a, b = x + slot / 2, x + slot * (n - 0.5)
        p.rule(a, yy, b, yy, p.mid, 1.25, head=True, name="Growth")
        t = f"{r:+.0f}% a year"
        tw = p.wide(t, 13, True) + 0.24
        p.box((a + b) / 2 - tw / 2, yy - 0.13, tw, 0.26, "FFFFFF", name="Growth back")
        p.text((a + b) / 2 - tw / 2, yy - 0.13, tw, 0.26, t, 13, p.main, True, "c", "m")


@exhibit("Ranked bars with the main one lit and one benchmark line.", "A plain ranking. Put it on the side, not as the main exhibit", "side", {
    "kind": "bars", "unit": "%", "rows": [{"name": "Us", "value": 12, "lit": True, "note": ""}, {"name": "Rival", "value": 8}], "line": {"name": "Industry 6", "value": 6}})
def bars(p, x, y, w, h, d):
    rows = d["rows"]
    dec = d.get("decimals")
    nw = d.get("name_w", 1.4)
    ln = d.get("line") or {}
    hi = d.get("max") or max([r["value"] for r in rows] + [ln.get("value") or 0])
    vw = d.get("value_w", 0.75)
    X = scale(0, hi, x + nw, x + w - vw)
    y0 = y + (0.28 if ln else 0.02)
    rh = (y + h - y0) / len(rows)
    note = any(r.get("note") for r in rows)
    bh = min(0.36, rh * (0.42 if note else 0.6))
    for i, r in enumerate(rows):
        yy = y0 + i * rh + (rh - bh - (0.26 if note else 0)) / 2
        c = p.lit if r.get("lit") else p.soft
        p.who(r["name"], x, yy - 0.08, nw - 0.12, bh + 0.16, pt=13, bold=bool(r.get("lit")), c=p.main if r.get("lit") else p.ink)
        p.box(X(0), yy, X(r["value"]) - X(0), bh, c, name="Bar")
        p.text(X(r["value"]) + 0.07, yy - 0.02, vw, bh + 0.04, num_(r["value"], dec) + d.get("unit", ""), 14, p.main, True, an="m")
        if r.get("note"):
            p.text(X(0), yy + bh + 0.03, x + w - X(0), 0.24, r["note"], 12, p.grey)
    if ln:
        p.rule(X(ln["value"]), y0 - 0.02, X(ln["value"]), y + h, p.ink, 1.25, "dash", name="Benchmark")
        tw = p.wide(ln["name"], 12, True) + 0.05
        p.text(min(X(ln["value"]) - tw / 2, x + w - tw), y, tw, 0.24, ln["name"], 12, p.ink, True, "c")


@exhibit("A bridge from a start to an end. Each step has a number, and the reason for it stands beside.",
         "Why a value moved, with one cause for each step", "main or full", {
             "kind": "bridge", "unit": "", "start": {"name": "FY25", "value": 100}, "moves": [{"name": "Volume", "value": 30, "why": "Two new customers from June"},
                                                                                             {"name": "Price", "value": -12, "why": "The quarterly reset came late"}], "end": {"name": "FY26", "value": 118}})
def bridge(p, x, y, w, h, d):
    ms = d["moves"]
    end = d["start"]["value"] + sum(m["value"] for m in ms)
    if abs(end - d["end"]["value"]) > 0.6 * 10 ** -d.get("decimals", 0):
        p.fault(f"the bridge does not add up: the steps give {num_(end)}, the end says {num_(d['end']['value'])}")
    why = any(m.get("why") for m in ms)
    ww = d.get("why_w", w * 0.4) if why else 0
    cw = w - ww - (0.3 if why else 0)
    n = len(ms) + 2
    slot = cw / n
    bw = slot * 0.68
    lv, run = [d["start"]["value"]], d["start"]["value"]
    for m in ms:
        run += m["value"]
        lv.append(run)
    names = [d["start"]["name"]] + [m["name"] for m in ms] + [d["end"]["name"]]
    foot = max(p.high(t, 12, slot - 0.06) for t in names) + 0.08
    lo = d.get("base", 0)
    Y = scale(lo, max(lv), y + h - foot, y + 0.3)
    dec = d.get("decimals", 0)
    prev = None
    big = max(range(len(ms)), key=lambda i: abs(ms[i]["value"]))
    for i in range(n):
        xx = x + slot * i + (slot - bw) / 2
        if i in (0, n - 1):
            a, b, c = lo, lv[-1] if i else lv[0], p.main
            t = num_(b, dec) + d.get("unit", "")
        else:
            a, b = lv[i - 1], lv[i]
            c = p.lit if i - 1 == big else p.soft
            t = ("+" if b >= a else "-") + num_(abs(b - a), dec)
        y0, y1 = Y(max(a, b)), Y(min(a, b))
        p.box(xx, y0, bw, max(y1 - y0, 0.02), c, name="Bridge step")
        p.text(xx - 0.25, y0 - 0.28, bw + 0.5, 0.26, t, 14, p.lit_ink if c == p.lit else p.main, True, "c", "m")
        if prev is not None:
            p.rule(prev[0], prev[1], xx, prev[1], p.mid, 0.75, "dot")
        prev = (xx + bw, Y(b))
        p.text(x + slot * i + 0.03, y + h - foot + 0.07, slot - 0.06, foot - 0.07, names[i], 12, p.ink, al="c")
        if why and 0 < i < n - 1:
            p.number(xx + bw / 2, max(y1 + 0.19, y0 + 0.19), i, 0.13, p.mid)
    p.rule(x, y + h - foot, x + cw, y + h - foot, p.mid)
    if lo:
        p.text(x, y - 0.02, 2.6, 0.22, f"The scale starts at {num_(lo)}", 12, p.grey)
    if why:
        rh = h / len(ms)
        wx = x + cw + 0.3
        for i, m in enumerate(ms):
            if i:
                p.rule(wx, y + i * rh, x + w, y + i * rh)
            p.number(wx + 0.14, y + i * rh + 0.26, i + 1, 0.14, p.lit if i == big else p.mid)
            p.text(wx + 0.42, y + i * rh + 0.12, ww - 0.42, rh - 0.16, m["why"], 14)


@exhibit("Bars from a low to a high value on one scale, with a mark for the middle or for us.", "A range of outcomes, a price range, a gap to rivals", "side or main", {
    "kind": "ranges", "min": 0, "max": 100, "step": 25, "unit": "%", "rows": [{"name": "Buyer A leaves", "low": 33, "high": 83, "lit": True}, {"name": "Buyer B leaves", "low": 29, "high": 76}]})
def ranges(p, x, y, w, h, d):
    lo, hi = d["min"], d["max"]
    rows = d["rows"]
    nw = d.get("name_w", 0)
    X = scale(lo, hi, x + nw + 0.02, x + w - 0.05)
    for v in ticks(d, lo, hi):
        p.rule(X(v), y + 0.26, X(v), y + h, p.pale)
        p.text(min(X(v) - 0.4, x + w - 0.75) if nw else min(max(X(v) - 0.4, x - 0.2), x + w - 0.75), y, 0.8, 0.22, num_(v), 12, p.grey, al="c")
    rh = (h - 0.3) / len(rows)
    bh = min(0.32, rh * 0.42)
    if d.get("from_zero"):                   # one end of every bar is zero, such as days ahead or behind
        p.rule(X(0), y + 0.26, X(0), y + h, p.ink, 1.25, name="Zero")
    for i, r in enumerate(rows):
        yy = y + 0.3 + i * rh
        if nw:
            p.who(r["name"], x, yy, nw - 0.1, rh, pt=13)
            by = yy + (rh - bh) / 2
        else:
            p.box(x, yy + 0.02, min(w, p.wide(r["name"], 13, True) + 0.1), 0.26, "FFFFFF", name="Name back")
            p.text(x, yy + 0.02, w, 0.26, r["name"], 13, p.main, True)
            by = yy + 0.33
        if r.get("note"):
            p.text(X(max(r["high"], 0)) + 0.75, by - 0.12, x + w - X(max(r["high"], 0)) - 0.75, bh + 0.24, r["note"], 13, p.ink, an="m")
        c = p.lit if r.get("lit") else p.main
        p.box(X(r["low"]), by, X(r["high"]) - X(r["low"]), bh, c, name="Range")
        for v, al, tx in ((r["low"], "r", X(r["low"]) - 0.77), (r["high"], "l", X(r["high"]) + 0.07)):
            if v == 0 and d.get("from_zero"):
                continue
            p.text(tx, by - 0.02, 0.7, bh + 0.04, num_(v) + d.get("unit", ""), 14, p.main, True, al, "m")


@exhibit("Two to four numbers in a row, each with the words that say what it is compared with.", "Facts that support the main exhibit", "strip", {
    "kind": "numbers", "items": [{"big": "15 to 92 days", "text": "is how far the cash gap grew in two years"}, {"big": "4 times", "text": "the rate of the industry over the same years"}]})
def numbers(p, x, y, w, h, d):
    it = d["items"]
    if h > w * 0.7 or d.get("down"):                        # one under the other in a side column
        rh = h / len(it)
        for i, a in enumerate(it):
            if i:
                p.rule(x, y + i * rh, x + w, y + i * rh)
            p.text(x, y + i * rh + 0.08, w, 0.4, a["big"], 20, p.lit_ink if a.get("lit") else p.main, True, serif=True, an="m")
            p.text(x, y + i * rh + 0.5, w, rh - 0.54, a["text"], 14)
        return
    cw = w / len(it)
    for i, a in enumerate(it):
        xx = x + i * cw + (0.16 if i else 0)
        if i:
            p.rule(x + i * cw, y + 0.04, x + i * cw, y + h - 0.02)
        p.text(xx, y, cw - 0.28, 0.36, a["big"], 18, p.lit_ink if a.get("lit") else p.main, True, serif=True, an="m")
        p.text(xx, y + 0.38, cw - 0.28, h - 0.38, a["text"], d.get("pt", 13))


@exhibit("Short reasons, each with a company, an icon or a number in front.", "Why the main exhibit looks like it does", "side", {
    "kind": "reasons", "items": [{"name": "Buyer A", "text": "It already makes this part for its own use"}, {"icon": "factory", "text": "The new plant opens in March 2027"}], "note": ""})
def reasons(p, x, y, w, h, d):
    it = d["items"]
    note = d.get("note", "")
    nh = p.high(note, 12, w) + 0.1 if note else 0
    fw = d.get("front_w", max([0] + [min(1.4, p.wide(a["name"], 13, True) + 0.15) for a in it if a.get("name")] + [0.55 if a.get("icon") else 0.42 for a in it]))
    need = [max(p.high(a["text"], 14, w - fw), 0.3) for a in it]
    gap = (h - nh - sum(need)) / len(it)
    if gap < 0.06:
        p.fault(f"the reasons need {sum(need) + 0.1 * len(it) + nh:.2f} in and have {h:.2f}")
    gap = min(gap, 0.5)
    yy = y + 0.04
    for i, a in enumerate(it):
        if i:
            p.rule(x, yy - gap / 2, x + w, yy - gap / 2)
        if a.get("name"):
            p.who(a["name"], x, yy, fw - 0.12, need[i] if not p.logos.get(a["name"]) else max(need[i], 0.36), pt=13)
        elif a.get("icon"):
            p.icon(a["icon"], x, yy + need[i] / 2 - 0.18, 0.36, p.lit if a.get("lit") else p.main)
        else:
            p.number(x + 0.15, yy + 0.14, i + 1, 0.14, p.lit if a.get("lit") else p.main)
        p.text(x + fw, yy, w - fw, need[i], a["text"], 14, an="m")
        yy += need[i] + gap
    if note:
        p.text(x, y + h - nh + 0.08, w, nh - 0.06, note, 12, p.grey)


@exhibit("The steps of a chain from left to right. The line grows with the value at each step, and rows of facts stand under it.",
         "Where a firm sits in a chain and who keeps the money", "full or main", {
             "kind": "chain", "steps": [{"name": "Chips and screens", "icon": "cpu", "value": 60}, {"name": "Parts", "icon": "circuit-board", "value": 25}, {"name": "Assembly", "icon": "factory", "value": 15, "lit": True}],
             "unit": "%", "value_words": "Share of the price", "rows": [{"head": "Made in India", "cells": ["No", "A few parts", "Yes"]}]})
def chain(p, x, y, w, h, d):
    st, rows = d["steps"], d.get("rows", [])
    hw = d.get("head_w", 1.45) if rows or d.get("value_words") else 0
    cw = (w - hw) / len(st)
    rhs = [max(p.high(c, 13, cw - 0.25) for c in r["cells"]) + 0.2 for r in rows]
    band = h - sum(rhs) - 0.1
    vals = [s.get("value") for s in st]
    has = all(v is not None for v in vals)
    top = y + 0.32
    ph = band - 0.4 - (0.3 if has else 0)
    m = top + ph / 2
    if has:
        mx = max(vals)
        hs = [max(0.07, v / mx * ph) for v in vals]
        for i, s in enumerate(st):
            x0 = x + hw + i * cw
            c = p.lit if s.get("lit") else p.soft if i % 2 else p.mid
            p.box(x0, m - hs[i] / 2, cw * 0.72, hs[i], c, name="Chain step")
            if i + 1 < len(st):
                p.ribbon(x0 + cw * 0.72, m - hs[i] / 2, m + hs[i] / 2, x0 + cw, m - hs[i + 1] / 2, m + hs[i + 1] / 2, p.pale, "Chain link")
            big = hs[i] > 0.75
            t = num_(s["value"]) + d.get("unit", "")
            if big:
                p.text(x0, m - 0.25, cw * 0.72, 0.5, t, 22, p.on(c), True, "c", "m", True)
            else:
                p.text(x0, m + hs[i] / 2 + 0.03, cw * 0.72, 0.36, t, 18, p.lit_ink if s.get("lit") else p.main, True, "c", "m", True)
            p.text(x0, y, cw - 0.1, 0.27, s["name"], 14, p.lit_ink if s.get("lit") else p.main, True)
        if d.get("value_words"):
            p.text(x, m - 0.5, hw - 0.15, 1.0, d["value_words"], 13, p.grey, an="m")
    else:
        p.rule(x + hw + cw * 0.36, m, x + w - cw * 0.64, m, p.soft, 4)
        for i, s in enumerate(st):
            cx = x + hw + i * cw + cw * 0.36
            c = p.lit if s.get("lit") else p.main
            p.dot(cx, m, 0.38, "FFFFFF", c, 2.25)
            if s.get("icon"):
                p.icon(s["icon"], cx - 0.2, m - 0.2, 0.4, c)
            p.text(x + hw + i * cw, y, cw * 0.72, 0.27, s["name"], 14, p.lit_ink if s.get("lit") else p.main, True, "c")
    yy = y + band + 0.1
    for r, rh in zip(rows, rhs):
        p.rule(x, yy, x + w, yy)
        p.text(x, yy + 0.09, hw - 0.12, rh - 0.12, r["head"], 13, p.main, True)
        for i, c in enumerate(r["cells"]):
            p.text(x + hw + i * cw, yy + 0.09, cw - 0.2, rh - 0.1, c, 13, p.lit_ink if st[i].get("lit") else p.ink, bool(st[i].get("lit")))
        yy += rh


@exhibit("Two stacked columns joined by bands, with the change of each part worked out on the right.", "How a mix moved between two dates, and which part made the growth", "main", {
    "kind": "mix_shift", "a": "FY21", "b": "FY26", "unit": "", "parts": [{"name": "Exports", "a": 20, "b": 200, "lit": True}, {"name": "Home market", "a": 180, "b": 250}], "change": "times"})
def mix_shift(p, x, y, w, h, d):
    ps = d["parts"]
    ta, tb = sum(q["a"] for q in ps), sum(q["b"] for q in ps)
    sc = (h - 0.68) / max(ta, tb)
    base = y + h - 0.3
    lw, rw, bw = d.get("name_w", 1.5), d.get("right_w", 1.7), d.get("bar_w", 1.15)
    xa, xb = x + lw, x + w - rw - bw
    ya = yb = base
    dec = d.get("decimals", 0)
    last = 99
    for i, q in enumerate(ps):
        ha, hb = q["a"] * sc, q["b"] * sc
        c = p.lit if q.get("lit") else (p.soft, p.mid, p.main)[i % 3]
        p.ribbon(xa + bw, ya - ha, ya, xb, yb - hb, yb, p.tint if q.get("lit") else p.pale)
        p.box(xa, ya - ha, bw, ha - 0.012, c, name="Part before")
        p.box(xb, yb - hb, bw, hb - 0.012, c, name="Part after")
        ly = min(ya - ha / 2, last - 0.27)
        p.text(x, ly - 0.24, lw - 0.62 if ha <= 0.24 else lw - 0.12, 0.48, q["name"], 13, p.lit_ink if q.get("lit") else p.ink, bool(q.get("lit")), "r" if False else "l", "m")
        if ha > 0.24:
            p.text(xa, ya - ha, bw, ha, num_(q["a"], dec), 14, p.on(c), True, "c", "m")
        else:
            p.text(xa - 0.6, ly - 0.13, 0.52, 0.26, num_(q["a"], dec), 13, p.main, True, "r", "m")
        last = ly
        if hb > 0.24:
            p.text(xb, yb - hb, bw, hb, num_(q["b"], dec), 14, p.on(c), True, "c", "m")
        ch = f"{q['b'] / q['a']:.1f} times" if d.get("change", "times") == "times" else f"{(q['b'] / q['a'] - 1) * 100:+.0f}%"
        p.text(xb + bw + 0.14, yb - hb / 2 - 0.2, rw - 0.14, 0.4, ch, 16 if q.get("lit") else 14, p.lit_ink if q.get("lit") else p.main, True, an="m")
        ya, yb = ya - ha, yb - hb
    for xx, t, yy, n in ((xa, ta, ya, d["a"]), (xb, tb, yb, d["b"])):
        p.text(xx - 0.3, yy - 0.38, bw + 0.6, 0.34, num_(t, dec) + d.get("unit", ""), 18, p.main, True, "c", "m", True)
        p.text(xx - 0.3, base + 0.05, bw + 0.6, 0.25, n, 13, p.main, True, "c")
    p.rule(xa, base, xb + bw, base, p.mid, 1)


@exhibit("A small table with one lit column or row. Numbers sit on the right, words on the left.", "Side facts that need exact values. Never the only exhibit", "side or main", {
    "kind": "table", "cols": ["", "Maker X", "Maker Y"], "widths": [2, 1, 1], "rows": [["Sales, million", "4,890", "363"]], "lit_col": 1})
def table(p, x, y, w, h, d):
    cols, rows = d["cols"], d["rows"]
    ws = d.get("widths") or [1] * len(cols)
    ws = [w * v / sum(ws) for v in ws]
    xs = [x + sum(ws[:i]) for i in range(len(ws))]
    pt = d.get("pt", 13)

    def is_num(j):
        return j > 0 and all(any(c.isdigit() for c in str(r[j])) and len(str(r[j])) < 14 for r in rows if str(r[j]).strip())
    hh = max(p.high(c, pt, ws[j] - 0.12, True) for j, c in enumerate(cols)) + 0.12
    need = [max(p.high(str(c), pt, ws[j] - 0.12) for j, c in enumerate(r)) + 0.14 for r in rows]
    spare = h - hh - sum(need)
    if spare < -0.03:
        p.fault(f"the table needs {hh + sum(need):.2f} in and has {h:.2f}")
    add = min(0.22, max(0, spare / len(rows)))
    lc = d.get("lit_col")
    if lc is not None:
        p.box(xs[lc], y, ws[lc], hh + sum(need) + add * len(rows), p.tint if d.get("strong") else "F1F5F8", name="Lit column")
    for j, c in enumerate(cols):
        al = "r" if is_num(j) else "l"
        p.text(xs[j] + 0.06, y, ws[j] - 0.12, hh - 0.08, c, pt, p.main, True, al, "b")
    yy = y + hh
    for i, r in enumerate(rows):
        rh = need[i] + add
        p.rule(x, yy, x + w, yy, p.mid if i == 0 else p.line)
        for j, c in enumerate(r):
            lit = j == lc or i == d.get("lit_row")
            p.text(xs[j] + 0.06, yy, ws[j] - 0.12, rh, str(c), pt, p.main if j == 0 or lit else p.ink, lit or j == 0, "r" if is_num(j) else "l", "m")
        yy += rh


@exhibit("One bar that is the whole, cut into its parts, with the small parts named on lines.", "What one price, one budget or one rupee is made of", "main or strip", {
    "kind": "whole", "unit": "%", "parts": [{"name": "Imported parts", "value": 77}, {"name": "Made in India", "value": 23, "lit": True, "note": "Mostly assembly"}]})
def whole(p, x, y, w, h, d):
    ps = d["parts"]
    tot = sum(q["value"] for q in ps)
    dec = d.get("decimals", 0)
    bh = min(0.95, h * 0.4)
    by = y + 0.62
    xx = x
    ends = x - 9
    for i, q in enumerate(ps):
        ww = q["value"] / tot * w
        c = p.lit if q.get("lit") else (p.mid, p.soft, p.pale)[i % 3]
        p.box(xx, by, ww - 0.015, bh, c, name="Part")
        t = num_(q["value"], dec) + d.get("unit", "")
        if p.wide(t, 20, True, True) < ww - 0.1:
            p.text(xx, by, ww, bh, t, 20, p.on(c), True, "c", "m", True)
        else:
            p.text(xx - 0.2, by + bh + 0.03, ww + 0.4, 0.24, t, 12, p.main, True, "c")
        nw = max(ww - 0.1, min(1.5, p.wide(q["name"], 13, True) + 0.08))
        nx = max(xx, ends + 0.15)
        nx = min(nx, x + w - nw)
        lift = 0 if ww > p.wide(q["name"], 13, True) else 0.0
        nh = p.high(q["name"], 13, nw, True)
        p.text(nx, by - 0.08 - nh - lift, nw, nh, q["name"], 13, p.lit_ink if q.get("lit") else p.main, True, an="b")
        if nx < ends:
            p.fault(f"names of the parts run into each other: {q['name']}")
        ends = nx + min(nw, p.wide(q["name"], 13, True))
        if q.get("note"):
            p.text(xx, by + bh + (0.08 if p.wide(t, 20, True, True) < ww - 0.1 else 0.3), max(ww - 0.15, 1.0), y + h - by - bh - 0.08, q["note"], 13)
        xx += ww


def main():
    a = sys.argv[1:]
    if a[:1] == ["show"]:
        if len(a) < 2 or a[1] not in KINDS:
            raise SystemExit("STOP: kinds are " + ", ".join(KINDS))
        print(json.dumps(KINDS[a[1]]["example"], indent=1))
        return
    for n, k in KINDS.items():
        print(f"{n:<11}{k['what']}\n{'':<11}Use for: {k['when']}. Fits: {k['size']}.")


if __name__ == "__main__":
    main()
