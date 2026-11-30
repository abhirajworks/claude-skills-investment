---
status: accepted (round 2). Amends ADR-0004.
---
# Features that the EMF can show are derived by rule; only semantic features are tagged by hand

Round 1 tagged every Feature by eye. Measured against mechanical detectors, the hand tags had high precision (0.95 to 1.00) but poor recall (as low as 0.14 for coloured text and 0.36 for dashed marks). So every Feature that can be detected from Primitives (connectors, axes, rotated text, legends, leader lines, crosshair lines, hairline bars, and so on) is now produced by `derive_features.py` with one written rule per Feature. Hand tags remain only for Semantic Features, such as sort order or profile columns, and they are stored per Sub-chart. `catalog_data.txt` (ADR-0004) is still the single hand-edited source for types, variants and Semantic Features; `catalog.json` merges it with the Derived Features.

## Consequences
- A Derived Feature is only as good as its rule. Round 2 of the grill found rule gaps: formatted and log value axes are missed, and a series colour that appears twice in one stack is counted as a segment order change (grill round 2, Q1 and Q3).
- Text-structure Features that are still hand-tagged (for example `grand_total`) should move to rules where a string pattern defines them.
