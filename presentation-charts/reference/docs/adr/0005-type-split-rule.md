# ADR-0005: When to split a chart type

Status: accepted, round 2. Answers grill round 1, Q7.

## Rule

Split two chart types only when their Type Builders need different layout logic: a different coordinate model, a different way of placing labels, or a different set of primitives. If only a parameter differs, keep one type and make the difference a variant or option.

## Consequences

- `donut` becomes a variant of `pie`. The polar layout and label placement are the same; only `inner_radius` (the blockArc adjustment) differs.
- `floating_range` is split into `floating_bar` (slide 289) and `floating_column` (slide 290). This matches bar_horizontal versus column and waterfall_horizontal versus waterfall. With a horizontal category axis, labels sit left of the bars, wrap within the row height, and the value axis runs along the x direction. With a vertical one, labels sit below the columns and wrap within the column width. These are different label and axis layouts, not a mirrored parameter.
- `stacked_column_breakout` stays its own type, because it adds a second stack and a connector fan in a second coordinate frame.
- `marimekko` and `bar_mekko` stay separate. The marimekko y axis is a 100% share; the bar_mekko y axis is a value and its stacks are not normalised. The label and axis models differ.

The type count stays at 25.
