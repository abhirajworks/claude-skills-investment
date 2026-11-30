---
name: "research-report-builder"
description: "Build a long-form, photo-led A4 research report (and a one-pager) on any industry or topic, with numbered exhibits, plain human writing and checked numbers. Use for \"build me a report\", \"industry review\", \"sector report\", \"research report as a PDF\"."
---

# Research report builder

## Goal
Build a finished research report as an A4 PDF, and a one-page summary if the user wants one. A reader with no background in the topic must be able to read the report from start to end. The report must look like a top research house made it: a photo cover, a welcome letter, a contents page, a "story in 6 charts" page, photo chapter openers, numbered exhibits, live page links and an appendix. If the user gives a reference report, study how it writes and lays out its pages. Never copy its name, branding, author, photos or words.

Every script lives in this skill folder. Read `README.md` and `build/DESIGN_SYSTEM.md` before you build. Charts come from the **presentation-charts** skill, which must be installed next to this skill (as in this repo), in `~/.claude/skills/presentation-charts`, or at the path in the `PC_CHARTS` environment variable.

Before the first build on a machine, check what the kit needs: Python 3 with pypdf, beautifulsoup4, python-pptx and Pillow, Node with the playwright package and Chromium, LibreOffice (`soffice`) for the charts, and poppler (`pdftoppm`, `pdffonts`, `pdftotext`, `pdftocairo`) for the checks. Install whatever is missing with pip, npm or the package manager. If something cannot be installed, say so before you start. On Windows, set the environment variable with `$env:REPORT_ROOT="..."` (PowerShell) or `set REPORT_ROOT=...` (cmd).

## Step 1 - Ask 5 questions first (one round, then wait)
Number each question and give your recommended answer under it. Do not build anything before the user answers.
1. **Main goal and decision.** What should the reader know or decide after reading? Recommend: the one question the report answers, in one line.
2. **Readers.** Who reads it, and what do they already know? Recommend: an investment team, strong in finance, with no knowledge of this sector.
3. **Scope and sources.** Which companies, markets and years? Which files are the source of truth (filings, workbooks, a data room)? Recommend: the files the user gave, with filed accounts first.
4. **Story and chapters.** What are the 3 to 5 chapters, and which result must the reader remember? Recommend: an outline built from the goal (see Step 3).
5. **Format and size.** How many pages, is a one-pager needed, and what are the brand name and the month? Recommend: 30 to 50 pages plus a one-pager, the user's firm as the brand, the current month.

## Step 2 - Design choices (second round, then wait)
Show these choices with a recommendation for each. If the user says "you choose", choose and say what you chose.
- **Colour scheme.** There are 6 schemes in `palettes/palettes.css`: Harbour (navy and blue), Forest (green and teal), Terracotta (charcoal and orange), Graphite (black and violet), Burgundy (wine and gold) and Slate and coral. Match the scheme to the sector, and do not reuse the scheme of the last report unless the user asks.
- **Photo theme.** Pick 1 theme that runs through the report, for example the places where the business happens (hills, harbours, cities, factories, farms) or the activity itself. Give each chapter opener a different subject.
- **Opener words.** Each chapter gets 1 or 2 giant faded serif words (for example "Market", "Abroad", "Answer"), chosen to fit the content.
- **Extras.** Offer a pull quote per chapter, Key questions bands, a checklist page, a signpost grid, timelines and waffle squares. Use only what the content supports.

## Step 3 - Structure
1. Cover: a full-bleed photo, the brand at top left, a big serif title, a one-line subtitle and the month at bottom right. Make the month bold, at least 12 pt, over a dark shade, so the reader can see it.
2. Welcome letter on 1 page: the question, the answer in one line, then one short paragraph per finding, each with "Page N".
3. Contents: big serif page numbers, a chapter name, and one grey sentence that states the finding of that chapter. Put a photo strip along the bottom.
4. "The story in 6 charts": 6 small exhibits that carry the whole argument.
5. Chapters: a photo opener, then body pages. Begin each chapter with what it found, never with a line that lists what the chapter covers.
6. Key questions band: only questions that the evidence leaves open. Never invent advice.
7. An appendix table of all the data on one basis, an About the research page (scope, how to read the numbers, sources) and a gradient closing page. Keep photo credits in `photos/credits.tsv` only, never in the PDF (see "Client-facing" below).

Start the fixed pages from `templates/sections/` (FRONT.html, OPENER.html, BACK.html). Group things that are alike in one chapter, and give a standout case its own pages.

### No repetition
- State each fact, number and finding in full ONE time, in the chapter that owns it.
- A fact may come back ONE more time only, briefly, as context for a new point, with a page link. A third mention anywhere in the report is a defect.
- The welcome letter gives each chapter's conclusion in words, with a page link. It does not copy the chapter's numbers. The contents page and the "story in charts" page follow the same rule.
- Chapter opener deks carry no numbers and no findings that the chapter then states again. They say what the part is about in one plain sentence.
- Body text never restates what an exhibit title, its chart or its table already shows. The text gives the cause, the method or the caveat, and points to the exhibit. Do not write a range in the paragraph and again in the exhibit title.
- Headings do not carry a number that the paragraph or stat box under them repeats.
- Example of the defect: the opener says "close to 300 companies with revenue above 100 million", chapter 1 opens with "Depending on the list, between 260 and 310 companies have revenue above 100 million", and Exhibit 1's title says the same range again.

### Length follows the evidence
If the sources do not fill the target page count, make the report shorter and tell the user why ("the sources fill N pages"). Never repeat material or pad to reach a page count.

### Client-facing (the report goes to partners and clients)
- No internal workings in the PDF or the one-pager: no research notes, no "earlier draft", no team process, no file names. Cite the original published sources by name.
- No photo credits in the deliverable. Log them in `photos/credits.tsv` for the team.

## Step 4 - Writing
Read the briefs in `briefs/` (VOICE_pass1_consistency.md and VOICE_pass2_no_shorthand.md) and apply both. In short:
- Write full, normal sentences that a person would say to a partner or an analyst. Plain does NOT mean short or compressed.
- Never use private shorthand labels such as "a building plus staff" or "the operator does not carry the building". Say what each label means in full words, with the numbers. For example, rewrite "At Company D the rent per site is more than the fee per site" as "Company D pays more in rent for each site in a year (4.2 million) than it earns in fees from that site (3.7 million)."
- Keep each paragraph on one topic, and make each sentence follow from the one before it. Do not write chains of short, dramatic sentences.
- Do not write signpost lines such as "Part C puts A and B together. It first shows...".
- Chapter titles, headings and exhibit titles must be full plain statements, for example "Which companies are still profitable after paying for their buildings".
- Do not use em-dashes, semicolons, tildes, contractions, "not X, but Y", hooks, rhetorical questions, neat closing lines, groups of three for rhythm, "we" or "out of 100".
- Every number keeps its cause, its basis (level, year, filed or derived) and a page cite. Explain each sector term once, in a normal sentence. Do not define basic finance terms.
- Test every sentence: would an analyst who has never read about this sector understand it on the first reading?

## Step 5 - Build
1. Make a project folder that holds `sections/`, `photos/`, `out/`, `report.json` (`{"short_title": "...", "out_name": "report.pdf"}`), `order.json` (see `build/order.example.json`) and a copy of `build/style.css` with the chosen palette pasted over its `:root` block.
2. Write each section as an HTML fragment, following `build/DESIGN_SYSTEM.md`.
3. Make charts only with `tools/mk.py` and the presentation-charts scripts: `python3 tools/mk.py specs.json <outdir>`. `templates/chart_specs_example.json` shows the spec format. Never draw a chart by hand. Use the same 5 palette hex codes in the specs. Tables are HTML.
4. Photos: use `tools/pexels.py` (find ids with a web search on pexels.com) or `tools/photo.py` (Wikimedia Commons, free licences only). Log every credit in `photos/credits.tsv`, which stays out of the PDF. Do not use identifiable faces of patients or vulnerable people. On a dark photo, put the giant opener words in a light colour.
5. Render with `REPORT_ROOT=<project> python3 build/render.py`. Headings stay with the content under them automatically.
6. Make the one-pager from `onepager/onepager_template.html`. It must be exactly 1 page.

## Step 6 - Variety
- Do not give 2 pages in a row the same layout. A page with text only counts as a defect, so give every text page an exhibit, a table, a pull quote or a visual list.
- Rotate the exhibit forms: bars, columns, stacked 100%, waterfall, line, bubble, marimekko, gantt, heatmap table, waffle, timeline and checklist. Each chapter needs at least 1 form that is not a bar chart.
- Each opener photo must differ from the others in subject and framing (aerial, landscape, street, detail).

## Step 7 - Checks before delivery (all of them, every time)
1. `pdffonts` shows 0 Type 3 fonts.
2. Look at every page in 40 dpi contact sheets. Check for headings split from their text, near-empty pages, a letter that spills onto 2 pages, unreadable cover text and big blank areas.
3. Look at every chart at 150 dpi. Check that no text overlaps, no label touches a bar and nothing is cut off.
4. No `[[` is left in the PDF text, which means all page links resolved.
5. Run `tools/nums.py` after every rewrite. No number may be lost or added without a reason.
6. Run a banned pattern scan, and read every heading list aloud as a newcomer.
7. Repetition scan: list every number that appears on more than one page of the PDF, with its pages. Any number on 3 or more pages, or stated in a paragraph and again in the exhibit title on the same page, is a defect. Cut it back to one full statement plus at most one context mention. Then read the letter, the openers and each chapter's first paragraph side by side and cut any finding said twice in words.
8. Client scan: search the PDF text for "research note", "draft", "internal", "Pexels", "credit" (photo) and the team's own name outside the brand line. None may remain.
9. Tell the user what you did not check.

## Working style
- Reply in short, plain sentences. Show 1 sample page in the chosen style before you build all the pages.
- Nothing goes to anyone outside the project without the user's approval.
