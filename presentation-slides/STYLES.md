# Drawing a deck the way a firm designs its pages

"Make it in BCG style", "McKinsey style", "Avendus style" or "mix them" is about the **design of the pages**: how a page is cut, what its one
drawing is, where the words stand, how the chart carries its notes. It is not about colours or fonts. The colours and the font stay those
of the user's brand. Never recolour a slide and call it a style.

**You draw these pages new, from zero.** Do not fill a library form and do not copy one. The library shows what is possible; this file says
how each firm thinks. If the user says "use the library" or "templates", go back to `pick.py` and `fill.py`.

If you are not sure what the user means by a word ("style", "like them", "same"), ask one short question before you build.

## The way of working

1. Do the interview (`QUESTIONS.md`) and write the story: one line for each page, a full sentence with the answer and the number in it.
2. For each page write the **job** (show a loss, compare five places, explain what one unit earns ...). Find the job in the firm's table
   below and take the page plan beside it. The plan gives the skeleton. The drawing comes from the deal's own numbers and things.
   **Only facts of the deal.** A page may work out shares, sums and growth from the facts, but it never adds a reason, a feature or a next step
   that nobody gave you. If the story has no fact for a line of the plan, leave the line out or ask the user.
3. Lay the plans side by side before you draw. No skeleton twice in one deck, except the plain chart page. At least one page in four is
   calm (one statement, one shape) and at least half carry a chart or a drawing to scale.
4. Write one file, `deck.py`: a function for each page and one list `PAGES = [(draw, content), ...]`, then `deck("<name>.pptx", PAGES)`.
   Start with `from firm_kit import *` (`tool/kits/firm_kit.py`; it brings `avkit` and `fx_kit` with it), or for the Avendus way `from bank_kit import *` (it brings `firm_kit` too). Compute every total, share, growth and
   payback in code from the raw numbers. Type no number twice.
5. Build, fix every `FIT` line, make the pictures, look at each page at full size. Then go through "Before you show it".

A page has one job, one drawing, and one place where the eye lands first.

**Scale.** Everything drawn as a length, an area or a count is to scale, and the largest amount on the page sets it. Only the first and the last column of a
bridge may be cut at the foot, on the column itself and never across an area. Then say on the page where the scale starts.

**Covers.** Use a real photo of the deal's own world: ask the user for one, else take it with `tool/photo.py` after the user says yes. With no photo, draw no
scene: use a plain fade and the panel or the line fan.

**Colour has one meaning in a deck.** The strong colour always stands for the same thing (the company, or "with the plan"), on every page and in every small bar.

## BCG: one picture, and a panel that points at it

How it thinks: the page is quiet, and one large coloured shape speaks. The chart or list is plain and airy. The coloured panel tells the
reader what to think of it, in large light words with two or three of them lit.

**Always:** light grey or white page. A light, plain title of one or two lines, no rule under it, big left margin (.69 in). A folded corner
top right with the section mark, and the section name beside it. Small thin line icons in rings. Group names stand at the right of their
column, against an upright line. Small round arrows between steps. Dotted frames, never solid boxes, round what matters.

| Job | Page plan (inches on 13.33 by 7.5) | Kit |
|---|---|---|
| Cover | picture on the top 78%, a see-through panel (.69, .67, 8.86 by 6.02) that hangs over its lower edge into the white foot. Company name top left in the panel, title low in it at 44 pt, date under it | `rect` with alpha stops |
| The case in one page, section opener | left third in colour with the statement at 34 pt. On the right three points and no small print: each has a tall thin roman number and one light line of 23 pt. A pair of bars beside it only when it proves the point. This is the calm page | `third_panel`, `numeral` |
| A loss, a bridge, a chart with a verdict | chart on the left 8 in. On the right a full height panel whose edge comes to a point toward the chart (x 9.05, point .72). Three short statements of 18 pt in it | `corner_page`, `point_panel`, `fold` |
| A market, a change over time | past years pale, the two years that count in full colour with their parts. Two level dashes and one upright arrow between them carry the difference, growth of each part at the right. A straight panel (from x 9.35) with "What we see", two statements of 20 pt and a round arrow on its edge. Title, corner and panel as on the other pages | `corner_page`, `night_panel(fill=PANEL)`, `go` |
| Choose between options | no table. Column heads with an icon in one grey band, group names on the left against upright lines, dotted lines between columns. Every row drawn in its own way: a road to scale, dots to count, words. Small arrows down to the result row in large figures. A dotted frame round the winner | `spine`, `focus`, `go` |
| Explain how one unit earns, or a change through stages | three or four equal columns with thin lines between them and a round arrow on each line. One drawing in each column, all to one scale (the largest amount of all columns sets it), so the levels run on from column to column. Under it a light head, a bold figure, two lines of words | `big_oval` for the one result |
| Many levers or trends | rows in groups. The group name with an icon in a ring, a line with a dot at both ends, each row a grey band that ends in a point, the first words lit | `spine(dots=True)` |
| The plan, the ask | panel on the left that points right, with the title and the money as one bar. On the right A, B, C in small discs, the largest use with its own chart, the others as short lines, the next step at the foot | `point_panel("left")`, `badge` |

**Chart habits:** at least one comment on a chart itself in every deck, in a small white box on a stem. A cut foot on tall columns (`cut`), the step as an icon under each step, the difference between two columns as dashed levels
with the figure between them, small white boxes on stems for names (`note_box`), past years faded, only the message in full colour.
**Never:** a rule under the title, a boxed table, more than one coloured panel, small print in the panel.

## McKinsey: a strong sentence, hairlines, and very large numbers

How it thinks: the title is the finding, in bold, up to two lines, with one word lit. Under it a plain line that says what is measured and in what
unit. The page is white and exact, with thin lines and no boxes. The proof is dense, but the two or three numbers to remember are huge.

**Always:** bold title at 26 pt with one lit word, then the measure and the unit, then a hairline. A hairline at the foot with the source. Near
black for most bars, one bright blue for the thing that counts. Exhibit names in bold with the unit in plain words, on a hairline.

| Job | Page plan | Kit |
|---|---|---|
| Cover | full dark page. A fan of fine lines that touches one large curve on the right, with a picture or a drawn shape inside the curve. Bold title of 46 pt on the left at mid height | `fan` |
| The case in one page | a slant cuts the page (x 8.05 at the top, 4.95 at the foot). Claim at 34 pt and three numbers at 54 pt on the white left side. The proof, white bars on dark, follows the slant on the right | `heading`, `poly` |
| One finding of a numbered list | dark panel on the left (3.73 wide) with a very large figure, one word, and the finding in bold. The figure is a number of the finding, or the number of the page in a list that goes on over the next pages. The whole right side is one drawing with the measure in words over it, and its answer inside it at 40 pt | `verdict_panel` |
| A market | two exhibits with an upright hairline between them: the total by year with a growth arrow and an oval on it, and the parts as rows with their own bars. The row that counts has a pale ground | `rule_page`, `head_rule`, `growth`, `gap`, `value_oval` |
| Position against others | a profile over the full width: one ruler for each question, worst on the left and best on the right, all places as marks at their true value, and one bright line that joins our marks. Put our weak question last, so the line swings, and say why in a note box. For two measures only: a map with two rulers and the good corner tinted | `rule_page`, `note_box` |
| Income, cost, a sum | a bridge laid on its side: one row for each item, bars that step right and then back, sums on a pale row, the share in an oval at the end of each row. Number panel at the right, with numbers that the title does not hold. One number panel in a deck | `rule_page(w=8.65)`, `number_panel`, `value_oval` |
| Three things side by side | three small charts of the same kind with one key, an upright hairline between them, the gap at the end of each chart marked with an arrow and a figure, two notes under each | `gap`, `sticker` |
| A story in time | daily or yearly columns with grey notes on dashed lines that drop to their day | `event` |
| The plan | full dark page, one white stair line. A large number on each landing, two short lines under it, the last step lit | `rule_page(dark=True)` |
| Now against then, problem against answer | the page in two halves, white and dark, each with its own bold title and hairline | `rect`, `head_rule` |

**Chart habits:** values in small ovals with one meaning for the page, a long growth arrow over columns, difference arrows between two ends, a small tag
between hairlines that names the case (`sticker`), names of series at the end of their line and not in a key.
**Never:** icons as decoration, rounded cards, shadows, more than three large numbers in one place, two lit words in one title.

## Avendus: many small proofs on one page, tied together

How it thinks: the page proves its title several times. After each statement ask what the reader doubts next: that is the next exhibit. Two to four exhibits stand on a
page, each needs the one before it, and arrows, shared rows or one shared scale tie them into one argument. Find the physical thing in the message (a flow, a
road, a level, a pipe, a gate), draw that to scale as the main exhibit, and hang the others from it. The page is full, but every part sits on one grid.

**Always (every page):** title .38, .30 at 26 pt, not bold. Second line .38, .75 at 15 pt in a softer colour with the second fact. Thin rule at y 1.11 that runs off
the right edge. Firm mark top right. Exhibits from .42 to 12.94 and from y 1.28 to 6.16, with .07 between parts, .10 between panels and .30 between exhibits.
Closing band .42 to 12.6, y 6.38, .64 high, dark, with a ringed icon and one line that says what follows (never the title again). Source at y 7.17. A small pale
drawing of the deal's own world in the right corner of the foot, the same on every page.

**Parts:** header bar .28 high with white words. A pair of bars shares one sentence: "The market has grown..." and "...and most new money goes to fruit". Grey label
column 1.38 wide at the left of rows, grey tag for measure and unit. Pale fields that fade downward, one for each stage or period, dashed lines between them.
Pentagon heads that point into their row. An upright hairline with one chevron on it, which means "so". One dark panel at most, for the total or the ask.

| Job | Page plan |
|---|---|
| Cover | the photo at the right and the foot, a white fade over the left 7.4 in. Mark y .70, title y 1.72 at 48 pt, short rule 4.20, date 4.32. White foot with a step at the right |
| The case in one page | three rows .42 to 8.84, each 1.50 high: pentagon head 1.8 wide, the proof as counted squares, one key figure at 6.9. A chevron, then the dark ask panel 9.22 to 12.94 |
| A loss or a saving | one tab for each stage, together from 1.88 to 10.4. One stream for today and one for the plan, as wide as their amounts, a branch for each loss, the saving between them. A dark panel with the two sums, in words that the title does not use |
| A market | columns .42 to 6.27, divider 6.54, bands from this year to the plan 6.80 to 12.94 with two columns of worked out numbers. Under both a pentagon, three points and a tinted box, and no closing band. The points say what it means for the company (its share, its growth against the market). They never read the chart again |
| History with reasons | period tags y 1.24 to 1.5 with heads, one chart field .39 to 7.77 with a tint for each period. Dark panel 7.98 to 12.96 with three icon blocks |
| Choose between options | when one measure is a distance or a time: the options stand on a road at y 4.10 at their true distance, what is lost above it, the table below it. The empty stretch is red, a dashed frame over it holds the main point. With no such measure, use the scorecard row |
| Income, cost and payback | two columns side by side, cut at the same height, so one income is seen to pay all costs. A beam opens from the profit to the payback chart, one sum in three boxes under it |
| Sources and uses, the plan | columns and discs by year above. Below them one pipe, as wide as the money. All sources join first, with the total on the pipe, and only then the uses leave. Else the drawing says who pays for what |
| Peers, a scorecard | up to seven outlined columns with tabs y 1.29 to 1.73, rows 1.05 high, small charts in the cells and not only words |
| Drivers or kinds | three open panels 1.31 to 5.0, 5.22 to 8.93, 9.04 to 12.74, heads .51 high with one round corner, two or three small exhibits in each |
| A story and its effect | rings .4 to 1.0 on an upright line, words to 4.0, divider 4.22 with a chevron, chart 4.5 to 12.8 with notes above and under the axis |
| Two sides of one matter | bars .71 to 6.5 and 7.03 to 12.58, stacks with notes, three cards each, divider 6.72 |

**Chart habits:** columns full at the top that fade toward the axis, the one that matters brighter, growth in a ring on a dashed arrow, dashed frames round the year or gap
that decides, worked out numbers (share, times, added, left over) on the mark they explain. An empty stretch in a chart takes a note, an arrow or a sum.
**Kit (`tool/kits/bank_kit.py`):** `sheet` for the frame of the page (give it one `drawing` for the corner), `close` for the closing band, `bar`, `tag`, `tab` for heads,
`ringed` for icons, `card` and `points` for words beside a chart, `fall` for a fading column, `chevron`, `dashed`, `rich` for mixed sizes. Bands and streams:
`poly(s, smooth(x0, a0, x1, a1) + smooth(x1, b1, x0, b0), ...)`, upper edge out and lower edge back.
**Never:** one lonely chart on a page, an exhibit without a head, a shadow, two exhibits that share no scale, no row and no arrow.

## A mix

One firm leads: its title, its page and its corner or rule stay on every page. Take whole page plans from the others for one page in three or four,
where their plan suits the job best, and draw them with the leader's title, foot and margins. Never put two title looks or two panel looks in one deck. A colour keeps
its meaning, a thing keeps its name, heads have one weight, and a closing line stands on every page or on none.

## Before you show it

- Cover the title: does the drawing still say it? Is every claim in the title, the panel and the notes true against the numbers drawn? Work out
  "x% more", "half" and "largest" again from the data.
- Lay all pages on one sheet. Would a reader take them for one deck by one hand? Is any skeleton there twice?
- Compare each page with its plan above: is the panel at that size, are the words that large? Most weak pages have small words and a small drawing.
- Nothing overlaps, no word stands alone on the last line of a title, no line runs through words, one page number on a page.
- Then the house checks in `SKILL.md`. These hold in every style: no em dash, no tilde, a source line, only facts of the deal, no logo or name of the firm
  whose way you draw in.
