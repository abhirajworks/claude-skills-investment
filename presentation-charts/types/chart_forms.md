# Chart forms (72) and valuation charts (6)

72 chart forms. Each one copies the **form** of a chart from a consulting or bank deck: layout, structure, label
placement, annotations and colour logic. Plus 6 valuation charts (football field, premiums paid, peer multiples,
sensitivity table, share price with events, multiple over time). All are native, editable PowerPoint shapes on a
**16:9 slide** (13.33 x 7.5 in).

Run every command from this skill's folder.

## Pick a form
- See every form as a picture in the chart library, section "Chart forms" (`reference/chart-library.pdf`; the page of
  form N is `form_to_page` in `reference/chart-library-index.json`). Read that page before you build.
- `python scripts/gen/extra_make.py --list` prints every form with its kind and sample title.

## Build one
1. `python scripts/gen/extra_make.py --form N --out <temp>\formN.json` writes form N's sample spec.
2. Replace **every** sample word and number with the user's data. Keep the keys. Lists (rows, bars, steps, regions)
   can be longer or shorter than the sample. The sample text is made up to show the form: never leave any of it on a
   deal slide. Put the real source in `source`.
3. `python scripts/gen/extra_make.py <temp>\formN.json --out <temp>\chart.pptx --render`
4. Look at the PNG next to the deck. Check: no text on text, nothing cut off, numbers right. A much longer list than
   the sample can crowd labels: shorten the names or split the slide.
5. Several slides in one deck: `{"slides": [spec, spec, ...]}`.

Valuation charts: `python scripts/gen/extra_make.py --example football_field --out <temp>\ff.json` (also
`premiums_paid`, `peer_multiples`, `sensitivity_table`, `share_price_events`, `multiple_over_time`), then step 2 to 4.

## Limits
- The gallery families (marimekko, stacked column, ...) make 4:3 slides; these forms make 16:9 slides. Do not mix the
  two sizes in one deck. `--narrow` puts a form on a 4:3 slide (the layout is then squeezed: check the PNG).
- The forms were checked on their sample data. Data with a very different shape (many more rows, very long names)
  can need a shorter label or a split slide.

## The 72 forms

### Stacked, 100% and breakout columns

| form | kind | sample title |
|---|---|---|
| 1 | `profile_cards` | Three groups make up most buyers |
| 3 | `breakout_reasons` | Premium market to grow 26-29% |
| 4 | `breakout_split_bars` | New buyers are young big spenders |
| 7 | `channel_shift_columns` | Stores lead; web is rising fast |
| 17 | `share_braces_columns` | Visits flat as booked offsets walk-in |
| 25 | `shift_split_columns` | Relaxed wear is now a major trend |
| 26 | `stack_to_waterfall` | Mixed routes hold firm |
| 27 | `profile_columns` | Gen Y are the most loyal buyers |
| 43 | `pie_breakout_columns` | Chat apps lead other web shopping |
| 44 | `total_breakout_column` | Five markets make 59% of spend |
| 49 | `cagr_columns` | EVs drive cell demand |
| 54 | `stacked_dual_axis` | Investment timing needs cooperation |
| 58 | `mini_stack_grid` | Fossil use falls fast |
| 59 | `stack_demand_lines` | New projects needed in a faster shift |
| 66 | `stack_line_inset` | Trade flows have fallen against GDP |

### Column stories, bars and waterfalls

| form | kind | sample title |
|---|---|---|
| 2 | `uplift_pairs` | (no title: the text sits in the chart) |
| 15 | `bridge_factors` | The new routing saves 5,180 van hours |
| 19 | `drill_histogram` | 41% of tagged stock sells in full |
| 20 | `step_compare` | Hub B clears stock faster |
| 22 | `likert_panels` | Residents favour tidier pavements |
| 32 | `pnl_bridge` | Clinic hubs can break even |
| 33 | `pnl_bridge` | Other funding mixes also work |
| 35 | `era_steps` | A healthier new phase |
| 37 | `sorted_bars_by_era` | Growth stays split by brand |
| 38 | `era_columns` | Margins held in every era |
| 39 | `winners_link` | Growth now costs more |
| 45 | `strip_columns` | Some tasks automate far more |
| 50 | `cascade_panels` | A top exporter of metal |
| 51 | `stacked_cost_curve` | A carbon charge lifts the curve |
| 67 | `reduction_bridge` | Savings could cut 2040 water use |

### Lines, areas, scatter, cost curves and maps

| form | kind | sample title |
|---|---|---|
| 8 | `shaded_map` | Young firms in 50 markets |
| 18 | `twin_line_panels` | Rolling volumes swing widely |
| 30 | `route_map` | Many islands, uneven links |
| 31 | `bars_and_map` | Outer island clinics lag |
| 34 | `indexed_line` | Trips pull ahead |
| 36 | `bubble_map` | Visitor spend gives extra lift |
| 47 | `map_donut` | Tools could touch every country |
| 52 | `trend_arrow_panels` | New screens drove input demand |
| 53 | `map_tables` | Five forces shape new tech |
| 56 | `peak_stacked_area` | Old fuels stay large to 2060 |
| 57 | `scenario_lines` | Output peaks far off target |
| 60 | `callout_map` | The outbreak spread worldwide |
| 61 | `stacked_area_legend` | Group A leads, Group B speeds up |
| 65 | `labelled_scatter` | Tools reach high and low pay jobs |
| 68 | `cost_curve` | Firms see the same savings |
| 71 | `cost_curve` | Rules reach homes, not plants |

### Tables, grids and matrices

| form | kind | sample title |
|---|---|---|
| 5 | `bump_chart` | Fast booking climbs to the top |
| 6 | `trend_line_table` | Older heavy users carry device reach |
| 12 | `check_table` | Every hurdle now has a tool |
| 13 | `quartile_heat_table` | Every site shows a different pattern |
| 23 | `rank_table` | No leader holds the top spot for long |
| 24 | `pyramid_table` | Top bands hold a third of spend |
| 42 | `icon_matrix` | Why people go in |
| 46 | `bubble_grid` | Back-office tasks suit software |
| 48 | `element_tile_grid` | Three inputs carry the most risk |
| 55 | `dot_timeline` | Electric fleets win on cost |
| 63 | `nested_circles` | How far clean power reaches |
| 64 | `heat_grid` | Departments go digital unevenly |
| 69 | `barrier_matrix` | Hurdles differ little between groups |
| 70 | `bar_table` | Farms hold most open savings |

### Diagrams, flows and org charts

| form | kind | sample title |
|---|---|---|
| 9 | `ecosystem` | Many players shape the food chain |
| 10 | `funnel_steps` | Brazilian makers export less often |
| 11 | `org_chart` | A leaner store network |
| 14 | `value_chain` | Sublet rents nearly match first lets |
| 16 | `impact_chain` | Keeping 1,900 more members |
| 21 | `wheel` | Partners can help the city stay dry |
| 28 | `journey_matrix` | A video app at every buying step |
| 29 | `journey_matrix` | Its media reaches many buyers |
| 40 | `process_numbers` | Squads redesign each service |
| 41 | `journey_line` | Buyers mix app and branch |
| 62 | `team_of_teams` | One desk runs the plant restart |
| 72 | `flow_hierarchy` | How the screening scheme works |

### Valuation charts

| kind | what it shows |
|---|---|
| `football_field` | Football field: value ranges by method, with current and offer lines |
| `premiums_paid` | Premiums paid: median premium by window in comparable deals |
| `peer_multiples` | Peer multiples: ranked bars with the target marked |
| `sensitivity_table` | Sensitivity table: value by two inputs, base case marked |
| `share_price_events` | Share price with events and the offer line |
| `multiple_over_time` | Valuation multiple over time against the peer median |
