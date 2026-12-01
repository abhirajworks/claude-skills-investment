"""Helpers for family F5 (diagrams, flows, org charts): rounded boxes, rich text, block arrows, arcs, icons.

All coordinates are chart points in the chart box. Native shapes only (custGeom paths and calibrated text boxes).
"""
import math

import common as C

KAP = 0.5523


def P(job, pts, fill=None, line=None, lw=0.75, dash='solid', key='shape', closed=True):
    """polygon or polyline with optional fill and outline."""
    pn = dict(color=line, width_pt=lw, dash=dash) if line else None
    return C.path(job, [dict(pts=[list(p) for p in pts], closed=closed)], fill, pn, key, kind='fill' if fill else 'line')


def rr_path(x, y, w, h, r):
    r = max(0.0, min(r, w / 2, h / 2))
    if r <= 0.01:
        return dict(pts=[[x, y], [x + w, y], [x + w, y + h], [x, y + h]], closed=True)
    k = KAP * r
    pts, ty = [], []

    def add(p, t):
        pts.append(list(p)); ty.append(t)
    add((x + r, y), 0)
    add((x + w - r, y), 1)
    for p in ((x + w - r + k, y), (x + w, y + r - k), (x + w, y + r)):
        add(p, 3)
    add((x + w, y + h - r), 1)
    for p in ((x + w, y + h - r + k), (x + w - r + k, y + h), (x + w - r, y + h)):
        add(p, 3)
    add((x + r, y + h), 1)
    for p in ((x + r - k, y + h), (x, y + h - r + k), (x, y + h - r)):
        add(p, 3)
    add((x, y + r), 1)
    for p in ((x, y + r - k), (x + r - k, y), (x + r, y)):
        add(p, 3)
    return dict(pts=pts, types=ty, closed=True)


def rbox(job, r, fill, line=None, rad=5.0, lw=0.75, dash='solid', key='box'):
    """rounded (rad > 0) or square box, fill and/or outline, never a shadow."""
    x, y, w, h = r
    if w <= 0.1 or h <= 0.1:
        return None
    pn = dict(color=line, width_pt=lw, dash=dash) if line else None
    if rad <= 0 and not pn:
        return C.rect(job, r, fill, key, kind='fill')
    return C.path(job, [rr_path(x, y, w, h, rad)], fill, pn, key, kind='fill' if fill else 'line')


def line(job, pts, color, lw=0.75, dash='solid', key='ln'):
    return C.line(job, pts, dict(color=color, width_pt=lw, dash=dash), key)


def head(job, tip, frm, color, hl=6.0, hw=4.0, key='head'):
    """filled triangle arrow head at tip, pointing away from frm."""
    (x1, y1), (x0, y0) = tip, frm
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    bx, by = x1 - ux * hl, y1 - uy * hl
    P(job, [(x1, y1), (bx - uy * hw, by + ux * hw), (bx + uy * hw, by - ux * hw)], fill=color, key=key)
    return bx, by


def arrow(job, a, b, color, lw=1.0, hl=6.0, hw=3.5, both=False, dash='solid', key='arrow'):
    """thin line arrow from a to b (head at b; at both ends when both)."""
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    s = (x0 + ux * hl * 0.8, y0 + uy * hl * 0.8) if both else (x0, y0)
    e = (x1 - ux * hl * 0.8, y1 - uy * hl * 0.8)
    line(job, [s, e], color, lw, dash, key)
    head(job, b, a, color, hl, hw, key)
    if both:
        head(job, a, b, color, hl, hw, key)


def elbow_arrow(job, pts, color, lw=1.0, hl=6.0, hw=3.5, key='elbow'):
    """polyline with a head at the last point."""
    pts = [tuple(p) for p in pts]
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    L = math.hypot(x1 - x0, y1 - y0) or 1
    e = (x1 - (x1 - x0) / L * hl * 0.8, y1 - (y1 - y0) / L * hl * 0.8)
    line(job, pts[:-1] + [e], color, lw, key=key)
    head(job, pts[-1], pts[-2], color, hl, hw, key)


def block_arrow(job, a, b, color, shaft=4.0, hw=6.5, hl=7.0, both=False, key='barrow'):
    """filled block arrow (one polygon) from a to b; heads at b (and a when both)."""
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    hl = min(hl, L / (2.2 if both else 1.2))
    s2 = shaft / 2
    pa = [(x0 + nx * s2, y0 + ny * s2), (x0 - nx * s2, y0 - ny * s2)]
    if both:
        bx, by = x0 + ux * hl, y0 + uy * hl
        pa = [(x0, y0), (bx - nx * hw, by - ny * hw), (bx - nx * s2, by - ny * s2)]
        pa_top = [(bx + nx * hw, by + ny * hw), (bx + nx * s2, by + ny * s2)]   # reversed: shaft, then head
    ex, ey = x1 - ux * hl, y1 - uy * hl
    right = [(ex - nx * s2, ey - ny * s2), (ex - nx * hw, ey - ny * hw), (x1, y1), (ex + nx * hw, ey + ny * hw),
             (ex + nx * s2, ey + ny * s2)]
    if both:
        pts = pa + right + list(reversed(pa_top))
    else:
        pts = [pa[1]] + right + [pa[0]]
    P(job, pts, fill=color, key=key)


def arc_pts(cx, cy, r, a0, a1, n=24):
    """points on a circle, angles in degrees (0 = east, 90 = south, as screen y grows down)."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


def arc_arrow(job, cx, cy, r, a0, a1, color, thick=4.0, hw=6.0, hl=7.0, key='arc'):
    """thick curved block arrow along a circle from angle a0 to a1 (head at a1)."""
    sgn = 1 if a1 > a0 else -1
    span = abs(a1 - a0)
    hdeg = math.degrees(hl / r) * sgn
    a_end = a1 - hdeg
    outer = arc_pts(cx, cy, r + thick / 2, a0, a_end)
    inner = arc_pts(cx, cy, r - thick / 2, a_end, a0)
    ang = math.radians(a_end)
    tipa = math.radians(a1)
    po = (cx + (r + hw) * math.cos(ang), cy + (r + hw) * math.sin(ang))
    pi = (cx + (r - hw) * math.cos(ang), cy + (r - hw) * math.sin(ang))
    tip = (cx + r * math.cos(tipa), cy + r * math.sin(tipa))
    P(job, outer + [po, tip, pi] + inner, fill=color, key=key)
    return span


def ring_sector(cx, cy, r0, r1, a0, a1, n=36):
    return arc_pts(cx, cy, r1, a0, a1, n) + arc_pts(cx, cy, r0, a1, a0, n)


# ----------------------------------------------------------------------------------------------------- rich text
def runs_from_marks(s, base, alt):
    """'plain *accent* plain' -> [(text, style)]: text between stars takes the alt style."""
    out = []
    for k, part in enumerate(s.split('*')):
        if part:
            out.append((part, alt if k % 2 else base))
    return out


def rich_wrap(runs, width):
    """greedy wrap of styled runs to width pt -> lines, each a list of (word, style)."""
    words = []                     # (word, style, glue to the previous word)
    prev_open = False              # previous run ended without a space
    for t, sty in runs:
        parts = t.split()
        for k, w in enumerate(parts):
            glue = bool(k == 0 and words and prev_open and t[:1] != ' ')
            words.append((w, sty, glue))
        if parts:
            prev_open = t[-1:] != ' '
    lines, cur, cw = [], [], 0.0
    for w, sty, glue in words:
        ww = C.text_width(w, sty)
        sp = 0.0 if (glue and cur) else (C.text_width(' ', sty) if cur else 0.0)
        if cur and cw + sp + ww > width and not glue:
            lines.append(cur); cur, cw = [], 0.0; sp = 0.0
        cur.append((w, sty, glue and bool(cur)))
        cw += sp + ww
    if cur:
        lines.append(cur)
    return lines


def _line_pieces(ln):
    """merge words of one line into same-style pieces: [(text, style)] with spaces kept."""
    pieces = []
    for k, (w, sty, glue) in enumerate(ln):
        sep = '' if (k == 0 or glue) else ' '
        if pieces and pieces[-1][1] is sty:
            pieces[-1][0] += sep + w
        else:
            if sep and pieces:
                pieces[-1][0] += ' '
            pieces.append([w, sty])
    return pieces


def _adv(t, s):
    """drawn advance of a run: GDI+ width, bold runs a little narrower as PowerPoint draws them."""
    return C.text_width(t, s)


def _space(s):
    """width of one word space as drawn between two runs (narrower than the GDI+ trailing-space advance)."""
    return max(0.0, C.text_width('n n', s) - C.text_width('nn', s))


def line_width(ln):
    return sum(C.text_width(t, s) for t, s in _line_pieces(ln))


def rich_draw(job, lines, x, y, align='c', valign='middle', pitch=None, key='rt'):
    """draw wrapped rich lines. x: left / centre / right per align. y: block middle, top or first baseline."""
    if not lines:
        return 0.0
    s0 = lines[0][0][1]
    p = pitch or max(C.line_pitch(w[1]) for ln in lines for w in ln)
    n = len(lines)
    vk = C.VK.get(s0.face.upper(), 0.35) * s0.size
    if valign == 'middle':
        b0 = y + vk - (n - 1) * p / 2
    elif valign == 'top':
        b0 = y + C.metrics(s0)[1]
    elif valign == 'bottom':
        b0 = y - (n - 1) * p
    else:
        b0 = y
    for i, ln in enumerate(lines):
        pcs = _line_pieces(ln)
        wd = sum(_adv(t.rstrip(), s) + (_space(s) if t.endswith(' ') else 0.0) for t, s in pcs)
        px = x if align == 'l' else (x - wd / 2 if align == 'c' else x - wd)
        for j, (t, s) in enumerate(pcs):
            C.text(job, t.rstrip(), px, b0 + i * p, s, align='l', valign='baseline', key=key)
            sp = _space(s) if t.endswith(' ') else 0.0
            nxt = pcs[j + 1][1] if j + 1 < len(pcs) else None
            px += _adv(t.rstrip(), s) + sp
    return n * p


def rich(job, s, x, y, width, base, alt=None, align='c', valign='middle', pitch=None, key='rt'):
    """wrap and draw a marked string; returns (n_lines, height)."""
    runs = runs_from_marks(s, base, alt or base) if isinstance(s, str) else s
    lines = rich_wrap(runs, width)
    h = rich_draw(job, lines, x, y, align, valign, pitch, key)
    return len(lines), h


def rich_height(s, width, base, alt=None, pitch=None):
    runs = runs_from_marks(s, base, alt or base) if isinstance(s, str) else s
    lines = rich_wrap(runs, width)
    if not lines:
        return 0.0
    p = pitch or max(C.line_pitch(w[1]) for ln in lines for w in ln)
    return len(lines) * p


def wrap_lines(s, sty, width):
    out = []
    for para in str(s).split('\n'):
        out += C.wrap(para, sty, width) or ['']
    return out


def bullets(job, items, x, y, width, sty, bullet_sty=None, gap=1.5, indent=8.0, key='bul', alt=None, pitch=None):
    """bullet list, top-left at (x, y top). items: marked strings. returns the height used."""
    bs = bullet_sty or sty
    p = pitch or C.line_pitch(sty)
    cy = y
    for it in items:
        runs = runs_from_marks(it, sty, alt or sty)
        lines = rich_wrap(runs, width - indent)
        b0 = cy + C.metrics(sty)[1]
        C.text(job, u'•', x, b0, bs, align='l', valign='baseline', key=key)
        rich_draw(job, lines, x + indent, b0, 'l', 'baseline', p, key)
        cy += len(lines) * p + gap
    return cy - y


def bullets_height(items, width, sty, gap=1.5, indent=8.0, alt=None, pitch=None):
    p = pitch or C.line_pitch(sty)
    return sum(len(rich_wrap(runs_from_marks(it, sty, alt or sty), width - indent)) * p + gap for it in items)


# ----------------------------------------------------------------------------------------------------- icons
def icon(job, kind, cx, cy, s, color, bg='FFFFFF', key='icon'):
    """simple generic line-art icons drawn with shapes (no pictures). s = icon size in pt."""
    h = s / 2
    lw = max(0.75, s / 14)
    if kind == 'megaphone':
        P(job, [(cx - h * 0.8, cy - h * 0.25), (cx + h * 0.5, cy - h * 0.8), (cx + h * 0.5, cy + h * 0.6),
                (cx - h * 0.8, cy + h * 0.15)], fill=color, key=key)
        rbox(job, (cx + h * 0.5, cy - h * 0.85, h * 0.25, h * 1.55), None, color, 1, lw, key=key)
        line(job, [(cx - h * 0.5, cy + h * 0.2), (cx - h * 0.2, cy + h * 0.95), (cx + h * 0.05, cy + h * 0.95),
                   (cx - h * 0.15, cy + h * 0.35)], color, lw, key=key)
    elif kind == 'person':
        C.oval(job, (cx - h * 0.38, cy - h * 0.95, h * 0.76, h * 0.76), color, key)
        P(job, [(cx - h * 0.85, cy + h * 0.95)] + arc_pts(cx, cy + h * 0.65, h * 0.85, 180, 360, 12)[1:-1] +
          [(cx + h * 0.85, cy + h * 0.95)], fill=color, key=key)
    elif kind == 'head':
        C.oval(job, (cx - h * 0.6, cy - h * 0.9, h * 1.2, h * 1.2), color, key)
        P(job, [(cx - h * 0.3, cy + h * 0.1), (cx + h * 0.4, cy + h * 0.1), (cx + h * 0.3, cy + h * 0.95),
                (cx - h * 0.35, cy + h * 0.95)], fill=color, key=key)
        arc_arrow(job, cx - h * 0.75, cy - h * 0.6, h * 0.3, 200, 470, color, lw * 1.2, lw * 2.2, lw * 2.4, key)
    elif kind == 'cart':
        line(job, [(cx - h, cy - h * 0.8), (cx - h * 0.65, cy - h * 0.8), (cx - h * 0.35, cy + h * 0.45),
                   (cx + h * 0.8, cy + h * 0.45)], color, lw * 1.4, key=key)
        P(job, [(cx - h * 0.55, cy - h * 0.55), (cx + h, cy - h * 0.55), (cx + h * 0.8, cy + h * 0.2),
                (cx - h * 0.4, cy + h * 0.2)], fill=color, key=key)
        for k in range(3):
            line(job, [(cx - h * 0.5, cy - h * 0.3 + k * h * 0.25), (cx + h * 0.92, cy - h * 0.3 + k * h * 0.25)],
                 bg, lw * 0.7, key=key)
        for ox in (-0.25, 0.6):
            C.oval(job, (cx + h * ox - h * 0.16, cy + h * 0.6, h * 0.32, h * 0.32), color, key)
    elif kind == 'chart':
        rbox(job, (cx - h, cy - h * 0.2, h * 0.9, h * 1.0), None, color, 0, lw, key=key)
        rbox(job, (cx + h * 0.05, cy - h * 0.05, h * 0.95, h * 0.85), None, color, 0, lw, key=key)
        for k, hh in enumerate((0.35, 0.55, 0.75)):
            C.rect(job, (cx - h * 0.85 + k * h * 0.26, cy + h * 0.8 - h * hh, h * 0.16, h * hh), color, key, 'fill')
        line(job, [(cx + h * 0.15, cy + h * 0.6), (cx + h * 0.4, cy + h * 0.3), (cx + h * 0.6, cy + h * 0.45),
                   (cx + h * 0.9, cy + h * 0.1)], color, lw, key=key)
        C.oval(job, (cx - h * 0.2, cy - h * 0.95, h * 0.6, h * 0.6), color, key)
    elif kind == 'search':
        C.oval(job, (cx - h * 0.8, cy - h * 0.8, h * 1.2, h * 1.2), None, key, pen=dict(color=color, width_pt=lw))
        line(job, [(cx + h * 0.25, cy + h * 0.25), (cx + h * 0.85, cy + h * 0.85)], color, lw * 1.4, key=key)
    elif kind == 'compare':
        C.oval(job, (cx - h * 0.3, cy - h * 0.7, h * 1.0, h * 1.0), None, key, pen=dict(color=color, width_pt=lw))
        line(job, [(cx + h * 0.55, cy + h * 0.2), (cx + h, cy + h * 0.75)], color, lw * 1.4, key=key)
        for k in range(3):
            line(job, [(cx - h, cy - h * 0.45 + k * h * 0.3), (cx - h * 0.45, cy - h * 0.45 + k * h * 0.3)], color, lw,
                 key=key)
    elif kind == 'basket':
        line(job, [(cx - h, cy - h * 0.6), (cx - h * 0.7, cy - h * 0.6), (cx - h * 0.45, cy + h * 0.45),
                   (cx + h * 0.75, cy + h * 0.45), (cx + h * 0.95, cy - h * 0.35), (cx - h * 0.6, cy - h * 0.35)],
             color, lw, key=key)
        for ox in (-0.25, 0.55):
            C.oval(job, (cx + h * ox - h * 0.12, cy + h * 0.65, h * 0.24, h * 0.24), None, key,
                   pen=dict(color=color, width_pt=lw))
    elif kind == 'headset':
        C.oval(job, (cx - h * 0.45, cy - h * 0.6, h * 0.9, h * 0.9), None, key, pen=dict(color=color, width_pt=lw))
        line(job, arc_pts(cx, cy - h * 0.15, h * 0.65, 180, 360, 12), color, lw, key=key)
        line(job, arc_pts(cx, cy + h * 1.0, h * 0.8, 200, 340, 10), color, lw, key=key)
    elif kind == 'truck':
        rbox(job, (cx - h * 0.6, cy - h * 0.5, h * 1.0, h * 0.85), None, color, 0, lw, key=key)
        line(job, [(cx + h * 0.4, cy - h * 0.2), (cx + h * 0.75, cy - h * 0.2), (cx + h, cy + h * 0.1),
                   (cx + h, cy + h * 0.35), (cx + h * 0.4, cy + h * 0.35)], color, lw, key=key)
        for ox in (-0.25, 0.65):
            C.oval(job, (cx + h * ox - h * 0.15, cy + h * 0.3, h * 0.3, h * 0.3), bg, key,
                   pen=dict(color=color, width_pt=lw))
        for k in range(2):
            line(job, [(cx - h * 1.1, cy - h * 0.2 + k * h * 0.3), (cx - h * 0.75, cy - h * 0.2 + k * h * 0.3)], color,
                 lw, key=key)
    elif kind == 'plus':
        a = h * 0.32
        P(job, [(cx - a, cy - h), (cx + a, cy - h), (cx + a, cy - a), (cx + h, cy - a), (cx + h, cy + a), (cx + a, cy + a),
                (cx + a, cy + h), (cx - a, cy + h), (cx - a, cy + a), (cx - h, cy + a), (cx - h, cy - a), (cx - a, cy - a)],
          fill=color, key=key)
    elif kind == 'cap':
        P(job, [(cx - h, cy - h * 0.3), (cx, cy - h * 0.8), (cx + h, cy - h * 0.3), (cx, cy + h * 0.2)], fill=color, key=key)
        P(job, [(cx - h * 0.55, cy), (cx + h * 0.55, cy), (cx + h * 0.55, cy + h * 0.55), (cx, cy + h * 0.8),
                (cx - h * 0.55, cy + h * 0.55)], fill=color, key=key)
    elif kind == 'hand':
        P(job, arc_pts(cx, cy - h * 0.1, h * 0.55, 0, 180, 12) + [(cx - h * 0.55, cy - h * 0.1)], fill=color, key=key)
        line(job, [(cx - h, cy + h * 0.2), (cx - h * 0.3, cy + h * 0.75), (cx + h * 0.4, cy + h * 0.75), (cx + h, cy + h * 0.3)],
             color, lw * 1.3, key=key)
    elif kind == 'syringe':
        P(job, [(cx - h * 0.9, cy + h * 0.5), (cx + h * 0.4, cy - h * 0.4), (cx + h * 0.6, cy - h * 0.1),
                (cx - h * 0.7, cy + h * 0.8)], fill=color, key=key)
        line(job, [(cx + h * 0.5, cy - h * 0.25), (cx + h, cy - h * 0.6)], color, lw * 1.2, key=key)
    elif kind == 'loop':
        arc_arrow(job, cx, cy, h * 0.75, 200, 470, color, lw * 1.3, lw * 2.5, lw * 2.6, key)
    elif kind == 'globe':
        C.oval(job, (cx - h, cy - h, s, s), None, key, pen=dict(color=color, width_pt=lw))
        C.oval(job, (cx - h * 0.45, cy - h, h * 0.9, s), None, key, pen=dict(color=color, width_pt=lw))
        line(job, [(cx - h, cy), (cx + h, cy)], color, lw, key=key)
        line(job, [(cx, cy - h), (cx, cy + h)], color, lw, key=key)
        for dy in (-0.55, 0.55):
            w2 = h * math.sqrt(1 - dy * dy)
            line(job, [(cx - w2, cy + h * dy), (cx + w2, cy + h * dy)], color, lw, key=key)
    else:  # dot
        C.oval(job, (cx - h * 0.5, cy - h * 0.5, h, h), color, key)


def smooth_path(pts, tension=0.5):
    """Catmull-Rom through pts -> one subpath with cubic Beziers (types 0, 3, 3, 3...)."""
    if len(pts) < 2:
        return dict(pts=[list(p) for p in pts], closed=False)
    out, ty = [list(pts[0])], [0]
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else pts[i + 1]
        t = tension / 3.0 * 2
        c1 = (p1[0] + (p2[0] - p0[0]) * t / 2, p1[1] + (p2[1] - p0[1]) * t / 2)
        c2 = (p2[0] - (p3[0] - p1[0]) * t / 2, p2[1] - (p3[1] - p1[1]) * t / 2)
        out += [list(c1), list(c2), list(p2)]
        ty += [3, 3, 3]
    return dict(pts=out, types=ty, closed=False)


def fit_lines(s, sty, width, min_size=6.0, max_lines=None):
    """wrap s to width; shrink the font (0.5 pt steps) until no word sticks out (and lines <= max_lines)."""
    st = sty
    while True:
        lines = wrap_lines(s, st, width)
        ok = all(C.text_width(l, st) <= width + 0.5 for l in lines) and (max_lines is None or len(lines) <= max_lines)
        if ok or st.size <= min_size:
            return lines, st
        st = st.but(size=st.size - 0.5)


# ----------------------------------------------------------------------------------------------------- round 2
def frame(job, aspect, valign='middle', stretch=1.0, width=1.0):
    """a sub-job inside the chart box with the liked page's own chart proportions (w / h = aspect).
    width: share of the box width used (centred). stretch (>= 1) lets the height grow a little past w / aspect so a
    wide original sits on the box without a tall white band. Returns the new job (shape names stay unique)."""
    W, H = job.w_pt, job.h_pt
    w = W * width
    h = min(H, w / aspect * stretch)
    if h >= H - 0.5 and w / H > aspect * stretch:
        w = min(w, H * aspect)
    x = (W - w) / 2
    y = {'top': 0.0, 'bottom': H - h}.get(valign, (H - h) / 2)
    E = C.EMU_PT
    bx = (int(job.box_emu[0] + x * E), int(job.box_emu[1] + y * E), int(w * E), int(h * E))
    return C.Job(slide=job.slide, box_emu=bx, chart=job.chart, page=job.page, _n=job._n, ink=job.ink)


def grad(shape, stops, angle=90.0):
    """swap a shape's fill for a native linear gradient. stops [(pos 0..1, 'RRGGBB')], angle in degrees
    (0 = left to right, 90 = top to bottom)."""
    from lxml import etree
    A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
    if shape is None:
        return None
    spPr = shape._element.spPr
    for tag in ('solidFill', 'noFill', 'gradFill'):
        for old in spPr.findall('{%s}%s' % (A, tag)):
            spPr.remove(old)
    geom = spPr.find('{%s}custGeom' % A)
    if geom is None:
        geom = spPr.find('{%s}prstGeom' % A)
    g = etree.Element('{%s}gradFill' % A, rotWithShape='1')
    gl = etree.SubElement(g, '{%s}gsLst' % A)
    for pos, col in stops:
        gs = etree.SubElement(gl, '{%s}gs' % A, pos=str(int(pos * 100000)))
        etree.SubElement(gs, '{%s}srgbClr' % A, val=col)
    etree.SubElement(g, '{%s}lin' % A, ang=str(int(angle * 60000)), scaled='0')
    spPr.insert(list(spPr).index(geom) + 1, g)
    return shape


def bez(p0, c1, c2, p1, t):
    u = 1 - t
    return (u * u * u * p0[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t * t * t * p1[0],
            u * u * u * p0[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t * t * t * p1[1])


def thick_arc(job, cx, cy, r, a0, a1, color, thick, hw, hl, grad_stops=None, key='tarc'):
    """curved block arrow (as arc_arrow) with an optional gradient along it."""
    sgn = 1 if a1 > a0 else -1
    hdeg = math.degrees(hl / r) * sgn
    a_end = a1 - hdeg
    outer = arc_pts(cx, cy, r + thick / 2, a0, a_end)
    inner = arc_pts(cx, cy, r - thick / 2, a_end, a0)
    ang, tipa = math.radians(a_end), math.radians(a1)
    po = (cx + (r + hw) * math.cos(ang), cy + (r + hw) * math.sin(ang))
    pi = (cx + (r - hw) * math.cos(ang), cy + (r - hw) * math.sin(ang))
    tip = (cx + r * math.cos(tipa), cy + r * math.sin(tipa))
    sh = P(job, outer + [po, tip, pi] + inner, fill=color, key=key)
    if grad_stops:
        # gradient runs from the tail to the head
        t0 = (cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))
        ang_deg = math.degrees(math.atan2(tip[1] - t0[1], tip[0] - t0[0])) % 360
        grad(sh, grad_stops, ang_deg)
    return sh


def flag(job, kind, x, y, w, h, key='flag'):
    """simple native flag blocks (no pictures). kind: tri_v (three vertical bands, colours), stripes, disc, cross."""
    k = kind if isinstance(kind, dict) else dict(type=kind)
    t = k.get('type')
    cols = k.get('colors', ['1F3C88', 'FFFFFF', 'D52B1E'])
    if t == 'tri_v':
        for i, c in enumerate(cols):
            C.rect(job, (x + w * i / len(cols), y, w / len(cols), h), c, key, 'fill')
    elif t == 'tri_h':
        for i, c in enumerate(cols):
            C.rect(job, (x, y + h * i / len(cols), w, h / len(cols)), c, key, 'fill')
    elif t == 'disc':
        C.rect(job, (x, y, w, h), cols[0], key, 'fill')
        d = h * 0.6
        C.oval(job, (x + w / 2 - d / 2, y + h / 2 - d / 2, d, d), cols[1], key)
    elif t == 'diamond':
        C.rect(job, (x, y, w, h), cols[0], key, 'fill')
        P(job, [(x + w * 0.1, y + h / 2), (x + w / 2, y + h * 0.1), (x + w * 0.9, y + h / 2), (x + w / 2, y + h * 0.9)],
          fill=cols[1], key=key)
        d = h * 0.42
        C.oval(job, (x + w / 2 - d / 2, y + h / 2 - d / 2, d, d), cols[2], key)
    elif t == 'cross':
        C.rect(job, (x, y, w, h), cols[0], key, 'fill')
        C.rect(job, (x + w * 0.3, y, w * 0.14, h), cols[1], key, 'fill')
        C.rect(job, (x, y + h * 0.43, w, h * 0.14), cols[1], key, 'fill')
    else:   # globe
        icon(job, 'globe', x + h / 2, y + h / 2, h, k.get('color', '595959'))


def icon2(job, kind, cx, cy, s, color, bg='FFFFFF', accent=None, key='icon'):
    """more line-art icons (round 2); unknown kinds fall back to icon(). accent = second tone for two-tone marks."""
    h = s / 2
    lw = max(0.75, s / 14)
    ac = accent or color
    if kind == 'building':
        C.rect(job, (cx - h * 0.9, cy - h * 0.1, h * 1.8, h * 1.0), color, key, 'fill')
        P(job, [(cx - h * 0.9, cy - h * 0.1), (cx - h * 0.9, cy - h * 0.55), (cx - h * 0.45, cy - h * 0.3),
                (cx - h * 0.45, cy - h * 0.55), (cx, cy - h * 0.3), (cx, cy - h * 0.55), (cx + h * 0.45, cy - h * 0.3),
                (cx + h * 0.45, cy - h * 0.95), (cx + h * 0.75, cy - h * 0.95), (cx + h * 0.75, cy - h * 0.1)],
          fill=color, key=key)
        for i in range(4):
            C.rect(job, (cx - h * 0.75 + i * h * 0.42, cy + h * 0.15, h * 0.22, h * 0.25), bg, key, 'fill')
            C.rect(job, (cx - h * 0.75 + i * h * 0.42, cy + h * 0.52, h * 0.22, h * 0.25), bg, key, 'fill')
    elif kind == 'people':
        for ox in (-0.42, 0.42):
            x0 = cx + h * ox
            C.oval(job, (x0 - h * 0.24, cy - h * 0.8, h * 0.48, h * 0.48), None, key, pen=dict(color=color, width_pt=lw))
            line(job, arc_pts(x0, cy + h * 0.75, h * 0.5, 180, 360, 10), color, lw, key=key)
        line(job, [(cx - h, cy + h * 0.75), (cx + h, cy + h * 0.75)], color, lw, key=key)
    elif kind == 'bag':
        P(job, [(cx - h * 0.7, cy - h * 0.35), (cx + h * 0.7, cy - h * 0.35), (cx + h * 0.8, cy + h * 0.95),
                (cx - h * 0.8, cy + h * 0.95)], fill=color, key=key)
        line(job, arc_pts(cx, cy - h * 0.35, h * 0.35, 180, 360, 10), color, lw * 1.2, key=key)
        C.rect(job, (cx - h * 0.08, cy - h * 0.05, h * 0.16, h * 0.8), bg, key, 'fill')
    elif kind == 'leaf':
        up = [(cx - h * 0.8 + h * 1.6 * t / 10, cy + h * 0.8 - h * 1.6 * t / 10 - math.sin(math.pi * t / 10) * h * 0.55)
              for t in range(0, 11)]
        dn = [(cx + h * 0.8 - h * 1.6 * t / 10, cy - h * 0.8 + h * 1.6 * t / 10 + math.sin(math.pi * t / 10) * h * 0.55)
              for t in range(1, 10)]
        P(job, up + dn, fill=color, key=key)
        line(job, [(cx - h * 0.95, cy + h * 0.95), (cx + h * 0.45, cy - h * 0.45)], bg, lw * 0.9, key=key)
    elif kind == 'wrench':
        a = math.radians(45)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        t = h * 0.17
        p0 = (cx - ux * h * 0.85, cy - uy * h * 0.85)
        p1 = (cx + ux * h * 0.55, cy + uy * h * 0.55)
        P(job, [(p0[0] + nx * t, p0[1] + ny * t), (p1[0] + nx * t, p1[1] + ny * t), (p1[0] - nx * t, p1[1] - ny * t),
                (p0[0] - nx * t, p0[1] - ny * t)], fill=color, key=key)
        C.oval(job, (p1[0] - h * 0.38, p1[1] - h * 0.38, h * 0.76, h * 0.76), color, key)
        C.oval(job, (p1[0] - h * 0.13 + ux * h * 0.22, p1[1] - h * 0.13 + uy * h * 0.22, h * 0.26, h * 0.26), bg, key)
    elif kind == 'drop':
        P(job, [(cx, cy - h)] + arc_pts(cx, cy + h * 0.3, h * 0.62, -40, 220, 16), fill=color, key=key)
    elif kind == 'house':
        P(job, [(cx - h, cy - h * 0.05), (cx, cy - h * 0.95), (cx + h, cy - h * 0.05), (cx + h * 0.72, cy - h * 0.05),
                (cx + h * 0.72, cy + h * 0.9), (cx - h * 0.72, cy + h * 0.9), (cx - h * 0.72, cy - h * 0.05)], fill=color,
          key=key)
        C.rect(job, (cx - h * 0.18, cy + h * 0.35, h * 0.36, h * 0.55), bg, key, 'fill')
    elif kind == 'pump':
        C.rect(job, (cx - h * 0.85, cy - h * 0.2, h * 1.0, h * 1.05), color, key, 'fill')
        C.rect(job, (cx + h * 0.15, cy - h * 0.05, h * 0.55, h * 0.25), color, key, 'fill')
        P(job, [(cx + h * 0.7, cy - h * 0.15), (cx + h * 0.95, cy - h * 0.15), (cx + h * 0.95, cy + h * 0.55)],
          line=color, lw=lw, closed=False, key=key)
        P(job, [(cx + h * 0.95, cy + h * 0.6), (cx + h * 0.8, cy + h * 0.85), (cx + h * 1.1, cy + h * 0.85)], fill=color,
          key=key)
        C.rect(job, (cx - h * 0.55, cy - h * 0.7, h * 0.4, h * 0.5), color, key, 'fill')
    elif kind == 'megaphone2':
        P(job, [(cx - h * 0.75, cy - h * 0.3), (cx + h * 0.45, cy - h * 0.85), (cx + h * 0.45, cy + h * 0.6),
                (cx - h * 0.75, cy + h * 0.15)], fill=color, key=key)
        P(job, [(cx - h * 0.95, cy - h * 0.3), (cx - h * 0.6, cy - h * 0.3), (cx - h * 0.6, cy + h * 0.15),
                (cx - h * 0.95, cy + h * 0.15)], fill=ac, key=key)
        rbox(job, (cx + h * 0.45, cy - h * 0.9, h * 0.22, h * 1.6), ac, None, 1, key=key)
        line(job, [(cx - h * 0.5, cy + h * 0.18), (cx - h * 0.25, cy + h * 0.9), (cx, cy + h * 0.9),
                   (cx - h * 0.12, cy + h * 0.32)], color, lw, key=key)
        for k, dy in enumerate((-0.45, -0.05, 0.35)):
            line(job, [(cx + h * 0.8, cy + h * dy), (cx + h * 1.05, cy + h * (dy - 0.12 + k * 0.12))], ac, lw * 0.8,
                 key=key)
    elif kind == 'person_bag':
        C.oval(job, (cx - h * 0.62, cy - h * 0.95, h * 0.7, h * 0.7), color, key)
        P(job, [(cx - h * 1.0, cy + h * 0.95)] + arc_pts(cx - h * 0.27, cy + h * 0.6, h * 0.73, 180, 360, 12)[1:-1] +
          [(cx + h * 0.46, cy + h * 0.95)], fill=color, key=key)
        P(job, [(cx + h * 0.15, cy - h * 0.05), (cx + h * 0.95, cy - h * 0.05), (cx + h * 1.0, cy + h * 0.95),
                (cx + h * 0.1, cy + h * 0.95)], fill=ac, line=bg, lw=lw * 0.8, key=key)
        line(job, arc_pts(cx + h * 0.55, cy - h * 0.05, h * 0.22, 180, 360, 8), ac, lw, key=key)
        P(job, [(cx + h * 0.55, cy + h * 0.75), (cx + h * 0.3, cy + h * 0.45), (cx + h * 0.55, cy + h * 0.3),
                (cx + h * 0.8, cy + h * 0.45)], fill=bg, key=key)
    elif kind == 'head_gear':
        P(job, [(cx - h * 0.2, cy + h * 0.95), (cx - h * 0.25, cy + h * 0.35)] +
          arc_pts(cx, cy - h * 0.15, h * 0.62, 150, 375, 16) +
          [(cx + h * 0.65, cy + h * 0.15), (cx + h * 0.42, cy + h * 0.25), (cx + h * 0.42, cy + h * 0.6),
           (cx + h * 0.2, cy + h * 0.6), (cx + h * 0.2, cy + h * 0.95)], fill=color, key=key)
        gx, gy, gr = cx - h * 0.55, cy - h * 0.6, h * 0.32
        pts = []
        for i in range(16):
            rr = gr * (1.0 if i % 2 == 0 else 0.72)
            a = math.radians(i * 22.5)
            pts.append((gx + rr * math.cos(a), gy + rr * math.sin(a)))
        P(job, pts, fill=ac, line=bg, lw=lw * 0.6, key=key)
        C.oval(job, (gx - gr * 0.35, gy - gr * 0.35, gr * 0.7, gr * 0.7), bg, key)
        arc_arrow(job, cx + h * 0.05, cy - h * 0.2, h * 0.28, 200, 470, bg, lw * 0.9, lw * 1.8, lw * 2.0, key)
    elif kind == 'cart2':
        line(job, [(cx - h * 1.05, cy - h * 0.85), (cx - h * 0.7, cy - h * 0.85), (cx - h * 0.4, cy + h * 0.45),
                   (cx + h * 0.85, cy + h * 0.45)], color, lw * 1.4, key=key)
        P(job, [(cx - h * 0.6, cy - h * 0.6), (cx + h * 1.05, cy - h * 0.6), (cx + h * 0.85, cy + h * 0.25),
                (cx - h * 0.42, cy + h * 0.25)], fill=ac, key=key)
        for k in range(1, 4):
            xx = cx - h * 0.6 + k * h * 1.65 / 4
            line(job, [(xx, cy - h * 0.6), (xx - h * 0.06, cy + h * 0.25)], bg, lw * 0.6, key=key)
        line(job, [(cx - h * 0.52, cy - h * 0.18), (cx + h * 0.95, cy - h * 0.18)], bg, lw * 0.6, key=key)
        for ox in (-0.25, 0.65):
            C.oval(job, (cx + h * ox - h * 0.17, cy + h * 0.6, h * 0.34, h * 0.34), color, key)
    elif kind == 'chart_mag':
        rbox(job, (cx - h * 1.05, cy - h * 0.15, h * 0.95, h * 1.0), bg, color, 0, lw, key=key)
        for k, hh in enumerate((0.3, 0.5, 0.7)):
            C.rect(job, (cx - h * 0.92 + k * h * 0.28, cy + h * 0.78 - h * hh, h * 0.18, h * hh), ac, key, 'fill')
        rbox(job, (cx + h * 0.0, cy - h * 0.05, h * 1.05, h * 0.9), bg, color, 0, lw, key=key)
        P(job, [(cx + h * 0.1, cy + h * 0.75), (cx + h * 0.35, cy + h * 0.35), (cx + h * 0.6, cy + h * 0.5),
                (cx + h * 0.95, cy + h * 0.1), (cx + h * 0.95, cy + h * 0.75)], fill=ac, key=key)
        C.oval(job, (cx - h * 0.4, cy - h * 1.0, h * 0.7, h * 0.7), bg, key, pen=dict(color=color, width_pt=lw * 1.3))
        line(job, [(cx + h * 0.2, cy - h * 0.4), (cx + h * 0.45, cy - h * 0.15)], color, lw * 1.6, key=key)
    else:
        icon(job, kind, cx, cy, s, color, bg, key)
