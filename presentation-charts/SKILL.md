---
name: presentation-charts
description: Make consulting-style PowerPoint charts from new data (mosaic / variable-width 100 % charts, bar mosaic, stacked column, stacked column 100 %, column, clustered column, floating column, combo column-line, horizontal bars, waterfall, bubble, scatter, line, area, gantt, pie, harvey-ball table, dashboards), plus 72 consulting and bank chart forms (heat grids, org charts, maps, cost curves, funnels, journeys) and 6 valuation charts (football field, premiums paid, peer multiples, sensitivity table), as native, editable shapes. Use when the user asks for a mosaic or variable-width chart, a "consulting-style chart in PowerPoint", a waterfall / bridge chart, or gives data for one of these chart types.
---

# presentation-charts

Makes one PowerPoint slide per chart from the user's numbers. The look (fonts, colours, pens, label rules, plot frame)
comes from `reference/style.json` and the clean slide template `reference/template.pptx`. **Run the scripts. Do not
draw charts by hand and do not estimate a value that a script or `reference/style.json` holds.**

Every chart is native PowerPoint shapes: a person can recolour, move, edit or delete every bar and label. The shapes do
not hold the numbers: when a number changes, change the JSON and run the script again.

## Setup (once per PC)
- Python 3.10 or newer: `pip install python-pptx lxml Pillow`.
- Optional, for a PNG preview (`--render`): Windows with Microsoft PowerPoint installed. The render runs PowerPoint
  without a window. If a PowerPoint add-in shows a "Welcome" dialog, the render waits until a person closes it (exit code 4).
- Decks and renders go to the temp folder `presentation-charts` (overwritten per run). To keep them elsewhere, set the
  environment variable `PRESENTATION_CHARTS_OUT` to a folder. Give the user the deck path and copy the deck where they
  want it.

## Procedure
1. Find this skill's folder (the base directory shown when the skill loads). **Run every command from that folder.**
2. Pick the family by chart type (table below). Read `types/<family>.md`.
3. Copy the first JSON example in that file and replace the data with the user's numbers (from chat, Excel or a
   data file). Keep the short form. Write the JSON to a temp folder, never into this skill folder.
4. Run the command with `--render` (Windows with PowerPoint) or without it. Read every warning the command prints
   (a label left out, a title shortened) and tell the user.
5. Look at the PNG if there is one. Check: no text on text, nothing cut at the slide edge, numbers right. If wrong,
   fix the JSON and run again.
6. Give the user the .pptx path.

| family | types | command (from this skill's folder) | reference |
|---|---|---|---|
| mosaic | mosaic (100 % stacks with variable column widths) | `python scripts/gen/mosaic.py page.json --render` | `types/mosaic.md` |
| bar_mosaic | bar_mosaic, stacked_bar_mosaic (variable-width columns) | `python scripts/gen/bar_mosaic.py page.json --render` | `types/bar_mosaic.md` |
| stacked_column | stacked_column, stacked_column_breakout | `python scripts/gen/stacked_column_new.py spec.json <name> --render` | `types/stacked_column.md` |
| stacked_column_100 | stacked_column_100 | `python scripts/gen/stacked_column_100_values.py spec.json --out <temp>\chart.pptx --render` | `types/stacked_column_100.md` |
| column | column, clustered_column, floating_column, combo_column_line | `python scripts/gen/column_make.py spec.json --render` | `types/column.md` |
| bar_horizontal | bar_horizontal, _stacked, _stacked_100, _clustered, floating_bar | `python scripts/gen/bar_horizontal_demo.py --json spec.json --render` | `types/bar_horizontal.md` |
| waterfall | waterfall, waterfall_horizontal | `python scripts/gen/waterfall.py spec.json --render` | `types/waterfall.md` |
| bubble_scatter | bubble, scatter | `python scripts/gen/bubble_scatter.py charts.json --render` | `types/bubble_scatter.md` |
| line_area | line, area_stacked, area_100 | `python scripts/gen/line_area_make.py spec.json --render` | `types/line_area.md` |
| gantt_pie_harvey | gantt, pie (pie, exploded, donut), harvey_ball_table | `python scripts/gen/gantt_pie_harvey_make.py data.json --render` | `types/gantt_pie_harvey.md` |
| dashboard | several charts on one slide | `python scripts/gen/dashboard.py spec.json --render` | `types/dashboard.md` |
| chart forms | 72 consulting and bank chart forms (heat grids, org charts, maps, cost curves, funnels, journeys) and 6 valuation charts (football field, premiums paid, peer multiples, sensitivity table, share price with events, multiple over time) | `python scripts/gen/extra_make.py spec.json --out <temp>\chart.pptx --render` | `types/chart_forms.md`, pictures in `reference/chart-library.pdf` pages 47 to 126 |

**Chart library.** `reference/chart-library.pdf` shows every chart type with its gallery examples (pages 3 to 46),
then every chart form and valuation chart (pages 47 to 126). In the PDF, "Marimekko" is the `mosaic` family here and
"Variable-width bars" is `bar_mosaic`. The gallery pages are examples to pick a look from: to make a chart like one,
use its family with the user's numbers. The `gallery.py copy N` command named on the cover is not part of this version.

Ready inputs: `python scripts/gen/bubble_scatter.py --example bubble_typical --out <temp>\x.json`,
`python scripts/gen/line_area_make.py --example line --out <temp>\x.json`,
`python scripts/gen/stacked_column_100_values.py --example > <temp>\x.json`.

## Input rules (every family)
- `title`, `subtitle`, `source` fill the slide's placeholders. Keep a title under about 42 characters.
- Percentages as `12`, not `0.12` (exceptions are named in the type file). Number format: `{prefix, suffix, decimals,
  thousands}` or a printed example such as `"$1,234.5M"`.
- Colours: hex without `#`. Default ramp: lime A9CF41, cyan 43C2D1, slate 6E7A9C, orange FF9C52, ...
- Fonts: `ARIAL` (default), `CENTURY GOTHIC`, `CALIBRI`, `VERDANA`; label size 10 to 12 pt.
- Leave `options.plot_area` and `bar_gap` out: the plot frame is then fitted to the content.
- Refused with `error:` and nothing written: negative values where the type has none (mosaic, 100 % stacks, pies,
  areas), wrong value counts, unknown types. Tell the user what to change.

## Known limits
- Dense data (more than about 12 line series, 30 categories, 45 gantt rows, 20 pie slices) loses labels, with a warning.
- Long bottom legends and rotated long category names can run off the slide edge (mosaic, stacked column 100 %):
  shorten the names. A bar mosaic with 25 or more columns crowds its labels.
- `stacked_column_new.py` accepts an empty (null) value without an error: check the data has no gaps.
- Charts are not linked to Excel: re-run the script when numbers change.
- The PNG preview needs Windows and PowerPoint; on other systems the deck is still written.

Maintainer: Abhiraj Jamwal.
