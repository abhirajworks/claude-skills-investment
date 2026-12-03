"""Blank design template: share shift. The market at two dates stands as two full columns, each cut into the players' shares in the
same order. A ribbon joins each player's share at the first date to its share at the second, so a ribbon that widens is a player
that gained and one that narrows lost. The company's ribbon carries the one bright colour; other gainers are pale blue and losers
grey. At the right each player carries its new share and its change in points, both worked from the shares, with its reason in a
second line; the company's change is the hero number, set on its own ribbon end with the line that says what it means. One finding
and a closing line sit under a rule at the foot. All words live in CONTENT; draw() holds layout only. Works for 3 to 8 players."""
import math

from qkit import (BODY_PT, BOTTOM, HERO_PT, INK, L, MIDDLE, NAVY, PP_ALIGN, R_, TOP,
                  bold_leads, group, lead_run, make, plain, poly, rule, tidy_footer, write)
from kit import RED, STATE, _width, lines_needed  # noqa: E402

SEG = "9AAEBB"                      # the other players' shares in the columns
MID = "9DB8CE"                     # the company flow: mid tint, its edges in the bright colour
GAIN = "C9DEEC"                     # ribbon of a player that gained
LOSS = "E3E6E9"                     # ribbon of a player that lost
SOFT = "56636D"                     # reasons: quieter than the figures, still 4.5 to 1 on white


def p(name, a, b, why="Short reason for the move, in a few words"):
    return {"name": name, "first": a, "second": b, "why": why}


CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "dates": ["Date one", "Date two"],
    "measure": "Share of market sales, 100% = Rs XX Cr and Rs XX Cr",
    "unit": "pts",
    "players": [
        p("Company name", 14, 21),
        p("Player name two", 26, 23),
        p("Player name three", 19, 17),
        p("Player name four", 12, 15),
        p("Player name five", 9, 7),
        p("All others", 20, 17),
    ],
    "lit": 0,
    "hero_line": "of market share won by the company between the two dates, the most of any player in the market",
    "finding": "Finding heading | Short supporting line goes here, to say who gave up the share, how fast it moved and why it moved",
    "close": "What it means | Closing line says whether the gain can last, what would reverse it and what the company must do next",
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           players=[p("Company name", 30, 38, "Short reason for the move, in a few more words here"),
                    p("Player name two", 45, 40, "Short reason for the move, in a few more words here"),
                    p("All others", 25, 22, "Short reason for the move, in a few more words here")],
           hero_line="of market share won by the company between the two dates, the most of any player in the market, and how it was won")
ALT2 = dict(CONTENT, players=CONTENT["players"][:5] + [p("Player name six", 4, 6), p("Player name seven", 3, 2), p("All others", 13, 9)], lit=3)

STRESS = dict(CONTENT, title="Action title states the finding in one full sentence and runs to the very end of the second title line here",
              source="Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
              dates=["Date one XXXX", "Date two XXXX"], measure="Share of market sales by value, 100% = Rs X,XXX Cr and Rs X,XXX Cr",
              players=[dict(x, name="A longer player name", why="A longer reason for the move in this line") for x in ALT2["players"]],
              hero_line="of market share won by the company between the two dates, the most of any player in the market here",
              finding="A longer finding heading | A longer supporting line goes here, to say who gave up the share, how fast it moved and why",
              close="What it means for us | A longer closing line says whether the gain can last, what would reverse it and what the company must do")

# the critic's round 1 case: reactive dye share in the west, 8 rows that add to 100 at both dates, one sliver at 3.2%
CRIT = dict(CONTENT, title="The company took 4.2 points of reactive dye share in three years, most of it from two importers",
            dates=["FY2022", "FY2025"], measure="Share of reactive dye sales in the west, 100% = Rs 1,850 Cr and Rs 2,310 Cr",
            players=[p("Company", 9.3, 13.5, "New mill contracts in Surat and Bhiwandi"),
                     p("Atul", 18.4, 18.9, "Held price, added a plant line"),
                     p("Colourtex", 15.2, 14.6, "Lost two Surat mills on price"),
                     p("Importer A", 14.1, 11.2, "Import duty raised landed cost"),
                     p("Importer B", 11.8, 9.4, "Import duty raised landed cost"),
                     p("Bodal", 9.6, 10.8, "Won exports, kept home share"),
                     p("Jay Chemical", 3.2, 3.6, "Small, steady, niche shades"),
                     p("All others", 18.4, 18.0, "Small mills, little change")],
            hero_line="of reactive dye share won since FY2022, the most of any maker in the west",
            finding="Who lost | The two importers gave up 5.3 points between them once the duty rose, more than the company gained",
            close="What it means | The gain rests on the duty, and if it falls the importers can win back the Surat mills on price")

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Dates 14. Measure line 80. Unit 4. Player name 22. Reason 44, one line (leave it
empty to show none). Hero line 110. Finding and closing line 130 each, the lead words before the bar in bold.
players: 3 to 8, in the order they stack from the top; put All others last. first and second are the shares at the two dates (each
set adds to 100); the share labels, the change in points and its sign are all worked from them, never typed. lit is the company
(0 is the first): its ribbon takes the bright colour and its change becomes the hero number. Columns and ribbons are drawn to
scale. Labels that would touch step apart and keep a leader to their share. Each player is one group."""

C1, C2, CW = 3.55, 7.05, 0.7        # the two columns
NX1 = C1 - 0.12                     # left labels end here
RLX = C2 + CW + 0.16                # right labels
GAP = 0.045


def tall(t, pt, w, bold=False):
    return lines_needed(plain(t), pt, bold, w - 0.02) * pt * 1.2 / 72 + 0.08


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


def ease(a, b, u):
    return a + (b - a) * (1 - math.cos(math.pi * u)) / 2


def pct(v):
    return f"{v:.1f}%"


def pts(v, unit):
    return f"{'+' if v > 0.05 else ('-' if v < -0.05 else '')}{abs(v):.1f} {unit}"


def draw(s, c):
    ps = c["players"]
    n = len(ps)
    lit_i = c["lit"]
    w_r = R_ - RLX
    # headings over the two columns, the measure between them
    gh = group(s, "Column headings")
    mh = 0.3
    write(gh, L, TOP - 0.02, R_ - L, mh, [(c["measure"], 1, False)], "Measure line", color=INK, anchor=MIDDLE)
    if _width(c["measure"], BODY_PT, False) > R_ - L - 0.1:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the measure line runs past one line; shorten it")
    for j, (x, d) in enumerate(zip((C1, C2), c["dates"])):
        dw = max(_width(d, 16, True) + 0.12, CW)
        write(gh, x + CW / 2 - dw / 2, TOP + 0.4, dw, 0.34, [(d, 1, True)], f"Date {j + 1}", pt=16, color=NAVY, anchor=MIDDLE,
              align=PP_ALIGN.CENTER)
    # the finding and the closing line under a rule at the foot
    fw = (R_ - L - 0.4) / 2
    fh = max(tall(c["finding"], BODY_PT, fw), tall(c["close"], BODY_PT, fw))
    fy = BOTTOM - fh
    gf = group(s, "Foot")
    rule(gf, L, fy - 0.12, R_, fy - 0.12, "Foot rule", color=NAVY, w=1.0)
    for k, (key, x) in enumerate((("finding", L), ("close", L + fw + 0.4))):
        tb = write(gf, x, fy, fw, fh, [(plain(c[key]), 1, False)], "Finding line" if k == 0 else "Closing line", color=INK)
        bold_leads(tb, [c[key]])
    y0, y1 = TOP + 0.86, fy - 0.34
    room = y1 - y0 - GAP * (n - 1)
    t1, t2 = sum(x["first"] for x in ps), sum(x["second"] for x in ps)
    a, b = y0, y0
    cuts = []
    for x in ps:
        h1, h2 = x["first"] / t1 * room, x["second"] / t2 * room
        cuts.append((a, a + h1, b, b + h2))
        a += h1 + GAP
        b += h2 + GAP
    lh = 0.28
    # right label heights: the share line, then the reason; the company's carries the hero instead
    nw = _width(pts(ps[lit_i]["second"] - ps[lit_i]["first"], c["unit"]), HERO_PT, True) + 0.14
    hl_h = tall(c["hero_line"], BODY_PT, w_r - nw - 0.08)
    hero_h = max(0.62, hl_h)
    rh = [lh + (hero_h if i == lit_i else 0) for i, x in enumerate(ps)]
    left = spread([(q[0] + q[1]) / 2 - lh / 2 for q in cuts], [lh] * n, y0 - 0.02, y1, 0.02)
    right = spread([(q[2] + q[3]) / 2 - lh / 2 for q in cuts], rh, y0 - 0.02, y1 + 0.1, 0.06)
    if right[0] < y0 - 0.04 or left[0] < y0 - 0.04:
        STATE["warn"].append(f"FIT slide {STATE['slide']}: the player labels need more height than the columns have; "
                             f"drop some reasons or join small players into All others")
    for i, (x, (a0, a1, b0, b1)) in enumerate(zip(ps, cuts)):
        role = f"Player {i + 1}"
        g = group(s, role)
        lit = i == lit_i
        d = x["second"] - x["first"]
        up = d >= 0
        # ribbon first, so the columns sit on top of its ends
        top, bot = [], []
        xa, xb = C1 + CW, C2
        for k in range(25):
            u = k / 24
            top.append((xa + (xb - xa) * u, ease(a0, b0, u)))
            bot.append((xa + (xb - xa) * u, ease(a1, b1, u)))
        # the company's flow: a mid tint with the bright colour on its edges, so the move reads without a solid block
        poly(g, top + bot[::-1], MID if lit else (GAIN if up else LOSS), f"{role} ribbon", line=RED if lit else None, lw=1.5)
        poly(g, [(C1, a0), (C1 + CW, a0), (C1 + CW, a1), (C1, a1)], NAVY if lit else SEG, f"{role} first share")
        poly(g, [(C2, b0), (C2 + CW, b0), (C2 + CW, b1), (C2, b1)], NAVY if lit else SEG, f"{role} second share")
        # left label: name and first share, ending at the column
        t1_ = pct(x["first"])
        sw = _width(t1_, BODY_PT, True) + 0.08
        write(g, NX1 - sw, left[i], sw, lh, [(t1_, 1, True)], f"{role} first value", color=NAVY, anchor=MIDDLE, align=PP_ALIGN.RIGHT)
        write(g, L, left[i], NX1 - sw - 0.08 - L, lh, [(x["name"], 1, lit)], f"{role} name", color=NAVY if lit else INK,
              anchor=MIDDLE, align=PP_ALIGN.RIGHT)
        if lit:                                   # the company's two share figures carry the bright colour as a short bar under each
            rule(g, NX1 - 0.05 - _width(t1_, BODY_PT, True), left[i] + lh / 2 + 0.13, NX1 - 0.05, left[i] + lh / 2 + 0.13, f"{role} first value mark", color=RED, w=2.25)
            w2 = _width(pct(x["second"]), BODY_PT, True)
            rule(g, RLX + 0.05, right[i] + lh / 2 + 0.13, RLX + 0.05 + w2, right[i] + lh / 2 + 0.13, f"{role} second value mark", color=RED, w=2.25)
        ym, yl = (a0 + a1) / 2, left[i] + lh / 2
        if abs(ym - yl) > 0.02:
            rule(g, NX1 + 0.02, yl, C1 - 0.03, ym, f"{role} first leader", color=SEG, w=0.75)
        # right label: second share and the change, then the reason or, for the company, the hero
        ym, yr = (b0 + b1) / 2, right[i] + lh / 2
        if abs(ym - yr) > 0.02:
            rule(g, C2 + CW + 0.03, ym, RLX - 0.03, yr, f"{role} second leader", color=SEG, w=0.75)
        # one running line, not columns: the share in bold, then the change, then the reason in a quieter grey
        tb = write(g, RLX, right[i], w_r, lh, [(pct(x["second"]), 1, True)], f"{role} second value", color=NAVY, anchor=MIDDLE)
        if lit:
            lead_run(tb, f", {'up' if up else 'down'} from {pct(x['first'])}", NAVY)
        else:
            lead_run(tb, f", {pts(d, c['unit'])}", NAVY)
            if x.get("why"):
                lead_run(tb, f". {x['why']}", SOFT)
        need = _width(pct(x["second"]), BODY_PT, True) + _width(f", {pts(d, c['unit'])}. {x.get('why', '')}", BODY_PT, False)
        if not lit and need > w_r - 0.04:
            STATE["warn"].append(f"FIT slide {STATE['slide']}: the reason for {x['name']} runs past one line; shorten it")
        if lit:
            write(g, RLX, right[i] + lh - 0.04, nw, 0.62, [(pts(d, c["unit"]), 1, True)], "Hero number", pt=HERO_PT, color=NAVY,
                  anchor=MIDDLE)
            write(g, RLX + nw + 0.08, right[i] + lh - 0.04 + max(0.0, (0.62 - hl_h) / 2), w_r - nw - 0.08, hl_h, [(c["hero_line"], 1, False)],
                  "Hero line", color=INK)
    tidy_footer(s)


if __name__ == "__main__":
    make("share_shift", draw, CONTENT, "share_shift.pptx", NOTES)
    make("share_shift", draw, [ALT, ALT2], "share_shift_alt.pptx", NOTES)
    make("share_shift", draw, [STRESS, CRIT], "share_shift_stress.pptx", NOTES)
