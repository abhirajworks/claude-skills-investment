# presentation-charts skill blueprint (round 4)

Goal: Claude can:
- (a) **Rebuild** any of the 290 gallery charts so it matches the original element by element;
- (b) **Generate** a new chart of any of the 25 types in the same visual language.

Both produce **editable PowerPoint shapes**.

Round-4 changes (grill round 3; each is checked by `src/doc_consistency.py`):
- every round-2 and round-3 decision that the answers described is now in this file: `silhouette_outline` (B0), coloured `connectors`, `ref_line` and `plot_lines`, the size-key caption inside the circle, the two spec flags `rebuild_ok` / `generate_ok` (§5.1), and the geometric done test (§6) (Q1);
- §4 option tables are **generated** from `catalog.json` by `src/option_coverage.py`: 0 unmapped (type, feature) pairs, and shared furniture options are named once and inherited by every builder (Q4);
- one feature vocabulary of 78 features, with aliases and drops in `src/vocab.py` (Q5);
- `plot_lines` replaces crosshair_lines and quadrant_dividers: quadrant divider, zero line or threshold line (Q6);
- the first Generate builder (`marimekko`) and the split Generate regression, layout given vs layout computed (Q9);
- the validation-set (deckH) result after the planned text fit, plus the stop rule and the meaning of "Rebuild done" (ADR-0009, Q8);
- duplicate strings are removed at load, and each label keeps a `strike_count` (Q3); the value axis needs evidence (Q2).

## 0. Key design decisions

| decision | verdict | why |
|---|---|---|
| python-pptx native charts (`add_chart`) | rejected as default | Native charts cannot draw variable-width columns (marimekko, bar_mekko and stacked_bar_mekko cover 93 slides), breakout connectors, CAGR or diff arrows, axis breaks, hairline bars, or baked white separator strokes. They also place labels their own way. |
| embed a generated EMF | rejected | Not editable. |
| drawn shapes (rect, custGeom, preset pie/blockArc, text box), grouped as `Gallery Chart <type>` | **chosen** (ADR-0001) | The original is itself drawn Primitives (EMF+ FillRects, DrawLines, DrawPath, DrawString), so shapes map 1:1. Proven on 27 + 10 slides (§5). |
| **Rebuild is type-agnostic** (Trace Rebuild; ADR-0006) | **chosen** | `rebuild.py` draws every Primitive of `examples/slideNNN.json` in EMF order; it needs no type builder. Type builders exist for Generate and are tested by the Generate regression (§5.3). |
| Generate geometry is separate from drawing | **chosen (round 4)** | A builder returns geometry (rects, anchors, pens); `primitives.py` draws it. The regression compares geometry with the spec's Primitives without rendering (§5.3). |

Optional later: `native=True` for column, clustered_column, line, pie and area, when the user wants an Excel-backed chart and accepts a looser match.

## 1. Folder layout of the future skill
```
presentation-charts/
  SKILL.md
  reference/
    catalog.md  catalog.json        # taxonomy; 290 slides -> sub_charts[] {emf, box_emu, chart_type, variant, features, semantic, derived, feature_details}
    style.json  style-spec.md       # template values + per-slide values (title bodyPr, native_extras, per-chart separator width, fills, pens, text calibration)
    examples/slideNNN.json          # Rebuild specs (literal labels with strike_count, exact rects, pens, roles, recovered values)
    adr/0001..0014                  # decisions (0005 type split, 0006 rebuild vs generate, 0009 validation set + stop rule, 0014 test set, 0010 plot area, 0011 bubble labels)
    CONTEXT.md                      # glossary (Chart Picture, Primitive, Feature, Plot Line, Size Key, Picture Bullet, ...)
  assets/
    icons/                          # the 5 picture-bullet icons of slide 205 (image245-249), used by harvey_ball_table Generate
  template/
    mekko-template.pptx             # original masters / layouts / theme, no slides
  scripts/
    gallery/
      style.py                      # Style dataclass; Style.from_slide(n); text_color(fill) = per-fill lookup, luminance fallback
      primitives.py                 # rect, path(custGeom incl. cubicBezTo), line(custDash), pie_slice, donut_slice, text_at_origin(angle), arrow, axis_break, legend, size_key
      text.py                       # GDI+ origin -> PowerPoint box: per-family metrics + per face|size|bold fit (+ per-string spc), rotation about the box centre
      labels.py                     # shared label engine: content, position, leader, fit order (Generate)
      furniture.py                  # shared furniture options inherited by every builder (§4): legend, side_column, rows_below, totals, value_axis, axis_break, axis_title, chart_title, ref_line, plot_lines, annotations, gridlines, marker_series
      layout.py                     # PlotArea (ADR-0010), Scale (linear, log, broken, unsigned negatives), nice ticks
      stack.py                      # §B0 stack data contract, shared by every stacked builder
      slide.py                      # new_slide(prs, title, subtitle, source, layout)
      rebuild.py                    # Rebuild: spec -> shapes, type-agnostic (work/src/rebuild.py)
      builders/                     # Generate: one module per type (§4), 25 modules; marimekko exists (work/src/gen_marimekko.py)
      dashboard.py                  # several builders in sub-boxes (43 dashboard slides)
    extract/
      emfplus.py  extract_all.py    # EMF+ Primitive extraction
      dedupe.py                     # drops the 458 redrawn strings, keeps strike_count (Q3)
      chart_pictures.py             # Chart Picture = a p:sp whose a:blipFill targets an .emf (350; the deck has no p:pic)
      derive_features.py  derive_roles.py  vocab.py   # mechanical features, role-derived features, one vocabulary
      emf_to_spec.py                # EMF -> examples/slideNNN.json, with the rebuild_ok / generate_ok flags
    verify/
      render_pptx.ps1               # PowerPoint COM -> 1600x1200 PNG (many slides per Open; WithWindow false; quits only if nothing else is open)
      check_rebuild.py              # THE GATE: S1-S5 per element (§5.3)
      check_rotated.py              # rotated-label check (S2r)
      mutation_test.py  mutation_s5.py   # prove the gate fails on a dropped / moved label, a wrong colour, a 2 px drift, a furniture edit
      gate_run.py  gate_deck.py     # gate over a rendered deck
      regress_<type>.py             # Generate regression per builder (§5.3); regress_marimekko.py exists
      option_coverage.py  doc_consistency.py   # docs = data checks
```
Every deck and render made while developing or verifying lives in a scratch folder outside the user's project (the user's rule); in this repo that is `src/paths.py` `PROTO`.

## 2. SKILL.md outline
1. **When to use.** The user asks for a marimekko / gallery / variable-width bar / cascade / any business chart "in gallery-style", or to recreate a gallery slide.
2. **Pick the mode.**
   - "recreate slide N" or "make it look exactly like slide N" → **Rebuild**: load `examples/slideNNN.json` and run `rebuild.py`. Done.
   - New data → **Generate**: continue with steps 3 to 7.
3. **Pick the type.** Use the decision order in catalog.md ("Rules used") and this **alias table**:

| user words | type |
|---|---|
| "variable-width bar", "variable-width column", "column widths = size" | `bar_mekko` (vertical, despite the name) |
| "gallery", "marimekko", "100% with widths" | `marimekko` |
| "variable-width stacked bar" | `stacked_bar_mekko` |
| "horizontal", "bars going right", "ranked bars" | `bar_horizontal*` |
| "cascade", "bridge", "walk" | `waterfall` (or `waterfall_horizontal` if horizontal) |
| "football field" | `floating_bar` |
| "range by year" | `floating_column` |
| "donut", "ring" | `pie` with `variant: donut` |
| "bar of bar", "breakout" | `stacked_column_breakout` |

   Rule: the word "bar" alone never selects a `bar_*` type; the orientation must come from the user's words or the data. Ask one question only if the data fits two types (for example shares with sizes → marimekko, shares only → stacked_column_100).
4. **Find the closest gallery example.** Filter `catalog.json` by `sub_charts[].chart_type` and by the features the request implies (feature names are the 78 of the vocabulary; an old name is resolved through `vocab.ALIAS`). Open that slide's PNG and its example spec, and copy its layout choices: font family, label pattern, legend position.
5. **Shape the data** into the builder's Generate schema. The builder computes totals, % and CAGR and applies format strings, never Claude. Rebuild never computes anything: its labels are literal strings (ADR-0006).
6. **Build:** `slide.new_slide(...)`, then `builders.<type>.build(slide, box, data, options, style)`.
7. **Verify (§5).** Render and look at the PNG; fix overlaps. For a Rebuild, the gate must pass.
8. **Fixed rules:**
   - Fonts: the example's family (Arial, Century Gothic, Calibri or Verdana). Labels 10 pt.
   - Label colour: Rebuild uses the label's own colour; Generate uses the per-fill lookup.
   - Separator: Rebuild uses the per-chart width; Generate uses 1.27 × h / 384.2.
   - No shadows or effects. One text box per string (a redrawn string is never stacked; Q3).

## 3. Shared modules
- **`style.py`**
  - `Style(font, label_pt=10, title_pt=40, subtitle_pt=16|18, source_pt=9, title_rgb='5C697C', subtitle_rgb='57576E', source_rgb='292934', sep_rgb='FFFFFF', sep_pt=None, palette=MEKKO_DEFAULT)`.
  - `Style.from_slide(n)` loads `style.json.per_slide[n]`, including the title/subtitle `bodyPr_xml` (fontScale), `native_extras` and the per-chart `separator_width_pt`.
  - `text_color(fill)` looks up `chart_text.colors.lookup_table[fill]` (0.27% error over 12,738 strings). For fills not in the table it falls back to "white iff WCAG luminance < 0.2752".
- **`primitives.py`** (implemented in `work/src/rebuild.py` and `pie_preset.py`)
  - `rect(x, y, w, h, fill)`: rectangle, no line. White separators are separate lines, as in the EMF. A line on the rect would widen the silhouette.
  - `path(subpaths, fill, pen)`: `custGeom` with `moveTo`, `lnTo`, `cubicBezTo` and `close`. EMF Beziers are copied exactly. Used for polygons, axis breaks, arrowheads, pie slices (Rebuild) and Harvey balls (Rebuild).
  - `line(pts, color, width_pt, dash, pattern, cap)`: `custGeom` with no fill. `a:custDash` comes from the EMF DashPattern × width. **Every pen-drawn option takes one pen `{color, width_pt, dash: solid|dash|dot|custom, dash_pattern}`**: connectors, breakout_lines, ref_line, plot_lines, marker_series, diff_annotation guides, trend_line, silhouette_outline, series lines.
  - `pie_slice(cx, cy, r, a0, a1)` → `prstGeom pie`; `donut_slice(..., r_in)` → `blockArc`. Used by Generate (Q16).
  - `text_at_origin(x, y, s, face, size, bold, italic, underline, color, angle, strike_count=1)`: zero-inset, no-wrap text box (§3 `text.py`). `strike_count > 1` draws one text box. The 0.1 pt / alpha 40% glyph outline that emulated the darker ink is off by default (ADR-0012 amendment, grill-4 Q8): it moved ink edges by 1 px and lowered S2 on 70 from 13/24 to 11/24, and overall from 40/52 to 39/52. Generate never double-strikes.
  - `arrow`, `bracket_arrow`, `axis_break`, `leader`, `data_rows`, `side_column`.
  - `legend(items, marker=square|circle|line, size_pt, line_dash=solid|dash|dot, position)`. These are the marker shapes measured over all 350 charts (`_legend_markers.json`):
    - `square`: rect, 372 swatches on 82 charts. Width 2.7 to 10.8 pt, median 9.6.
    - `circle`: filled ellipse, 38 swatches on 8 charts (3, 21, 23, 28, 41, 78, 244, 287), all bubble charts. Diameter 9.2 to 9.6 pt.
    - `line`: a pen segment 8.5 to 16.5 pt long (median 13.8) in the series pen. `dash` is used on 18, 29, 40, 70, 105, 279, 281 and 290; `solid` on 21, 171, 204 and 239; `dot` on 228.

    One legend can mix markers. For example, 21 has circles and a solid line.
  - `size_key(cx, cy, d_pt, caption, pen=000000, width_pt)`. This is its own primitive (the Size Key), separate from the legend: an outlined, unfilled circle with its value caption **inside the circle, centred** (130: '200 / M SF / Inventory' inside; 3: '100M'). It appears on 19 of the 22 bubble charts (3, 23, 28, 51, 56, 65, 67, 78, 83, 89, 96, 104, 115, 130, 141, 149, 161, 244, 288; `_size_keys.json`). The diameter is 52.3 to 60.9 pt and the pen is black at 1.09 to 1.5 pt. In Generate, the diameter is set by the size scale (area ∝ value) through `recover_values.size_k`.
- **`text.py`** (Q18, Q19; grill-3 Q8)
  1. Pen origin = GDI+ layout origin + (pad·size) along u + (ascent·size) along v, plus the fitted (dx, dy). Here u = (cos a, sin a) and v = (-sin a, cos a).
  2. In the unrotated PowerPoint box the pen sits at (left·size − bw/2, base·size − bh/2) from the centre.
  3. Rotate that offset by a and subtract it from the pen origin. That gives the box centre. Set `rotation = a`.
  4. Tracking: `a:rPr spc` from the per face|size|bold fit. Optional per-string spc from GDI+ at 160 dpi ClearTypeGridFit (`q8_hint.py`, `MK_SPC_MAP`): it wins on Arial 8 pt (unseen in the fit) and loses on Arial 12 pt, so in round 5 it is used only for the face and size where deckA shows it winning (ADR-0009 stop rule). The earlier clause that also allowed face/size keys absent from deckA is withdrawn (ADR-0014): it was read off the validation set.
  - Metrics and fits: `style.json.text_calibration`.
  - Multi-line labels are separate strings (the EMF draws them that way); there are no glyph-by-glyph strings in the deck.
- **`layout.py`** (Generate only)
  - `PlotArea(box, furniture)` (ADR-0010): there are no inset constants, because no inset has an IQR < 2 pt, even per type and furniture set (style-spec §6, "Layout"). The plot box is the chart box minus the measured extent of each furniture item present: the widest tick string plus the axis gap on L, the side or CAGR column and right-legend widths on R, the totals row (box bottom 2.24 pt above the plot, median of 225 marimekko totals) on T, and the category, data and legend rows (pitch 8.0 pt at 9 / 11 pt) on B. Strings are measured with `fonts.advance`. **Status:** the first version misses by 38 pt (median of the worst edge per chart) on the 54 marimekkos (§5.3), mostly on the right side (median w +41 pt) and the top (y -10.6 pt). It is the next work item.
  - `Scale(min, max, log=False, breaks=[], unsigned_negatives=False)`. The last option covers slide 40's axis, which prints 20 40 below 0 without minus signs.
  - Nice ticks.
  - Label fit order: inside, else leader line, else shrink, else suppress.

### B0. Stack data contract (`stack.py`, every stacked builder)
Canonical input:
```
stacks[] = {label, width?, total_label?, segments[] = {series, value, label?, color?, hairline?}}
```
- **`series` is a name.** It comes from the segment's own label name, else its legend entry, else (last resort) its fill. Colour never identifies the series: `fill_repeats_in_stack` (26 sub-charts) shows one fill used twice in a stack, so `color` is a per-segment attribute that overrides the series colour.
- **Order is per stack.** 16 sub-charts on 15 slides have `segment_order_varies`: the same series sit in a different order in two stacks (keyed by name; for example 140 and 278). A `series x stacks` matrix is accepted in Generate as a convenience and converted to the canonical form.
- `sort_by: none | total | <side column key>`, default `none`. Slide 140 is `sort_by: side_column`. Rebuild never re-sorts.
- `connectors: {mode: edges|totals|steps, pen: {color, width_pt, dash: solid|dash|dot|custom, dash_pattern}}` (68 sub-charts on 56 slides) is shared by bar_horizontal_stacked_100, stacked_column, stacked_column_100, waterfall. The list is the catalog's, checked by `doc_consistency.py`; connectors are a pen class found by geometry (`src/pen_classes.py`, both ends on shape corners), so a type that never draws one does not get the option.
  - Connectors join the same boundary in adjacent stacks, so they slope when the boundaries do not line up (190 panel 1: 4 sloped, 1 horizontal).
  - Horizontal charts with connectors: 124, 262.
  - The dashed lines from a broken-out segment's corners to the breakout stack are `breakout_lines`, the type's own primitive on stacked_column_breakout (11 sub-charts), not connectors.
- **Hairline rule:** a segment whose extent is under 1 pt is drawn as a 1 pt line in its fill colour, with no rect (14, 52, 131, 208, 248, 273).
- `silhouette_outline: {color='000000', width_pt, edges}` (49 sub-charts on 48 slides): an open stepped pen along the stack tops and the right edge, plus the bottoms of negative stacks. 48 are black at 0.75 to 1.5 pt; one is 3DE097 at 1.5 pt (55).
- `palette: default | one_hue_per_column` (27 slides) and `mode: series | profile` (each stack has its own categories, 11 sub-charts).
- Separator: a white line of `sep_pt` along every shared edge.

### B1. Label and totals contract (`labels.py`, `totals.py`, every builder; grill-4 Q10)

`labels` is given per label class. The classes are `segment`, `category`, `top` (stack top / bar end), `point` and `slice`, and each takes the same keys:
```
labels = {<class>: {
  content: [name | value | pct, ...],            # what is printed, in this order
  format:  {value: {prefix, suffix, decimals, thousands}, pct: {decimals, wrap: '' | '(…)'}},
  join:    ' ' | '\n',                           # separator between content items ('\n' stacks them)
  position: inside|outside|top|end|beside,       # src/enums.py LABEL_POSITION
  side:    above | below | outside_ring,         # for position outside
  wrap_width_pt: null | <pt> | 'column',         # word-wrap to a width; 'column' = the column width minus 2 pt
  rotate_if_narrow_pt: null | <pt>,              # -90 deg when the column is narrower (rotated_text: 16 marimekko charts)
  leader:  auto | always | never,                # fit order: inside, leader, shrink, suppress
  overrides: [{target: <segment id | category | slice>, position, dx, dy, leader}]   # hand-placed labels (§5.3)
}}
totals = {col: {content: value | text, format, position: top | end},
          grand: {lines: [str, ...], placement: top_right|top_left|ring_centre|outside_plot}}
```
`format.value` is read off the chart's own labels when it is rebuilt from the gallery: a `$` prefix, the suffix letter (M, B, T, K or %), decimals and a thousands separator. In Generate it is given. `overrides` is the per-label position that §5.3 says computed layout cannot reach. Grand-total placements in the catalog: top_right 42, top_left 1, ring_centre 1, outside_plot 1.

Three gallery slides written in this contract (values from `catalog.json` and the specs):
- **261** (marimekko):
  - `labels.segment = {content: [value, pct], format: {value: {suffix: 'M', decimals: 0}, pct: {decimals: 0, wrap: '(…)'}}, join: ' ', position: inside}` gives "36M (24%)".
  - `labels.category = {content: [name], wrap_width_pt: 'column', position: below}` gives "Latin / America / and / Caribbean" on 4 lines under the narrow column.
  - `totals.col = {content: value, format: {suffix: 'M', decimals: 0}, position: top}` gives "149M" … "25M".
  - The 'WW %' column is a `side_column` (B0 / Q4 schema) with `total: {text: '29%', rule: true}` and bold.
- **37** (marimekko):
  - `labels.segment = {content: [name, pct], format: {pct: {decimals: 0, wrap: ''}}, join: ' ', position: inside, leader: auto, overrides: [{target: 'Coal (South & Central America)', position: outside, leader: always}, …]}` gives "Oil 29%". The three small segments ("Coal 1%", "Hydro 1%", "Other 2%") are placed outside with leaders.
  - `totals.col = {content: value, format: {thousands: ',', decimals: 0}, position: top}` gives "5,704".
  - `totals.grand = {lines: ['Total =', '13,437'], placement: top_right}`.
  - Plus `rows_below = [{caption: '% of Total'}, {caption: 'YOY Growth'}]` and `side_column = [{header: '% of Total'}]`.
- **210** (donut):
  - `labels.slice = {content: [name, value, pct], format: {value: {suffix: 'M', decimals: 1}, pct: {decimals: 0, wrap: '(…)'}}, join: '\n', position: inside, leader: auto, overrides: [{target: 'Ethiopia', position: outside, side: outside_ring, leader: always}]}` gives "Brazil / 63.4M / (37%)". The 4% slice goes outside on a curved leader.
  - `totals.grand = {lines: ['Total 2020 Coffee', 'Production =', '169.6M 60-kg Bags'], placement: ring_centre}`.

## 4. Generate builders (one per type)
Every builder has the signature `build(slide, box_emu, data, options={}, style) -> GroupShape`, and is split into `geometry(data, plot, options) -> Geometry` (pure maths, tested by §5.3) and `draw(slide, geometry, style)` (primitives). Stacked types take the B0 contract. Every builder inherits the shared furniture and label options listed first below; the per-type rows add the type options.

**Data and primitives per builder:**

| builder | data (abridged) | primitives |
|---|---|---|
| `marimekko` | B0, width ∝ stack total | rect + white lines, text, rotated text in narrow columns, leader. **Built:** `work/src/gen_marimekko.py` (geometry). |
| `bar_mekko` | B0 with one segment, `width` = size | rect, line, text |
| `stacked_bar_mekko` | B0, width = size, not normalised | as marimekko |
| `stacked_column_100` | B0 | rect, dashed line |
| `stacked_column_breakout` | B0 + `breakouts:[{from_stack, from_segment, to_stack}]` | rect, dashed lines from the segment corners |
| `stacked_column` | B0 (values may be negative) | rect, arrow, dash |
| `column` | `bars:[{label, value, color?}]` | rect, arrow |
| `clustered_column` | `categories`, `series` | rect, dashed group marks (18) |
| `combo_column_line` | `categories`, `columns`, `lines` | rect + open path (3 pt) |
| `waterfall` | `steps:[{label, value\|segments, kind: start\|delta\|subtotal\|end}]` | rect, dashed line, break polygon |
| `waterfall_horizontal` | as waterfall | rect, line |
| `bar_horizontal` | `rows:[{label, value, color?}]` | rect (track bars: a grey 100% rect behind, variant track_bars) |
| `bar_horizontal_stacked` | B0 (rows) | rect, dashed line |
| `bar_horizontal_stacked_100` | B0 (rows) | rect, dashed line |
| `bar_horizontal_clustered` | `rows`, `series` | rect, bracket |
| `floating_bar` | `items:[{label, low, high}]` | rect, text at both ends |
| `floating_column` | `items:[{label, low, high, mid?}]` | rect, dash |
| `line` | `x`, `series` | open path, 3 pt |
| `area_stacked` / `area_100` | `x`, `series` | closed path |
| `bubble` | `points:[{label, x, y, size, color, label_pos?: inside\|above\|below\|left\|right\|leader, label_offset_pt?}]`, `label_default: inside\|outside` | ellipse path (area ∝ size), `plot_lines`, `size_key`. **Label placement is an input, not a rule** (ADR-0011): over 67 labelled bubbles on 18 charts, 14 are inside, 29 outside and 24 on leaders. Default when `label_pos` is missing: inside if the label block is ≤ 0.52 × diameter wide and high (37 of 43 non-leader labels), else below with a 2 pt gap. |
| `scatter` | `points:[{label, x, y, group}]` | marker path, `plot_lines`, trend line |
| `pie` | `slices:[{label, value, color}]`, `variant: labels_inside\|exploded\|donut` | `prstGeom pie` (blockArc for donut). Rebuild uses the EMF Bezier custGeom instead (Q16). A donut centre total is `totals.grand` with `placement: ring_centre` (210). |
| `gantt` | `header`, `rows:[{group, task, start, end, color, label}]`, `milestones`, `shaded`, `bar_shape: rect\|thick_line_arrow\|home_plate` | Everything is drawn: grid lines, header bands, rect bars (45, 165, 187, 253), 4.75 pt line bars with 5 x 5 pt triangle heads (135), `MSO_SHAPE.PENTAGON` (homePlate) bars (199), 4-point diamond milestones. No native table and no chevrons (Q21). |
| `harvey_ball_table` | rows x cols of `empty\|quarter\|half\|three_quarter\|full\|check` | Native `a:tbl`. **Generate writes each cell's icon as a picture bullet (`a:buBlip`, `buSzPct` 180000) from `assets/icons/`** (copies of image245-249, each mapped to the value its parsed path shows), as ADR-0001 (amended) says. Rebuild copies the table XML verbatim. Its catalog features are all part of the type itself (vocab DROP), so it has no option rows below. |

**Options per builder.** The tables between the markers are generated by `src/option_coverage.py` from `catalog.json`. Do not edit them by hand.

<!-- option-coverage:start -->
_Generated by `src/option_coverage.py` from `catalog.json` (grill-3 Q4). Do not edit by hand. Unmapped (type, feature) pairs: **0**._

**Shared options, inherited by every Generate builder** (one implementation each):

| option | catalog features it draws | given as |
|---|---|---|
| `legend` | `legend`, `legend_inline` | legend={position, marker: square\|circle\|line, layout: column\|row} |
| `side_column` | `side_column`, `table_columns_left`, `table_columns_right`, `side_total_value`, `cagr_column` | side_column=[{kind: values\|cagr, side: right\|left, header, underline_header, cells: [{text, anchor: {stack, segment} \| {row} \| {y}, bold}], total: {text, caption, rule: pen}}] |
| `rows_below` | `data_rows`, `pct_of_total_row` | rows_below=[{caption, cells[] \| compute: share\|growth\|total}] |
| `totals` | `col_totals`, `grand_total` | totals={col: {content: value\|text, format, position: top\|end}} (B1) |
| `value_axis` | `value_axis_y`, `value_axis_x`, `axis_line`, `axis_min_nonzero`, `log_x_axis`, `dual_axis` | value_axis=[{side: y, position: left\|right, reversed: bool, scale: linear\|log\|broken, ticks, pct, min, max, values}] |
| `axis_break` | `axis_break` | axis_break={at, on: axis\|bars} (white zig-zag) |
| `axis_title` | `axis_title` | axis_title=[{text, pos: above_left\|left_rotated\|below\|right}] |
| `chart_title` | `chart_titles` | chart_title=text (sub-chart heading above the plot; dashboards) |
| `ref_line` | `ref_line` | ref_line=[{orient, value, label, pen: {color, width_pt, dash: solid\|dash\|dot\|custom, dash_pattern}}] (an average line is a ref_line with a label) |
| `plot_lines` | `plot_lines` | plot_lines=[{orient, value \| mid, dash, width_pt, color}] |
| `annotations` | `arrows`, `diff_annotation`, `curves` | annotations=[{kind: cagr_arrow\|diff_arrow\|bracket\|triangle, from, to, text}] |
| `gridlines` | `grey_lines` | gridlines={color, width_pt} (grey frames and gridlines) |
| `pens` | `colored_lines` | each pen-drawn element takes {color, width_pt, dash}: series lines, trend line, marker series, silhouette, gantt bars |
| `marker_series` | `marker_series` | marker_series=[{name, values, pen: {color, width_pt, dash}, length: category_width}] + its legend line sample (18, 105, 290) |
| `labels` | `labels_inside`, `labels_above`, `labels_at_end`, `value_labels_top`, `value_labels_end`, `leader_lines`, `seg_labels_name`, `seg_labels_value`, `seg_labels_pct`, `seg_labels_name_value`, `seg_labels_name_pct`, `seg_labels_value_pct`, `seg_labels_name_value_pct`, `slice_labels_name_pct`, `point_labels`, `marker_labels`, `series_labels_inside` | labels={<class>: {content: [name\|value\|pct], format, join, position: inside\|outside\|top\|end\|beside, side, wrap_width_pt, rotate_if_narrow_pt, leader, overrides}} (B1) |
| `text` | `bold_text`, `italic_text`, `underlined_text`, `white_text`, `white_text_on_dark`, `colored_text`, `rotated_text` | text style per label class: {bold, target} |

**Per type: every feature seen on its sub-charts (count) and the option that draws it.** Shared options are listed by name; type options are in bold.

| builder | charts | shared options used (features, count) | type options (features, count) |
|---|---|---|---|
| `marimekko` | 66 | `labels` (labels_inside 66, labels_above 51, leader_lines 18, seg_labels_name_value 17, seg_labels_name 17, seg_labels_value_pct 5, seg_labels_name_value_pct 4, seg_labels_name_pct 2, value_labels_top 2, seg_labels_pct 2); `value_axis` (value_axis_y 58, axis_line 46, value_axis_x 2); `text` (white_text 57, rotated_text 16, bold_text 7, white_text_on_dark 3, underlined_text 3); `totals` (col_totals 53, grand_total 42); `axis_title` (axis_title 31); `rows_below` (data_rows 21, pct_of_total_row 10); `legend` (legend 11, legend_inline 2); `side_column` (side_column 7, side_total_value 4, table_columns_right 2, cagr_column 1); `ref_line` (ref_line 3); `chart_title` (chart_titles 1) | **`silhouette_outline`** (silhouette_outline 45); **`palette`** (one_hue_per_column 20); **`stacks`** (fill_repeats_in_stack 19, segment_order_varies 10); **`sort_by`** (sorted_desc 3); **`groups`** (group_labels 3); **`colors`** (highlight_series 1); **`gaps`** (gap_columns 1) |
| `stacked_column_100` | 49 | `labels` (labels_inside 49, labels_above 19, seg_labels_name_pct 15, seg_labels_pct 11, seg_labels_value_pct 6, leader_lines 5, seg_labels_name_value_pct 3, seg_labels_name 2, seg_labels_value 1, value_labels_top 1); `text` (white_text 33, bold_text 14, underlined_text 14, colored_text 4); `totals` (col_totals 19, grand_total 1); `side_column` (side_column 16, cagr_column 4, side_total_value 4, table_columns_right 2); `legend` (legend 15, legend_inline 12); `value_axis` (axis_line 14, value_axis_y 9); `chart_title` (chart_titles 11); `axis_title` (axis_title 10); `rows_below` (data_rows 1) | **`connectors`** (connectors 29); **`mode`** (profile_columns 11); **`gaps`** (gap_columns 9); **`palette`** (one_hue_per_column 7); **`stacks`** (fill_repeats_in_stack 4, negatives 1); **`groups`** (group_labels 3); **`sort_by`** (sorted_desc 1); **`colors`** (highlight_series 1) |
| `waterfall` | 36 | `labels` (labels_above 35, value_labels_top 31, labels_inside 8, seg_labels_pct 2, leader_lines 2); `value_axis` (axis_line 28, value_axis_y 11, axis_min_nonzero 1); `axis_title` (axis_title 18); `annotations` (arrows 17, diff_annotation 1); `axis_break` (axis_break 15); `rows_below` (data_rows 12, pct_of_total_row 3); `chart_title` (chart_titles 7); `totals` (col_totals 7); `text` (white_text 6); `legend` (legend 5); `pens` (colored_lines 5); `gridlines` (grey_lines 2) | **`steps`** (total_bar 36, stacked_steps 10, subtotals 8, up_down_colors 5); **`connectors`** (connectors 25); **`colors`** (color_by_category 11, highlight_bar 7); **`stacks`** (negatives 4); **`hairline`** (hairline_bar 1) |
| `bar_mekko` | 34 | `labels` (labels_above 31, value_labels_top 30, labels_inside 3); `axis_title` (axis_title 28); `rows_below` (data_rows 25, pct_of_total_row 5); `value_axis` (axis_line 24, value_axis_y 16, axis_min_nonzero 1); `ref_line` (ref_line 10); `chart_title` (chart_titles 6); `side_column` (side_total_value 5, side_column 3); `text` (underlined_text 3, white_text 3, rotated_text 3, bold_text 3); `axis_break` (axis_break 3); `pens` (colored_lines 2); `legend` (legend 2); `totals` (grand_total 1) | **`sort_by`** (sorted_desc 8); **`colors`** (color_by_category 7); **`stacks`** (negatives 5); **`silhouette_outline`** (silhouette_outline 4); **`hairline`** (hairline_bar 1) |
| `stacked_column` | 30 | `totals` (col_totals 30); `labels` (labels_above 30, labels_inside 28, seg_labels_value_pct 9, seg_labels_value 6, seg_labels_pct 5, value_labels_top 3, leader_lines 2, marker_labels 2, seg_labels_name_value 2); `legend` (legend 25, legend_inline 14); `value_axis` (axis_line 19, value_axis_y 10); `text` (underlined_text 16, white_text 15, bold_text 6, rotated_text 1, colored_text 1); `side_column` (cagr_column 14, side_column 11, side_total_value 1); `axis_title` (axis_title 13); `rows_below` (data_rows 12); `annotations` (arrows 10, diff_annotation 1); `chart_title` (chart_titles 7); `marker_series` (marker_series 6); `axis_break` (axis_break 2); `ref_line` (ref_line 1); `pens` (colored_lines 1) | **`connectors`** (connectors 12); **`stacks`** (negatives 5, segment_order_varies 2, fill_repeats_in_stack 2); **`colors`** (highlight_series 2, color_by_category 1); **`palette`** (one_hue_per_column 1); **`hairline`** (hairline_bar 1) |
| `bar_horizontal` | 28 | `labels` (value_labels_end 25, labels_at_end 23, labels_inside 5, seg_labels_pct 1); `axis_title` (axis_title 19); `value_axis` (axis_line 13, value_axis_x 1); `chart_title` (chart_titles 12); `legend` (legend 10); `text` (underlined_text 8, bold_text 7, colored_text 1, white_text 1, italic_text 1); `side_column` (side_column 6, table_columns_right 6, table_columns_left 5); `pens` (colored_lines 4); `annotations` (arrows 1); `gridlines` (grey_lines 1) | **`colors`** (highlight_bar 15, color_by_category 10); **`sort_by`** (sorted_desc 14); **`hairline`** (hairline_bar 3); **`stacks`** (negatives 1); **`steps`** (up_down_colors 1); **`groups`** (group_labels 1) |
| `bubble` | 22 | `value_axis` (axis_line 22, value_axis_x 20, value_axis_y 20, log_x_axis 3); `annotations` (curves 22); `labels` (labels_inside 21, point_labels 21, leader_lines 16); `axis_title` (axis_title 20); `text` (white_text 17); `plot_lines` (plot_lines 15); `legend` (legend 8); `axis_break` (axis_break 5); `chart_title` (chart_titles 2) | **`size_key`** (bubble_size_key 19); **`colors`** (color_by_category 4); **`diagonal_bands`** (diagonal_bands 3); **`trend_line`** (trend_line 3) |
| `column` | 16 | `labels` (labels_above 15, value_labels_top 13, labels_inside 1); `annotations` (arrows 10, diff_annotation 1); `chart_title` (chart_titles 10); `axis_title` (axis_title 9); `value_axis` (axis_line 8, value_axis_y 4, axis_min_nonzero 1); `rows_below` (data_rows 5, pct_of_total_row 1); `totals` (col_totals 4); `ref_line` (ref_line 4); `text` (rotated_text 2, bold_text 1); `legend` (legend 2); `axis_break` (axis_break 1); `pens` (colored_lines 1); `side_column` (cagr_column 1) | **`sort_by`** (sorted_desc 2); **`colors`** (color_by_category 2, highlight_bar 1) |
| `clustered_column` | 11 | `labels` (labels_above 7, value_labels_top 4, labels_inside 3, seg_labels_name 2, marker_labels 1, seg_labels_value 1); `value_axis` (axis_line 6, value_axis_y 4, dual_axis 1); `legend` (legend 6); `annotations` (arrows 6, diff_annotation 2); `chart_title` (chart_titles 5); `axis_title` (axis_title 5); `totals` (col_totals 3); `pens` (colored_lines 3); `gridlines` (grey_lines 2); `text` (bold_text 1, colored_text 1, underlined_text 1); `rows_below` (data_rows 1); `marker_series` (marker_series 1); `side_column` (side_column 1) | **`groups`** (group_labels 1); **`stacks`** (negatives 1) |
| `stacked_column_breakout` | 11 | `labels` (labels_inside 11, labels_above 8, seg_labels_name_pct 4, seg_labels_name_value_pct 4, seg_labels_name_value 2, leader_lines 2, seg_labels_name 1); `text` (white_text 10, underlined_text 1); `totals` (col_totals 8); `axis_title` (axis_title 5); `chart_title` (chart_titles 3); `value_axis` (axis_line 3, value_axis_y 2); `side_column` (cagr_column 1, side_column 1) | **`breakout`** (breakout_lines 11); **`stacks`** (fill_repeats_in_stack 1); **`colors`** (highlight_series 1) |
| `scatter` | 9 | `value_axis` (axis_line 9, value_axis_x 9, value_axis_y 9); `axis_title` (axis_title 9); `labels` (point_labels 9, leader_lines 2); `plot_lines` (plot_lines 5); `pens` (colored_lines 5); `axis_break` (axis_break 3); `legend` (legend 3); `text` (bold_text 1) | **`trend_line`** (trend_line 5); **`colors`** (color_by_category 2) |
| `gantt` | 6 | `value_axis` (axis_line 6); `labels` (labels_inside 6, labels_at_end 1); `text` (white_text 5, rotated_text 1); `pens` (colored_lines 4); `gridlines` (grey_lines 4); `side_column` (table_columns_left 3); `legend` (legend 1) | **`header`** (date_header 6); **`groups`** (group_rows 5); **`milestones`** (milestones 4); **`shaded`** (shaded_period 3) |
| `bar_horizontal_stacked_100` | 5 | `legend` (legend 5); `labels` (labels_inside 4, seg_labels_pct 3, labels_at_end 1, seg_labels_value_pct 1, value_labels_end 1); `axis_title` (axis_title 3); `chart_title` (chart_titles 2); `ref_line` (ref_line 1); `value_axis` (value_axis_x 1, axis_line 1); `totals` (col_totals 1); `side_column` (side_column 1, table_columns_right 1); `text` (underlined_text 1, white_text 1) | **`connectors`** (connectors 2); **`stacks`** (segment_order_varies 2); **`sort_by`** (sorted_desc 1) |
| `combo_column_line` | 5 | `value_axis` (axis_line 5, dual_axis 5, value_axis_y 5); `axis_title` (axis_title 5); `pens` (colored_lines 5); `labels` (labels_above 5, value_labels_top 5, labels_inside 1); `rows_below` (data_rows 2); `legend` (legend 1); `text` (white_text 1, underlined_text 1); `gridlines` (grey_lines 1); `side_column` (cagr_column 1, side_column 1) | - |
| `line` | 5 | `pens` (colored_lines 5); `annotations` (arrows 4, diff_annotation 3, curves 1); `value_axis` (axis_line 4, value_axis_y 3); `legend` (legend_inline 2, legend 1); `side_column` (side_column 2, cagr_column 1); `text` (underlined_text 2); `axis_title` (axis_title 2); `chart_title` (chart_titles 2); `labels` (point_labels 1); `gridlines` (grey_lines 1) | **`colors`** (highlight_bar 1) |
| `bar_horizontal_stacked` | 4 | `legend` (legend 4); `value_axis` (axis_line 3); `side_column` (side_column 3, cagr_column 1); `text` (underlined_text 3, bold_text 1); `totals` (col_totals 3); `labels` (labels_at_end 3, value_labels_end 3, labels_inside 2, seg_labels_value 1, seg_labels_pct 1); `axis_title` (axis_title 1); `ref_line` (ref_line 1) | **`sort_by`** (sorted_desc 3); **`stacks`** (segment_order_varies 2) |
| `pie` | 4 | `annotations` (curves 4); `labels` (labels_inside 4, slice_labels_name_pct 3, labels_above 1); `text` (white_text 3); `axis_title` (axis_title 1); `totals` (grand_total 1) | - |
| `area_100` | 2 | `value_axis` (axis_line 2, value_axis_y 2); `axis_title` (axis_title 2); `rows_below` (data_rows 2); `labels` (series_labels_inside 2, labels_inside 1); `text` (white_text 2); `ref_line` (ref_line 1) | - |
| `area_stacked` | 2 | `value_axis` (axis_line 2, value_axis_y 2); `axis_title` (axis_title 2); `side_column` (cagr_column 2, side_column 2); `rows_below` (data_rows 2); `text` (underlined_text 2, white_text 1); `labels` (labels_inside 1, series_labels_inside 1); `legend` (legend 1, legend_inline 1) | - |
| `bar_horizontal_clustered` | 1 | `annotations` (arrows 1); `value_axis` (axis_line 1); `labels` (labels_at_end 1, value_labels_end 1); `legend` (legend 1) | - |
| `floating_bar` | 1 | `value_axis` (axis_line 1, value_axis_x 1); `axis_title` (axis_title 1); `labels` (labels_at_end 1, value_labels_end 1); `ref_line` (ref_line 1) | - |
| `floating_column` | 1 | `value_axis` (axis_line 1); `labels` (labels_above 1, labels_inside 1, value_labels_end 1); `legend` (legend 1); `marker_series` (marker_series 1) | - |
| `stacked_bar_mekko` | 1 | `totals` (col_totals 1); `rows_below` (data_rows 1); `labels` (labels_above 1, labels_inside 1, seg_labels_pct 1); `legend` (legend 1) | - |
| `waterfall_horizontal` | 1 | `value_axis` (axis_line 1); `axis_title` (axis_title 1); `text` (bold_text 1, colored_text 1, white_text 1); `labels` (labels_at_end 1, labels_inside 1, seg_labels_pct 1, value_labels_end 1) | **`colors`** (highlight_bar 1); **`steps`** (subtotals 1, total_bar 1) |

Type options and how they are given:

- `segment_order_varies` → **`stacks`**: B0: segments are listed per stack, keyed by series name. Builders: bar_horizontal_stacked, bar_horizontal_stacked_100, bar_mekko, marimekko, stacked_column, stacked_column_100, stacked_column_breakout, waterfall.
- `fill_repeats_in_stack` → **`stacks`**: B0: segment.color overrides the series colour. Builders: bar_horizontal_stacked, bar_horizontal_stacked_100, bar_mekko, marimekko, stacked_column, stacked_column_100, stacked_column_breakout, waterfall.
- `one_hue_per_column` → **`palette`**: palette='one_hue_per_column' (shades of one hue per stack). Builders: marimekko, stacked_column, stacked_column_100.
- `profile_columns` → **`mode`**: mode='profile' (each stack has its own categories, no shared legend). Builders: stacked_column_100.
- `silhouette_outline` → **`silhouette_outline`**: silhouette_outline={color, width_pt, edges}. Builders: bar_mekko, marimekko.
- `hairline_bar` → **`hairline`**: automatic: a segment < 1 pt is a 1 pt line in its fill. Builders: bar_horizontal, bar_mekko, stacked_column, waterfall.
- `breakout_lines` → **`breakout`**: drawn by the type: dashed lines from the broken-out segment corners to the breakout stack, pen={color, width_pt, dash}. Builders: stacked_column_breakout.
- `connectors` → **`connectors`**: connectors={mode: edges|totals|steps, pen: {color, width_pt, dash: solid|dash|dot|custom, dash_pattern}}. Builders: bar_horizontal_stacked_100, stacked_column, stacked_column_100, waterfall.
- `gap_columns` → **`gaps`**: gaps=[{before | between: groups, pt}]. Builders: marimekko, stacked_column_100.
- `group_labels` → **`groups`**: groups=[{label, members}] (label under a group of stacks). Builders: bar_horizontal, clustered_column, marimekko, stacked_column_100.
- `sorted_desc` → **`sort_by`**: sort_by=none|total|<side column key>. Builders: bar_horizontal, bar_horizontal_stacked, bar_horizontal_stacked_100, bar_mekko, column, marimekko, stacked_column_100.
- `highlight_bar` → **`colors`**: colors={highlight: [labels], base}. Builders: bar_horizontal, bar_mekko, column, line, marimekko, stacked_column, stacked_column_100, stacked_column_breakout, waterfall, waterfall_horizontal.
- `highlight_series` → **`colors`**: colors={highlight_series}. Builders: bar_horizontal, bar_mekko, column, line, marimekko, stacked_column, stacked_column_100, stacked_column_breakout, waterfall, waterfall_horizontal.
- `color_by_category` → **`colors`**: colors={by: category} (+ legend). Builders: bar_horizontal, bar_mekko, bubble, column, line, marimekko, scatter, stacked_column, stacked_column_100, stacked_column_breakout, waterfall, waterfall_horizontal.
- `negatives` → **`stacks`**: negative values stack below 0; unsigned_negatives for 40. Builders: bar_horizontal, bar_horizontal_stacked, bar_horizontal_stacked_100, bar_mekko, clustered_column, marimekko, stacked_column, stacked_column_100, stacked_column_breakout, waterfall.
- `up_down_colors` → **`steps`**: colors={up, down}. Builders: bar_horizontal, waterfall, waterfall_horizontal.
- `stacked_steps` → **`steps`**: steps[].segments. Builders: waterfall, waterfall_horizontal.
- `subtotals` → **`steps`**: steps[].kind='subtotal'. Builders: waterfall, waterfall_horizontal.
- `total_bar` → **`steps`**: steps[].kind='end' / a total bar. Builders: bar_horizontal, waterfall, waterfall_horizontal.
- `date_header` → **`header`**: header={unit: month|week|day}. Builders: gantt.
- `milestones` → **`milestones`**: milestones=[{date, label}]. Builders: gantt.
- `shaded_period` → **`shaded`**: shaded=[{from, to, color}]. Builders: gantt.
- `group_rows` → **`groups`**: rows[].group, banded. Builders: bar_horizontal, gantt.
- `bubble_size_key` → **`size_key`**: size_key={value, caption} (caption inside the circle). Builders: bubble.
- `diagonal_bands` → **`diagonal_bands`**: diagonal_bands=[{slope, color}]. Builders: bubble.
- `trend_line` → **`trend_line`**: trend_line={fit: linear, pen}. Builders: bubble, scatter.
<!-- option-coverage:end -->

`plot_lines` (bubble, scatter): `[{orient: h|v, value | mid: true, kind: quadrant_divider|zero_line|threshold_line, dash, dash_pattern, width_pt, color}]`. Over 43 lines on 20 charts there are 18 quadrant dividers (all solid), 14 zero lines (10 dashed [4, 6]) and 11 threshold lines (all solid). For example, 196 has a solid quadrant pair at x = 5 and y = 15 (the frame middle) and a dashed zero pair (`_plot_lines.json`).

`dashboard.build(slide, [(box, type, data, options), ...], shared={value_scale: [[k, ...]], row_baselines: [{y_pt, caption, caption_in, panels}], x_scale: [[k, ...]]})` covers the 43 dashboards. Each sub-chart takes its own features from `catalog.json[...].sub_charts[k]`. The `shared` argument is `catalog.json[...].shared`, derived by `src/dashboard_shared.py` (grill-4 Q5):
- **value_scale**: the panels in a group are drawn with ONE value per pt. The dashboard layer computes it once, as the largest value per pt any panel needs to fit its own box, and passes it to every builder in the group as `scale_pt`. A builder given `scale_pt` does not fit its own plot height. Detected as overlapping feasible intervals of printed label / bar length (rounding half-unit and 0.1 pt): 7 of the 21 dashboards with 2 or more measurable panels (29, 43, 62, 163, 166, 193, 247). 219 is NOT shared: 54.1 GW is 31.5 pt in panel 1 (1.717 GW/pt) and 71.8 GW is 36.5 pt in panel 2 (1.967 GW/pt); only its broken total bars look the same.
- **row_baselines**: a data row that runs across panels is drawn at one slide y, and its caption only in `caption_in`. The other panels draw their cells with no caption (247: "% of total revenue" at y 494.1 pt, caption in image300, cells in image301 and image302). Such a panel carries `data_rows {shared_with, caption, y_pt}`.
- **x_scale**: equal width per unit (163, 276), as before.

## 5. Verification

### 5.1 Rebuild spec (`emf_to_spec.py`, ADR-0006)
For each chart, the spec holds:
- `stacks[].segments[]`: exact rect or path, hex, share, value, value_source, value_range.
- `value_axis`: ticks and a fit. An axis needs evidence (grill-3 Q2): an exact arithmetic progression at even spacing, or tick marks at n-1 or more labels for a looser scale; `broken` also needs a break mark. Over all 350 charts there are 195 axes, all real (precision 195/195, checked against the PNGs for the 23 non-linear and the 18 tick-less linear ones). The catalog detector and the spec share the same function (0 disagreements).
- `labels[]`: every DrawString as a literal, with origin, font, size, b/i/u, colour, angle, matrix, role, attach and `strike_count` (redrawn copies removed at load: 458 strings on 104 charts).
- `lines[]`: every pen with its role (0 `other` pens).
- `other_fills[]`: every non-segment fill with its role.
- `validation`: two flags (round 3):
  - `rebuild_ok`: every DrawString is in `labels` and every fill is a segment or a named other fill. **350 of 350 charts.**
  - `generate_ok`: also 0 free strings, 0 `other` pens, every data item valued, and every checkable numeric label agreeing with the recovered values. **272 of 350 charts.**
  - Numeric labels: 3,094 of 3,256 checkable labels agree (26 on broken bars are unverifiable).

There are 65 example specs on disk (the representatives, the gate decks deckA and deckH, and the Critic's checks); any slide can be regenerated with `emf_to_spec.py`.

### 5.2 Render
`render_pptx.ps1` calls PowerPoint COM `Slide.Export(png, "PNG", 1600, 1200)`, the same size as the originals. It opens the deck with WithWindow false, closes only the deck it opened, and quits PowerPoint only when no other presentation is open. Render many slides per Open, because the charting add-in may show a modal welcome dialog. That dialog is a licence prompt, so a human must close it; the script never clicks it.

### 5.3 The gates
**Rebuild gate (`check_rebuild.py`; ADR-0007).** The gate is per element. A whole-slide pixel difference is reported for information only.

| check | what it tests | bar |
|---|---|---|
| S1 | every Primitive exists as `mk_<kind>_<i>` with the exact string, hex and pen | 0 missing |
| S2 | label ink box, original vs render | \|d left\|, \|d right\|, \|d bottom\| ≤ 0.75 pt |
| S2r | rotated labels (`check_rotated.py`), measured along u and v | 0.75 pt |
| S3 | rect edges, and colour on a 7 x 7 interior grid (±3 per channel); paths: mask IoU | edges ≤ 0.5 pt; IoU ≥ 0.95 |
| S4 | pen colour at the line midpoint | found within 2 px |
| S5 | slide furniture: every non-Chart-Picture shape (title, subtitle, source, native extras, tables with picture bullets) has the same shape id, the same XML for `xfrm`, `bodyPr`, `a:p` and `a:tbl`, the same hyperlink targets, and the same ink box | XML and links equal; ink ≤ 0.75 pt |

`mutation_test.py` proves the gate catches a deleted label (S1), a label moved 2 px (S2), a segment colour +12 (S3) and a 2 px drift of the whole render (S2 37, S3 11); all of these passed the old 5% rule. `mutation_s5.py` catches a 2 px title move, a 1-character subtitle edit, a changed hyperlink and an added fontScale (4 of 4).

**Generate regression (`regress_<type>.py`; grill-3 Q9).** Feed an example's **recovered values** (never its rects) to the type builder's `geometry()`, then compare with the example's own Primitives: rect edges (≤ 0.5 pt), segment-label block centres (≤ 0.75 pt), total and category anchors (≤ 0.75 pt). It runs in two modes, so the error sources are not mixed:
- **layout given**: the plot box is the union of the spec's stack rects, and gaps between stacks are given as options. This tests the builder's maths.
- **layout computed**: the plot box comes from `PlotArea` (§3 layout.py), either from the chart picture box or from the original's ink box. This tests the layout model.

Marimekko, the first builder (`regress_marimekko.py` → `_regress_marimekko.json`), on its 54 `generate_ok` charts:

| mode | rect edges ≤ 0.5 pt | charts with every edge ≤ 0.5 pt | segment-label centres ≤ 0.75 pt | totals ≤ 0.75 pt | categories ≤ 0.75 pt |
|---|---|---|---|---|---|
| layout given | 1030 / 1087 | 49 / 54 | 962 / 988 | 122 / 225 | 245 / 302 |
| layout computed (ink box) | 10 / 1087 | 0 / 54 | 40 / 988 | 5 / 225 | 22 / 302 |

The 5 charts that miss with the layout given (57, 77, 215, 271, 284; worst 1.21 pt) take their widths from rounded printed totals. The off-centre labels (39, 133, 153, 91, 82) are deliberate placements in the original, which need a per-label position input (as ADR-0011 does for bubbles).

**Totals rule (grill-4 Q12, ADR-0015).** `src/total_gap.py` fits on the odd slides and scores on the even slides (and the reverse) over 225 totals on 46 marimekkos. A constant box gap (round 4) passes 55/93 and 79/132 within 0.75 pt. `gen_marimekko.total_origin_gap(font, size, k_rows)` (origin gap = a_font + b_font·size + k_rows·1.117·size) passes 80/93 and 90/132. The leftover error is per chart (13, 27, 33, 250 shifted -1.2 to -2.6 pt), so Rebuild copies a total's y from the spec and Generate reports its error.

**S2w (grill-4 Q7).** This gate element checks strings of 3 or more words. For each one, the x of every word-gap ink valley must be within 0.75 pt of the original (`check_rebuild.word_gaps`). On deckA it scores **79 / 113** (`_s2w_deckA.json`), and 14 of the failing strings pass S2: their ends match but their spaces do not. The drift is one-sided and grows along the string, from -0.45 pt at the first gap to -2.5 pt at the fifth, so the rebuilt spaces are too narrow. S2w is now part of "Rebuild done" (≥ 95%). Next step: a per-space spacing correction fitted on deckA only.

### 5.4 Current status
**In-sample deck** (deckA, 27 slides; re-scored in round 4 against the deduplicated specs): S1 0 missing, S2 1007 / 1144, S3 420 / 454, S4 1750 / 1771, S5 102 / 102, S2r 33 / 36. Slides passing every element: 0 / 27.

**Validation Set, deckH** (ADR-0009 / ADR-0014: 75, 117, 145, 159, 173, 215, 229, 244, 271, 285; scored every round, never fitted on; `proto/rebuild/deckH_gate.jsonl`). The **Test Set** (47, 35, 11, 49, 86, 58, 27, 97, 148, 133) is frozen and scored only when Rebuild done is claimed:

| round | text model | S1 missing | S2 | S3 | S4 | S5 | slides passing every element |
|---|---|---|---|---|---|---|---|
| 3 (re-scored on round-4 specs) | per-face spc | 0 | 264 / 361 (73.1%) | 146 / 154 | 645 / 651 | 36 / 36 | 0 / 10 |
| **4** | per-string spc from GDI+ 160 dpi ClearTypeGridFit | 0 | **285 / 361 (78.9%)** | 147 / 154 | 645 / 651 | 36 / 36 | **1 / 10** (285) |

The gain is on Arial 8 pt (271, 285) and the loss on Arial 12 pt (215, 229). S2 is below 95%, so by the stop rule the round reports and stops; the round-5 candidate (per-string spc only where deckA shows it winning) comes from deckA evidence only.

## 6. Build order and "done"
1. **Rebuild.** Raise S2 on the Validation Set, using deckA evidence only: the per-key spc choice, then neighbour-ink masking in S2 and S2r. **Rebuild is done** (ADR-0009, ADR-0014) when the Validation Set and then the frozen Test Set reach, all at once: S1 0 missing; S2 and S2r ≥ 95%; S3 and S4 ≥ 98%; S5 100%. Slides that pass every element are reported but not required.
2. **Generate builders by coverage:** marimekko (66 charts, built) → stacked_column_100 (49) → waterfall (36) → bar_mekko (34) → stacked_column (30) → bar_horizontal (28) → bubble (22) → column (16) → breakout (11) → clustered (11) → scatter (9) → the rest.
3. **`PlotArea`** calibrated until "layout computed" reaches the layout-given figures (the gap today: median 38 pt).

**A Generate builder is done** when it passes a **geometric** test on every `generate_ok` chart of its type, not only on its representatives:
- **Layout given:** every rect edge ≤ 0.5 pt (a chart whose widths come from rounded printed totals may miss by the rounding, and is listed). For non-stack types the measured quantity is the type's own geometry: point centres for scatter and bubble, bar ends for floating_bar and floating_column, task start and end for gantt, slice angles for pie. Each must be ≤ 0.5 pt.
- **Label anchors:** segment, total and category labels are within 0.75 pt of the original, except labels the original places by hand. Those are listed and become a per-label position input.
- **Rendered check:** the rendered Generate output of the representative slides passes S1, S3 and S4 against the original.
- Marimekko today: layout given passes on 49 / 54 (the 5 misses are rounding); label anchors 962 / 988; totals 122 / 225 (the total gap is not constant: IQR 2.17 to 3.14 pt). **Not done** on totals.
