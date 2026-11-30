---
status: accepted (round 5, grill-4 Q4), scope limited
---
# Where a feature has a written derivation, the derivation is authoritative and an unconfirmed hand tag is dropped

`legend_inline` and `side_total_value` were hand-only. Once derived (`src/inline_side.py`), the derivation found 12 and 10 real cases the hand tags missed (checked on the PNGs) and one hand error (251). So a hand tag the derivation does not confirm is dropped and kept in `feature_details.hand_overruled`. This extends ADR-0008. Scope today: only these two features; other hand tags still enter the catalog unchecked (grill-5 Q3).
