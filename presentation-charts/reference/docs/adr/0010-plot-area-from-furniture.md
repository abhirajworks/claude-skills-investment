---
status: accepted (round 3, grill round 2 Q15)
---
# Generate lays out the plot box from measured furniture, not from inset constants

No plot inset in the gallery is constant: per type, variant and furniture set the IQR is 4.7 to 135 pt, and a furniture-presence model leaves 10 to 104 pt of residual, because furniture width depends on its text and the author sets the chart box. So `PlotArea(box, furniture)` subtracts the measured extent of each furniture item (string widths from the font metrics) and adds only the gap constants whose IQR is under 2 pt (label row 4.5/4.6 pt above the plot, first row 4.3 pt below at 11 pt, row pitch 8.0 pt). A future reader should not "restore" the median inset table: it was removed because its numbers had no meaning.
