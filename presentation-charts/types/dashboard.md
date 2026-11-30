# dashboard (Generate builder)

Copied by the orchestrator from `gen_status/dashboard.md` ("How to use", written by the builder, checked by its critic and the audit, round 3, 2026-10-10). Run every command from this skill's folder.

## How to use

All commands run from `<this skill's folder>`. The one deck goes to `PROTO/gen/dashboard.pptx` (overwritten) and the renders to `PROTO/gen/dashboard/`; new data goes to `PROTO/gen/dashboard_new.pptx` and
`PROTO/gen/dashboard_new/slide001.png` (`PROTO` = the scratchpad `proto` folder from `scripts/paths.py`). Nothing is written under `C:\Users\example-user\tester`.

### Test the 43 gallery dashboards
```
python scripts/gen/dashboard_test.py --list                      # the 43 slide numbers
python scripts/gen/dashboard_test.py --phase build               # about 25 s
python scripts/gen/dashboard_test.py --phase render              # about 10 s, through the shared render lock; exit 4 = Welcome dialog (a person must close it)
python scripts/gen/dashboard_test.py --phase score --budget 75   # repeat until no "BUDGET USED" line (2 calls)
```
Slide numbers can be added to `build` (`dashboard_test.py 247 29 --phase build`). Do not use `picture_test.py dashboard` without slide numbers (it selects all 290). Ablation: set `MEKKO_DASH_SHARED=0` before `build`.

### Make a dashboard from new data
```
python scripts/gen/dashboard.py spec.json [--out deck.pptx] [--render]
```
A check of seven ready cases: `python scripts/gen/dashboard_newdata.py [--render]` (decks and PNGs in `PROTO/gen/dashboard_newdata/`). Invalid input exits 2 with `error: ...`; repairs and checks print as `warning: ...` lines
(a long title, a shared scale with a big spread, text over text, a panel that drew nothing): show them to the user. `spec.json`:
```json
{"title": "Two Regions, One Scale", "subtitle": "Revenue bridge for each region ...", "source": "Source: Company data",
 "shared": {"value_scale": [[0, 1]]},
 "panels": [
  {"family": "waterfall", "box_pt": [36, 150, 324, 330],
   "spec": {"steps": [{"name": "2022", "value": 120}, {"name": "Price", "value": 30}, {"name": "Volume", "value": -15}, {"name": "2023"}],
            "number_format": {"prefix": "$", "suffix": "M"}}},
  {"family": "waterfall", "box_pt": [372, 150, 324, 330],
   "spec": {"steps": [{"name": "2022", "value": 40}, {"name": "Price", "value": 10}, {"name": "Volume", "value": -5}, {"name": "2023"}],
            "number_format": {"prefix": "$", "suffix": "M"}}}]}
```
* `panels[]`: `family` + `spec`, or `chart`. Families and their short forms:
  `waterfall` (`waterfall_simple` short form: `steps`, `number_format`, `label_pt`), `column` (`column_data.make_page` spec), `stacked_column` and `stacked_column_100` (the arguments of
  `stacked_column_new.make_record`: `categories`, `series`, `values`, `fmt`, `label_pt`), `bar_horizontal` / `bar_horizontal_stacked` / `bar_horizontal_stacked_100` / `bar_horizontal_clustered` / `floating_bar`
  (the chart short form of `bar_horizontal_demo.py`: `rows` = `[[category, [values]]]`, `series`, `colors`, `fmt`, `starts`, `features`, `label_pt`, `variant`; `type` optional, default = the family),
  `line` / `area` / `area_100` / `area_stacked` (`{"chart": {...}}` as in `line_area_make.py`, plus an optional `plot_area`). `chart` = any gen_data chart record (one entry of a page file of `bar_mekko` or
  `bubble_scatter`, the pie / gantt / harvey `user` records of `gantt_pie_harvey_make.py` wrapped as `{"chart_type": "pie", "style": {...}, "user": {...}}`, or a record from gen_data).
  `box_pt` = [x, y, w, h] on the 720 x 540 pt slide. Panels are drawn in list order.
* `shared.value_scale`: groups of panel indexes drawn on ONE value per pt (the largest any panel needs; the value axes of the smaller panels run to the same range). `shared.shared_rows`:
  `[{"caption": "...", "caption_in": 0, "panels": [0, 1, 2]}]` puts a data row of those column panels on one y. `shared.align_rows: false` turns the row alignment off.
* Verified (looked at): see "New data" above.

### Known limits (new data)
* A panel is as good as its family: a line chart with `"cagr": true` in a 324 pt wide panel prints the CAGR column over the series names (`"cagr": false` or a wider panel); a bar_mekko reference line label
  can run past the panel's right edge into the next panel; a column panel next to a waterfall has a value axis the waterfall has not.
* A reference line in a column panel (`reference_lines`) or a bar panel (`ref_line`) stops with `error: ...` (exit 2, nothing
  written; since 2026-10-15): the panel frame keeps no room beside the plot for its label, and the bar short form dropped it
  without a word. Put such a chart on its own slide.
* Panels of different families have their own label sizes: give all panels the same `label_pt`.
* Zero lines of a shared-scale group differ when one panel has a negative value (its plot bottom rises); the layer does not align them.
* A negative total label can touch the category label (stacked_column, column), and the family decides the axis range (a stack with -$8M gets an axis to -$20M).
* A shared scale with a spread of more than 10 times draws the small panel flat (true to scale) and warns; remove it from the group to give it its own scale.
* Short forms exist for waterfall, column, stacked_column(_100), the five bar_horizontal types and line / area. Every other type needs a `chart` record made by that family's own maker or taken from its page file.
* The text-over-text check only reports; it does not move anything.
* `MEKKO_DASH_SHARED=0` changes nothing on the gallery slides (every gallery panel has a given frame); it still switches off sharing for new data.
