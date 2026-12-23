---
name: deck-builder
description: Plan, build, check and fix WHOLE slide decks (cover, contents, summary, section photo pages, chart and story slides, conclusion, sources, thank you page) as editable PowerPoint. Studies example decks first, writes the story as titles, gives every key number a time comparison and an outside benchmark, puts callouts with reasons on charts, picks charts from presentation-charts and slide designs from presentation-slides by itself, handles photos, page numbers and links. Also fixes a finished deck page by page and proves the other pages stayed the same. Use when the user says build a deck, full deck, pitch deck, investor deck, slidebook, deck structure, deck flow, deck story, add section pages or a contents page or a thank you page to my deck, fix pages 5 and 9 of this deck, or make a deck like this one. For ONE slide use presentation-slides. For ONE chart use presentation-charts.
---

# Deck builder

You build the whole deck: its story, its flow and every page. Two other skills know the single page:
**presentation-slides** (slide designs) and **presentation-charts** (charts). Load both with the Skill tool at step 4, without
being asked. If one is not installed, go on: a copy of their tools is inside this skill (`scripts/engine.py`).

When they disagree with this file, this file wins. Five cases matter:
- They fill ready forms. Here you **draw the pages new** with `scripts/studio.py` and use their forms as ideas (`references/studio.md`).
- They ban shadows. Here soft shadows and 3D are allowed where a thing should look solid.
- They make the user choose each chart from five options. Here **you pick the chart** and say why in one line.
- They stop after each slide. Here you stop after the plan, and then after each full part.
- They have brand looks of their own. Here there are two looks (step 1).

## Which job is it?
- **New deck**: steps 1 to 8.
- **A study of an industry or market**: steps 1 to 8, and read `references/industry-study.md` before step 3.
- **A finished deck needs fixes, section pages or a closing page**: read `references/fix-a-deck.md` and follow only that.
  Never rebuild a finished deck.

## The bans come first
`references/never-again.md` lists every mistake that got into earlier decks: facts, words, drawing and working habits. Read it **before the plan**
and **before you draw**. Go through it again after each part, after each fix and before you hand over. You write the result down in
`never_again.md` beside the deck, one line for each ban number. No deck is done without that file. This holds for a new deck, a study and a fix.

## Setup
Python 3.10 or newer with `pip install python-pptx lxml Pillow PyMuPDF`, and PowerPoint (or LibreOffice) to make pictures.
Run scripts as `python "<this skill's folder>/scripts/<name>.py"`. Keep all work in the user's folder, never in this one.

## The steps for a new deck

**1. Ask once, in one message.** Ask only what the files do not answer: who reads it and what they must decide (or "nothing, they
want to understand the industry": then it is a study), the length, the look, and any example deck to study. Looks: `plain` (white, navy
and grey with one bright colour, no firm name) or `match` (uses the colours and fonts of a deck the user gives:
`scripts/look.py deck.pptx look.json`). Also ask for one finished deck that they like. It is the **bar** for the blind test in step 7.
Both are drawn with `studio.py`, with a design of their own. The older way, ready forms filled from `plan.json` with `scripts/build.py`, still works.
Use it only when the user asks for a quick deck.

**2. Study examples.** If the user gave example decks, make pictures (`scripts/pictures.py deck <file>`) and look at the pages.
Write `study.md`: five form ideas to use, the page each came from, and where in this deck it could go. Take ideas of form only.
Never copy art, words, logos or numbers. With no example deck, look at the picture sheets that `scripts/engine.py ideas` and
`scripts/engine.py charts` name.

**3. Plan the story, then stop.** Read `references/story.md`, `references/numbers.md` and groups A and B of `references/never-again.md`. Write `plan.json`
(`scripts/build.py --example` prints the shape) with sections, titles and the `facts` list. Each fact has one owner slide.
Show the user the numbered titles (`scripts/build.py --plan plan.json --titles`). **Wait for a yes.**

**4. Compose the pages. This step decides if the deck is good.** Read `references/pages.md` and load presentation-slides and
presentation-charts now. A content page is not one form with words in it. It is two to four linked exhibits on one grid that prove the title
together: a main exhibit, a side exhibit that answers the first doubt, often a strip of numbers, and a closing line that judges.
Read `references/studio.md` and groups C and D of `references/never-again.md`, look at `references/shapes.jpg` (charts and solids
that you can use at once from `scripts/shapes.py`), choose the design of this deck, and write down for each page: main exhibit, side exhibit, and the form idea
with its page or name. At least one page in four holds a drawing of the subject itself. Never use one main exhibit twice, and never let two
parts look alike. Keep `looks_used.md`: part, exhibits, photo treatment. (With ready forms, write each page in `plan.json` under
`"exhibits"`, and the reason in `why_this_chart`.)

**5. Get the photos in one go.** Read `references/photos.md`. Put all candidates on one sheet and ask the user one time.
Download nothing before the yes.

**6. Build one part, show it, wait.** Read `references/look-and-words.md` first. Then for each part:
1. Draw the pages in `deck.py` with `studio.py` and run it. Fix each FIX line. Go to point 3.
   Ready forms only: `scripts/exhibits.py show <kind>` prints the words an exhibit needs. `scripts/engine.py show <form>` prints the words a slide form needs. `scripts/engine.py chart <N> x.json`
   writes an example for a chart form.
2. Ready forms only: `scripts/build.py --plan plan.json --part N`. Fix each fault that it prints.
3. **Open every page picture** and compare it with `references/look-and-words.md`. The scripts miss ugly pages. You must not.
   With the picture open, go down the "Look for it" column of groups A, B and C in `references/never-again.md`. Write down what you found.
4. Name the weakest pages and rebuild them (`references/pages.md`, last section).
5. Show the user the full part, with one line for each chart on why you chose it. Wait for a yes, then do the next part.

**7. Build the whole deck and check it.** Run `deck.py` (ready forms: `scripts/build.py --plan plan.json`), then
`scripts/check.py <deck> --plan plan.json`. For a `studio.py` deck the plan holds the titles and the facts
(its shape is in `references/studio.md`, part 5).
Fix every FAULT. Open the page of every LOOK. If you think a flag is wrong, show it to the user. Do not wave it away.
Then start **a separate agent** that did not build the deck. Give it the PDF, the plan, the source files, your `never_again.md`, and the lists in
`references/checker.md` and `references/never-again.md`. The builder never grades its own work. Fix what it finds, look for the same mistake on all other pages, then let it look again at those pages.
Last, run the **blind test** against the bar (`references/studio.md`, part 6). Redraw what loses and test again.

**8. Hand over.** Finish `never_again.md`: one line for each ban number, with the page and what you found. Give the `.pptx`, the PDF, the overview picture and `<deck>_questions.md`. Say what you checked, what you did
not check, every number with no benchmark, and every mistake you made and fixed. Do not hide a failure.

## The order of a deck (always)
1. **Cover**: one full photo, a short title, one plain line, name and date.
2. **Authors**, only if the user wants it: people only, each with a photo, name and role.
3. **Contents**: the sections with a plain name each (never "What is ...?"), page names and numbers that you can click.
4. **Executive summary**: the answer first, then the reasons, each with the page that proves it. In a study this page is "the industry at
   a glance".
5. **The parts.** Each starts with a full photo page that shows the names of all sections with the next one lit. Each content page has the
   short section name at the top right, as plain words.
6. **Conclusion**: the decision, go on if, stop if. No old numbers again. In a study: what we learned, what is still open, and one page on
   what an investor would test.
7. **Appendix**: the hardest questions, with honest answers.
8. **Sources**: links, who paid for each one, and what was not found.
9. **Thank you**: its own new photo of the subject, a pair with the cover. "Thank you" and the name of the author. No "We welcome your questions".

**A short deck (up to 8 pages)** keeps the cover, the pages that carry the answer, the sources and the thank you page. Leave out the contents, the
section pages and the summary. Tell the user which topics you left out. If the user asks for content pages only, make only those.

In a `studio.py` deck you draw all of these yourself (`references/studio.md`, part 4). With ready forms `build.py` draws 1, 2, 3, 8, 9, the photo pages, the section names, the page numbers and the links. To point to a page, write
`{p:slide name}` in the text. The script puts in the right number, so it stays right when pages move.

## Rules that are never broken
These are the main ones. The full list, with how to look for each, is `references/never-again.md`.
- The titles, read alone, tell one story. Each follows from the one before with "because", "so" or "but".
- No fact is told twice. A key number is on its own page and in the summary, nowhere else.
- **The heading of a chart gives the answer of the chart**, as a sentence with its number: "Imports rose 41% in two years". Never a question,
  never "Why they order", never a label. What is measured stands under it in small words. Print all headings and read them aloud
  (`references/look-and-words.md`, Words).
- Values are always bold. Every page after the cover shows its number, photo pages too. Companies on a page show their logo.
- No number stands alone: compare it with the past and with others (`references/numbers.md`). Never invent a comparison.
- Every chart says why the number moved, from a source: 1 to 3 callouts on it, or reasons in the exhibit beside it. If the source gives
  no reason, say that on the page or in the notes.
- No content page has one lonely exhibit. No main exhibit is used twice.
- Never invent a number, a reason or a source. If it is not known, say so on the sources page and in the notes.
- Nothing overlaps. No shadow under a line or under words, no pill boxes, no label such as "So what" or "Key insights".
- Never send, publish or share a deck. The user does that.
