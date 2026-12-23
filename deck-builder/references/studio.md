# Draw the pages new

A block that you fill with words looks like a block that you filled with words. So the pages of a deck are **drawn new, by code, for its
own facts**. `scripts/studio.py` is the pen. You write one file, `deck.py`, in the user's folder.

## 1. Choose the look of this deck first
Copy `DESIGN` from `studio.py` and change it. No size, font or colour is fixed by this skill. Write one line for each choice.
- **Digits.** Some title fonts, such as Georgia, have digits of uneven height. Look at a number in the title font first. If you do not
  like it, choose another font for the numbers.
- **Colour with a meaning.** Say what each strong colour stands for, for example dark = made at home, bright = from abroad. Use it so on
  every page: bars, words, solids, even the photos. All the rest is grey. One dark, one bright, a few greys.
- **Sizes that fit the amount of words.** Many exhibits on a page: body 12 to 13 pt. Few: 14 to 16. The steps must be clear to see:
  title about 2 times the body, key numbers 1.6 to 2 times, headings a little larger than the body and in semibold. Labels 11 pt or more.
- **Two fonts.** One with character for titles and key numbers, one narrow and clear for the rest. `fonts/` has Inter Tight. The fonts go
  inside the file, so it opens the same on every PC with PowerPoint. Use only fonts that may be embedded.
- **Photos that share one mood** with those colours.

Two decks for two subjects must not look like twins. If you could change the title and use the look for any deck, choose again.

## 2. Look for the form
- `references/example-pages.jpg` shows ten worked pages, and `scripts/example_pages.py` is their code. Read the code of the closest one.
- `references/shapes.jpg` shows eight full pages with 13 charts and 8 solids. `scripts/shapes.py` holds them as functions that work out their own scale:
  `from shapes import *` (it brings `studio.py` with it), then for example `eras(p, x, y, w, h, labels, values, spans, fall=(1, 3), again="A repeat")`.
  The top of the file says when to use each. Is your point another one? Copy the function into `deck.py` and change it. Never two in one deck.
- `scripts/engine.py ideas` names picture sheets of 250 page designs. `scripts/engine.py ideas ring` lists those with that word and the file
  with their code. `scripts/engine.py charts` names the chart forms.
- Take the idea, then draw it with your facts. Never paste a form in and change the words.

## 3. Draw
`d.sections = [dict(short="Supply", q="Can they make more?", photo="...")]` comes first, because `sec` is the number of the section in that
list and its short name goes at the top right. `p = d.page(name, title, sub, source, close, sec)` gives the frame. Then place everything in inches on a 13.33 x 7.5 page.

| You need | Use |
|---|---|
| Heading of a chart: the answer in bold, under it what is measured | `p.head(x, y, w, "Imports rose 41% in two years", "INR crore, FY24 to FY26")` |
| Key numbers | `k="num"`. Values inside words become bold by themselves |
| Logo of a company | `p.logo(file, x, y, w, h)` |
| Map of countries | `at, h = p.world(x, y, w, {"India": colour})`, then columns and labels at `at(lon, lat)` |
| Page number on a photo page | `d.foot(p, c="FFFFFF")` |
| Words, key number, callout with a stem | `p.text`, `p.figure`, `p.note` |
| A live chart that opens in Excel | `p.chart(...)`, with your own labels on top |
| Thin bars, points, ranges | `p.bar`, `p.oval`, `p.path` |
| Bands that split and join | `ribbon` in `p.poly` |
| Solids with light, depth and a floor shadow | `q = p.iso(x, y, k)`, then `q.ground`, `q.box`, `q.rod`, `q.ring` |
| Tanks, coins, stacks | `p.drum`, and `seat` under it so that it does not float |
| Machine, shaft, plate, housing, turbine, screen | the solids in `shapes.py` |
| Parts and a total that must add up when printed | `add_up(parts, total)` in `shapes.py` |
| Swap the main and the side exhibit | `p2 = shift(p, -4.3)` in `shapes.py` |
| Soft shadow under a solid or a card on a photo | `p.shadow` |
| Photo, cut to size | `p.picture(file, x, y, w, h, at=(.5, .5), zoom=1)` |
| Link to a page, page number in words | `p.link(shape, name)`, `{p:name}` |

- **Work out places from the numbers.** Write `y = lambda v: ...` once and use it for bars, labels and lines. Then the drawing cannot lie.
- **Bars are thin**: .14 to .3 in beside words, up to .6 in in a column chart. A row of fat blocks looks cheap.
- **3D has a job.** Use it for the thing itself (a machine, a tank, a part) and where height or count carries the value. Not for a plain
  comparison, and never on a line or on words. Values stand outside a solid when it is small.
- **Callouts**: each main chart says at the right point what happened there. A stem never crosses a part or a word.
- **Space**: exhibits share top lines and bottom lines. Rows have one step. If one column ends early, open its rows or give it one more fact.
- **Every line of a table keeps its labels in one column.** Not one above, one beside and one below.

## 4. The five frame pages carry as much care as the others
- **Cover**: a sharp photo of the subject, title at 48 pt or more on its plain side, one line, name and date close under it.
- **Contents**: one column for each part. A cut of its photo, its name, its pages with numbers that you can click. The pages before and
  after the parts have rows of their own.
- **Section page**: full photo. The names of all parts in order, one under the other. The coming one is large, the others smaller but easy
  to read. It shows its page number.
- **Sources**: a table. Name with link, what it was used for, who paid for it, and in words "opened" or "quoted by another report", never a coloured dot. Beside it,
  what was not found.
- **Thank you**: a new photo of the subject itself, in the same light and mood as the cover, so that the two feel like one pair. "Thank you", and
  under it the name of the author, role and date. No "We welcome your questions". The words stand together at the middle height.

The title of the sources page starts with the word "Sources". Then `check.py` knows that it needs no speaker questions.
**No photos allowed or found?** Draw the subject itself, large, on a plain dark page, for the cover and the thank you page alike.

## 5. Save and look
`d.save()` writes the deck with its fonts, the PDF, a picture of each page and an overview. It prints what does not fit, words on words, lines
through words, fat bars and holes. Fix them all. Then open **every** page picture. A clean print does not mean a good page.

`check.py` needs a small `plan.json`. The titles must be the same as in the deck, because it finds the pages by them:
```
{"title": "Name of the deck", "sections": [{"question": "Name of the part", "short": "Part", "slides": [{"name": "growth", "title": "Sales grew 25%"}]}],
 "facts": [{"fact": "sales growth", "value": "25%", "owner": "growth", "source": "who says it", "how": "given, or your sum",
            "time": "against the past", "outside": "against others, or none found"}]}
```

## 6. The blind test. Do not skip it
The deck is done when it beats a real one, not when it is finished.
1. **Take the bar**: a finished deck that the user liked. If there is none, ask for one. It is a bar for quality. Never copy its look or its order.
2. **Make pairs**: your page and its page of the same kind, in one picture, A over B, order shuffled. Cover page numbers, sources and markers.
3. **Two critics** who did not build the deck, on separate shuffles. For each pair they write both titles, pick A or B, and name the
   faults with a place and a fix. No ties, no scores. Check that the titles they wrote are the ones in the picture.
4. Redraw each page that lost, and fix every real fault on the pages that won. Then use new critics.
5. Stop when both pick yours in most pairs and no page loses clearly with both. Tell the user the true count, also when it is bad.
