"""Blank design template: a market wheel with a side panel. A hub holds the company; around it an inner ring names the market's
sectors, and an outer ring splits each sector into sub-segments split by dashed spokes, with players plotted in their wedge. The
hero sector is wider and darker, so position says where each player sits and tone says where the page's point is. On the right, a
second view sets regions under toned heads with their named players, each shown as a ring with initials.
Form taken from a professional deck page, with rings in place of logos, and made clearer. All words live in CONTENT; draw()
holds layout only. Takes 3 to 6 sectors, 1 to 3 sub-segments each, and 2 to 5 regions. Needs qkit.py in this folder. All editable, no pictures.
Each sector is one named group with its wedges, spokes and text; each region is one group."""
import math

from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, INK, L, MIDDLE, MIN_PT, MSO_SHAPE, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  arc_pts, box, group, make, mark, named, poly, rule, tidy_footer, write)

CTR = PP_ALIGN.CENTER
RING = [BLUE, "7FB0D2", "7FB0D2", "7FB0D2", "7FB0D2", "7FB0D2"]


def sub(name="Sub-segment", players=("Player name", "Player name")):
    return {"name": name, "players": list(players)}


def sector(name, subs, weight=1.0, hero=False):
    return {"name": name, "subs": subs, "weight": weight, "hero": hero}


def region(name, players=("Player name and its role here", "Player name and its role here"), hot=()):
    return {"name": name, "players": list(players), "hot": list(hot)}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "hub": {"icon": "building-2", "name": "Company"},
    "sectors": [
        sector("Sector one", [sub(), sub(), sub()], 1.6, True),
        sector("Sector two", [sub(), sub()]),
        sector("Sector three", [sub(), sub()]),
        sector("Sector four", [sub(), sub()]),
        sector("Sector five", [sub(), sub()]),
    ],
    "panel_head": "Heading names the second view of the market",
    "takeaway": "Takeaway line ties the regions back to the wheel: navy discs mark players that also sit in the lead sector",
    "regions": [region("Region one", hot=(0,)), region("Region two"), region("Region three", hot=(1,)), region("Region four"),
                region("Region five", ("Player name and its role here", "Player name and its role here"))],
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           sectors=[sector("Sector one", [sub(), sub(), sub()], 1.3, True), sector("Sector two", [sub(), sub(), sub()]), sector("Sector three", [sub(), sub(), sub()])],
           regions=CONTENT["regions"][:3])
ALT2 = dict(CONTENT, sectors=[sector("Sector one", [sub(), sub()], 1.25, True)] + [sector(f"Sector {w}", [sub(), sub()]) for w in ("two", "three", "four", "five", "six")],
            regions=CONTENT["regions"][:4])

LS = ("A longer player", "A longer player")
LR = ("A longer player and its role here", "A longer player and its role here")
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "hub": {"icon": "building-2", "name": "Long name"},
    "sectors": [sector("A longer sector", [sub("A longer segment", LS) for _ in range(3)], 1.42, True)] +
               [sector("A longer sector", [sub("A longer segment", LS), sub("A longer segment", LS)]) for _ in range(4)],
    "panel_head": "A longer heading names the second view of the market and what it covers",
    "takeaway": "A longer takeaway line ties the regions back to the wheel, and says what the blue rings mark in full here",
    "regions": [region("A longer region name", LR) for _ in range(4)] + [region("A longer region name", ("A longer player, its role",) * 3)],
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Hub name 10. Sector 16, in up to 2 lines. Sub-segment 18, player 16, 2 players a sub-segment.
Panel head 70. Region 22, player and role 30. Takeaway 110. List a region player in hot to fill its ring blue, to tie it to the lead sector. Rings show a player's initials in place of a logo: type 2 letters, or lay the real logo over the ring.
Set hero on the one sector that carries the point: it turns navy and blue with white text. Its weight (for example 1.4) sets how much wider it is than the others.
Sectors start at the top right and run clockwise. To change the count, start from the alt file: slide 2 has 3 sectors with 3 sub-segments and 3 regions; slide 3 has 6 sectors and 4 regions. The main file has 5 sectors and 5 regions.
Each sector is one group and each region is one group; copy or delete them, or edit the wedge points by hand."""

CX, CY = 3.46, 4.02         # wheel centre
R0, R1, R2, R3 = 0.60, 0.64, 1.62, 2.70     # hub, inner ring from, inner ring to / outer ring from, outer ring to
PX = 6.62                   # side panel starts
GAP_DEG = 0.9               # white gap each side of a wedge


def clear_art(slide):
    """A white field behind the content, under every other shape, so the template's pale art stays out of the content area."""
    sh = named(box(slide, 0, 0.98, 13.33, 6.52, fill=WHITE), "Content field")
    tree = slide.shapes._spTree
    tree.remove(sh._element)
    tree.insert(2, sh._element)


def wedge(s, a0, a1, r0, r1, fill, name):
    return poly(s, arc_pts(CX, CY, r1, a0, a1) + arc_pts(CX, CY, r0, a1, a0), fill, name)


def polar(a, r):
    return CX + r * math.cos(math.radians(a)), CY + r * math.sin(math.radians(a))


def initials(g, x, y, d, fill, ink, role):
    named(box(g, x, y, d, d, fill=fill, kind=MSO_SHAPE.OVAL, paras=[("AB", 1, False)], pt=MIN_PT, color=ink, inset=0.0, floor=MIN_PT), role)


def draw(slide, c):
    clear_art(slide)
    ss = c["sectors"][:6]
    tot = sum(s["weight"] for s in ss)
    hero_i = next((i for i, s in enumerate(ss) if s.get("hero")), None)
    # the hero sector faces the side panel: it is centred on the right of the wheel
    a = -(ss[0]["weight"] / tot * 360) / 2
    for i, s in enumerate(ss):
        span = s["weight"] / tot * 360
        role = f"Sector {i + 1}"
        g = group(slide, role)
        hero = i == hero_i
        a0, a1 = a + GAP_DEG, a + span - GAP_DEG
        wedge(g, a0, a1, R2 + 0.04, R3, "1E6A96" if hero else (PALE if i % 2 else PALEST), f"{role} outer wedge")
        wedge(g, a0, a1, R1, R2, NAVY if hero else RING[1], f"{role} inner wedge")
        mx, my = polar((a0 + a1) / 2, (R1 + R2) / 2 + 0.03)
        write(g, mx - 0.5, my - 0.25, 1.0, 0.5, [(s["name"], 1, True)], f"{role} name", color=WHITE if hero else INK, floor=MIN_PT, anchor=MIDDLE, align=CTR)
        n = len(s["subs"])
        for j, b in enumerate(s["subs"]):
            sa = a0 + (a1 - a0) * j / n
            if j:
                p, q = polar(sa, R2 + 0.08), polar(sa, R3 - 0.06)
                rule(g, p[0], p[1], q[0], q[1], f"{role} spoke {j}", color=WHITE if hero else BLUE, w=1.0, dots=True)
            ma = sa + (a1 - a0) / n / 2
            tx, ty = polar(ma, (R2 + R3) / 2 - 0.03)
            ink = WHITE if hero else INK
            w = 1.16
            tb = write(g, tx - w / 2, ty - 0.32, w, 0.64, [(b["name"], 1, True)] + [(p, 1, False) for p in b["players"][:2]], f"{role} segment {j + 1}",
                       pt=MIN_PT, color=ink, floor=MIN_PT, anchor=MIDDLE, align=CTR)
        a += span
    # hub
    hg = group(slide, "Hub")
    d = R0 * 2
    named(box(hg, CX - R0, CY - R0, d, d, fill=NAVY, kind=MSO_SHAPE.OVAL), "Hub disc")
    k = 0.46
    mark(hg, c["hub"]["icon"], CX - k / 2, CY - 0.42, k, WHITE, "Hub icon", 1.7)
    write(hg, CX - R0 + 0.06, CY + 0.08, d - 0.12, 0.3, [(c["hub"]["name"], 1, True)], "Hub name", color=WHITE, floor=MIN_PT, anchor=MIDDLE, align=CTR)
    # side panel
    g = group(slide, "Panel head")
    write(g, PX, TOP, R_ - PX, 0.36, [(c["panel_head"], 1, True)], "Panel head text", pt=H_PT, color=NAVY, floor=BODY_PT, anchor=MIDDLE)
    rule(g, PX, TOP + 0.41, R_, TOP + 0.41, "Panel head rule", color=BLUE, w=2.0)
    rs = c["regions"][:5]
    top = TOP + 0.56
    n = len(rs)
    cols = 2
    rows = (n + 1) // cols
    last_alone = n % cols == 1
    gx, gy = 0.3, 0.2
    hd = 0.34
    d = 0.38
    step = 0.5
    tk_h = 0.62 if c.get("takeaway") else 0
    need = [hd + 0.06 + step * (len(rs[k]["players"][:3]) if not (last_alone and k == n - 1) else 1) for k in range(n)]
    rh = [max(need[r * cols:(r + 1) * cols]) for r in range(rows)]
    free = BOTTOM - top - tk_h - sum(rh) - gy * rows
    gy = gy + max(0.0, free) / max(1, rows)
    w2 = (R_ - PX - gx) / 2
    y = top
    for row in range(rows):
        for col in range(cols):
            i = row * cols + col
            if i >= n:
                break
            r = rs[i]
            role = f"Region {i + 1}"
            g = group(slide, role)
            alone = last_alone and i == n - 1
            x = PX if alone else PX + col * (w2 + gx)
            w = R_ - PX if alone else w2
            write(g, x, y, w, hd - 0.04, [(r["name"], 1, True)], f"{role} name", pt=H_PT, color=NAVY, floor=H_PT, anchor=MIDDLE)
            rule(g, x, y + hd, x + w, y + hd, f"{role} rule", color=BLUE, w=1.5)
            ps = r["players"][:3]
            for j, p in enumerate(ps):
                hot = j in r.get("hot", [])
                if alone:
                    pw = w2 + gx                     # on the same column edges as the regions above
                    px, py = x + (j % 2) * pw, y + hd + 0.06 + (j // 2) * step + (step - d) / 2
                    tw = pw - d - 0.2
                else:
                    px, py = x, y + hd + 0.06 + j * step + (step - d) / 2
                    tw = w - d - 0.14
                initials(g, px, py, d, NAVY if hot else PALE, WHITE if hot else NAVY, f"{role} ring {j + 1}")
                write(g, px + d + 0.1, py - 0.04, tw, d + 0.08, [(p, 1, False)], f"{role} player {j + 1}", color=INK, floor=MIN_PT, anchor=MIDDLE)
        y += rh[row] + gy
    if tk_h:
        g = group(slide, "Takeaway")
        ty = BOTTOM - tk_h
        rule(g, PX + 0.02, ty + 0.12, PX + 0.02, BOTTOM - 0.12, "Takeaway mark", color=BLUE, w=3.0)
        write(g, PX + 0.18, ty, R_ - PX - 0.18, tk_h, [(c["takeaway"], 1, False)], "Takeaway text", color=NAVY, floor=MIN_PT, anchor=MIDDLE)
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d14p20", draw, CONTENT, "s7_d14p20.pptx", NOTES)
    make("s7_d14p20", draw, [ALT, ALT2], "s7_d14p20_alt.pptx", NOTES)
    make("s7_d14p20", draw, STRESS, "s7_d14p20_stress.pptx", NOTES)
