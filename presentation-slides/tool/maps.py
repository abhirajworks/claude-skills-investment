"""Draw a world or region map as editable PowerPoint shapes, one named freeform per country. No pictures.

    from maps import world_map, country_names
    world_map(slide, x, y, w, fill="B9D9EA", highlight={"India": "005A84"}, bounds=(-180, -57, 180, 84))

x, y, w are inches. bounds are west, south, east, north in degrees. Height follows from the bounds.
Data: Natural Earth 1:110m through world-atlas, in library/maps. Small countries may be missing at this scale.
"""
import json
import os

from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "library", "maps", "countries-110m.json")


def _load():
    t = json.load(open(F, encoding="utf-8"))
    sx, sy = t["transform"]["scale"]
    tx, ty = t["transform"]["translate"]
    arcs = []
    for a in t["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in a:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)
    return t["objects"]["countries"]["geometries"], arcs


def _ring(ids, arcs):
    out = []
    for i in ids:
        p = arcs[i] if i >= 0 else arcs[~i][::-1]
        out += p if not out else p[1:]
    return out


def country_names():
    return sorted(g["properties"]["name"] for g in _load()[0])


def world_map(slide, x, y, w, fill="B9D9EA", highlight=None, bounds=(-180, -57, 180, 84), line="FFFFFF"):
    geos, arcs = _load()
    highlight = highlight or {}
    W, S, E, N = bounds
    k = Inches(w) / (E - W)
    ox, oy = Inches(x), Inches(y)
    grp = slide.shapes.add_group_shape()
    grp.name = "Map"
    for g in geos:
        name = g["properties"]["name"]
        if name == "Antarctica":
            continue
        polys = g.get("arcs", [])
        polys = [polys] if g["type"] == "Polygon" else polys
        for poly in polys:
            r = _ring(poly[0], arcs)
            if any(abs(r[i][0] - r[i - 1][0]) > 180 for i in range(1, len(r))):
                r = [(a + 360 if a < 0 else a, b) for a, b in r]  # ring crosses the date line
            if not any(W <= a <= E and S <= b <= N for a, b in r):
                continue
            pts = [(int(ox + (min(max(a, W), E) - W) * k), int(oy + (N - min(max(b, S), N)) * k)) for a, b in r]
            pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
            if len(pts) < 4:
                continue
            fb = grp.shapes.build_freeform(pts[0][0], pts[0][1], scale=1.0)
            fb.add_line_segments(pts[1:], close=True)
            sh = fb.convert_to_shape()
            sh.name = f"Map {name}"
            sh.fill.solid()
            sh.fill.fore_color.rgb = RGBColor.from_string(highlight.get(name, fill))
            sh.line.color.rgb = RGBColor.from_string(line)
            sh.line.width = Pt(0.25)
            sh.shadow.inherit = False
    grp.shapes._recalculate_extents()
    return grp
