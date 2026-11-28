"""Join finished one slide files into one deck, in the order given. Works on any machine, no PowerPoint needed.

  python join.py --out deck.pptx slide_a.pptx slide_b.pptx slide_c.pptx

Every file comes from fill.py, so all share one template and the layouts match by name. Shapes are copied as they
are, so everything stays editable. The first file gives the deck its template."""
import argparse
import copy
import sys

from pptx import Presentation


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("files", nargs="+")
    a = ap.parse_args()
    deck = Presentation(a.files[0])
    layouts = {l.name: l for l in deck.slide_layouts}
    for f in a.files[1:]:
        src = Presentation(f)
        for s in src.slides:
            lay = layouts.get(s.slide_layout.name)
            if lay is None:
                sys.exit(f"STOP: {f} uses layout '{s.slide_layout.name}', which the first file does not have")
            new = deck.slides.add_slide(lay)
            for sh in list(new.shapes):
                sh._element.getparent().remove(sh._element)
            for sh in s.shapes:
                new.shapes._spTree.insert_element_before(copy.deepcopy(sh._element), "p:extLst")
            if s.has_notes_slide and s.notes_slide.notes_text_frame.text:
                new.notes_slide.notes_text_frame.text = s.notes_slide.notes_text_frame.text
    deck.save(a.out)
    print("joined", len(deck.slides), "slides into", a.out)


if __name__ == "__main__":
    main()
