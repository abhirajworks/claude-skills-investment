"""Blank design template: a world map on a deep blue field, in five tones, with a callout for each region tied to its place on the map.
The strongest band is the brightest. The lead region's key number stands large on the field, with a line to the region and the tone scale
under it. One callout sits in open sea beside its region; the others stand on one line under the field, each straight below its region, on a
single drop line that ends in a dot. Ringed arrows give each trend, and the one region moving the other way is marked in red.
Form taken from a professional deck, and made richer. All words live in CONTENT; draw() holds layout only. Takes 3 to 5
callouts under the field, plus the one at sea and the lead region. Needs qkit.py in this folder. Map from the skill maps tool: one editable
shape per country. All editable PowerPoint, no pictures. Each callout is one named group with its ring, arrow, leader, name and measures."""
import zlib

from qkit import (BODY_PT, BOTTOM, HERO_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PP_ALIGN, R_, RED, TOP, WHITE,
                  box, group, make, mark, named, rule, tidy_footer, write)
from maps import _load, _ring, world_map  # noqa: E402

TONES = ["FFFFFF", "D4E8F4", "B4D7EC", "97C8E6", "7CBAE0"]        # strongest band first: the brightest on the deep field
FIELD = "083F60"
BOUNDS = (-168, -56, 178, 84)
MAP_X, MAP_Y, MAP_W = 2.92, TOP + 0.08, 10.16
K = MAP_W / (BOUNDS[2] - BOUNDS[0])
ROW_Y = BOTTOM - 1.34    # callouts stand on one line under the field
COL = 2.26               # left column on the field
ROW_X = 4.62             # first callout under the field
GUT = 0.155


def pos(lon, lat):
    return MAP_X + (lon - BOUNDS[0]) * K, MAP_Y + (BOUNDS[3] - lat) * K


# anchor of each region on the map (lon, lat)
SLOTS = {"north_america": (-112, 52), "south_america": (-60, -12), "europe": (8, 48), "africa": (-2, 13), "middle_east": (46, 25),
         "asia": (78, 22), "china": (104, 35), "oceania": (134, -25)}
BASE = {"north_america": 0, "south_america": 2, "europe": 1, "africa": 3, "middle_east": 2, "asia": 2, "china": 1, "oceania": 3}


def region(lon, lat, name):
    if name == "China":
        return "china"
    if lon < -30:
        return "north_america" if lat > 14 else "south_america"
    if lon > 110 and lat < -9:
        return "oceania"
    if -25 < lon < 42 and lat > 36:
        return "europe"
    if 34 < lon < 63 and 12 < lat < 42:
        return "middle_east"
    if -20 < lon < 52 and lat < 37:
        return "africa"
    return "asia"


def tones():
    """A tone per country: its region's band, moved one step either way so the map keeps its grain. Recolour any country by hand."""
    geos, arcs = _load()
    out = {}
    for g in geos:
        name = g["properties"]["name"]
        p = g.get("arcs", [])
        p = [p] if g["type"] == "Polygon" else p
        r = max((_ring(q[0], arcs) for q in p), key=len)
        lon, lat = sum(a for a, _ in r) / len(r), sum(b for _, b in r) / len(r)
        reg = region(lon, lat, name)
        band = BASE[reg] + (zlib.crc32(name.encode()) % 3 - 1 if reg != "north_america" else zlib.crc32(name.encode()) % 2)
        out[name] = TONES[min(max(band, 0), 4)]
    return out


DRIVERS = {"one": "Line on the main driver", "two": "Line on demand trends", "three": "Line on supply here", "four": "Line on policy here",
           "five": "Line on prices here", "six": "Line on trade here", "seven": "Line on the outlook"}


def reg(key, n, trend="up", **kw):
    d = {"slot": key, "name": {"south_america": "Latin America", "europe": "Europe", "africa": "Africa", "middle_east": "Middle East", "asia": "South Asia", "china": "East Asia", "oceania": "Oceania"}.get(key, f"Region {n}"), "trend": trend, "m1": ("Cases", "XX,XXX"), "m2": ("Per million", "X,XXX"),
         "note": DRIVERS[n]}
    d.update(kw)
    return d


def page(keys, sea="europe", **kw):
    words = ["two", "three", "four", "five", "six", "seven"]
    d = {"title": "Action title states the finding in one full sentence", "source": "Source: add source",
         "hero": "north_america", "hero_value": "XX,XXX", "hero_line": "Key measure, with its unit and its period, and why this region leads the whole page now",
         "scale_label": "Level by country", "scale": ["Over X,XXX", "X,XXX to X,XXX", "XXX to X,XXX", "XX to XXX", "Under XX"],
         "trend": ["Moving up", "Moving down, against the rest"],
         "hero_name": "North America",
         "note": "Note on how the data is cut, what each band means, and what can fairly be compared across the whole map, region by region and year by year, in full here",
         "sea": reg(sea, "one"), "regions": [reg(k, words[i], "down" if k == "china" else "up") for i, k in enumerate(keys)]}
    d.update(kw)
    return d


FIVE = ["south_america", "africa", "middle_east", "china", "oceania"]
CONTENT = page(FIVE)
ALT = [page(["south_america", "africa", "asia", "oceania"]), page(["south_america", "middle_east", "oceania"])]
STRESS = page(FIVE, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot",
              hero_value="Rs 1,250 Cr", hero_line="A longer key measure, with its unit and its period")
for r_ in STRESS["regions"] + [STRESS["sea"]]:
    r_.update(name="A longer region", m1=("Measure 1", "Rs 1,250 Cr"), m2=("Measure 2", "XX.X%"), note="A longer line on what drives this region now, to the end")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Region name 15. Measure names 12, or 9 beside an 11-character value. Values 11, for example Rs 1,250 Cr. Region note 30. Lead name 16, value 11, line 44. Scale labels 11. Trend keys 30. Note 140.
Trend is up or down. The region going against the rest takes a red ring.
Countries are separate shapes: select a country and change its fill to the tone of its band. The five tones are in the scale on the field. The brightest is the strongest.
Each callout is one group with its ring, arrow, leader, name, measures and note. If you change a region, drag the leader dot on to it.
Start from the alt file for other counts: slide 2 has 4 callouts under the field, slide 3 has 3. The main file has 5, plus the one at sea and the lead region."""

RING = 0.36


def ring(g, role, x, y, trend, dark=False):
    down = trend == "down"
    fill = WHITE if not dark else FIELD
    line = RED if down else (NAVY if not dark else WHITE)
    ic = RED if down else (WHITE if dark else NAVY)
    named(box(g, x, y, RING, RING, fill=fill, line=line, lw=1.5, kind=MSO_SHAPE.OVAL), f"{role} trend ring")
    mark(g, "arrow-down-right" if down else "arrow-up-right", x + 0.07, y + 0.07, RING - 0.14, ic, f"{role} trend arrow", 2.0)


def dot(g, role, ax, ay):
    named(box(g, ax - 0.07, ay - 0.07, 0.14, 0.14, fill=FIELD, line=WHITE, lw=1.5, kind=MSO_SHAPE.OVAL), f"{role} leader dot")


def lead(s, c):
    """The lead region: its key number stands on the field, with a line to the region."""
    g = group(s, "Lead region")
    x, y, w = L + 0.16, TOP + 0.10, COL - 0.1
    ax, ay = pos(*SLOTS[c["hero"]])
    cx, _ = pos(-124, 42)                          # the west coast: white over the sea, dark over the land
    rule(g, x + w + 0.02, ay, cx, ay, "Lead region leader sea", color=WHITE, w=1.0)
    rule(g, cx, ay, ax, ay, "Lead region leader land", color=FIELD, w=1.0)
    dot(g, "Lead region", ax, ay)
    write(g, x, y, w, 0.33, [(c["hero_name"], 1, True)], "Lead region name", pt=14, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    write(g, x, y + 0.32, w, 0.64, [(c["hero_value"], 1, True)], "Lead region number", pt=HERO_PT, color=WHITE, floor=22, anchor=MIDDLE)
    write(g, x, y + 0.96, w, 0.78, [(c["hero_line"], 1, False)], "Lead region line", pt=BODY_PT, color=WHITE, floor=MIN_PT)


def scale(s, c):
    g = group(s, "Tone scale")
    x, w = L + 0.16, COL - 0.32
    y = TOP + 1.82
    write(g, x, y, w, 0.33, [(c["scale_label"], 1, False)], "Scale label", pt=14, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    y += 0.36
    for j, (nm, t) in enumerate(zip(c["scale"], TONES)):
        named(box(g, x, y + j * 0.40, 0.30, 0.30, fill=t), f"Scale band {j + 1}")
        write(g, x + 0.42, y + j * 0.40, w - 0.42, 0.30, [(nm, 1, False)], f"Scale band {j + 1} name", color=WHITE, floor=MIN_PT, anchor=MIDDLE)


def measures(g, role, r, x, y, w, ink, val):
    for j, (lab, v) in enumerate((r["m1"], r["m2"])):
        yy = y + j * 0.23
        write(g, x, yy, 1.04, 0.28, [(lab, 1, False)], f"{role} measure {j + 1} name", color=ink, floor=MIN_PT, anchor=MIDDLE)
        write(g, x + 0.86, yy, w - 0.86, 0.28, [(v, 1, True)], f"{role} measure {j + 1} value", color=val, floor=MIN_PT, anchor=MIDDLE, align=PP_ALIGN.RIGHT)


def at_sea(s, r):
    """One callout on the field itself, in open sea beside its region."""
    role = "Region 1"
    g = group(s, role)
    x, y, w = 2.70, 3.70, 1.60
    ax, ay = pos(*SLOTS[r["slot"]])
    rule(g, x, y, x + w, y, f"{role} top rule", color=WHITE, w=1.0)
    rule(g, x + w, y, x + w, ay, f"{role} leader up", color=WHITE, w=0.75)
    rule(g, x + w, ay, ax, ay, f"{role} leader across", color=WHITE, w=0.75)
    dot(g, role, ax, ay)
    ring(g, role, x, y + 0.08, r["trend"], dark=True)
    write(g, x + RING + 0.08, y + 0.06, w - RING - 0.08, 0.4, [(r["name"], 1, True)], f"{role} name", pt=14, color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    measures(g, role, r, x, y + 0.48, w, WHITE, WHITE)


def callout(s, k, r, x, w):
    role = f"Region {k + 2}"
    g = group(s, role)
    y = ROW_Y
    ax, ay = pos(*SLOTS[r["slot"]])
    if r["slot"] == "south_america":               # go up the open sea first, so the line stays off the land
        lx = x + 0.34
        rule(g, lx, y, lx, ay, f"{role} leader up", color=WHITE, w=1.0)
        rule(g, lx, ay, ax, ay, f"{role} leader across", color=WHITE, w=1.0)
    else:
        lx = min(max(ax, x + 0.12), x + w - 0.12)  # straight drop when the region is over the callout
        rule(g, lx, y, ax, ay, f"{role} leader", color=WHITE, w=1.0)
    dot(g, role, ax, ay)
    ring(g, role, x, y + 0.10, r["trend"])
    write(g, x + RING + 0.08, y + 0.08, w - RING - 0.08, 0.4, [(r["name"], 1, True)], f"{role} name", pt=14, color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    measures(g, role, r, x, y + 0.50, w, INK, NAVY)
    write(g, x, y + 0.97, w + 0.1, 0.3, [(r["note"], 1, False)], f"{role} note", floor=MIN_PT)


def foot(s, c):
    """Foot left: the trend key and the note."""
    g = group(s, "Trend key and note")
    y = ROW_Y + 0.10
    w = ROW_X - L - 0.3
    ring(g, "Trend key up", L, y, "up")
    write(g, L + RING + 0.08, y, 0.95, 0.36, [(c["trend"][0], 1, False)], "Trend key up label", floor=MIN_PT, anchor=MIDDLE)
    ring(g, "Trend key down", L + 1.42, y, "down")
    write(g, L + 1.42 + RING + 0.08, y - 0.04, w - 1.42 - RING - 0.08, 0.46, [(c["trend"][1], 1, False)], "Trend key down label", floor=MIN_PT, anchor=MIDDLE)
    write(g, L, y + 0.46, w, 0.8, [(c["note"], 1, False)], "Note", floor=MIN_PT)


def ground(s):
    """A white page ground under the content, so the template corner art stays out of the map."""
    named(box(s, 0, TOP - 0.02, 13.333, 7.2 - TOP, fill=WHITE), "Page ground")


def draw(s, c):
    ground(s)
    named(box(s, L, TOP, R_ - L, ROW_Y - TOP, fill=FIELD), "Map field")
    world_map(s, MAP_X, MAP_Y, MAP_W, fill=TONES[4], highlight=tones(), bounds=BOUNDS, line=FIELD)
    rs = c["regions"][:5]
    n = len(rs)
    w = (R_ - ROW_X - (n - 1) * GUT) / n
    for k, r in enumerate(rs):
        callout(s, k, r, ROW_X + k * (w + GUT), w)
    at_sea(s, c["sea"])
    lead(s, c)
    scale(s, c)
    foot(s, c)
    tidy_footer(s)


if __name__ == "__main__":
    make("s7_d4p6", draw, CONTENT, "s7_d4p6.pptx", NOTES)
    make("s7_d4p6", draw, ALT, "s7_d4p6_alt.pptx", NOTES)
    make("s7_d4p6", draw, STRESS, "s7_d4p6_stress.pptx", NOTES)
