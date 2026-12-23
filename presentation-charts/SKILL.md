---
name: presentation-charts
description: Make consulting-style PowerPoint charts from new data (marimekko, variable-width bar, stacked column, stacked column 100 %, column, clustered column, floating column, combo column-line, horizontal bars, waterfall, bubble, scatter, line, area, gantt, pie, harvey-ball table, dashboards) as native editable shapes, in the style of a 290-slide chart gallery with a PDF chart library; plus 72 chart forms copied from consulting and bank decks (heat grids, org charts, maps, cost curves, funnels, journeys, small multiples and more) and 6 valuation charts (football field, premiums paid, peer multiples, sensitivity table). Use when the user asks for a "marimekko", "variable-width chart", "consulting-style chart in PowerPoint", a waterfall / bridge chart, names a gallery slide or a chart from the chart library, or gives data for one of these chart types.
---

# presentation-charts

Makes one PowerPoint slide per chart from the user's numbers. The look (fonts, colours, pens, label rules, plot frame)
comes from the 290-slide chart gallery. **Run the scripts. Do not draw charts by hand and do not estimate a
value that a script or `reference/style.json` holds.**

Every chart is native PowerPoint shapes: a person can recolour, move, edit or delete every bar and label. The shapes do
not hold the numbers: when a number changes, change the JSON and run the script again.

## Forced rules before any chart is built (read first, every time, also in full-deck mode)

These five rules come before every other step in this skill, and before any chart goes into a deck. They hold
for one chart, for a deck built slide by slide, and for the full deck built in one run. Skipping them to get
output faster is the failure they exist to stop.

1. **Forms first, with proof.** Before choosing a chart for any data, list the chart forms
   (`python scripts/gen/extra_make.py --list` in presentation-charts), open their pictures in the chart library
   PDF, and write a shortlist of 3 to 5 forms per dataset with the form numbers. A gallery chart only if no form
   fits, and say why. A new chart type of your own only if neither fits, and say why. Never judge a form by its
   name: look at its picture.
2. **The user chooses.** For each chart, show the 5-option picture built from that shortlist
   (`scripts/options_sheet.py`), say which one you recommend and why, and wait for the user's pick. In a deck,
   show the options for every chart before building the deck. Never choose a chart alone unless the user tells
   you to in words.
3. **No hand-over until DECK CLEAN.** Fix every flag the checker raises (`fill.py`, `deck.py`, `balance.py`) and
   rebuild until it prints `CLEAN` / `DECK CLEAN`. If a flag truly cannot be fixed, list each one with the reason
   and ask the user to accept it before calling the work done. Never call a flag a false alarm on your own.
4. **Side-by-side check.** Before showing a chart slide, put it next to its form's picture in the chart library
   (or the page it was copied from) and compare: scale, bar thickness, white space, alignment, type sizes. It
   must hold up beside it. Fix it, or pick another form, before the user sees it.
5. **The user chooses the frame style.** Before building the cover and dividers of a deck, show the frame
   options picture (`deck.py --plan deck.json --frames`) and wait for the user's pick.

## Never do these (hard rules, every slide, every chart, every deck)

These come from the user's own corrections on real decks. Each one is a hard rule. Check every slide against
this list before you show it. An earlier correction still applies in every later version.

**Cover, section openers and closing page**
1. Never split a cover or opener into a half colour panel and a half photo. The photo fills the whole slide.
2. Never put a black, navy or coloured box behind text on a photo. No caption cards.
3. Never fade, tint, wash, darken or put a see-through layer on a cover photo. It stays sharp and in full colour.
4. Never use a photo under 4K (3840 px on the long edge). Never upscale, blur or soften a photo. No soft-focus shots.
5. Never set text over a busy part of a photo (city lights, cables, buildings, birds). Put text only on a plain
   area (sky, sea, a dark wall). If the subject is on that side, move the text to the other side. Every letter
   must stay readable.
6. Never pick a photo with no plain area for the text. Choose the photo for its empty space first.
7. Never use blue for text or numbers on photo slides. Use white on dark photos and near-black on light ones.
8. Never show private people who can be recognised. Never let a brand logo or a shop sign show in a photo.
9. Never use a photo that is not tied to the topic of its section.
10. Never put photo credits or photo attributions anywhere in the deck.
11. Never put a small name or date line at the very top of the cover. The name and date sit with the subtitle.
12. Never keep "PART 01" style labels when the big section number is already on the slide.

**Colour**
13. Never colour large panels or backgrounds blue on content slides. Blue stays on shapes, charts and small marks.
14. Never use more than one bright focus colour on a slide. Everything else is navy or grey.
15. Never leave striped or banded gradients. Use one smooth gradient or one solid colour.
16. Never make muddy in-between tints when you recolour. Every colour comes from the palette.

**Type**
17. Never shrink fonts to make content fit. Fix the layout. Body text stays at full size (about 12 pt or more).
18. Never use a serif font for body text or for bold labels inside a sentence. Serif is for titles, subheads and
    big numbers only.
19. Never fake bold on a font that has no bold.
20. Never add letter spacing. Never write more than two words in capitals.
21. Never use em dashes, tildes or semicolons on a slide.
22. Never let "Rs" (or any currency sign) separate from its number at a line break.

**Layout and space**
23. Never crowd the top of the slide. The title has clear space above it, at the same height on every slide.
24. Never shrink a whole slide to make margins. Content stays at 98% of its size or more.
25. Never vary the left margin. The cover, the openers and the content slides share one left edge.
26. Never let text touch or cross a box edge, a column divider or another text box. Leave a clear gap between columns.
27. Never leave an empty band under a one-line title while the body is crammed. Share the spare space evenly.
28. Never let a shape cover the page number. The source line and the page number sit on one baseline at the foot.
    Only the source line (and the page number) goes under the bottom border. Nothing else sits below it.
29. Never send a slide with overlapping text or labels.
30. Never let rewritten text overflow its box, run into a neighbouring label, or end up smaller than the rest of
    the slide. Keep the original font, size and alignment.

**Clutter**
31. Never put small header labels above titles ("EXECUTIVE SUMMARY", "THE LENS", "CONSUMER").
32. Never add shadows or glows. Never put a shadow under any border, line or rule, ever.
33. Never use "Main risk", "What I take from it" or "So what" boxes or bands. Write them as plain text with a thin
    rule above.
34. Always put a thin line, with no shadow, under every slide title. Also put the same thin line under a block
    heading (a column head, a chart head, a panel head) whenever it helps the reader. It is one thin line: never a
    box, a shadow, a second colour or a thick bar. Skip it where it would crowd a short label.

**Words**
35. Never write a long or AI-sounding cover subtitle. One short, relevant line.
36. Never write robotic fragments such as "Why wait volumes are back" or "Read infrastructure, not shoppers".
    Short sentences are fine, but every sentence is complete and clear on one read.
37. Never use a phrase a reader cannot decode, such as "pays a fraction of private prices". Say who pays whom,
    how much and why it matters, with the numbers next to it.
38. Never show a number without a sentence that says what it means for the reader. A separate "What it means"
    line is not needed on every slide. Use it only when the slide needs it, and keep it above the bottom margin.
39. Never use jargon without one plain sentence that explains it.
40. Never repeat a conclusion on more than two slides in the whole deck. Every other slide needs a new point or
    new wording.
41. Never remove real content to make space.

**Dates and facts**
42. Never use the wrong month or year. Check today's date and use the right tense: an event whose date has passed
    is past tense ("capped since 9 Nov", not "cap starts 9 Nov").
43. Never keep a forecast for a past period without saying whether it happened.
44. Before you change a line that states a fact, search for its current status first.

**Process**
45. Never restructure, remake or change the design language when asked for refinements. Change only what was asked.
46. Never edit a PDF directly when the user wants changes. Convert it to an editable PowerPoint first.
47. Never send a slide or a file without opening every changed slide as an image and checking it yourself:
    alignment, overlap, margins, photos and dates.
48. Never guess when a short request is unclear (for example "compactness"). Ask one quick question first.
49. Never ignore a correction the user already gave. Earlier fixes apply in every later version.

## Setup (once per PC)
- Windows with Python 3.10 or newer: `pip install python-pptx lxml Pillow PyMuPDF`.
- Optional, for a PNG preview (`--render`): Microsoft PowerPoint installed. The render runs PowerPoint without a window.
  If the charting add-in shows a "Welcome" dialog, the render waits until a person closes it (exit code 4).
- Decks and renders go to `%TEMP%\presentation-charts` (overwritten per run). To keep them elsewhere, set the
  environment variable `PRESENTATION_CHARTS_OUT` to a folder. Give the user the deck path and copy the deck where they
  want it.

## How to work with the user (always, unless the user names one exact chart)
1. **Read the data.** Say its shape in one line: parts of a whole, parts across groups of different size, change over
   time, a ranking, a bridge from one total to another, two or three measures per item, places, a flow or a process,
   a valuation range.
2. **Pick 5 options from the library** that can each show this data: the 25 chart types (library page 2,
   `reference/catalog.md`), the 290 gallery slides (`python scripts/gen/gallery.py list [chart_type]`), the 72 chart
   forms and 6 valuation charts (library pages 47 and 48, `python scripts/gen/extra_make.py --list`). Look at each
   candidate's picture first (Read its library page). Mix gallery slides and forms when both fit. Never offer a chart
   the data cannot fill.
3. **Send the options as one picture:**
   `python scripts/options_sheet.py g4 g186 f17 f64 v:football_field --note "..." --note "..." --out <temp>/options.png`
   (gN = gallery slide, fN = chart form, v:kind = valuation chart; one `--note` per option, in order, saying how the
   user's data fills it). Show the picture to the user (attach or display it). Under it, write one line per option
   (A to E) and say which one you recommend. **Wait for the pick.**
4. **Build the pick with the user's data.** Gallery pick: start from that slide's record
   (`python scripts/gen/gallery.py data N --out <temp>/x.json`), replace every text and value, and run it with the
   family command (`types/<family>.md`, "Full record"), so the layout matches the picture. Form or valuation pick:
   `python scripts/gen/extra_make.py --form N` (or `--example <kind>`) gives the spec to fill.
5. **Custom changes.** When the user wants something none of the 5 shows (another colour, an extra line or column, two
   charts on one slide, a mix of two options), change the closest spec: the options in `types/<family>.md` and
   `types/chart_forms.md` (colours, labels, reference lines, side columns, legends), `dashboard` for several charts on
   one slide. For a chart none of the library shows, or a mix of two, **design a new kind** in the library's style
   (`types/custom_charts.md`: a short Python draw function built from the same primitives, colours and text rules,
   run with `extra_make.py --kinds`). Offer it as one of the 5 options when it would show the data best. Never draw a
   chart by hand or as a picture.
6. Render, check the picture, give the user the deck (Procedure, steps 4 to 6).
7. **Offer the full deck, as the last line of every hand over**: "I can turn this into a full deck now: cover,
   contents, a divider for each section and designed slides around these charts, like a consulting deck." On a
   yes, hand over to the `presentation-slides` skill ("Full deck in one run" in its SKILL.md), with the charts
   made so far and the data. There each chart sits inside a designed slide with a message title and a so-what,
   never on a page of its own. If `presentation-slides` is not installed, say so and stop: do not build a deck of
   plain chart pages.

## One type scale, one bar rule, one colour rule (every chart form)

Every chart form is drawn for the box it will sit in, at its final size. Nothing is drawn small and stretched later.
The numbers live in one file, `scripts/gen/chart_style.py`, and the checker reads the same file.

- **Type scale (points on a 13.33 x 7.5 in slide).** Chart heading 14 or more. Category and axis labels 11 to 12.
  Value labels 11 to 12 and always bold. Notes 9 to 10. No text on a chart below 9.
- **Bars.** A column is about 62% of its slot, never wider than 1.45 in or thinner than 0.3 in. A sideways bar is
  about 62% of its row, at most 0.55 in thick. When few bars hit the cap, they move closer and stay centred.
- **Colours.** Pass the brand: `--brand-colors MAIN,ACCENT,DARK`. The main data colour becomes the brand colour.
  Other series become shades of it, apart from each other. Reds and oranges become the accent. Greys stay grey.
  No red, yellow or green signal colours unless the brand has them.
- **Labels and marks.** A value label that does not fit its bar or segment moves just beside it, or is left out.
  Text on a dark fill turns white. Arrows, brackets and icons never cross a bar.
- **Draw for a box:** `extra_make.py spec.json --out x.pptx --box 0.29,1.22,13.12,6.78 --brand-colors 722EB7,2A0F47,2A0F47 --check`.
  `deck.py` in presentation-slides does this for every chart slide that gives a `"spec"`.

### The geometry check
`--check` runs `presentation-slides/tool/geocheck.py` on the shapes (not on a picture). It prints each fault per
slide, and `DECK CLEAN` only when there are none. It blocks: TEXT OVERLAP, TEXT ON EDGE (a label half on a bar),
LINE ON MARK (an arrow, bracket or icon on a bar), LINE ON TEXT, SMALL TEXT (under 9 pt), VALUE NOT BOLD,
OFF PALETTE, LOW CONTRAST, SMALL CHART (the chart uses under 70% of its box, or its data under 20%), FAT BAR,
THIN BAR, OFF PAGE, VALUE TAGS NOT ALIGNED (tags in one column of bars must share one x), ORPHAN WRAP (a label
ending on one word), TITLE NUMBER NOT ON SLIDE (every number in the action title must be shown, roundings allowed)
and LABEL TOUCHES LINE (a bracket, arrow or pointer closer than 4 pt to a label), TITLE WORD NOT ON SLIDE (a content word of the title that no text on the slide carries, such as crypto over a chart of gold), NO HEADING (every chart needs a heading or unit line saying what it measures) and NO FORM TAG (chart shapes not drawn by extra_make.py), MARKS OVERLAP (bubbles or dots of one kind cutting into each other), VALUE SCALE (a printed value that does not match its bar's length within 3%) and PAST AXIS (a bar beyond the top of its axis), BASELINE (bars of one series on one base line), ROW RHYTHM (one pitch for the bars of a group), VALUE DETACHED (a value label within 6 pt of its bar), MARK SCALE (bubble areas in proportion to their values), LEGEND MATCH (a swatch in a colour its marks use), PANEL EDGES (side-by-side panels share top and bottom) and TITLE SIZE (the action title at least 1.5 times the largest chart label). A one-word first or last line of a label is an ORPHAN WRAP. It also blocks TEXT CLIPPED (a text covered by a shape drawn over it, or running out of its box, whatever the key), TICK COLLISION, SERIES TOO CLOSE (delta E under 10), LINE LOW CONTRAST (under 3 to 1), EMPTY PANEL, ORDINAL NOT MONOTONIC and CATEGORIES TOO CLOSE. A slide the check cannot finish in 90 s reports CHECK STOPPED. It also blocks CLAIM NOT FROM DATA on words ("half", "a third", "double", "grow 40%") that the printed values do not bear out, ICON INVISIBLE (a whole icon, all its parts together, that does not show on the fill under it), LEGEND REPEATS (two swatches of one legend in one colour), EMPTY HALF (half the chart area left empty) and MIXED SIZES (sibling boxes in one row set at different sizes). Each form has 60 s to draw; past that the build stops with FORM TIMEOUT and names the loop. Ordinal and diverging colours keep their steps; another colour too close to a step moves instead.

**Colours by kind.** A form says what its colours are with `chart_style.declare(colours, kind, key)`: kind `series` (categories: brand main for the key series, then dark, grey, the accent, light and dark in turn), `ordinal` (levels, lightest for the lowest) or `diverging` (two sides and a grey middle). When a form does not say, the legend's words decide (order words or numbers read ordinal; against and in favour read diverging). No two data colours are left within delta E 12 of each other, coloured text keeps 4.5 to 1 and lines 3 to 1. Text on a fill needs 4.5 to 1 contrast, or 3 to 1 at 18 pt or 14 pt bold. Run alone, `geocheck.py` needs `--brand` or `--colors`; without them it prints PALETTE NOT CHECKED and fails. Bar caps can be set per form
from its liked page (`FORM_CAPS` in chart_style.py); every shape carries its form's name so the check uses them.
Fix the spec or pick another form until it is clean.

Rules the forms follow for any data:
- A title only states numbers the slide shows. If the data has no number for a claim, retitle from the numbers it has.
- Factors that do not make up a bridge step (they neither multiply nor add to it) go in a side note
  (`"factor_join": "note"`, `"factor_note"`), never under the step bar.
- A 100% stack has its axis at 100, no total labels and no total line. One series has no legend. An axis title
  never repeats the heading.

## The chart library and the gallery: 290 example slides (use them)
- **Chart library: `reference/chart-library.pdf`** (46 pages). Page 2 lists the 25 chart types with the page of each;
  each type has one section: what it shows, how to tell it from its neighbour, the data it needs, and every gallery slide
  of that type as a picture with its slide number. Read its pages to pick a chart type, or to show the user the options.
  `reference/chart-library-index.json` maps a slide number to its library page.
- Full-size pictures: `reference/gallery/slide001.jpg` ... `slide290.jpg`. Data of each: `gen_data/slide001.json` ...
- `python scripts/gen/gallery.py list [chart_type]` lists every slide with its chart type and title.
  `reference/catalog.md` describes each of the 25 chart types and its features, with slide numbers.
- **Before you build, look at 2 or 3 gallery pictures of the same chart type** (Read the .jpg) and match their layout:
  where the legend, totals, axis title and data rows go. When the user names or shows a gallery slide, use that one.
- `python scripts/gen/gallery.py copy N [N ...] --render` rebuilds gallery slides as editable shapes (close to the
  original, not a pixel copy). Use it to show the user a style, or as a starting deck.
- `python scripts/gen/gallery.py data N --out <temp>\x.json` gives slide N's full data record. For a chart that needs a
  gallery feature the short form lacks (data rows, side columns, CAGR column, arrows), copy that record, replace the
  texts and values, and run it with the family command (`types/<family>.md`, "Full record").

## Chart forms: 72 forms from consulting and bank decks (16:9)
- The chart library's last section, "Chart forms", shows each form as a picture, one per page. When the user wants a
  chart "like a consulting slide", a heat grid, org chart, map, cost curve, journey, funnel, small multiples or a
  valuation chart (football field, premiums paid, peer multiples, sensitivity table), pick a form there.
- `python scripts/gen/extra_make.py --form N --out <temp>\formN.json` gives a ready spec; replace every sample word
  and number. Steps and limits: `types/chart_forms.md`.
- **Whole bank pages in the Avendus style (127)**, built around charts as in a bank's sector report: several charts, icons and a key
  message on one page. `types/bank_pages.md` lists them all: id, what to use it for, what it draws and its picture. They are drawn by the
  `presentation-slides` skill, so install it beside this one (`pick.py --look page --idea numbers` makes a short list).

## Procedure
1. Find this skill's folder (the base directory shown when the skill loads). **Run every command from that folder.**
2. Offer 5 options and get the pick (section "How to work with the user"). For the chosen chart type (the chart library's contents page, or `reference/catalog.md`) and its family (table below).
   Read `types/<family>.md`. Look at 2 or 3 gallery pictures of that type (section above).
3. Copy the first JSON example in that file and replace the data with the user's numbers (from chat, Excel or a
   data room file). Keep the short form. Write the JSON to a temp folder, never into this skill folder.
4. Run the command with `--render`. Read every warning the command prints (a label left out, a title shortened) and
   tell the user.
5. Look at the PNG. Check: no text on text, nothing cut at the slide edge, numbers right. If wrong, fix the JSON and run again.
6. Give the user the .pptx path.
7. Offer the full deck (step 7 of "How to work with the user").

| family | types | command (from this skill's folder) | reference |
|---|---|---|---|
| marimekko | marimekko | `python scripts/gen/marimekko.py page.json --render` | `types/marimekko.md` |
| bar_mekko | bar_mekko, stacked_bar_mekko | `python scripts/gen/bar_mekko.py page.json --render` | `types/bar_mekko.md` |
| stacked_column | stacked_column, stacked_column_breakout | `python scripts/gen/stacked_column_new.py spec.json <name> --render` | `types/stacked_column.md` |
| stacked_column_100 | stacked_column_100 | `python scripts/gen/stacked_column_100_values.py spec.json --out <temp>\chart.pptx --render` | `types/stacked_column_100.md` |
| column | column, clustered_column, floating_column, combo_column_line | `python scripts/gen/column_make.py spec.json --render` | `types/column.md` |
| bar_horizontal | bar_horizontal, _stacked, _stacked_100, _clustered, floating_bar | `python scripts/gen/bar_horizontal_demo.py --json spec.json --render` | `types/bar_horizontal.md` |
| waterfall | waterfall, waterfall_horizontal | `python scripts/gen/waterfall.py spec.json --render` | `types/waterfall.md` |
| bubble_scatter | bubble, scatter | `python scripts/gen/bubble_scatter.py charts.json --render` | `types/bubble_scatter.md` |
| line_area | line, area_stacked, area_100 | `python scripts/gen/line_area_make.py spec.json --render` | `types/line_area.md` |
| gantt_pie_harvey | gantt, pie (pie, exploded, donut), harvey_ball_table | `python scripts/gen/gantt_pie_harvey_make.py data.json --render` | `types/gantt_pie_harvey.md` |
| dashboard | several charts on one slide | `python scripts/gen/dashboard.py spec.json --render` | `types/dashboard.md` |
| chart forms | 72 forms from consulting and bank decks, 6 valuation charts (16:9 slides) | `python scripts/gen/extra_make.py spec.json --out <temp>\chart.pptx --render` | `types/chart_forms.md` |
| bank pages | 127 whole pages in the Avendus style, with several charts each | `python ../presentation-slides/tool/fill.py --show <id>` | `types/bank_pages.md` |
| custom | a new kind written for this chart, in the library style | `python scripts/gen/extra_make.py --kinds <temp>\my_chart.py spec.json --out <temp>\chart.pptx --render` | `types/custom_charts.md` |

Ready inputs: `python scripts/gen/bubble_scatter.py --example bubble_typical --out <temp>\x.json`,
`python scripts/gen/line_area_make.py --example line --out <temp>\x.json`,
`python scripts/gen/stacked_column_100_values.py --example > <temp>\x.json`.

## Input rules (every family)
- `title`, `subtitle`, `source` fill the slide's placeholders. Keep a title under about 42 characters.
- Percentages as `12`, not `0.12` (exceptions are named in the type file). Number format: `{prefix, suffix, decimals,
  thousands}` or a printed example such as `"$1,234.5M"`.
- Colours: hex without `#`. Default: the gallery ramp (lime A9CF41, cyan 43C2D1, slate 6E7A9C, orange FF9C52, ...).
- Fonts: `ARIAL` (default), `CENTURY GOTHIC`, `CALIBRI`, `VERDANA`; label size 10 to 12 pt.
- Leave `options.plot_area` and `bar_gap` out: the plot frame is then fitted to the content.
- Refused with `error:` and nothing written: negative values where the type has none (marimekko, 100 % stacks, pies,
  areas), wrong value counts, unknown types. Tell the user what to change.

## Known limits
- A chart has the gallery style; it is not a pixel copy of a gallery slide (the gallery author placed some labels by hand).
  `gallery.py copy` of some gallery slides refuses or warns (missing values in the original data): pick another slide.
- Dense data (more than about 12 line series, 30 categories, 45 gantt rows, 20 pie slices) loses labels, with a warning.
- Long bottom legends and rotated long category names can run off the slide edge (marimekko, stacked column 100 %):
  shorten the names. A variable-width bar with 25 or more columns crowds its labels.
- `stacked_column_new.py` accepts an empty (null) value without an error: check the data has no gaps.
- Charts are not linked to Excel: re-run the script when numbers change.

## Background
`reference/docs/adr/` (design decisions), `reference/docs/CONTEXT.md` (glossary), `reference/style-spec.md` (where every
style value comes from), `reference/blueprint.md` (builder design). Maintainer: Abhiraj Jamwal.
