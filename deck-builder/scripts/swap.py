"""Change only the bad pages of a finished deck.

  python swap.py --deck old.pptx --new fixed_pages.pptx --map 5=1,9=2 --out new.pptx

Old page 5 is replaced by page 1 of fixed_pages.pptx, old page 9 by page 2. All other pages stay as they are.
Speaker notes come with the new page. Links from other pages to a replaced page are moved to the new page.
Then make both PDFs and run same.py to prove it."""
import argparse
import copy
import io
import os
import re
import sys

from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flow as F

R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for a in ("--deck", "--new", "--map", "--out"):
        ap.add_argument(a, required=True)
    a = ap.parse_args()
    if os.path.abspath(a.out) in (os.path.abspath(a.deck), os.path.abspath(a.new)):
        F.stop("write to a new file. The old deck stays as it is.")
    prs, src = Presentation(a.deck), Presentation(a.new)
    if (prs.slide_width, prs.slide_height) != (src.slide_width, src.slide_height):
        F.stop("the two decks have different page sizes")
    old, new = list(prs.slides), list(src.slides)
    if not re.fullmatch(r"\s*\d+\s*=\s*\d+\s*(,\s*\d+\s*=\s*\d+\s*)*", a.map):
        F.stop('--map must look like 5=1,9=2 (old page = new page)')
    pairs = [tuple(int(x) for x in p.split("=")) for p in a.map.split(",")]
    if len({o for o, _ in pairs}) != len(pairs):
        F.stop("--map names the same old page twice")
    for o, n in pairs:
        if not 1 <= o <= len(old) or not 1 <= n <= len(new):
            F.stop(f"--map {o}={n}: the old deck has pages 1 to {len(old)}, the new file has 1 to {len(new)}")
    lay = {l.name: l for m in prs.slide_masters for l in m.slide_layouts}
    order, gone = list(old), {}
    for o, n in pairs:
        s = new[n - 1]
        if s.slide_layout.name not in lay:
            F.stop(f"the old deck has no layout called '{s.slide_layout.name}'. Build the new page from the old deck's own file.")
        t = prs.slides.add_slide(lay[s.slide_layout.name])
        for sh in list(t.shapes):
            sh._element.getparent().remove(sh._element)
        bg = s._element.cSld.find(qn("p:bg"))
        if bg is not None:
            t._element.cSld.insert(0, copy.deepcopy(bg))
        els = [copy.deepcopy(sh._element) for sh in s.shapes]
        for e in els:
            t.shapes._spTree.append(e)
        for root in els + ([t._element.cSld.find(qn("p:bg"))] if bg is not None else []):
            for x in list(root.iter()):
                for key in list(x.attrib):
                    if not key.startswith(R) or not x.get(key):
                        continue
                    rel = s.part.rels[x.get(key)]
                    if rel.is_external:
                        x.set(key, t.part.relate_to(rel.target_ref, rel.reltype, is_external=True))
                    elif rel.reltype == RT.IMAGE:
                        x.set(key, t.part.get_or_add_image_part(io.BytesIO(rel.target_part.blob))[1])
                    elif rel.reltype == RT.SLIDE:
                        x.getparent().remove(x)
                        print(f"note: new page {n} had a link to another page of its own file. The link was taken off. Add it again by hand.")
                        break
                    else:
                        F.stop(f"new page {n} holds a linked part ({rel.reltype.split('/')[-1]}) that this tool cannot move. "
                               "Edit the page inside the old deck.")
        note = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
        if not note.strip() and old[o - 1].has_notes_slide:
            note = old[o - 1].notes_slide.notes_text_frame.text
            if note.strip():
                print(f"note: new page {n} has no speaker notes, so the notes of old page {o} stay. Check that they still fit.")
        if note.strip():
            t.notes_slide.notes_text_frame.text = note
        order[o - 1] = t
        gone[old[o - 1].part] = t.part
    for s in order:
        for rel in s.part.rels.values():
            if not rel.is_external and rel.target_part in gone:
                rel._target = gone[rel.target_part]
    F.drop(prs, F.order_slides(prs, order))
    prs.save(a.out)
    print(f"saved {a.out}: {len(order)} pages, {len(pairs)} replaced (old pages {', '.join(str(o) for o, _ in pairs)})")


if __name__ == "__main__":
    main()
