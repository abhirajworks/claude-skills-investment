---
name: presentation-slides
description: Turns deal data into one investor ready slide at a time, or a full deck in one run. ALWAYS starts with a short interview (about five questions), which only the user can waive in words. Two ways to build: fill a form from its library of design templates (always with four other designs for the same data), or draw NEW pages from zero the way a firm designs them ("BCG style", "McKinsey style", "Avendus style", or a mix: the layout and structure of the pages, not colours). Never plain chart or table slides. Uses the deal's facts, adds logos of firms it names, checks each slide, and returns editable PowerPoint plus an A to E options picture. Use when the user says make a slide for this, make a deck, make it in BCG style, McKinsey style deck, mix the styles, investor slide, which slide design fits this data, show me slide options, or design a new slide form. The default brand is standard (navy, Calibri); users can add their own. For plain charts use presentation-charts.
---

# Presentation slides

Deal data and an idea go in. One finished, editable slide comes out, in the chosen brand (default `standard`),
with four other designs for the same data beside it and an offer of a custom design. The user picks by looking.

**The product is slide design, not charts.** A deck of plain charts and tables looks plain. Each slide is a
designed form built from shapes and structure. A chart can sit inside a slide; it is never the idea of one.

**The library is a school, not a copy shop.** Its 253 forms were built by studying strong professional consulting
and banking decks. Use a library form when it fits. But the purpose of this skill is also to design new forms
from what that study taught: one structural idea, one hero, the kits and the drawing parts. So every hand
over offers a custom design, and you build one whenever the user says yes or no library form fits.

## Two kinds of library form

- **Light forms (126).** White page, one structural idea, blank words such as "Heading one". All rules below hold for them.
- **Bank pages (127).** Whole pages the way an investment bank draws them: 5 covers, 6 dividers, 5 contents pages, a closing page, team
  pages, market pages with several charts, deal logs, valuation pages, and pictures of how a business works. In `templates.json`
  they carry `"drawn": "page"`. `pick.py --look page` shows only these, `--look form` only the light ones.

For a bank page:
1. Its fades, soft shadows, dark head strips, small dense labels, title look and page foot **are** the design. Rules 3, 13, 14, 17, 32 and
   the title height and title rule do not apply to it, and the tools leave it as drawn. Do not take its shadows off. Do not add them to
   light forms.
2. It carries a **made-up sample story**, not blank words. `fill.py` prints `SAMPLE LEFT in slot '...'` for each slot that still shows it.
   Fill the slot from the deal, or give it `""`, `[]` or `null` if the page works without it. Never leave a sample name or figure.
3. Keep one look through a deck: bank pages with a bank cover, or light forms with a photo cover. Mix only when the user asks.
4. Frame pages: `pick.py --section Cover` (or `Contents`, `Divider`, `Close`). In `deck.json` the cover is
   `"cover": {"template": "<id>", "content": "<file>"}`, and contents pages, dividers and the closing page are normal
   `{"template": ...}` slides in their place. Set `"agenda": false` when you use a contents page from the library.
5. A page with a `photo` slot takes the deck's own photo (a path, 3840 px or wider). With none, a plain drawn scene stands in.

## "In BCG style", "McKinsey style", "Avendus style", or a mix

This means the **design of the pages**: how a page is cut, its one drawing, its panels, how the chart carries its notes. It never means
colours: those stay the user's brand. Read `STYLES.md` and draw every page **new, from zero**, with `tool/kits/firm_kit.py` (Avendus way: `bank_kit.py`): one `deck.py` for the whole deck.
Do not pull forms from the library for it, and do not recolour library slides. For these decks `STYLES.md` wins over the rules below on frame pages, title look,
title rule, panels and fades. All other rules stay. If a word in the request can mean two things, ask one short question before you build.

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
32. Never add shadows or glows to a light form. Never put a shadow under any border, line or rule, ever. Bank pages keep
    the soft shadows and glows they are drawn with.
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

## How one run goes (the user's own order)

1. The user calls the skill and gives the data. No data? Ask for it. Stop until you have it.
2. **Brand.** The default is `standard`. If the user has added other brands and did not name one, ask.
3. **Interview**: about five questions on the goal, the reader, the kind of slide and what to show (`QUESTIONS.md`).
4. Build **one slide**. Never start with a whole deck.
5. Show **five options**: A is your pick, B, C, D and E back it up with other designs for the same data.
6. Under the options, **offer a custom design** made for this data from what the library teaches.
7. The user picks. Then, and only then, the next slide.
8. **At the end of every hand over, offer the full deck**: "I can turn this into a full deck now: cover,
   contents, a divider for each section and every section's slides, built in one run like a consulting deck."
   On a yes, follow "Full deck in one run" below.

## Read this first: six rules, no exceptions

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
   four other designs as B, C, D, E, then one line that offers a custom design. The one exception is the full
   deck mode, and only after the user says yes to it in words.
6. **A plain chart is never a slide.** Not a bar chart, a pie or a table on its own page, not even in a deck. When
   a point needs a chart, use a library form that holds a chart, or draw a new form around the chart
   (`NEW_DESIGN.md`), with a message title, a callout on the data and a so-what.

**Big jobs:** for more than 10 slides or forms, a full deck, or copying the form of PDF pages, read `LOW_TOKENS.md` first.
Scripts do the first draft and the checks, the work goes in groups of 10, and each group starts in a fresh chat.

## What is in this folder

- `library/templates/`: **253 design forms** (126 light forms, 127 bank pages). Each has a script, `build.py`. In the small upload
  copy of this skill all scripts sit in one file, `forms.json`; the tools read both. `fill.py --source <id>` prints the script's path.
  Index files sit beside the folders:
  - `templates.json`: for each form, its job, when to use it, the form itself, the slots, the deck section.
  - `facets.json`: made by script. The list each form draws, how many items it takes, how many figures it shows.
  - `parts.json`: the drawing helpers inside the scripts (donut, capsule, wedge, hub, arrow ...), for new forms.
- `QUESTIONS.md`: the question round. Read it first.
- `NEW_DESIGN.md`: how to draw a form the library does not hold.
- `LOW_TOKENS.md`: how to do a big job with few tokens. `tool/trace_page.py`: first draft of a page from a PDF.
  `tool/pair_sheet.py`: many slides beside their real pages in one picture.
- `tool/pick.py`: shortlists forms. `tool/peek.py`: gives the preview picture of a form.
  `tool/fill.py`: puts deal content into a form and checks it. `tool/options.py`: the A to E picture.
  `tool/logos.py`: finds the logos of the firms on a slide and puts them in.
  `tool/join.py`: joins slides into one deck. `tool/deck.py`: builds a full deck in one run from a deck plan.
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

**Logos of the firms on the slide.** When a slide names real firms (competitors, customers, investors, lenders,
buyers, partners), show their logos, as a bank deck does. The library holds none, so get them for each deck:
1. List the firms the slides name. If the user gave logo files, use those first:
   `python "<skill>/tool/logos.py" add "<Firm>" <file> --to "<work>/logos" [--also "<short name>"]`.
2. For the rest: `python "<skill>/tool/logos.py" find "<Firm A>" "<Firm B>"`. It only looks. It prints which firm each
   logo belongs to, its web site, size and licence. Many firms share a name, so check the line that says what the
   firm does. No result: try `--site <the firm's web site>`, then ask the user for the file.
3. Show the user the list and ask before you download. After the yes: `logos.py get "<Firm>" --pick <n> --to "<work>/logos"`.
   Then show the user the picture from `logos.py sheet "<work>/logos"`, so they can see that every logo is right.
4. Write the firm's name as the whole text of its box in the content file. `fill.py` and `deck.py` put the logo
   there by themselves when it is in `<work>/logos`. With no logo, the name stays as words. For a deck that is
   already built: `logos.py apply <deck>.pptx --logos "<work>/logos"`.
Rules: only firms the slide talks about, never as decoration. Never stretch, crop, recolour or redraw a logo. Never
take one from another firm's deck, and never guess: a wrong logo is worse than a name. Do not search online for a
deal's code name or for a firm the user calls confidential: ask the user for that file. `credits.tsv` in the logo folder
records each source and stays out of the deck. The web needs `www.wikidata.org`, `commons.wikimedia.org` and `upload.wikimedia.org`.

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
- **the full deck offer, as the very last line**: "I can turn this into a full deck now: cover, contents, a divider for each section and every section's slides, built in one run like a consulting deck."
Then ask which one they want: A, B, C, D, E or a custom one. Write the pick into `slide_brief.md`. If they pick
custom, follow `NEW_DESIGN.md` and show the new form as A with the user's two best library options beside it.

## A deck, slide by slide

The default. The rules apply to every slide.

1. Interview once: the deck questions in `QUESTIONS.md`. Wait for the answers.
2. Plan the story with `library/deck_blueprint.md`: sections in this order, skipping any with no data: Deal at a
   glance, Why this deal, Market, Business model, Proof, Financials, Competition, Growth plan, Risks and scenarios,
   Transaction. One action title per slide: a full sentence that states the message. Reading the titles alone
   must tell the whole story.
3. Show the plan as a short list of titles. Wait for a yes.
4. Build **slide 1 only**, with steps 2 to 7: five options and the custom offer. Wait for the pick.
5. Then the next slide, the same way. Pass `--avoid` so no form repeats within three slides, and vary the pattern:
   not four column forms in a row. Ask only what is new for that slide; the brief holds the rest.
6. When every slide has a pick, build the full deck with `deck.py` (below), so it gets its cover, contents and
   dividers. The slides already picked are kept as they are.

## Full deck in one run

Use this when the user says yes to the full deck offer, or asks for "a full deck", "the whole deck", "a deck like
McKinsey or BCG". It makes what a consulting or bank deck is: a frame (cover, contents, a divider that states each
section's answer, a disclaimer) around 12 to 25 designed slides, every one a library form or a new form.

1. **Interview once** (the deck questions in `QUESTIONS.md`) unless it is already done. Read every file given.
2. **Plan the deck** with `library/deck_blueprint.md`: the deal on one page first, then one section per investor
   question, each with 2 to 4 slides, then risks, the transaction, and the ask with next steps. For each slide
   write the action title, the shape of the data (the `--idea` words) and the numbers it will use. A section
   with no real data is cut, not padded. Show the plan as numbered titles under their sections and wait for a yes.
3. **Choose a form for every slide**, as in steps 2 and 3 for one slide: `pick.py` with `--avoid` set to the forms
   already used, then judge by eye. No form twice in the deck. Vary the kind from slide to slide (a ring, then
   columns, then a flow, then tiles), the way a consulting deck never shows the same page twice in a row.
4. **Fill every slide**: `fill.py --show <id>`, then a `content_<name>.json` per slide with the deal's words and
   numbers. Same rules as a single slide: never invent, "To confirm" for a gap, change the icons to the deal.
5. **Find the photos.** The frame pages carry full-bleed photos, as in a printed bank or consulting report: one
   for the cover, one for each divider, one strip for the contents page and one for the closing page. Pick one
   theme that runs through the deck (the places where the business happens, or the work itself) and give each
   divider a different subject and framing (aerial, street, detail). Use only free licences:
   `python "<skill>/tool/pexels.py" get <id> <work>/photos/<name>.jpg` (find ids with a web search on pexels.com)
   or `python "<skill>/tool/photo.py" search|get` (Wikimedia Commons, it refuses non-free licences). Both log the
   credit in `photos/credits.tsv`, which stays out of the deck. Never take a photo, logo or art from another
   firm's deck. No faces of patients or vulnerable people. Ask the user before downloading, and if no photo can
   be had, say so: the frame pages then fall back to a plain dark field.
6. **Write `deck.json`** (`python "<skill>/tool/deck.py" --example` prints the shape): the title, subtitle,
   output path, `photos` (`cover`, `strip`, `closing`), an optional `brand_line` and disclaimer, and the slides in
   order. A section starts with a divider: `{"divider": "02 | The market", "word": "Market", "question": "Why
   will this grow?", "answer": "<the section's answer in one sentence>", "photo": "photos/market.jpg"}`. `word` is
   the one giant word on the divider; `question` is the investor question the section answers. The contents page
   is made from the dividers by itself.
   **Let the user pick the frame design**: `python "<skill>/tool/deck.py" --plan deck.json --frames` writes
   `frame_options.png`, the cover and a section opener in each of the seven frame styles: `photo` (full photo
   with a dark wash), `navy` (navy field, the picture fading in from the right), `chevron` (full photo with a
   see-through arrow), `diagonal` (colour panel with a slanted edge over a photo), `split` (white half and photo
   half), `band` (photo band over a white page), `card` (white card on a full photo). Read
   `library/frame_taste.md` first: it records which frame pages the user liked from McKinsey, BCG, Bain and the
   banks, and why. Show the picture, give your pick and why it suits this deal, and set `"frame_style"` in
   `deck.json` to the one chosen. Options that go with it:
   - `"contents_style": "tracker"`: the dark contents page with "Contents" up the left side and the sections
     across the page (the default with `navy`); `"list"` is the white page with a photo strip.
   - `"divider_style": "tracker"`: each divider is that contents page with its section lit, plus its question
     and answer. `"frame"` (default) draws the divider in the frame style.
   - `"stats": [["Rs 132 Cr", "FY26 revenue"], ...]` on a divider: three big numbers in a dark box on the photo.
   - `"thank_you": true` (and `"contact"`): a closing page that mirrors the cover. The disclaimer comes last.
7. **Build**: `python "<skill>/tool/deck.py" --plan deck.json [--brand <brand>]`. It fills every slide, draws
   the cover, contents and dividers on the brand template, joins them, and writes the `.pptx`, a PDF, an
   overview picture of every slide and a report. It prints CLEAN or the fault for every slide, including `SPARSE`, `EMPTY CORNER`, `CROWDED` and `TOO MANY COLOURS` from the balance check. Fix each fault in
   that slide's content file and run again: only the changed slides are rebuilt.
8. **Look at the overview picture and at every slide yourself** (step 5 of one slide). Then read only the titles
   in order: they must tell the story. Fix and rebuild until the deck prints `DECK CLEAN`.
9. **Hand over**: the overview picture, the `.pptx` and the PDF, the list of numbers to confirm, and what you
   did not check. Then offer: "Name any slide to see four other designs for it, or a custom one." For a swap,
   build the options for that slide as for one slide, put the chosen form in `deck.json`, and run `deck.py`
   again.

### Chart slides: real charts inside a designed slide

A deck needs real charts, and `presentation-charts` makes them. Never leave a chart out because rule 6 forbids a
chart page: put it in a chart slide.

**Use the chart forms first.** `presentation-charts` holds 72 chart forms copied from McKinsey, BCG, Bain and
bank pages (`python scripts/gen/extra_make.py --list`, pictures in its chart library from page 47): column runs
with a growth arrow and an insights panel, breakout columns, P&L and factor bridges, cost curves, heat grids,
maps, football fields. Each is already a designed consulting page: its heading, notes, call-outs and insight
panel are part of the design. A plain gallery column or bar is the last choice, used only when no form fits the
data. Pick the form whose structure is the message (a total and what makes it up: a breakout column; a number
that moves from A to B: a bridge; growth over time: columns with a growth arrow). Fill it only with real data;
if a form needs numbers the deal does not have, choose another form, never invent them. A form also needs data
of the shape it was drawn for: a breakout column needs four or more parts of similar size (when one part is
most of the whole, it shows almost nothing; use a bridge or plain ranked bars); a growth arrow needs three or more
periods; an insight panel needs three points that each add something the chart does not show.

Give the form's spec to `deck.json`. `deck.py` then draws the chart for the slide: presentation-charts draws it
straight into the content band, in the brand's colours, on its one type scale and bar rule. Nothing is scaled,
slimmed or moved afterwards.

```
{"spec": "charts/revenue.json", "name": "c01_revenue", "tracker": "Financials",
 "title": "Revenue grew about 80% a year to Rs 132 Cr in FY26",
 "source": "Source: ...", "so_what": "optional, one line"}
```

The spec is the form's JSON (`extra_make.py --form N` gives one to fill), as a file or written inline. The chart's
own title and source give way to the slide's message title, tracker and source line. A full-height insight panel at
the right edge bleeds to the page edges and the title stops before it. `"bleed"` in a spec is ignored in a deck,
because a deck page has its title. `"estimate": [2]` gives a plan or forecast bar a pale tint and a tag, so it does
not read as a result.

The type scale, bar rule and colour rule are in presentation-charts `scripts/gen/chart_style.py`: chart heading 14 pt
or more, labels 11 to 12 pt, values 11 to 12 pt bold, notes 9 pt or more; columns about 62% of their slot, at most
1.45 in; brand shades only.

An older `"chart": "x.pptx"` entry (a chart page made elsewhere) is still placed, but it is a scaled copy: when its
scale is off by more than 10% the slide is flagged `SCALED COPY`. Give the spec instead. The build prints one USE A SPEC line for each such page.

**The geometry check.** `deck.py` and `fill.py` run `tool/geocheck.py` on every slide's shapes. A slide is `CLEAN`,
and the deck `DECK CLEAN`, only when it finds no text overlap, no label half on a bar, no arrow or icon on a bar,
no line through text, no text under 9 pt, no value that is not bold, no colour outside the brand, no low contrast
text, no chart lost in its box, no bar wider or thinner than the caps, value tags in one column at one x, no label
ending on one word, no bracket or pointer within 4 pt of a label, and no number in the title that the slide does
not show. Run it alone with
`python tool/geocheck.py deck.pptx --brand <brand>`. Look at every chart slide next to the form's picture in the
chart library as well; the check does not replace the look.

## The eight design moves

1. Colour statement panel: a solid panel states the verdict beside the form.
2. Zoom: one bar opens into a detail.
3. One thing lit: only the cell, step or column that carries the message has strong colour.
4. Big number tiles: two or three large numbers carry the slide.
5. Callouts on the data: notes sit on the form, not in a box beside it.
6. Closing line (optional, not on every slide): one plain line says the so-what. It sits above the bottom margin.
7. Uneven space: one third to two thirds, not half and half.
8. Metaphor frames: stairs, funnels and rings turn a list into a picture.

## House rules

- Design is the test. Never make a lean or thin slide, and never cut to a word limit. Rich, layered slides win.
- **Colour carries meaning, not decoration.** Read `library/color_theory.md` before you fill a slide. In short:
  white ground, the brand colour for the main shapes, one accent only for the thing the reader must not miss; light
  the one item the title talks about and grey the rest; one meaning per colour through the whole deck; red only for
  bad news; at most three strong colours on a page (`TOO MANY COLOURS` from the balance check).
- **A slide must look designed for its content, never like a form with words pasted in.** The form gives the
  shapes; the slide must still sit well on the page. Look at every picture for balance: no blank band or bare
  quarter of the page, and no page so packed it has no air. `fill.py` and `deck.py` measure this against real
  consulting and bank pages (`tool/balance.py`) and print `SPARSE`, `EMPTY CORNER`, `CROWDED` or `TOO MANY COLOURS`. Fix it by
  giving the form more or fewer items, moving the so-what into the empty space, or choosing another form; never
  by stretching text or adding a decorative box.
- No needless boxes. One hero object. No dark colour over the whole slide. White space is good.
- No dark blue background boxes. A panel, field or card is white with a thin outline or a pale tint; blue stays
  on the shapes, diagrams, charts and small marks. `tool/lighten.py` does this, and `fill.py` runs it for you.
- **No shadows on light forms.** No drop shadow, text shadow or glow on any shape, line or text. `tool/lighten.py` removes
  every one, and `fill.py` runs it. Never add one by hand. Bank pages keep theirs.
- **No boxed takeaway strips.** Do not put "Next step" and "Main risk" (or "So what", "At stake") in two coloured
  boxes or pills at the foot: it looks machine made. Write them as plain text with a thin rule above. `lighten.py`
  does this for the library forms; in a new form, draw them that way from the start.
- If a design is rejected twice, the fault is the layout, usually that it reads as a table. Change the layout.
- Never invent a number. Every figure comes from the deal, with a source line on the slide.
- Stay inside the brand's template: its background, footer, colours and font. `fill.py --brand` sets all of it,
  and the text is measured in the brand's own font so it still fits. Never change template files, and never
  mix two brands in one deck.
- No em dashes and no tildes on a slide. No text under 11 point (bank pages: 9.5 point), except the source line and the footer.
- Take only the form from any source deck. Never copy art, wording, logos or numbers. Real logos come from
  `tool/logos.py`, for the firms the slide names.
- Never send a slide to anyone. The user shows it.
- No agents unless the user asks. If they ask, state the count and get a yes before each launch.

## Keeping the library right (for the maintainer)

After adding or changing a form in `library/templates`, run `python facets.py` and `python parts.py` in `tool/`.
The shared drawing code of the bank pages is in `tool/kits`: `avkit.py` (page looks), `fx_kit.py` (fades, glass, shadows), and `av_frames*`,
`av_charts`, `av_slides`, `av_models`.
`python tool/brand_library.py <brand> <folder>` builds all forms blank in a brand, to look at.
Claude's skill upload takes at most 200 files and a description of at most 1,024 characters.
