---
status: accepted (round 5, grill-4 Q5)
---
# The dashboard layer owns shared value scales and shared rows; panel builders do not fit their own height when told a scale

On 247 the three panels share one $B-per-pt scale and one data row whose caption is only in panel 1; built panel by panel they would get three scales. `src/dashboard_shared.py` detects a shared scale as overlapping (or < 0.5% apart) feasible intervals of label value / bar length, and a shared row as a captioned baseline that carries numbers in a sibling panel at the same slide y. `dashboard.build(..., shared=...)` computes one value per pt for the group and passes it as `scale_pt`; shared rows are drawn once at one y with the caption only in `caption_in`. 219 was checked and is not shared (13% apart).
