"""Read the look of a deck the user gives, so a new deck can match it.

  python look.py deck.pptx look.json

It writes the title font, the body font and the main colour. Look at the deck's pictures and correct the file by eye:
the counts are only a first guess."""
import collections
import colorsys
import json
import sys

from pptx import Presentation
from pptx.oxml.ns import qn


def main(src, out):
    prs = Presentation(src)
    theme = {}
    for r in prs.slide_masters[0].part.rels.values():
        if r.reltype.endswith("/theme"):
            from lxml import etree
            x = etree.fromstring(r.target_part.blob)
            for n in ("dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4"):
                e = x.find(".//" + qn("a:" + n))
                if e is not None and len(e):
                    theme[n] = e[0].get("val") if e[0].tag.endswith("srgbClr") else e[0].get("lastClr")
            for n in ("majorFont", "minorFont"):
                e = x.find(".//" + qn("a:" + n) + "/" + qn("a:latin"))
                theme[n] = e.get("typeface") if e is not None else ""
    big, small, colours = collections.Counter(), collections.Counter(), collections.Counter()
    for s in prs.slides:
        for sh in s.shapes:
            if sh.has_text_frame:
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        f = r.font.name
                        if f and not f.startswith("+"):
                            (big if (r.font.size and r.font.size.pt >= 20) else small)[f] += len(r.text)
            for c in sh._element.iter(qn("a:srgbClr")):
                colours[c.get("val").upper()] += 1
            for c in sh._element.iter(qn("a:schemeClr")):
                v = theme.get({"tx1": "dk1", "tx2": "dk2", "bg1": "lt1", "bg2": "lt2"}.get(c.get("val"), c.get("val")))
                if v:
                    colours[v.upper()] += 1

    def strong(h):
        _, l, s = colorsys.rgb_to_hls(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
        return s > 0.25 and 0.08 < l < 0.6
    top = [c for c, _ in colours.most_common() if strong(c)][:5]
    k = dict(title=(big.most_common(1) or [(theme.get("majorFont"), 0)])[0][0], body=(small.most_common(1) or [(theme.get("minorFont"), 0)])[0][0],
             main=(top or [theme.get("accent1") or "0F2650"])[0], other_colours=top[1:])
    json.dump(k, open(out, "w", encoding="utf-8"), indent=1)
    print(json.dumps(k, indent=1))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    main(*sys.argv[1:])
