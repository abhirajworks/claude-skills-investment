---
status: accepted (round 3, grill round 2 Q14)
---
# Bubble label position is an input per point, with a default rule only as fallback

Over 67 labelled bubbles on 18 charts, placement is inside 14, leader 24 and outside 29, with outside gaps from -42 to 89 pt; slide 244 alone uses five placements. No geometric rule explains it (the best "inside if the label fits within 0.52 x diameter" rule gets 37 of 43 non-leader labels). So the `bubble` Type Builder takes `label_pos` per point; the fit rule (inside if it fits, else below with a 2 pt gap) is used only when the caller gives none.
