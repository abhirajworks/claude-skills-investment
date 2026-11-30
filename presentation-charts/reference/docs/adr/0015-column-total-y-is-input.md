---
status: accepted (round 5, grill-4 Q12)
---
# A column total's vertical position is an input in Rebuild; Generate uses a validated rule and reports its error

Round 4 fitted `TOTAL_GAP = 2.24 pt` (text-box bottom above the plot top) on the same 225 totals it was scored on, and only 122 passed within 0.75 pt.

Round 5 (`src/total_gap.py`, `_total_gap.json`) uses 225 totals on 46 generate_ok marimekko charts. Each rule is fitted on the odd slides and scored on the even slides, then the other way round:

| rule | fit odd → test even | fit even → test odd |
|---|---|---|
| R0 constant box gap (round 4) | 55 / 93 | 79 / 132 |
| R2 origin gap = a + b·size | 66 / 93 | 83 / 132 |
| R3 R2 per font family | 76 / 93 | 99 / 132 |
| **R4 R3 on totals with nothing under them, + k_rows × pitch × size** | **80 / 93** (median 0.00, p90 2.00 pt) | **90 / 132** (median 0.00, p90 2.31 pt) |

- The gap is set by the font size (a line, not a constant), by the font family, and above all by **k_rows**: the number of text rows stacked between the total and the plot top over its stack. A row can be a callout for a thin top segment ("Other 36,117" on 112, 147, 215 and 242), or the lower line of a two-line total (271). Each row lifts the total by about one line pitch (1.12 × size on the odd half).
- The Arial line is the same in both halves: origin gap = 2.50 + 1.117 × size. The even half has too few Century Gothic sizes to fit a slope, so the fit is unstable there.
- What remains is per chart, not per total. 13, 27, 33 and 250 shift every total by -1.2 to -2.6 pt. 16, 52 and 82 have single totals placed 5 to 15 pt higher. No variable I measured (size, family, bold, rows, width) predicts either effect.

Decision:
- **Rebuild:** a total's y is copied from the spec (like the bubble labels, ADR-0011). It is never computed.
- **Generate:** R4 is the default, so `gen_marimekko` needs the total font, size and k_rows. Its out-of-sample pass rate (68-86% within 0.75 pt) is reported, not hidden. The caller can override with `totals.col.y_pt`.
- The R4 constants are refitted only on the training half, and they are scored on the other half, never on the fitting set.
