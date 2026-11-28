"""Builder D helpers for batch 7. ground(): a plain white sheet at the very back of the content area, below the title rule, so the template's
background art stays out of the content. Analysts leave it alone; it carries no text."""
from qkit import WHITE, box, named

def ground(slide):
    sh = named(box(slide, 0, 0.985, 13.3333, 7.5 - 0.985, fill=WHITE), "Content ground (keeps template art out of the content)")
    tree = slide.shapes._spTree
    tree.remove(sh._element)
    tree.insert(2, sh._element)
    return sh
