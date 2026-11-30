# Presentation Charts

The language of the presentation-charts skill: recreating the 290-slide chart gallery as editable PowerPoint shapes, and drawing new charts in the same visual language.

## Source material

**Gallery**:
The original 290-slide PowerPoint chart gallery deck. It is the ground truth for every claim.
_Avoid_: deck (ambiguous with rebuilt output), template

**Chart Picture**:
One rectangle (`p:sp`) on a gallery slide whose `a:blipFill` is an EMF made by the charting add-in. All 350 are `p:sp`; the deck has no `p:pic`. It is identified by its EMF fill, not by its `title` attribute (47 of 350 have no title).
_Avoid_: chart object, image, the original charting tool Chart (as an identifier)

**Primitive**:
One drawing record inside a Chart Picture's EMF+ stream (filled rectangle, line, path, string). Primitives are the unit of comparison.
_Avoid_: element, record (when meaning the drawn thing)

## Taxonomy

**Chart Type**:
One of the catalogued kinds of chart (for example `marimekko`, `waterfall`), defined by geometry, not by data meaning. Each Chart Type has exactly one Type Builder.
_Avoid_: chart kind, template

**Variant**:
A named, recurring configuration of one Chart Type that the same Type Builder draws by setting options.
_Avoid_: subtype

**Feature**:
One visible, optional piece of chart furniture (connector, data row, side column, axis break, ...). It belongs to a Chart Picture, not to a slide.
_Avoid_: option (an option is the Type Builder's parameter that draws a Feature)

**Derived Feature**:
A Feature detected mechanically from a chart's Primitives by a written rule.
_Avoid_: auto tag

**Semantic Feature**:
A Feature that needs a judgement about meaning (sort order, profile columns), and so is tagged by hand.
_Avoid_: hand feature, manual tag

**Series**:
One data series of a stacked chart. A Series is not the same as a fill colour: one colour can appear twice in one stack.
_Avoid_: colour (as an identifier)

**Dashboard**:
A gallery slide that carries more than one Chart Picture.
_Avoid_: multi-chart slide, combo (combo is a Chart Type)

**Sub-chart**:
One Chart Picture on a Dashboard, with its own Chart Type and Features.

**Primary Type**:
The Chart Type a slide is filed under: the type of its largest Chart Picture.

**Bar / Column**:
"Column" is vertical and "Bar" is horizontal, except in the vendor name **Variable-width Bar**, which is vertical variable-width columns of one value.
_Avoid_: using "bar" for a vertical shape anywhere except `bar_mekko`

## Chart furniture

**Separator Stroke**:
The white line drawn along the shared edges of touching segments; segments themselves are drawn edge to edge with no gap.
_Avoid_: gap, border, outline

**Pen Class**:
The role of one non-solid pen, decided by its geometry rather than its dash style (ADR-0016): Connector, Breakout Line, Diff Guide, Marker, Plot Span, Legend Sample, or Fragment. The Pen Class, not the pen's name or style, decides which Feature the pen is.
_Avoid_: dashed mark, dash type

**Connector**:
A dashed line whose two ends sit on matching segment edges or step tops of adjacent columns or rows, and which is visible on the slide.
_Avoid_: link line, bridge

**Breakout Line**:
A dashed line from the corners of a broken-out segment to the stack that expands it; part of the `stacked_column_breakout` type itself.
_Avoid_: breakout connector

**Diff Guide**:
A dashed line from a bar top or point to the end of a difference arrow; part of a diff annotation.
_Avoid_: guide marker, dashed mark

**Step Kind**:
The kind of one waterfall step: start, delta, subtotal or end. Start, subtotal and end are Total Bars; a delta floats (ADR-0017).
_Avoid_: bar type

**Anchor**:
What a side-column cell or inline-legend name is aligned to: a segment of one stack, a line end, a data row, or a bare y. Elements on one Anchor share one y.
_Avoid_: row position

**Shared Value Scale**:
Two or more Sub-charts of one Dashboard drawn with one value per point, so equal values have equal lengths across panels (ADR-0018).
_Avoid_: common axis, same scale

**Shared Row**:
A Data Row that runs across several Sub-charts at one slide y, with its caption in only one of them.
_Avoid_: spanning row

**Word Gap**:
The ink valley between two words of one label; S2w compares its x with the original's.
_Avoid_: space width

**Hairline Bar**:
A segment or bar too small to show as a filled area, drawn instead as a 1 pt line in its own colour.
_Avoid_: thin bar, zero bar

**Silhouette Outline**:
A single pen drawn around the outer edge of a chart's bars or columns as a stepped line (black on most charts, coloured on slide 55). It is not a Separator Stroke and not an axis.
_Avoid_: frame, border, top outline (a top outline is only one case of it)

**Plot Line** (Quadrant Divider / Zero Line / Threshold Line):
An axis-parallel line inside a bubble or scatter plot (round 4, grill-3 Q6; 43 lines on 20 charts). A **Quadrant Divider** sits at the middle of the plot frame, whether or not the plot has a scale (196: x = 5 on -10..20, y = 15 on -10..40). A **Zero Line** sits at value 0 (most are dashed [4, 6]). A **Threshold Line** sits at another stated value, such as an average (123: 3.3% and $1,284).
_Avoid_: crosshair line (it hid the three kinds), quadrant lines

**Picture Bullet**:
A small icon carried as the bullet of an empty paragraph inside a native table cell (slide 205 only). It is native text furniture, not a Chart Picture and not a drawn shape (ADR-0001, Consequences).
_Avoid_: Table Icon, embedded icon, icon picture

**Size Key**:
The outlined, unfilled circle on a bubble chart whose caption (inside it) states the value one bubble of that size stands for.
_Avoid_: bubble legend, legend item (a Size Key is not a Legend entry)

**Legend Marker**:
The swatch beside a legend entry: a square, a circle, or a short line (solid, dashed or dotted) in the series pen.
_Avoid_: swatch (when the shape matters), legend box

**Axis Scale**:
How a value axis maps numbers to positions: linear, linear with rounded tick labels, linear with hidden ticks (sparse), log, broken, or mirrored (unsigned negatives).
_Avoid_: axis type

**Data Row**:
A row of numbers printed under the category labels, with its caption at the far left.
_Avoid_: table row, footer row

**Side Column**:
A column of text to the right (or left) of the plot, aligned to rows or segments, usually with an underlined header.
_Avoid_: side table, annotation column

**Marker Series**:
A second series shown as short horizontal dashes per category instead of bars.
_Avoid_: target line, forecast line

**Palette Family**:
One gallery default ramp (lime, cyan, slate, orange, coral, mint, grey) of five shades from light to dark.
_Avoid_: theme colours (the charts do not use the theme)

## Work modes

**Rebuild** (also: Trace Rebuild):
Recreating one gallery chart so that it matches the original, by redrawing the Primitives of its Rebuild Spec one for
one, without a Type Builder (ADR-0006, amended round 3). It proves the render path, not the builders; the builders are
proven by the Generate regression.
_Avoid_: recreation, copy, clone

**Rebuild Spec**:
The extracted record of one gallery slide that a Rebuild draws from: literal labels, exact shapes, pens and colours, plus the recovered data values.
_Avoid_: example (ambiguous with a gallery example slide)

**Label Role**:
What a chart label is for (category, segment value, stack total, axis tick, legend, data row cell, ...). A label with no known role is a Free Label.
_Avoid_: label type

**Label Meaning**:
What number a numeric label shows, chosen once per chart and Label Role: the value, a share of its stack, of the total, of the widest or largest stack, an end value, an extent on a cut axis, or a position.
_Avoid_: label format (a format is the string pattern, not the meaning)

**Validation Set**:
The 10 gallery slides of deckH (75, 117, 145, 159, 173, 215, 229, 244, 271, 285). It is scored every tuning round and may be diagnosed per label, but no constant is fitted on it (ADR-0009, ADR-0014). Formerly called the Hold-out Set.
_Avoid_: hold-out set, hold-out (for deckH)

**Test Set**:
The 10 gallery slides frozen in round 5 (47, 35, 11, 49, 86, 58, 27, 97, 148, 133), in none of deckA, deckH or the round-4 blind check. It is scored once, only when "Rebuild done" is claimed, with no per-label report (ADR-0014).
_Avoid_: hold-out, final deck

**Redrawn String**:
A chart string that the add-in draws two or three times at the same origin. It is kept as one label with a **Strike Count** of 2 or 3 (ADR-0012).
_Avoid_: duplicate label, double label

**Structural Gate**:
The comparison of a Rebuild with the original, element by element (S1-S5). Each element passes or fails; the gate reports the share that pass.
_Avoid_: pixel diff, score

**Rebuild Done**:
The state in which the Structural Gate's pass shares on the Test Set (after the Validation Set) all meet their thresholds at once (ADR-0009, ADR-0014). It does not require every slide to pass every element.
_Avoid_: all-pass, finished

**Generate Regression**:
Feeding a gallery chart's recovered values to a Type Builder and comparing the geometry it returns with that chart's Primitives. It runs as **Layout Given** (the plot box is taken from the original) or **Layout Computed** (the plot box comes from the furniture model) (ADR-0013).
_Avoid_: builder test, generate gate

**Generate**:
Drawing a new chart from user data in the gallery's visual language.
_Avoid_: create, new build

**Type Builder**:
The script that draws one Chart Type from a data dict and options.
_Avoid_: builder (ambiguous with the Builder agent)

**Builder agent / Critic agent**:
The two agents of the gauntlet loop: the Builder agent produces deliverables, the Critic agent grills it.
