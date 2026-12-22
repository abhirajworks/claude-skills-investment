# Building a new form

The library is 253 forms. It is also 253 scripts, their drawing helpers and the shared kits. Use them to draw a
form the library does not hold. Do this when `pick.py` prints `WEAK FIT`, when the best library form would
force the data, or when the user asks for something new.

**This is the point of the skill, not a side path.** The library was built by studying the best consulting and
bank pages. What that study taught is here to make new pages, not only to refill old ones. Every hand over offers
a custom design; build one when the user says yes.

A new form is always shown **beside** library options, never alone. One or two of the four alternatives on the
options picture may be new forms. If the chosen slide is new, at least two of the alternatives come from the
library, so the user always has a proven fallback.

## How a good form is found (do this before any code)

1. **Say the idea in one line with a verb.** Not "a slide on unit economics". Say "one number that four other
   numbers explain", or "a stake that moves from one holder to another". The verb gives the shape.
2. **Find the one structural idea.** Every strong page in the library has exactly one: arcs that leave a
   statement, a wedge that grows, rings before and after joined by an arrow, capsules that mirror on a centre
   line. Pick one. Two ideas on a page fight.
3. **Look at three library previews that are near it.** `pick.py` prints the paths. Open them. Take the move
   you like from each. You may combine: the hero ring of one, the ruled rows of another, the closing band of a
   third.
4. **Change the pattern on purpose.** If the last slides were columns, go radial. If they were panels, go to a
   line, a stair, a spine, a diagonal. Variety of pattern across a deck is part of the taste. The families in
   the library: columns on a line, rows with a spine, rings and orbits, hub and fan, arcs, wedges and stairs,
   chevrons and arrows, capsules, tiles in a staggered wall, layered waves, honeycomb, trees on a level grid,
   maps with hubs, twin panels with a bridge.
5. **Sketch the boxes in words first**: hero where and how large, what sits around it, what closes the page.

## Taste rules (the user's own, in his words where he gave them)

- **Design is the test.** A page of plain boxes with text is a table, and "table look" is the fault he rejects
  most. If it was rejected twice, change the layout, not the colour.
- **One hero object, clearly the largest.**
- **No needless boxes.** Margins, thin rules, brackets, a tint behind a group. A box only where it means
  something.
- **Never lean.** Do not cut words to make room. Keep the layers: kicker, statement, the form, the reasons, a
  closing line. The gate fails a page under 150 words.
- **Not heavy.** No dark colour over the whole slide. Dark is for the hero and one band.
- **White space is good.** Clean beats dense. Uneven space, one third to two thirds, beats half and half.
- **Only the thing that matters is lit.** One warm accent, on one object.
- No tildes, no em dashes. No pictures. No copied art, wording, logos or numbers from any source deck.

## The kit

Copy `tool/kits/qkit.py` and `tool/kits/new_form_starter.py` into the deal's work folder. The starter is a
working form: run it once to see the calls work, then replace its `CONTENT` and `draw()`.

From `qkit`:

| Call | What it draws |
|---|---|
| `write(s, x, y, w, h, [(text, rel_size, bold)], name, pt, color)` | a text box that shrinks to fit and never grows over its neighbour |
| `box(s, x, y, w, h, fill, line, paras, kind=MSO_SHAPE...)` | any native shape, with text if you give `paras` |
| `rule(s, x1, y1, x2, y2, name, color, w, dots)` | a thin line; use it instead of a box edge |
| `poly(s, [(x, y)...], fill, name)` | any filled outline: wedges, blades, arrows, stairs |
| `curve(s, pts, name, color, w, head)` | an open line through points with an arrow head |
| `arc_pts(cx, cy, r, a0, a1)` | points on a circle, to feed `poly` or `curve` |
| `mark(s, icon_name, x, y, size, color, role)` | a line icon from the icon set |
| `group(s, name)` | a named group, so an analyst moves a row as one thing |
| `bullets`, `bold_leads`, `plain` | real hanging bullets; "Lead words \| the rest" bolds the lead |
| `named(shape, name)`, `tidy_footer(slide)` | name every shape; always call `tidy_footer` last |
| `make(name, draw, CONTENT, name + ".pptx", NOTES)` | builds the file inside the brand template |

Sizes and colours: `HERO_PT 32, H_PT 16, BODY_PT 12, MIN_PT 11`; `NAVY, BLUE, MID, PALE, PALEST, INK`.
The content area runs from `TOP` 1.10 to `BOTTOM` 6.74 and from `L` 0.29 to `R_` 13.12, in inches.

From `b7a_kit`: `grad(shape, stops, angle)` for a gradient fill, `ring_seg(...)` for a slice of a ring,
`bez(p0, p1, p2, p3)` for a smooth curve, `clean_page(s)` to hide the faint template art.
From `dkit`: `ground(slide)`, a white sheet behind the content.

**For any other part, search `library/templates/parts.json`.** It lists the helpers each template's script
defines, with a line on what each does: `donut`, `capsule`, `wedge`, `ramp`, `hub`, `arrow`, `honeycomb`
cells, tree connectors. Open that template's `build.py` (`python tool/fill.py --source <id>` prints where it is), copy the helper into your file, and change it. That
is how the library's art becomes new art.

## The form of the file

- `CONTENT` holds every word. `draw(slide, content)` holds layout only and reads every word from `content`.
- The number of items is read from the list in `CONTENT`; never hard code three of something.
- Give every shape a name an analyst can read.

## Checks, in this order

1. `python <name>.py` must print no `FIT` line.
2. `python "<skill>/tool/gate.py" <name> 0` from the work folder: **9 of 9**. It checks no pictures, nothing
   off the slide, text 11 pt or more, contrast, 150 words or more, 5 font sizes or fewer plus one display
   number, bold under 30%, shapes named, icon groups sound.
3. `python "<skill>/tool/render_check.py" --pptx <name>.pptx --dpi 150`, then **open the picture and look**.
   The gate cannot see taste. Ask: is there one hero? Does it read as a table? Would it sit beside the
   library previews without looking weaker? If not, change the layout.
4. Change the item count (one fewer, one more) and the longest text, build again, look again.

## Brand of a new form

A new form is drawn in the library's drawing palette, like every library form. Use the brand in
`slide_brief.md`: build it with the environment variable `PRESENTATION_SLIDES_BRAND=<brand>` set (this puts it
on the brand's template and measures the text in the brand's font), then run
`python "<skill>/tool/lighten.py" <name>.pptx` and `python "<skill>/tool/rebrand.py" <brand> <name>.pptx`
(the brand's colours and font). Use `FONT` from the kit for every text; never hard code a font in a form.

## Keeping a good one

If the user likes a new form, tell them it can join the library. Do not add it yourself during a deal. To add
it: blank the words back to placeholders, add `ALT` and `STRESS` content, put its folder in
`library/templates`, add a row to `templates.json`, then run `python facets.py` and `python parts.py` in `tool/`.
