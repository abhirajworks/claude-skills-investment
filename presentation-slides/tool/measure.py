#!/usr/bin/env python3
"""Measures the anatomy of one PDF page. Every number is in points on a slide scaled to 960 wide (13.33 inch)."""
import collections
import re

import fitz
import numpy as np

SRC = re.compile(r"^\s*(source|sources|note|notes|\*|\(\d\))\b", re.I)
fitz.TOOLS.mupdf_display_errors(False)


def family(name):
    n = name.split("+")[-1]
    n = re.sub(r"[-,](Bold|Italic|BoldItalic|Regular|Light|Semibold|SemiBold|Medium|Black|Oblique|BoldOblique|LightItalic|It|BoldMT|ItalicMT|MT|Roman|Book).*$", "", n)
    return re.sub(r"(PSMT|PS|MT)$", "", n)[:24]


def gutter(cols, lo, hi):
    """Widest empty vertical band inside the content width. cols is a bool occupancy array."""
    best = (0, None)
    i = lo
    n = hi
    while i < n:
        if not cols[i]:
            j = i
            while j < n and not cols[j]:
                j += 1
            if j - i > best[0]:
                best = (j - i, (i + j) / 2)
            i = j
        else:
            i += 1
    return best


def pixels(p, k):
    z = 480 / p.rect.width
    px = p.get_pixmap(matrix=fitz.Matrix(z, z), colorspace=fitz.csRGB, alpha=False)
    a = np.frombuffer(px.samples, dtype=np.uint8).reshape(px.height, px.stride)[:, :px.width * 3].reshape(px.height, px.width, 3).astype(np.int16)
    g = a.mean(2)
    ink = g < 232
    H, W = ink.shape
    s = 960 / W
    # ignore the 10000-style site stamp strip of 10X EBITDA at the very top of scanned pages
    ys, xs = np.where(ink)
    m = {}
    if len(xs):
        m.update(left=float(np.percentile(xs, 0.3) * s), right=float((W - np.percentile(xs, 99.7)) * s), top=float(np.percentile(ys, 0.3) * s), bottom=float((H - np.percentile(ys, 99.7)) * s))
    m["ink"] = float(ink.mean())
    m["colour"] = float(((a.max(2) - a.min(2)) > 45).mean())
    rows = ink.mean(1)
    rule_y = [float(y * s) for y in range(H) if rows[y] > 0.55 and (y == 0 or rows[y - 1] < 0.55) and (y + 3 >= H or rows[min(H - 1, y + 3)] < 0.55)]
    m["px_rules"] = rule_y[:8]
    lo, hi = int(W * 0.2), int(W * 0.8)
    occ = ink[int(H * 0.2):int(H * 0.88)].mean(0) > 0.012
    w, c = gutter(occ, lo, hi)
    m["gutter_w"] = float(w * s)
    m["split"] = float(c / W) if c else None
    return m


def page(p, i):
    r = p.rect
    if r.width <= r.height * 1.15:
        return None
    k = 960 / r.width
    H = r.height * k
    m = dict(page=i, h=round(H, 1))
    m.update(pixels(p, k))
    d = p.get_text("dict")
    spans = []
    for b in d["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                t = s["text"].strip()
                if t:
                    spans.append((s["size"] * k, s["font"], s["flags"], t, [v * k for v in s["bbox"]], s["color"]))
    words = sum(len(x[3].split()) for x in spans)
    m["words"] = words
    m["vector"] = words >= 15
    m["lines"] = sum(len(b.get("lines", [])) for b in d["blocks"])
    szc = collections.Counter()
    for x in spans:
        szc[round(x[0])] += len(x[3])
    m["n_sizes"] = len([k_ for k_, v in szc.items() if v >= 8])
    m["draws"] = len(p.get_drawings())
    if not m["vector"]:
        return m
    chars = sum(len(x[3]) for x in spans)
    top = [x for x in spans if x[4][1] < H * 0.2 and len(x[3]) >= 3]
    if top:
        ts = max(x[0] for x in top)
        tt = [x for x in top if x[0] >= ts * 0.9]
        m["title_size"] = round(ts, 1)
        m["title_font"] = family(tt[0][1])
        m["title_bold"] = bool(tt[0][2] & 16) or "bold" in tt[0][1].lower()
        m["title_left"] = round(min(x[4][0] for x in tt), 1)
        m["title_top"] = round(min(x[4][1] for x in tt), 1)
        m["title_bottom"] = round(max(x[4][3] for x in tt), 1)
        m["title_lines"] = len({round(x[4][1] / 4) for x in tt})
        m["title_words"] = sum(len(x[3].split()) for x in tt)
        m["title_colour"] = f"{tt[0][5]:06X}"
    else:
        ts = 0
    body = [x for x in spans if x[0] < ts * 0.9 or not ts]
    wts = collections.Counter()
    for x in body:
        wts[round(x[0] * 2) / 2] += len(x[3])
    if wts:
        arr = sorted(wts.items())
        tot = sum(v for _, v in arr)
        c = 0
        q = {}
        for sz, v in arr:
            c += v
            for name, f in (("body_p25", .25), ("body_p50", .5), ("body_p75", .75)):
                if name not in q and c >= tot * f:
                    q[name] = sz
        m.update(q)
    m["max_size"] = round(max(x[0] for x in spans), 1)
    fam = collections.Counter()
    for x in spans:
        fam[family(x[1])] += len(x[3])
    m["fonts"] = fam.most_common(3)
    m["bold_share"] = round(sum(len(x[3]) for x in spans if (x[2] & 16) or "bold" in x[1].lower()) / chars, 3)
    m["italic_share"] = round(sum(len(x[3]) for x in spans if (x[2] & 2) or "italic" in x[1].lower() or "oblique" in x[1].lower()) / chars, 3)
    nums = [x for x in spans if re.fullmatch(r"[~<>+\-$€£₹]?[\d.,]+\s?[%xXMBKk+]*", x[3]) and x[0] >= (m.get("body_p50", 10) * 1.5)]
    m["big_numbers"] = len(nums)
    if nums:
        m["big_number_size"] = round(float(np.median([x[0] for x in nums])), 1)
        m["big_number_bold"] = sum(1 for x in nums if (x[2] & 16) or "bold" in x[1].lower()) / len(nums)
    srcs = [x for x in spans if SRC.match(x[3]) and x[4][1] > H * 0.72]
    m["has_source"] = bool(srcs)
    if srcs:
        m["source_size"] = round(srcs[0][0], 1)
        m["source_y_from_bottom"] = round(H - srcs[0][4][3], 1)
        m["source_italic"] = bool((srcs[0][2] & 2) or "italic" in srcs[0][1].lower())
    hr, vr = [], []
    fills = set()
    n_shapes = 0
    for dr in p.get_drawings():
        q = dr["rect"]
        w, h = q.width * k, q.height * k
        if w > 930 and h > H * .9:
            continue
        n_shapes += 1
        col = dr.get("fill") or dr.get("color")
        if dr.get("fill"):
            fills.add(tuple(round(c, 1) for c in dr["fill"]))
        th = max(dr.get("width") or 0, 0) * k
        if h <= 2.5 and w >= 120:
            hr.append((round(q.y0 * k, 1), round(w, 1), round(max(h, th), 2)))
        if w <= 2.5 and h >= 70:
            vr.append((round(q.x0 * k, 1), round(h, 1), round(max(w, th), 2)))
    m["shapes"] = n_shapes
    m["fills"] = len(fills)
    m["hrules"] = sorted(hr)[:8]
    m["vrules"] = sorted(vr)[:6]
    if "title_bottom" in m:
        below = [x for x in hr if x[0] >= m["title_bottom"] - 4 and x[0] <= m["title_bottom"] + 30 and x[1] > 400]
        m["title_rule"] = bool(below)
        if below:
            m["title_rule_gap"] = round(below[0][0] - m["title_bottom"], 1)
            m["title_rule_w"] = below[0][2]
    foot = [x for x in hr if x[0] > H * 0.85 and x[1] > 400]
    m["foot_rule"] = bool(foot)
    return m


