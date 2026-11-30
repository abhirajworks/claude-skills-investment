---
status: accepted (round 5, grill-4 Q2)
---
# Waterfall step kinds and step colours are derived by geometry on every waterfall

Hand tags covered 4-5 of 37 waterfalls, and the Generate schema needs `kind: start|delta|subtotal|end` on every step. `src/waterfall_steps.py` groups bars into steps, finds the baseline, and calls a step a total when it touches the baseline (or is cut by an axis break) and is first, last, or ends at the running level. Colour classes over single-segment deltas give `color_by_category`, `up_down_colors` or `highlight_bar`. Every waterfall carries `steps = {n, kinds, seq}`, and `axis_break` is a list with the steps it cuts. Rejected: keeping hand tags as the source, because the regression cannot run without a kind on every step.
