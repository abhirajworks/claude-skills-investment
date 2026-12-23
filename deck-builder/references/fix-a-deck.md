# Fix a finished deck

Read `never-again.md` first. Look for those mistakes on every page of the old deck, then on every page that you change.
Change only the bad pages. Never build the whole deck again. The old file stays as it is. Save a new version (v2, v3).

1. **Make pictures** of the old deck: `scripts/pictures.py deck old.pptx`. Run `scripts/check.py old.pptx`. Look at every page.
2. **List the pages to change** with one line each on what is wrong. Show the list. If the user already named the pages, change only those,
   and only tell them about the others.
3. **Change them.**
   - Words, numbers, colours or a moved shape: edit the shape in the copy with python-pptx. Keep its font, size and place. Change text run
     by run, so the style stays.
   - A page that must be drawn again: make it with the same look (`scripts/look.py` reads the old look). Draw it on a copy of the old
     deck's own layout, then `scripts/swap.py --deck old.pptx --new fixed.pptx --map 5=1,9=2 --out new.pptx`.
4. **Add the flow**, if asked: section photo pages, the section name at the top right, a thank you page.
   `scripts/flow.py --deck old.pptx --plan flow.json --out new.pptx`. It moves page numbers, contents numbers, "p. 9" and "pages 8 to 14".
   Read the list of moves that it prints. It does not move numbers in source lines and notes, because "page 38" there is often a page of
   another report. It lists them as NOT MOVED. If one means this deck, put its words in `"move_numbers"` and run again. Words such as "the next page" or "slide nine" are yours to check.
   Set `"corner": true` for the section names, only if the deck has no such mark yet and the top right corner is empty.
   Set `"section_bars": true` only if the user wants small bars too, or if the deck already has them.
5. **Prove the rest is the same.** Make the new PDF, then `scripts/same.py old.pdf new.pdf --changed 5,9 --added 6`.
   "OTHER pages changed" must be 0. If you added section names or bars, give `--bars` too: it leaves out only the strip where they are.
   Keep each deck beside its PDF with the same name, or the speaker notes are not compared.
6. **Check again**: `scripts/check.py new.pptx`, look at each changed page, then a separate agent with `references/checker.md` and `references/never-again.md` checks the changed
   pages. Then look for each mistake that you fixed on all other pages. Write `never_again.md` beside the new deck.
7. **Hand over**: the new file, the pages that changed, the proof line from step 5, and what you saw but did not change.

A number that changes must change on every page that uses it, in the notes and in the questions file. Search for the old value.
If the deck is a PDF only, ask for the PowerPoint file. A PDF turned into slides loses its shapes: say so first.
