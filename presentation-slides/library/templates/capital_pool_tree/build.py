"""Capital pool tree: one dark box splits into three to five pools, and each pool runs down a column of size, rules, holdings and use of its limit.
One idea: the tree reads across, the column reads down, and the first two pools may share their lower rows. A grey label column names the rows,
small rings show how much of the limit is in use and a dark bar closes the page."""
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_models import *
from av_models import _get

CONTENT = {
    "title": "Four public budgets are open to small firms, and most of the room\nthat the rules give them is still free", "no": 18,
    "source": "Source: Budget papers, order records. Sample figures. Notes: (1) Orders signed with firms of under 50 staff (2) Public hospitals only, as private ones buy on their own\n(3) Covers roads, bridges and rail stations",
    "root": "Public Buying Budget",
    "labels": ["Total (FY26)", "Rules for\nSmall Firms", "Orders Today\n(FY26)^^1^^", "Share of the\nRoom in Use"],
    "pools": [("Town Councils", "$84bn", ["Up to 8% of the budget may go to small firms", "Three offers for each order", "A firm has to\n- Work in the same region\n- Show two years of accounts"]),
              ("School Boards", "$37bn", ["Up to 8% of the budget may go to small firms", "Small orders need one offer"]),
              ("Hospitals", "$126bn^^2^^", ["Up to 5% of the budget may go to small firms", "All goods need a health mark", "Five orders a year at most"]),
              ("Road Office", "$58bn^^3^^", ["Up to 12% of the budget may go to small firms", "Work starts within 60 days", "Each firm needs insurance"])],
    "held": [(2, "$2.9bn", 14, 0, .30, "30%"), (1, "$0.8bn", 6, 34, .127, "13%"), (1, "$1.5bn", 6, 21, .216, "22%")],
    "close": ("handshake", "Small firms win $5.2bn of these orders today, and the rules leave room for $22.9bn. More firms need help with their first offer, as nine in ten never send one.")}
ALT = dict(CONTENT, hues=["blue", "teal", "violet"], title="Three budgets can be shown with one column each", source="Source: Budget papers, order records. Sample figures. Notes: (1) Orders signed with firms of under 50 staff",
           pools=[("Town Councils", "$84bn", CONTENT["pools"][0][2]), ("Hospitals", "$126bn", CONTENT["pools"][2][2]), ("Road Office", "$58bn", CONTENT["pools"][3][2])],
           held=[(1, "$2.0bn", 8, 2, .298, "30%"), (1, "$0.8bn", 8, 32, .127, "13%"), (1, "$1.5bn", 8, 19, .216, "22%")],
           close=("handshake", "In all three budgets, small firms use less than a third of the room that they have."))
STRESS = dict(CONTENT, title="Five budgets keep every row, plate and ring in line",
              pools=[("Town Councils", "$84bn", ["Up to 8% of the budget may go to small firms", "Three offers for each order", "Work in the same region"])] + CONTENT["pools"][1:] + [("Housing Office", "$22bn", ["No limit for small firms", "Most orders are for repairs"])],
              held=CONTENT["held"] + [(1, "$0.6bn", 5, 9, None, "No limit")],
              close=("handshake", "Small firms win $5.2bn from the four budgets with a limit, where the rules leave room for $22.9bn. The Housing Office has no limit and adds another $0.6bn."))
NOTES = "3 to 5 pools: name, size, 2 to 3 rules of up to 60 letters (a rule may hold two short sub lines, with up to four pools). Lower rows: pools joined, value held, count of name plates, how many more there are, share (None when there is no limit), share as words. The joined counts must add up to the number of pools."

HUES_ = ["blue", "blue", "teal", "violet", "amber"]           # one hue for each kind of pool, joined pools share one. The deck may pass its own as "hues"


def draw(s, c):
    linepage(s, dict(c, source=" "), c["no"])
    H = [HUES[q] for q in c.get("hues", HUES_)]
    old = _get(s, "Source line")
    old._element.getparent().remove(old._element)
    rich(s, 45, 746, 1290, 773, c["source"], 8, GREY, name="Source line")          # two lines of notes under the closing bar
    n = len(c["pools"])
    x0, x1, g = 158, 1356, 11
    w = (x1 - x0 - g * (n - 1)) / n
    A = [x0 + k * (w + g) for k in range(n)]
    M = [a + w / 2 for a in A]
    mid = (x0 + x1) / 2
    ln(s, mid, 183, mid, 191, "4A5058", 1, name="Tree line")
    ln(s, M[0], 191, M[-1], 191, "4A5058", 1, name="Tree line")
    for m in M:
        head_end(ln(s, m, 191, m, 214, "4A5058", 1, name="Tree arrow"), "triangle", "med")
    shadow(headbar(s, mid - 160, 148, mid + 160, 184, c["root"], 15.5, fill=[(0, "123A66"), (100, NAVY)], r=6, name="Root box"), 5, 2, 90, 28)
    cuts = [247, 291, 436, 552, 639]
    sidelabels(s, 38, 153, cuts, c["labels"], 13.5, rule=6)
    pt = 11.5 if n < 5 else 10.5
    for k, (name, size, rules) in enumerate(c["pools"]):
        a, b = A[k], A[k] + w
        headbar(s, a, 219, b, 247, name, 14, r=6)
        box(s, a, 247, b, 434, fill=mix(H[k][3], H[k][2], .22 if k % 2 == 0 or H[k] != H[k - 1] else .04), name="Pool panel")
        rich(s, a + 8, 250, b - 8, 290, size, 16, H[k][0], True, "c", "m", name="Pool size")
        ln(s, a + 11, 291, b - 11, 291, WHITE, 1.5, name="Pool rule")
        rich(s, a + 19, 299, b - 12, 432, "\n".join(rules), pt, "222A34", bullet="\u2022", ind=.17, bcolor=H[k][1], gap=.96, after=0, name="Pool rules")
        if k and not any(sum(h[0] for h in c["held"][:j]) < k < sum(h[0] for h in c["held"][:j + 1]) for j in range(len(c["held"]))):
            ln(s, a - g / 2, 212, a - g / 2, 639, "C9CCD1", .75, name="Column divider")
        elif k:
            ln(s, a - g / 2, 212, a - g / 2, 434, "C9CCD1", .75, name="Column divider")
    k, seed = 0, 0
    for j, (span, val, plates, more, share, txt) in enumerate(c["held"]):
        a, b = A[k], A[k + span - 1] + w
        chip(s, a, 441, b, 469, val, 14, H[k][0], "4A5565", bold=True, lw=.9, name="Value held")
        per = min(7 if span > 1 else 4, int((b - a) / 76))        # plates in a row: a name never comes closer than 12 units to the next
        if plates + (more > 0) > 2 * per:                       # two rows of plates at most, the rest is counted in words
            more, plates = more + plates - (2 * per - 1), 2 * per - 1
        cells = plates + (more > 0)
        cw = (b - a - 16) / per
        for i in range(cells):
            row, col = divmod(i, per)
            left_ = min(per, cells - row * per)
            cx = (a + b) / 2 + (col - (left_ - 1) / 2) * cw
            cy = 492 + row * 40 if cells > per else 512
            if i < plates:
                mark(s, cx, cy, c.get("plate", "Firm ") + "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i], i, 16 if n < 5 else 14, 10.5 if n < 5 else 10, room=(cw - 10, 32))
            else:
                rich(s, cx - cw / 2, cy - 11, cx + cw / 2, cy + 11, f"+ {more} more", 11, H[k][0], align="c", anchor="m", name="More plates")
        box(s, a - (5 if j == 0 else 0), 556, b, 639, fill=mix(H[k][3], H[k][2], .22 if span == 1 else .04), name="Limit panel")
        cx = (a + b) / 2 - 26
        if share is None:                                        # no limit, so no ring
            rich(s, a + 6, 584, b - 6, 612, txt, 14, H[k][0], True, "c", "m", name="Limit share")
            k += span
            continue
        donut(s, cx, 598, 30.5, 15.5, [(share, H[k][1]), (1 - share, "C3CAD5")], name="Limit ring")
        rich(s, cx + 37, 584, cx + 110, 612, txt, 14.5, H[k][0], True, anchor="m", name="Limit share")
        k += span
    swoop(s, 671, 741, c["close"][1], c["close"][0], 14)


make("capital_pool_tree", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
