---
status: accepted
---
# Charts are drawn as grouped PowerPoint shapes, not native charts or embedded EMFs

The gallery's charts are themselves drawn primitives (EMF+ filled rectangles, lines and strings), and native python-pptx charts cannot draw variable-width columns (marimekko, bar_mekko, stacked_bar_mekko: 93 of 290 slides), white separator strokes, connectors, bracket arrows or axis breaks, and they place labels their own way. Embedding a generated EMF would match but would not be editable. So every Type Builder draws rectangles, lines, freeforms and text boxes, grouped as one group per chart. A native-chart mode may be added later only as an explicitly looser option.

## Considered Options
- python-pptx native charts: rejected as the default (cannot express the geometry; layout engine differs).
- Generated EMF picture: rejected (not editable; it reproduces the add-in rather than an editable chart).

## Consequences
- (round 3, grill-2 Q11) The rule applies to **Chart Pictures**: a `p:sp` whose `p:spPr/a:blipFill` targets an add-in EMF (all 350; the deck has no `p:pic`, corrected in round 4). Picture bullets (`a:buBlip`, slide 205 only: 19 bullets over 5 icon files, image245-249.emf, `buSzPct` 180000) are native, editable text furniture inside a table cell. They move and scale with the cell, which a `custGeom` overlay would not. A Rebuild keeps them as they are. Generate writes them from the skill assets `assets/icons/`, which are copied from image245-249, each mapped to the value its parsed path shows (round-1 Q21). The S5 gate compares them as part of the `a:tbl` XML.
