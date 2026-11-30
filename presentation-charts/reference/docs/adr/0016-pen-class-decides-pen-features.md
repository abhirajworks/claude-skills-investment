---
status: accepted (round 5, grill-4 Q1)
---
# A non-solid pen's geometry, not its name or dash style, decides which feature it is

Round 4's `dashed_marks` bucket sent every leftover non-solid pen to `marker_series`, so 219's connectors and 275's diff-arrow guides would have been generated as marker series. `src/pen_classes.py` now classifies all 602 deduped non-solid pens by geometry, in a fixed order (legend sample, diff guide, plot span, connector / breakout line, marker, leader, fragment), and `r5_features.apply_pens` maps each class to exactly one feature. `option_coverage.py` fails if a pen-derived feature lacks the class that defines it, or a class on a chart surfaces as anything else. Consequence: a type gets the `connectors` option only if a connector pen is found on one of its charts.

Open (grill-5 Q1): the rule does not yet test that the pen is visible; pens drawn under a later solid line (124, 228) are classed as connectors.
