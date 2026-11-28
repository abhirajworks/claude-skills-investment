"""Blank design template: a statistics cascade. A navy panel states the whole sample, with one hero number and the headline points.
A shallow wedge narrows it to the main cuts: each cut has a bold name with its count, then key figures in columns and a
split bar of the mix. A second wedge narrows to the last findings, one line each, with a figure at the left.
Form taken from a professional deck page, and made clearer. All words live in CONTENT; draw() holds layout only.
Takes 2 to 3 cuts, 2 to 3 figures a cut, 2 to 4 mix parts, and 1 to 3 findings. Needs qkit.py in this folder. All editable, no pictures.
Each cut and each finding is one named group."""
from qkit import (BLUE, BODY_PT, BOTTOM, H_PT, HERO_PT, INK, L, MIDDLE, MIN_PT, NAVY, PALE, PALEST, PP_ALIGN, R_, TOP, WHITE,
                  bullets, box, bold_leads, group, make, named, plain, poly, rule, tidy_footer, write)

CTR = PP_ALIGN.CENTER
MIX = [PALE, "7FB0D2", BLUE, NAVY]
LIGHT = (PALE, "7FB0D2")


def fig(value="XX%", head="Median spread", line="Above and below the price"):
    return {"value": value, "head": head, "line": line}


def cut(name, count, weights=(26, 57, 17)):
    return {"name": name, "count": count, "figures": [fig(), fig("XX%", "Mean spread", "Above and below the price"), fig("XX%", "Stock and cash mix", "Share of the cut")], "mix": [{"label": f"Type {w}", "share": s, "value": "XX%"} for w, s in zip("ABCD", weights)]}


def finding(value, text):
    return {"value": value, "head": "Of the sample", "text": text}


F = "Pricing period | of 20 days is the most common, used in XX% of the sample"
F2 = "Asymmetric collars | make up XX% of the sample, with the rest close to even"

CONTENT = {
    "title": "Action title states the finding in one full sentence",
    "source": "Source: add source",
    "hero": {"value": "XX", "label": "Items in the sample"},
    "points": ["Of XX deals since 2003, XX% used floating collars and XX% used fixed collars",
               "Among deals with collars, XX% had walk-away rights for one side or both",
               "Walk-away rights ran XX% to the target, XX% to the acquirer and XX% to both",
               "No merger of equals in the sample used a collar"],
    "mix_head": "Mix by type",
    "cuts": [dict(cut("Floating collars", "N = XX", (26, 57, 17)), figures=[dict(fig(), hero=True), fig(), fig()]), cut("Fixed collars", "N = XX", (18, 64, 18))],
    "findings": [finding("XX%", F), finding("XX%", F2)],
}

ALT = dict(CONTENT, title="Action title states the finding in one full sentence, and this one runs on to a second line to test the fit",
           cuts=CONTENT["cuts"] + [cut("Cut name three", "N = XX", (40, 40, 20))], findings=[finding("XX%", F)])
ALT2 = dict(CONTENT, cuts=[dict(cut("Cut name one", "N = XX", (30, 30, 25, 15)), figures=[fig(), fig()]), dict(cut("Cut name two", "N = XX", (10, 50, 25, 15)), figures=[fig(), fig()])],
            findings=[finding("XX%", F), finding("XX%", F), finding("XX%", F)])

LF = "Lead words | of a longer finding go here, then the line says what it means, on what share of the sample, over what period and with what limits on the basis"
STRESS = {
    "title": "Action title states the finding in one full sentence and runs to the very end of the second title line here",
    "source": "Source: add source, with the file, the sheet, the period and the basis of each number set out in one long line across the foot of the page",
    "hero": {"value": "1,250", "label": "Items in the sample, long"},
    "points": ["A longer first headline point says how the sample splits, with XX% one way and the rest the other, and why it matters",
               "A longer second headline point says what share carries the feature, at XX%, and with what limits",
               "A longer third headline point says what stands out, with only XX% outside the pattern here"],
    "mix_head": "Mix by type of deal",
    "cuts": [dict(cut("A longer cut name", "N = 1,250"), figures=[fig("125.5%", "A longer measure", "A longer line on the measure")] * 3) for _ in range(2)],
    "findings": [finding("125.5%", LF), finding("125.5%", LF)],
}

NOTES = """How to fill this page.
Character limits, spaces included. Title 110. Hero number 6, hero label 26. Headline points 105 each, up to 4, with the one key figure in each set in bold.
Cut name 22, count 12. Figure value 7, figure heading 18, figure line 30. Set hero on the one figure that matters most: it steps up to 40 pt. Mix parts 8 each; set share and the bar draws itself, then type the value.
Finding figure 7, heading 18, finding line 150, with bold lead words.
The wedges say the page narrows from the whole sample to the cuts, then to the last findings. To change the count, start from the alt file:
slide 2 has 3 cuts and 1 finding, slide 3 has 2 figures a cut, 4 mix parts and 3 findings. The main file has 2 cuts and 2 findings.
Each cut and each finding is one group, so copy or delete it and close up the gap."""

PANEL_H = 1.38
WEDGE_H = 0.2
GAPW = 0.06             # gap each side of a wedge
LAB_W = 2.0             # cut label
HERO_W = 2.65           # hero number block
MIX_W = 3.4             # mix bar column


def clear_art(slide):
    """A white field behind the content, under every other shape, so the template's pale art stays out of the content area."""
    sh = named(box(slide, 0, 0.98, 13.33, 6.52, fill=WHITE), "Content field")
    tree = slide.shapes._spTree
    tree.remove(sh._element)
    tree.insert(2, sh._element)


def wedge(s, y, name):
    mid, half = (L + R_) / 2, 1.3
    poly(s, [(mid - half, y), (mid + half, y), (mid, y + WEDGE_H)], "7FB0D2", name)


def bold_key(tb, key="XX%"):
    """Bold the one key figure in each line."""
    for p in tb.text_frame.paragraphs:
        r = p.runs[0]
        t = r.text
        i = t.find(key)
        if i < 0:
            continue
        size, color = r.font.size, r.font.color.rgb
        r.text = t[:i]
        for part, b in ((key, True), (t[i + len(key):], False)):
            n = p.add_run()
            n.text = part
            n.font.name, n.font.size, n.font.bold = r.font.name, size, b
            n.font.color.rgb = color


def draw(slide, c):
    clear_art(slide)
    # the whole sample
    g = group(slide, "Sample panel")
    named(box(g, L, TOP, R_ - L, PANEL_H, fill=NAVY), "Sample panel fill")
    hp = c["hero"]
    write(g, L + 0.2, TOP + 0.1, HERO_W - 0.3, 0.74, [(hp["value"], 1, True)], "Hero number", pt=40, color=WHITE, floor=HERO_PT, anchor=MIDDLE)
    write(g, L + 0.2, TOP + 0.84, HERO_W - 0.3, 0.42, [(hp["label"], 1, False)], "Hero label", color=WHITE, floor=MIN_PT)
    rule(g, L + HERO_W, TOP + 0.16, L + HERO_W, TOP + PANEL_H - 0.16, "Hero rule", color=PALE, w=1.0)
    tb = write(g, L + HERO_W + 0.22, TOP + 0.08, R_ - L - HERO_W - 0.42, PANEL_H - 0.16, [(plain(p), 1, False) for p in c["points"]], "Headline points",
               color=WHITE, floor=MIN_PT, anchor=MIDDLE)
    bold_key(tb)
    bullets(tb, PALE)
    y = TOP + PANEL_H + GAPW
    wedge(slide, y, "Wedge one")
    y += WEDGE_H + GAPW
    # room for cuts and findings
    cuts = c["cuts"][:3]
    fs = c["findings"][:3]
    wedge_room = WEDGE_H + 2 * GAPW
    head_h = 0.0
    fh = 0.7
    room = BOTTOM - y - wedge_room - fh * len(fs) - 0.06 * (len(fs) - 1)
    ch = (room - 0.1 * (len(cuts) - 1)) / len(cuts)
    x0 = L + LAB_W + 0.18
    fx1 = R_ - MIX_W - 0.25
    for i, k in enumerate(cuts):
        role = f"Cut {i + 1}"
        g = group(slide, role)
        write(g, L, y + 0.04, LAB_W - 0.08, ch - 0.08, [(k["name"], 1, True), (k["count"], BODY_PT / H_PT, False)], f"{role} name", pt=H_PT, color=NAVY,
              floor=BODY_PT, anchor=MIDDLE)
        fgs = k["figures"][:3]
        fw = (fx1 - x0) / len(fgs)
        for j, f in enumerate(fgs):
            fx = x0 + j * fw
            write(g, fx, y - 0.06, fw - 0.12, ch + 0.12, [(f["value"], (40 if f.get("hero") else 22) / BODY_PT, True), (f["head"], 1, True), (f["line"], 1, False)], f"{role} figure {j + 1}",
                  color=INK, floor=BODY_PT, anchor=MIDDLE)
            tb = g.shapes[-1]
            for r in tb.text_frame.paragraphs[0].runs:
                r.font.color.rgb = __import__("qkit").rgb(NAVY)
            if j:
                rule(g, fx - 0.1, y + 0.12, fx - 0.1, y + ch - 0.12, f"{role} figure rule {j}", color=PALE, w=0.75)
        mx = R_ - MIX_W
        write(g, mx, y + 0.04, MIX_W, 0.28, [(c["mix_head"], 1, True)], f"{role} mix head", color=NAVY, floor=MIN_PT, anchor=MIDDLE)
        tot = sum(m["share"] for m in k["mix"])
        x = mx
        by = y + 0.34
        bh = ch - 0.34 - 0.34
        for j, m in enumerate(k["mix"]):
            w = MIX_W * m["share"] / tot
            last = j == len(k["mix"]) - 1
            tone = MIX[j + (4 - len(k["mix"]))]
            named(box(g, x, by, w if last else w - 0.02, bh, fill=tone), f"{role} mix bar {j + 1}")
            write(g, x, by, w - 0.02, bh, [(m["value"], 1, True)], f"{role} mix value {j + 1}", color=INK if tone in LIGHT else WHITE, floor=MIN_PT, anchor=MIDDLE, align=CTR)
            write(g, x, by + bh + 0.02, w - 0.02, 0.28, [(m["label"], 1, False)], f"{role} mix label {j + 1}", color=INK, floor=BODY_PT)
            x += w
        if i < len(cuts) - 1:
            rule(g, L, y + ch + 0.05, R_, y + ch + 0.05, f"{role} rule", color=PALE, w=0.75)
        y += ch + 0.1
    y += GAPW - 0.16
    wedge(slide, y, "Wedge two")
    y += WEDGE_H + GAPW
    for i, f in enumerate(fs):
        role = f"Finding {i + 1}"
        g = group(slide, role)
        write(g, L, y - 0.03, LAB_W - 0.08, fh + 0.06, [(f["value"], 1, True), (f["head"], BODY_PT / H_PT, False)], f"{role} figure", pt=H_PT, color=NAVY, floor=H_PT, anchor=MIDDLE)
        tb = write(g, x0, y, R_ - x0, fh, [(plain(f["text"]), 1, False)], f"{role} text", color=INK, floor=MIN_PT, anchor=MIDDLE)
        bold_leads(tb, [f["text"]])
        if i < len(fs) - 1:
            rule(g, L, y + fh + 0.03, R_, y + fh + 0.03, f"{role} rule", color=PALE, w=0.75)
        y += fh + 0.06
    tidy_footer(slide)


if __name__ == "__main__":
    make("s7_d15p12", draw, CONTENT, "s7_d15p12.pptx", NOTES)
    make("s7_d15p12", draw, [ALT, ALT2], "s7_d15p12_alt.pptx", NOTES)
    make("s7_d15p12", draw, STRESS, "s7_d15p12_stress.pptx", NOTES)
