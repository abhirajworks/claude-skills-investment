---
name: presentation-slides
description: Turns deal data and an idea into one investor ready slide at a time, always with four other designs for the same data and an offer of a custom design. ALWAYS starts with a short interview (about five questions), which only the user can waive in words, and ONLY builds slides from its library of 96 design templates or new forms drawn from what that library teaches, never plain chart or table slides. Picks the form, fills it with the deal's facts, checks it, and returns editable PowerPoint plus an A to E options picture. Works slide by slide, never a whole deck in one go. Use when the user says make a slide for this, make a deck, investor slide, make slides for this deal, which slide design fits this data, show me slide options, or design a new slide form. The default brand is standard (navy, Calibri); users can add their own. For plain data charts use presentation-charts.
---

# Presentation slides

Deal data and an idea go in. One finished, editable slide comes out, in the chosen brand (default `standard`),
with four other designs for the same data beside it and an offer of a custom design. The user picks by looking.

**The product is slide design, not charts.** A deck of plain charts and tables looks plain. Each slide is a
designed form built from shapes and structure. A chart can sit inside a slide; it is never the idea of one.

**The library is a school, not a copy shop.** The 96 forms were built by studying strong professional consulting
and banking decks. Use a library form when it fits. But the purpose of this skill is also to design new forms
from what that study taught: one structural idea, one hero, the kits and the 751 drawing parts. So every hand
over offers a custom design, and you build one whenever the user says yes or no library form fits.

## How one run goes (the user's own order)

1. The user calls the skill and gives the data. No data? Ask for it. Stop until you have it.
2. **Brand.** The default is `standard`. If the user has added other brands and did not name one, ask.
3. **Interview**: about five questions on the goal, the reader, the kind of slide and what to show (`QUESTIONS.md`).
4. Build **one slide**. Never start with a whole deck.
5. Show **five options**: A is your pick, B, C, D and E back it up with other designs for the same data.
6. Under the options, **offer a custom design** made for this data from what the library teaches.
7. The user picks. Then, and only then, the next slide.

## Read this first: five rules, no exceptions

1. **Ask before you build.** Your first action is the interview in `QUESTIONS.md`: about five
   questions. Do it for every request, even when the request looks clear. The only way out of the five questions
   is the user saying so in words ("skip the questions", "no questions", "just make it"). "Make a deck from this
   article" is NOT that. **Never decide on your own that assuming the answers is faster.** If you cannot use a
   question tool, write the questions in your reply as a numbered list, then stop. Build nothing until the user
   answers.
2. **The brand is the user's call.** Use `standard` unless the user names another brand folder they have
   added. Do not take it from the deal, the data or an older chat. `fill.py --brand` defaults to `standard`.
3. **Every slide comes from a library form or a new form drawn the library's way.** Use `pick.py`, then `fill.py`,
   or `NEW_DESIGN.md` for a new form. Never draw a slide yourself with plain charts, tables, bullets or text
   boxes. Never use `build_slides.py`, a `slides.json` file or any list of "structures": that is the old path and
   the user rejected what it makes. Not even as a fallback.
4. **If a tool fails, fix it or stop and tell the user. Never switch to drawing your own slides.**
   - No PowerPoint? The scripts use LibreOffice for pictures. Install it if you can (`apt-get install -y
     libreoffice-impress fonts-crosextra-carlito`, or the Windows installer).
   - Missing Python packages? `pip install python-pptx pymupdf pillow lxml`.
   - The template handling this skill uses is bundled in `tool/vendor`.
   - No way to make pictures at all? Build the `.pptx` files anyway, say pictures could not be made, and ask.
5. **One slide at a time, and every slide ends with five options and the custom offer**: the chosen slide as A,
   four other designs as B, C, D, E, then one line that offers a custom design. This holds for a deck too.

## What is in this folder

- `library/templates/`: **96 blank design forms.** Each folder has its script (`build.py`) and what it needs.
  Index files sit beside the folders:
  - `templates.json`: for each form, its job, when to use it, the form itself, the slots, the deck section.
  - `facets.json`: made by script. The list each form draws, how many items it takes, how many figures it shows.
  - `parts.json`: the 751 drawing helpers inside the scripts (donut, capsule, wedge, hub, arrow ...), for new forms.
- `QUESTIONS.md`: the question round. Read it first.
- `NEW_DESIGN.md`: how to draw a form the library does not hold.
- `tool/pick.py`: shortlists forms. `tool/peek.py`: gives the preview picture of a form.
  `tool/fill.py`: puts deal content into a form and checks it. `tool/options.py`: the A to E picture.
  `tool/join.py`: joins slides into one deck.
- `tool/kits/`: the shared drawing kit and a starter file for new forms.
- `tool/gate.py`, `tool/render_check.py`: the 9 check gate and the picture maker.
- `library/design_thinking.md`, `library/deck_blueprint.md`, `library/final_bar.md`: design rules, deck order
  and the test for a finished deck.
- `tool/vendor/presentations/brands/`: one folder per brand (`brand.json`, `template.potx`). `standard` ships.

Needs Python 3 with `python-pptx`, `PyMuPDF`, `Pillow` and `lxml`, and PowerPoint or LibreOffice for pictures.

## Steps for one slide

**0. Work folder.** Make a folder for the deal's slides. Everything goes there. Never edit the library.

**1. Interview.** Rules 1 and 2 above. Read every file the user gave, then run `QUESTIONS.md`: about five
questions, all in one message (and the brand, if the user has more than one). Answer yourself what the data answers and
show that answer as your guess. Wait for the answers. Save `slide_brief.md`, with the brand in it.

**2. Shortlist.**
```
python "<skill>/tool/pick.py" --job "<the message, in plain words>" --idea <one or more> --items <count> --numbers none|few|many --section "<deck section>" --avoid <forms on the slides before>
```
Ideas: `compare flow time hierarchy cycle matrix numbers map parts risk people argument choice system`.
It prints one best fit, four alternatives of different kinds, and a few more, each with the path of its preview.

**3. Judge by eye. This step is yours, not the script's.** Open the preview pictures of the shortlist. Choose
the form whose one structural idea is the deal's message: a stake that moves wants rings joined by an arrow,
not a table of stakes. Check the item count and the figures it needs against the real data. Then choose four
alternatives that are **different in kind** from the choice and from each other (a ring, a line of columns, a
fan, a stair: not four grids). Drop any form the deal has no real data for. If the script printed `WEAK FIT`, or the
best form would force the data, go to 4b for the main slide and keep library forms as the alternatives.

**4a. Fill from the library.** For the choice and each alternative:
```
python "<skill>/tool/fill.py" --show <id>
```
prints the slots as JSON, and the form's character limits. Write a `content_<id>.json` with the deal's words in
the same shape, then:
```
python "<skill>/tool/fill.py" --template <id> --content content_<id>.json --work "<work folder>" --slide <short name> --tracker "<section>" [--brand <brand>]
```
`--brand` defaults to `standard`: the form goes on that brand's template, every blue takes the brand's main
hue and every red its accent hue at the same brightness, and the text takes the brand's font. It writes
`<short name>__<id>.pptx` and `.png` and prints one of:
- `CLEAN`: done.
- `FIT ...`: that text is too long for its box. Shorten that one text, or move it to a larger slot. Do not cut
  the slide down.
- `GAPS ...`: a placeholder is still on the slide. Fill it from the deal, or remove that item from the list.
  **Never invent a number or a fact to close a gap.** If the deal does not have it, write "To confirm" and list
  it in the hand over.
- `UNKNOWN KEY`: a key in your JSON is not a slot of this form. Check the spelling against `--show`.

A list replaces the whole list, so the form draws as many items as you give, inside the range `pick.py` printed.
**Change the icons to fit the deal**: the placeholders carry sample icons (a plane, a ship). Icon names are the
file names in `library/icons` (for example `bed-double`, `building`, `users`); `python -c "import icons;
print(icons.find_icons('bed'))"` from `tool/` lists them. Where the data and a model disagree, say so on the
slide; do not smooth it over.

**4b. Or draw a new form.** Follow `NEW_DESIGN.md`: one structural idea, parts taken from the kits and from
`parts.json`, gate 9 of 9, then look at it. Save it as `<short name>__new_<name>.pptx` and `.png` in the work
folder so it shows on the options picture. A new form is never shown alone: at least two library alternatives
go with it. Do this without being asked when no library form fits, and whenever the user says yes to the
custom offer in step 7.

**5. Look at every picture yourself.** Check: one hero and it is the right one, nothing overlaps, no large
empty area, the title reads in five seconds, every number matches the input. Fix and run again.

**6. Make the options picture.**
```
python "<skill>/tool/options.py" --work "<work folder>" --slide <short name> --main <chosen id>
```
It writes `<short name>_options.png`: the chosen slide large as A, the four alternatives under it as B, C, D, E,
and a line at the foot that offers a custom design.

**7. Hand over.** Always give all of these:
- the options picture, shown to the user;
- the chosen slide's `.pptx`, and the four alternative `.pptx` files, all editable;
- one line per option on what it shows best and what it gives up, so the user can choose fast. Say why A is your
  pick;
- **the custom offer, as its own last line**: "I can also build a custom design for this slide, drawn new from
  what the library teaches." Add one line on the idea you would draw if you have one (for example "a stair of the
  six homes with the fullest on top"). Say it every time, even when A fits well;
- every gap and every number marked "To confirm";
- what you did not check.
Then ask which one they want: A, B, C, D, E or a custom one. Write the pick into `slide_brief.md`. If they pick
custom, follow `NEW_DESIGN.md` and show the new form as A with the user's two best library options beside it.

## A deck is built one slide at a time

Never build a whole deck in one go. The five rules apply to every slide.

1. Interview once: the deck questions in `QUESTIONS.md`. Wait for the answers.
2. Plan the story. Sections in this order, skipping any with no data: Deal at a glance, Why this deal, Market,
   Business model, Proof, Financials, Competition, Growth plan, Risks and scenarios, Transaction. One action
   title per slide: a full sentence that states the message.
3. Show the plan as a short list of titles. Wait for a yes.
4. Build **slide 1 only**, with steps 2 to 7: five options and the custom offer. Wait for the pick.
5. Then the next slide, the same way. Pass `--avoid` so no form repeats within three slides, and vary the pattern:
   not four column forms in a row. Ask only what is new for that slide; the brief holds the rest.
6. When every slide has a pick, join them: `python "<skill>/tool/join.py" --out "<deck>.pptx" <a>.pptx <b>.pptx`.
7. Where a slide's shape is a plain chart, build it with `presentation-charts` and join it in.

## The eight design moves

1. Colour statement panel: a solid panel states the verdict beside the form.
2. Zoom: one bar opens into a detail.
3. One thing lit: only the cell, step or column that carries the message has strong colour.
4. Big number tiles: two or three large numbers carry the slide.
5. Callouts on the data: notes sit on the form, not in a box beside it.
6. Closing band: a strip at the foot says the so-what.
7. Uneven space: one third to two thirds, not half and half.
8. Metaphor frames: stairs, funnels and rings turn a list into a picture.

## House rules

- Design is the test. Never make a lean or thin slide, and never cut to a word limit. Rich, layered slides win.
- No needless boxes. One hero object. No dark colour over the whole slide. White space is good.
- No dark blue background boxes. A panel, field or card is white with a thin outline or a pale tint; blue stays
  on the shapes, diagrams, charts and small marks. `tool/lighten.py` does this, and `fill.py` runs it for you.
- **No shadows, ever.** No drop shadow, text shadow or glow on any shape, line or text. `tool/lighten.py` removes
  every one, and `fill.py` runs it. Never add one by hand.
- **No boxed takeaway strips.** Do not put "Next step" and "Main risk" (or "So what", "At stake") in two coloured
  boxes or pills at the foot: it looks machine made. Write them as plain text with a thin rule above. `lighten.py`
  does this for the library forms; in a new form, draw them that way from the start.
- If a design is rejected twice, the fault is the layout, usually that it reads as a table. Change the layout.
- Never invent a number. Every figure comes from the deal, with a source line on the slide.
- Stay inside the brand's template: its background, footer, colours and font. `fill.py --brand` sets all of it,
  and the text is measured in the brand's own font so it still fits. Never change template files, and never
  mix two brands in one deck.
- No em dashes and no tildes on a slide. No text under 11 point, except the source line and the footer.
- Take only the form from any source deck. Never copy art, wording, logos or numbers.
- Never send a slide to anyone. The user shows it.
- No agents unless the user asks. If they ask, state the count and get a yes before each launch.

## Keeping the library right (for the maintainer)

After adding or changing a form in `library/templates`, run `python facets.py` and `python parts.py` in `tool/`.
`python tool/brand_library.py <brand> <folder>` builds all forms blank in a brand, to look at.
Claude's skill upload takes at most 200 files and a description of at most 1,024 characters.
