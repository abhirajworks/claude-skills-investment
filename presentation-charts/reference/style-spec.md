# chart gallery style spec (round 4)

Every value below was read from the deck XML or parsed from the chart EMFs; none is an eyeball estimate. `style.json` is the machine-readable copy, and its `per_slide` section holds the real values for each of the 290 slides. The gallery does **not** have one uniform style: the charts use 4 font families and at least 4 palettes, and gallery bakes per-chart stroke widths into each EMF. So a **Rebuild** always takes its values per slide and per Primitive (from `style.json.per_slide[n]` and `examples/slideNNN.json`). The template defaults below are for **Generate** only (ADR-0006).

Units: EMU (914400 per inch, 12700 per pt). Chart geometry is in Chart Picture points; 1 EMF+ world unit = 1 pt exactly (§6).

Round-2 corrections, with the grill question that raised each:

| item | round 1 | round 2 | Q |
|---|---|---|---|
| EMF unit | 1.0016 pt | **1.0 pt** (EMF+ clip rect = picture size on 350 of 350 EMFs) | Q17 |
| title size | declared size only | declared × `fontScale`; raw `bodyPr` stored per slide | Q10 |
| chart fills per slide | top 12 colours | uncapped; per-Primitive fills in examples | Q11 |
| white separator | binned slide counts | exact width per chart, plus the resize rule | Q12 |
| chart text colour | "only 000000 / FFFFFF" | 7 more colours on 7 slides; per-fill lookup | Q13 |
| chart picture | `title="the original charting tool Chart"` | a `p:sp` whose `p:spPr/a:blipFill` targets an `.emf` (350; the deck has 0 `p:pic`) | Q14 |
| source box count | 207 at 9 pt | 217 or 220, with the definition given | Q15 |
| native extras | not covered | `per_slide[n].native_extras[]`, verbatim XML | Q9 |
| text placement | one Arial constant | per family, size and weight calibration (§8) | Q18 |

Tools (all in `work/`):
- `src/native_shapes.py` → `_native_shapes.json`
- `src/chart_pictures.py` → `_chart_pictures.json`
- `src/emfplus.py` + `src/extract_all.py` → `_prims/<emf>.json`, holding every EMF+ Primitive
- `src/style_stats.py` → `_style_stats.json`
- `src/build_style.py` → `style.json`

## 1. Slide
| item | value | source |
|---|---|---|
| size | 9144000 x 6858000 EMU (10 x 7.5 in, 4:3, `screen4x3`) | `ppt/presentation.xml` `p:sldSz` |
| background | FFFFFF (bg1 via `p:bgRef idx=1001`) | `slideMaster1.xml` `p:bg` |
| master decoration | white, invisible rectangle "Rectangle 9" at y=220786, h=228600, full width | `slideMaster1.xml` |
| slide number | placeholder at (8077200, 6477000), hidden (`p:hf sldNum="0"`) | master / layout 11 |
| layouts used | layout11 "Custom Layout" 217, layout12 "1_Title Only" 67, layout14 3, layout13 2, layout5 1 | `slides/_rels/*.rels` |
| hidden helper | 214 slides carry a hidden 1 pt text box `btfpLayoutConfig` at (12700, 12700). Counted in `per_slide[n].hidden_helpers` and not rebuilt. | slide XML |

## 2. Theme ("Clarity" colours, "Office Classic 2" fonts)
- Colours: dk1 292934, lt1 FFFFFF, dk2 D2533C, lt2 F3F2DC, accent1 93A299, accent2 AD8F67, accent3 726056, accent4 4C5A6A, accent5 808DA0, accent6 79463D, hlink 0000FF, folHlink 800080.
- Major and minor fonts: both **Arial**.
- Source: `ppt/theme/theme1.xml`.
- Chart Pictures take their colours from the EMF, not from the theme (§7).

## 3. Title (placeholder `type=title`)
| item | value | source |
|---|---|---|
| box | x 457200, y 381000, cx 8229600, cy 990600 | layout11/12 `Title 1` xfrm (overrides the master's y=533400) |
| anchor / insets | `anchor=ctr`; 91440/45720/91440/45720 | master `bodyPr` |
| font | Arial (+mj-lt), **40 pt**, `spc=-100`, kern 1200, regular | master `p:titleStyle lvl1pPr` |
| colour | **5C697C** = accent5 808DA0 at lumMod 75% (HLS) | layout11/12 `lstStyle` |
| autofit | **`normAutofit fontScale="90000"` on 2, 68, 105, 107, 113, 163**: rendered size = declared × 0.9 (slide 2: declared 40, rendered 36). 96 slides set `noAutofit`. | slide XML `p:txBody/a:bodyPr` |
| rendered size (after fontScale) | 40 pt on 231 slides, 36 on 44, 32 on 8, 32.4 on 2 (36 × 0.9), 28 on 2, 44 on 2, 34 on 1 | `style.json.per_slide[n].title.size.rendered_pt` |
| per-slide record | `title.xfrm`, `size{declared_pt, declared_from, fontScale, rendered_pt, lnSpcReduction}`, `bodyPr_xml` (verbatim) | `style.json.per_slide[n].title` |

## 4. Subtitle (placeholder `subTitle idx=1`)
| item | value | source |
|---|---|---|
| box (layout11) | x 457200, y 1143000, cx 8229600, cy 685800; **16 pt** | layout11 `Subtitle 2` |
| box (layout12) | x 457200, y 1371600, cx 8229600, cy 685800; **18 pt** | layout12 `Subtitle 2` |
| font | Arial (+mn-lt), **italic**, left, marL 0, no bullet, `normAutofit` | layout `lstStyle lvl1pPr` |
| colour | **57576E** = tx1 292934 at lumMod 75% + lumOff 25% | layout `lstStyle` |
| autofit | `fontScale="92500"` on 14 slides: 21, 25, 61, 63, 154, 217, 218, 219, 226, 232, 235, 252, 259, 276. `lnSpcReduction` on 154 (20000), 213 (10000), 224 (10000). 17 slides in all. | slide `a:bodyPr/a:normAutofit` |
| overrides | 91 slides move the box. Size overrides: 16 pt on 30, 18 on 8, 20 on 2, 15 on 1. Slide 289 has no subtitle. | slide XML |

## 5. Source / notes text box
| item | value | source |
|---|---|---|
| shape | `TextBox`, `wrap=square`, `spAutoFit`, default insets | slide XML |
| typical position | x 408738, y 6489709, cy 230832 (one 9 pt line). Width varies. | **24 slides** share this off + cy: 1, 2, 10, 12, 13, 18, 20, 22, 26, 38, 44, 53, 249, 250, 256, 258, 259, 260, 261, 264, 266, 267, 268, 269 (`grep -l 'x="408738" y="6489709"' ppt/slides/*.xml` gives 27; 230, 242 and 257 have cy 261610 / 246221 / 261610). Next most common: x 381000 y 6477000 (15), x 457200 y 6477000 (13), x 304800 y 6477000 (12). |
| size (counts and definitions) | 271 non-placeholder boxes start with Source/Sources/Note/Notes. Of these, 220 have a first non-blank run of 9 pt; **217** start with Source/Sources/Notes (excluding "Note:") and are 9 pt (the Critic's count); 219 have every run at 9 pt; 212 start with "Source" and are 9 pt. First-run sizes overall: 9 pt 220, 10 pt 21, 10.5 pt 9, 11 pt 7, 8 pt 7, 12 pt 7. The round-1 figure of 207 is withdrawn (not reproducible). | `style.json.source_box.counts`; `src/native_shapes.py` |
| font | Arial (+mn-lt) on about 170 slides; Century Gothic set explicitly on 93 (82 of the 97 Century Gothic chart slides) | `a:rPr sz`, `a:latin` |
| colour | 292934 (tx1 via `p:defaultTextStyle`); linked names are 0000FF, underlined | `presentation.xml` |
| absent | 45, 135, 165, 187, 199, 206, 273, 279–290 | |
| notes | 36 and 124 have a "Note: ..." box in the same position, stored as `per_slide[n].source` | |
| Rebuild | copy the slide's own box verbatim | `per_slide[n].source` |

## 5a. Native extras (grill Q9)
`style.json.per_slide[n].native_extras[]` lists every other non-picture shape on 20 slides: 61, 69, 81, 84, 96 (2: "Raise Price", "Reduce Cost"), 108, 116, 128, 138, 144, 153, 154, 164, 166, 193, 205, 207, 236, 285, 289. Each entry records name, element, xfrm, text, geometry, fill, runs (size, latin font, colour) and the **verbatim XML**. The empty "Subtitle 12" boxes on 61, 69, 81, 84, 108, 116, 128, 138 and 144 are included because they exist. A Rebuild copies them unchanged.

## 6. Chart Picture
- **Definition (Q14, settled round 4).** A Chart Picture is a `p:sp` (a rectangle) whose `p:spPr/a:blipFill/a:blip r:embed` targets an `.emf` part. All 350 are `p:sp`; no slide XML contains a `p:pic` (grep `<p:pic>` over slide1-290.xml: 0 files). `src/chart_pictures.py` also accepts a `p:pic` so a future deck cannot slip past it, but the gallery has none. ADR-0001 and docs/CONTEXT.md now say the same.
  - There are **350**, on 289 slides.
  - 303 carry `title="the original charting tool Chart"`.
  - 47 have no title (slides 206–246, 289, 290). Their `descr` still holds the gallery payload.
  - Slide 205 also has 19 EMF icons inside the cells of a native table. These are Picture Bullets (`a:buBlip` inside the table cells), not Chart Pictures.
  - The add-in's `descr` and tags are encrypted and cannot be read.
- **Typical box.** x 455930, y 1598930, cx 8232140, cy 4879340 EMU = 648.2 x 384.2 pt, on 23 slides. Every box is in `per_slide[n].charts[k].box_emu`.
- **Units (corrected).** 1 EMF+ world unit = **1.0 pt** on the slide. Evidence:
  - The first `EmfPlusSetClipRect` equals (0, 0, picture_w_pt, picture_h_pt) on 350 of 350 EMFs.
  - The only world transforms are one `ScaleWorldTransform(1, 1)` per EMF, plus per-string `SetWorldTransform` (rotation and translation only).
  - Round 1's 1.0016 came from the GDI header (rclFrame / device units). Over 648 pt it drifted 1.04 pt.
  - Source: `style.json.emf_units`.
- **Dual EMF / EMF+.** PowerPoint renders the EMF+ records, so those are authoritative:
  - Fills: `FillRects`, `FillPolygon`, `FillPath`, always solid ARGB.
  - Pens: `DrawLines`, `DrawPath`, with pen objects carrying width, ARGB, DashStyle and DashPattern.
  - Text: `DrawString`. **All 14,616 DrawString records use an inline ARGB brush** (flag 0x8000).
- **Segment gaps are white strokes, not geometric gaps.** Rects are drawn edge to edge. A solid FFFFFF pen is then drawn along every shared edge, as DrawLines or as DrawPath outlines.
  - Dominant white pen per slide: **1.27 pt on 102 slides, 1.5 on 61, 1.0 on 27, 0.75 on 12, 0.5 on 7**. About 50 slides use other widths: 0.99 ×6, 0.1 ×5, 1.18 ×5, 1.22 ×5, 1.21 ×4, 1.23 ×4, and singles or pairs between 0.25 and 1.43.
  - **Rule:** width = nominal × scale, with nominal in {1.5, 1.27, 1.0, 0.75, 0.5, 0.25, 0.1}. The scale is 1 on 247 charts, picture_h_pt / 384.2 on 58 charts (e.g. 61/image84: 1.23 = 1.27 × 372.1 / 384.2), and picture_w_pt / 648.2 on 4 charts. 6 charts are unexplained (52 ×2, 69, 131, 151, 157). 35 charts have no white pen.
  - The add-in bakes the resized width into the EMF.
  - **Rebuild:** use `per_slide[n].charts[k].separator_width_pt` exactly.
  - **Generate:** use 1.27 × picture_h_pt / 384.2.
  - Source: `style.json.chart_lines.segment_separator`.
- **Hairline bars (Q3).** A segment under 1 pt is drawn as a 1 pt line in its fill colour, with no FillRect. Seen on 14, 52, 131, 208, 248 and 273.
- **Axis and tick lines.** Solid 000000. Exact pens per chart are in `per_slide[n].charts[k].pens`. Many marimekkos have only tick labels and no axis line (13).
- **Dashed pens (round 3, grill-2 Q7): NOT always black.** 613 non-solid pens deck-wide; the full table (58 rows of
  colour, width, style, pattern and role, each with a slide list) is in `style.json.chart_lines.dashed_pens` and
  `work/_dash_table.md` (`python work/src/dash_scan.py`). Styles: `dash` = EMF+ DashStyleDash (preset), `dot` =
  DashStyleDot (preset), `custom` = DashStyleCustom with a DashPattern in units of the pen width.

  | role | colour | width pt | style, pattern (x width) | slides |
  |---|---|---|---|---|
  | connector | 000000 | 1.27 (21 charts), 1.0 (14), 1.5 (13), 0.5, 0.75, 0.6, 0.85 and singles 0.1-1.26 | dash (preset) | e.g. 81, 85, 113 / 20, 42, 251 / 10, 22, 49 |
  | average / reference line | 000000 | 2.54 (66, 179, 188, 200), 1.0 (16, 271, 276), 0.85 (47, 143), 0.75 (263), 0.8 (43), 1.25 (222), 1.78 (68), 2.35 (137) | custom [7, 4] | |
  | average / reference line, coloured | 97B546 2.54 (145 "Average 60%"), F3C74C 2.49 (100), F6D479 2.54 (142), 9BB8CC and 474430 2.54 (160), CACBCB 1.69 (203), 3B4254 2.0 (25), FFFFFF 1.0 (44, on dark fills) | | custom [7, 4] | |
  | reference line, dotted | 3AA6B3 | 2.0 | custom [3, 3] | 289 |
  | marker series (short dash per category), coloured | 27717A 2.5 (40), FF664D 1.5 (105), 808080 1.5 (18), 55565A 1.2 (29), 3AA6B3 2.0 / 3.0 / 1.5 (279, 281, 290) | | custom [7, 4] | |
  | marker series, dotted | 55565A | 2.25 | custom [3, 3] | 228 |
  | marker series, black | 000000 | 0.75 (46, 239, 251, 263, 275), 1.0 (239), 0.85 (143) | custom [7, 4] | |
  | plot line: zero line, dashed (round 4: `plot_lines`, kind zero_line) | 000000 | 1.27 (83, 104, 115, 189, 196), 1.5 (244) | custom [4, 6] | 10 lines |
  | plot line: quadrant divider / threshold / solid zero line | 000000 | 0.85 (51), 1.09 (56), 1.18 (149), 1.21 (89), 1.27 (65, 83, 96, 109, 123, 196), 1.5 (3, 23, 32, 41, 78, 244, 287) | solid | 33 lines; `_plot_lines.json` |
  | legend sample of a dashed series | same colour and width as the series | | **preset** dash (for [7, 4] series) or **preset dot** (for [3, 3], 228) | 18, 29, 40, 105, 279, 281, 290, 228 |

  **Duplicates (the Critic's question).** Each line is drawn once, and the extractor emits each record once. The
  slides that list one colour as both `custom` and `dash` hold two different lines: the custom-pattern pens are the
  data marks, and the preset-style pen is the 13.7 pt legend sample. Slide 40 (`_prims/image57.emf.json`): i=70..76 are
  27717A 2.5 pt custom [7, 4] marker dashes at x 61..527, y 130..154; i=137 is 27717A 2.5 pt DashStyleDash from
  (542.7, 243.3) to (556.4, 243.3), next to the legend text "NPS" (i=138). Slide 228: i=102..111 custom [3, 3],
  and i=166 preset `dot` (561.1..574.9, the legend). `rebuild.py` draws each Primitive once, so nothing is doubled.
  **Rebuild:** copy colour, width, style and pattern per Primitive (`a:prstDash` for preset, `a:custDash` for custom).
  **Generate:** every pen-drawn option (`ref_line`, `plot_lines`, `connectors`, `breakout_lines`, `marker_series`, the
  `diff_annotation` guides) takes one pen `{color, width_pt, dash: solid|dash|dot|custom, dash_pattern}` (blueprint §3;
  `custom` uses `dash_pattern`). An average line is a `ref_line` with a label ("Average 61%" on 68); there is no
  separate average-line option.
- **Line-chart series:** 3.0 pt solid in the series colour.
- **Coloured furniture:** 55's silhouette outline is 3DE097 at 1.5 pt (48 other charts draw it in black, 0.75 to 1.5
  pt); 135's gantt bars are 35C483 lines at 4.75 pt.
- **Chart text.**
  - Families by slide: **Arial 145, Century Gothic 97, Calibri 36, Verdana 11**.
  - Sizes 7–12 pt; the mode is 10 pt.
  - Regular weight. Bold is used for emphasised rows and totals; column headers ("CAGR", "% Change") are underlined.
  - Rotation is -90° (65 strings, 15 slides) or -45° (111 strings, 8 slides). No string is a single rotated glyph.
- **Text colour (Q13, corrected).** Over non-blank strings: 000000 11,441; FFFFFF 1,457; FF0000 37; 00B050 24; EA4D34 13; 27717A 10; 33CC33 6; 008000 6; A50021 1.
  - Coloured text appears on 7, 43, 60, 116, 186, 257 and 281 (`style.json.chart_text.colors.colored_text_slides`).
  - **Rebuild:** each label carries its own colour, copied from its Primitive.
  - **Generate:** per-fill lookup = the majority text colour seen on that fill hex (`chart_text.colors.lookup_table`). It gets 35 of 12,738 wrong (0.27%). Fills the deck never shows fall back to "white iff WCAG luminance < 0.2752", a rule that alone gets 413 wrong (3.24%).
- **Multi-line labels** are separate DrawStrings about 1.1 × size apart; slide 13 has baselines at 289.5 and 300.5 at 10 pt. Rotated multi-line labels share one matrix (slide 1).

### Layout: what is constant and what is not (round 3, grill-2 Q15)
`src/layout_by_variant.py` writes `_layout_by_variant.json`. Its inputs are the per-slide insets in `_layout_measures.json`
(208 single-chart slides) and the catalog features. It reports each plot inset per (type, variant), with n and IQR, and fits
a least-squares model, inset = base + Σ coef × [furniture present], with its residual IQR. The rule is that a constant is
kept only if its IQR is < 2 pt.

**None of the plot insets is a constant.** Raw IQR, then the residual IQR after the furniture model, in pt:

| type (n) | L | T | R | B |
|---|---|---|---|---|
| marimekko (59) | 27.5 → 24.6 | 23.0 → 19.8 | 30.5 → 23.4 | 28.1 → 31.6 |
| waterfall (27) | 57.0 → 31.6 | 19.6 → 24.0 | 51.1 → 51.1 | 4.7 → 18.3 |
| stacked_column_100 (27) | 98.6 → 39.2 | 25.6 → 20.1 | 135.4 → 103.5 | 34.5 → 34.5 |
| bar_mekko (26) | 29.9 → 17.5 | 37.4 → 38.1 | 40.5 → 40.5 | 17.0 → 16.1 |
| stacked_column (18) | 42.2 → 42.7 | 12.6 → 13.1 | 98.3 → 37.7 | 15.5 → 30.3 |
| bar_horizontal (13) | 67.4 → 57.8 | 10.0 → 10.0 | 64.5 → 63.8 | 30.2 → 30.2 |

Furniture present/absent explains part of the spread. For example, the marimekko R inset gains +16.1 pt for a side column
and +43.9 pt for a right legend, and stacked_column_100 L gains +73.8 pt for a value axis. But the residual stays at 10 to
100 pt, because the width of the furniture depends on its text (tick strings, captions, legend names, side-column
values), and the chart box itself is set by the author. **So Generate does not use inset constants.** It lays the plot
out from the furniture: plot box = chart box minus the measured extent of each furniture item (string widths from
`fonts.advance`), plus the gap constants below. The old median table was removed because its numbers had no meaning.

**Gap constants that pass the IQR < 2 pt rule** (baselines relative to the plot edge, by label size):

| gap | label pt | n | median | IQR |
|---|---|---|---|---|
| nearest label row above the plot (column totals) | 9 / 10 | 20 / 80 | 4.5 / 4.6 | 0.7 / 0.7 |
| first label row below the plot | 11 | 47 | 4.3 | 0.5 |
| row pitch below the plot | 9 / 11 | 19 / 43 | 8.0 / 8.0 | 0.0 / 0.5 |
| white separator width | all | 194 | 1.2 | 0.1 (exact per chart: §6) |

These gaps fail the rule and stay open (bimodal: with and without tick marks): first row below at 9, 10 and 12 pt (IQR 6.7,
8.0, 9.8); row pitch at 10 and 12 pt (IQR 4.0); nearest row above at 11 and 12 pt (IQR 2.5, 3.0).

## 7. Chart colours
**Rebuild (Q11):** colours come per Primitive from `examples/slideNNN.json`. Every segment and every other fill carries its exact hex, and every pen its exact ARGB. `per_slide[n].charts[k].fills_by_area` is now an **uncapped summary**: every fill colour ordered by area, at most 35 in one chart, with 32 charts above 12. Examples: 39/image56 has 25; 48/image69 27; 82/image109 25; 13/image18 13, including 7C9930.

**Generate: gallery default ramps.** 154 slides take ≥ 80% of their coloured area from these. Each runs light to dark; the number in brackets is the slide count.

| family | 1 | 2 (base) | 3 | 4 | 5 |
|---|---|---|---|---|---|
| lime | C4EB5E (55) | **A9CF41 (114)** | 7C9930 (49) | 586B22 (39) | 405019 (27) |
| cyan | 69EAFA (50) | **43C2D1 (103)** | 3AA6B3 (61) | 27717A (50) | 164145 (41) |
| slate | 8695BD (26) | **6E7A9C (41)** | 4E5870 (25) | 3B4254 (30) | 2B303D (26) |
| orange | FFB885 (15) | **FF9C52 (60)** | D98545 (22) | B7703B (17) | 844210 (16) |
| coral | FF8673 (10) | **FF664D (24)** | EA4D34 (19) | 9E3423 (10) | 5E1F15 (8) |
| mint | 45FFAA (8) | **3DE097 (24)** | 35C483 (12) | 248458 (8) | 13442E (5) |
| grey ("Other") | DDDDDD (16) | CAC8C8 (11) | BDBBBB (14) | 99999A (6) | 77777A / 55565A (7) |

- Also seen: BCF5FC (the lightest cyan, used on 13). Black 000000 fills are used for ticks, legend outlines and break marks.
- Slide 13 ordering: successive shades of one family from bottom (darkest) to top; "Other" is grey. Segment order can vary per stack (`segment_order_varies` on 16 sub-charts on 15 slides, keyed by segment name; round 3), so builders take per-stack segment lists.
- Older palettes (`style.json.palettes`): `blue_classic`, `earth_classic`, `sage_classic`, plus one-off brand and highlight colours (FF0000 on 14 slides).

## 8. Text placement calibration (Q18)
A Rebuild converts each EMF+ DrawString (a GDI+ layout origin) into a PowerPoint text box with zero insets and no wrap. The values are in `style.json.text_calibration`, with code in `src/rebuild.py` `text_anchor()` and `add_label()`.

**Base metrics per family** (em):

| family | GDI+ pad | GDI+ ascent (usWinAscent) | PPT left | PPT first baseline |
|---|---|---|---|---|
| Arial | 1/6 | 0.9053 | 0.0788 | 0.9675 |
| Century Gothic | 1/6 | 0.9712 | 0.09 | 0.9787 |
| Calibri | 1/6 | 0.9521 | 0.0788 | 0.945 |
| Verdana | 1/6 | 1.0054 | 0.1013 | 0.99 |

- **Per face, size and bold:** a pen offset (dx, dy) and tracking `spc`, written as `a:rPr spc` in 1/100 pt. There are 21 keys, e.g. ARIAL|10|0: dx -0.83, dy -0.24, spc -0.095 (n = 471).
- **Unseen size:** dx -0.8, spc derived from GDI+'s whole-pixel font size (ppem = size × 96/72).
- **Width ratio** (PowerPoint / GDI+, median): Arial 10 0.957, Calibri 11 0.946, Century Gothic 10 0.964, Verdana 9 0.959.
- **Rotation:** the pen origin moves along the rotated axes u = (cos a, sin a) and v = (-sin a, cos a), and is then mapped to the centre of the PowerPoint box, which rotates about its centre.

Measured on 27 rebuilt slides (`proto/rebuild/deckA_gate.json`):

| family | labels within 0.75 pt |
|---|---|
| Arial | 682 / 760 |
| Calibri | 249 / 300 |
| Century Gothic | 80 / 90 |
| Verdana | 37 / 38 |
| rotated (slides 1, 129, 66) | 33 / 36 |

- Baseline error: median 0 and p90 1 px in every family.
- The residual is string width, which drifts up to 4 pt on long strings.
- **This fit is in-sample.** The Validation Set deckH (ADR-0009, ADR-0014: 75, 117, 145, 159, 173, 215, 229, 244, 271, 285) scored S2 268 / 368 = 72.8% in round 3; the round-4 result after the planned fit is in blueprint §5.4.
