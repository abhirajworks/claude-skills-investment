"""Two sponsor compare: two kinds of owner stand side by side under dark caps, and three grey labels on the left name the rows.
The one idea: both columns answer the same three questions in the same place, names first, then the model as a chain of verbs, then the
economics in full sentences. Takes up to 15 name plates a side and 3 or 4 points a side."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "Own Shops or Partners | Two ways to grow a cafe chain", "sub": "Both ways can reach a hundred cafes, but they need different money, different people and a different head office",
    "no": 19, "source": "", "labels": ["Sample\nNames", "Steps", "How It\nWorks Out"],
    "sides": [
        {"head": "Own Shops", "cols": 5, "names": ["Cafe A", "Cafe B", "Cafe C", "Cafe D", "Cafe E", "Bean F", "Bean G", "Bean H", "Bean I", "Bean J", "Cup K", "Cup L", "Cup M", "Cup N", "Cup O"],
         "chain": ["Rent", "Build", "Staff", "Run"],
         "points": ["**All of the profit stays:** A shop that sells Rs 2 Mn a month keeps Rs 300,000 after rent and wages, and shares it with nobody.",
                    "**Changes are quick:** A new price or a new cake is in every shop on the same morning, because there is one owner to ask. Four shops test it for two weeks, and the rest follow if the queue gets longer.",
                    "**Cash runs out first:** Each shop costs Rs 9 Mn before the first cup is sold and needs ten months to cover its own bills. A chain that opens ten a year has to find Rs 90 Mn each year before it earns anything back.",
                    "**Managers grow up inside:** A good barista can run a shop after two years and then move to the next new one."]},
        {"head": "Partner Shops", "cols": 4, "names": ["Brew P", "Brew Q", "Brew R", "Brew S", "Roast T", "Roast U", "Roast V", "", "Mug W", "Mug X", "Mug Y", ""],
         "chain": ["Choose", "Train", "Supply", "Check"],
         "points": ["**The partner pays for the shop:** A head office of thirty people can open forty cafes a year, where own shops would allow ten.",
                    "**A fee that hardly moves:** The chain earns 6% of sales each month and a margin on beans and cups. In a weak year the fee falls far less than the profit of a shop does, so banks like it.",
                    "**Someone who knows the street:** A partner from the town knows which corner is busy at eight in the morning, and sweeps the floor like an owner.",
                    "**Every change is a talk:** Each new idea has to be explained to every partner, and some say no. One dirty shop also hurts the name of all the others, so someone must visit each month."]}],
    "bar_label": "What to\nTake Away", "bar": "Own shops earn more from each cup but use far more cash. Partner shops open four times as fast and bring a small, steady fee. A chain that wants both can own the cafes in its home city and look for partners in every other town."}
ALT = dict(CONTENT, title="Two ways to open a clinic in a new town", sub="Local owners and national groups follow different steps, and each one suits a different town", no=8, labels=["Sample\nNames", "Steps", "What It\nMeans"],
           sides=[{"head": "Local Owner", "cols": 4, "names": ["Care A", "Care B", "Care C", "Care D", "Clinic E", "Clinic F", "Clinic G", "Clinic H"], "chain": ["Rent", "Open", "Learn", "Expand"],
                   "points": ["**Low cost to start:** The owner rents a small floor and buys used equipment, so the first site can open for less than Rs 8 Mn.", "**Known in the town:** Families already know the doctor, which fills most of the visits within the first three months.",
                              "**Slow to grow:** A second site needs a second trusted doctor, and most owners wait four years before they find one."]},
                  {"head": "National Group", "cols": 4, "names": ["Group P", "Group Q", "Group R", "Group S", "Net T", "Net U", "Net V", "Net W"], "chain": ["Map", "Buy", "Brand", "Scale"],
                   "points": ["**One standard:** Every site has the same rooms, prices and records, so a new one can open in ten weeks from the day of the lease.", "**Cheaper supplies:** Central buying lowers the cost of tests and materials by about a fifth against a single clinic.",
                              "**Higher fixed cost:** Rent, brand and head office need 60 visits a day before the site covers its own cost."]}],
           bar_label="Where Each\nOne Wins", bar="Local owners win on trust in small towns. National groups win on cost and speed in towns with more than 200,000 people.")
STRESS = dict(CONTENT, title="Fifteen names on each side and four long points test how much fits here", sides=[CONTENT["sides"][0], dict(CONTENT["sides"][1], cols=5, names=["Brew P", "Brew Q", "Brew R", "Brew S", "Brew T"] + ["Roast U", "Roast V", "Roast W", "Roast X", "Roast Y"] + ["Mug A", "Mug B", "Mug C", "Mug D", "Mug E"])])

NOTES = ("Names: up to 5 columns and 3 rows a side, an empty text leaves a gap. Chain: 3 to 5 single words. Points: 3 or 4 a side, up to 190 letters each, with a bold lead. "
         "Bar: up to 3 lines, with a label on two short lines.")

TONES = [("A3DAD2", "EAF6F4", "DDF1EE"), ("B9CBEA", "EBF0F9", "E1E9F5")]


def draw(s, c):
    g = Stage(s)
    page_rule(g, c, c["no"])
    g.vivid = True
    for (y, h, r), t in zip(((195, 157, 3), (357, 35, 6), (397, 241, 3)), c["labels"]):
        g.pill(47, y, 132, h, r=r, fill="D9DADD", name="Row label")
        g.text(49, y, 128, h, t, 16, "1B2430", True, "c", "m", name="Row label words")
    g.line(773, 142, 773, 638, "C3C7CD", 1.0, name="Divider")
    for x0, d, (a, b, body) in zip((195, 792), c["sides"], TONES):
        g.pill(x0, 143.5, 560, 208, r=12, fill=WHITE, line=HUE["teal"][2] if x0 < 500 else HUE["blue"][2], lw=1.0, name="Side frame")
        g.frame(x0 + 5, 149, 550, 47.5, r=10, corners="tl tr", fill=NAVY, name="Side cap")
        g.text(x0 + 10, 149, 540, 47, d["head"], 16, WHITE, True, "c", "m", name="Side head")
        n, N = d["cols"], d["names"]
        rows_ = math.ceil(len(N) / n)
        cw, rh = 552 / n, (344 - 204) / max(rows_, 2)
        for i in range(1, n):
            g.line(x0 + 4 + i * cw, 210, x0 + 4 + i * cw, 332, "C9CDD2", .9, name="Name divider")
        for i, nm in enumerate(N):
            if nm:
                cx, cy = x0 + 4 + (i % n) * cw, 204 + (i // n) * rh
                k = (i * 5 + (0 if x0 < 500 else 7)) % 12
                own = None if i < 12 else (VIOLET, HUE["coral"][0], HUE["green"][0])[i % 3]      # past twelve the marks repeat, so the hue changes
                tall = i % 5 in (1, 3)                    # some marks stand over their names, some are large, as real logos do
                if tall:
                    z = min(46, rh - 3)
                    g.logo(cx + 10, cy + (rh - z) / 2, cw - 20, z, nm, k, pt=11.5 if n < 5 else 11, ms=z - 17, stack=True, caps=False, color=own)
                else:
                    big = i % 5 == 2
                    g.logo(cx + 10, cy, cw - 20, rh, nm, k, pt=(15 if big else 12.5) if n < 5 else (12.5 if big else 11.5), ms=(32 if big else 25) if n < 5 else (24 if big else 21), caps=False, color=own)
        g.pill(x0, 357, 560, 35, r=6, fill=[(0, a), (100, b)], ang=0, name="Model strip")
        ws = [width(w, 15.5) * K for w in d["chain"]]
        x = x0 + 280 - (sum(ws) + 34 * (len(ws) - 1)) / 2
        for i, (w, t) in enumerate(zip(ws, d["chain"])):
            g.text(x, 357, w + 12, 35, t, 15.5, "1E2B3A", anchor="m", name="Model step", check=False)
            if i < len(ws) - 1:
                g.icon("arrow-right", x + w + 8, 365.5, 18, "1E2B3A", 1.5, name="Model arrow")
            x += w + 34
        g.rect(x0, 397, 560, 241, fill=body, name="Economics panel")
        P = d["points"]
        for pt in (12.5, 12, 11.5, 11, 10.5):               # the largest size that leaves clear air between the points
            hs = [g.height(p, pt, 518, .96) for p in P]
            gap = min(26, (241 - 24 - sum(hs)) / max(1, len(P) - 1))
            if gap >= 11:
                break
        y = 397 + (241 - sum(hs) - gap * (len(P) - 1)) / 2
        if gap < 3:
            WARN.append(f"FIT points too tall in {d['head']}: gap {gap:.0f}")
        for p, h in zip(P, hs):
            chevron(g, x0 + 9, y + pt * .86, 13, 13, HUE["teal"][1] if x0 < 500 else HUE["blue"][1], .55)
            g.text(x0 + 29, y, 520, h, p, pt, "1B222B", gap=.96, name="Point")
            y += h + gap
    closing_bar(g, c["bar"], label=c["bar_label"], pt=12.5)


make("two_sponsor_compare", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
