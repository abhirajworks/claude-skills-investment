---
status: accepted (round 4, grill round 3 Q9)
---
# The Generate regression runs in two modes, and only Layout Given gates a builder's maths

The first marimekko builder put every rect edge within 0.5 pt on 49 of 54 charts when it was given the original plot box. It missed by a median of 38 pt when it computed the plot box from the furniture model.

Mixing the two error sources would hide whether a fault is in the stacking maths or in the layout. So every `regress_<type>.py` reports two modes:
- **Layout Given** (the plot box is the union of the original's data rects) is the done test for the builder's geometry.
- **Layout Computed** (the plot box comes from `PlotArea`) is reported. It becomes a gate only once `PlotArea` is calibrated.

A future reader should not merge the two into one score.
