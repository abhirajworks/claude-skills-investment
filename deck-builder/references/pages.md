# How to compose a content page

A page that holds one ready form or one chart looks like everybody's slide. A good page is **composed**: two to four exhibits that prove one
sentence together. This file tells you how to choose them. `studio.md` tells you how to draw
them new. Names such as `flow` or "chart form 15" below are forms to take the idea from. Only when you use ready forms do
you fill them through `plan.json`.

## 1. Start from the sentence, then from the doubt
Write the title. Then write the first doubt a careful reader has: "says who?", "since when?", "compared with what?", "why?", "what if it stops?".
The main exhibit proves the title. The side exhibit answers the doubt. The strip gives two or three numbers that a chart cannot hold.
The closing line judges: what to ask, what to fear, what to pay for. It never repeats the title.

## 2. Pick exhibits by the question

| The page must show | Main exhibit | Beside it |
|---|---|---|
| How something works, or where money or goods go | `flow`, `chain`, or a drawing of the thing itself (`draw`) | `numbers`, `reasons` |
| Why cash is stuck | `days` | `columns` of profit against cash |
| Why a value moved | `bridge`, chart forms 15, 32, 33 | `reasons`, a small `columns` |
| Who made the growth | `mix_shift`, chart forms 25, 44 | `columns` of the total |
| Two lines that drift apart | `gap_lines`, chart form 18 | `timeline` or `reasons` for the turn |
| How firms differ on two measures | `dots`, chart form 65 | `tests` or `table` |
| Size, margin and profit at once | blocks where width x height = profit (`draw`) | `ranges` |
| A forecast with a part not proven | `fork`, `fan`, chart form 57 | `numbers` with what must be true |
| Who passes what matters | `tests`, chart form 12 | `numbers` |
| What changes when | `timeline`, chart forms 35, 55 | `columns` of what it did to the money |
| What one price or budget is made of | `whole`, chart forms 4, 44, 51 | `reasons` for the largest part |
| The decision | `gates` | nothing, it stands alone |

**First look at `references/shapes.jpg`**: eight full pages with sample data. Your pages must be as full, as clear and as tied to their subject.
Each has another skeleton. Take the closest, then change it for your facts (`scripts/shapes.py` holds the code).

`references/exhibits.jpg` shows the 20 linked exhibits. `scripts/exhibits.py` lists them, and `scripts/exhibits.py show <kind>` prints the words
that one needs. Rates, sums and shares are worked out by the script, so give raw numbers.

## 3. Which skill holds which form
- **presentation-charts** draws data with a special shape. Put `"spec"` in the exhibit. It is drawn at its final size for that place.
  - Fit in main and side: 4, 9, 17, 19, 20, 31, 40, 42, 49, 56, 57, 61, 65, 66, 72.
  - Fit in main only: 1, 2, 7, 10, 11, 12, 13, 15, 18, 21, 22, 25, 27, 28, 29, 30, 32, 33, 35, 37, 38, 39, 41, 43, 44, 45, 47, 50, 51, 52, 53, 54,
    55, 59, 62, 63, 69, 70.
  - Need the full page (`at: full`, or a page of their own with `alone_ok`): 3, 5, 6, 8, 14, 16, 23, 24, 26, 34, 36, 46, 48, 58, 60, 64, 67, 68, 71.
  - The lists come from the sample words of each form. Long words need more room. Some forms write a fixed unit such as %. Read the picture.
- **presentation-slides** draws whole pages: the summary, the decision, the hard questions, a system or a structure. Put `"template"` on the slide.
  Its icons are used by `chain` and `reasons`.
- **The linked exhibits of this skill** draw relations: flow, days, tests, shifts, gates.
- **Your own drawing** draws the thing the deck is about: the phone in layers, the coil, the mould, the route. Write a small python file with
  `def draw(p, x, y, w, h, d)` and name it in `"draw"`. `scripts/kit.py` has the tools. Every deck needs one or two of these. They are the pages that
  people remember. A drawing must carry facts. It is never decoration.

## 4. Test every exhibit before you draw it
- **Does it change what the reader thinks?** If the page is as strong without it, drop it. A strip of three nice numbers is the usual filler.
  Use `numbers` on less than half of the pages, and only for numbers that need no chart.
- **Is it what the source says?** Keep the source's group: a figure for "white goods" is not a figure for air conditioners. Keep the source's
  scope: a figure for the core business does not stand beside figures for whole companies.
- **Is the title safe?** Never build a title on a number that you derived from an estimate. Say "estimates put" in the title when it is one.
- **Did someone already explain it?** Before you write "nobody knows why", search the company's own words again.
- **Can the firm in the title get it?** Each bar must apply to who the title names. Show what belongs to others apart, or leave it out.
- **Same period?** A reason must cover the same months as the change that it explains. If not, say which months it is about.
- **Does the mark measure the limit?** In a test table each mark needs evidence in the unit of the limit. "Under 75 days" needs days. If you have
  no such number, the mark is "unknown". If the leader leads because data on others is missing, say so on the page.
- **Do the tests decide?** The page with the tests and the decision page use the same tests with the same limits. The deck ends with one name or
  one clear choice, not with general advice.

## 5. Place them
- `at`: `main`, `side`, `side_top`, `side_low`, `strip` (under main), `strip_full` (full width), `full`, or four shares of the body `[left, top, width, height]`, 0 to 1.
- `split` is the width of the main side, 0.55 to 0.64. Change it from page to page.
- Use a second line under the title (`sub`) for one new fact, not for a copy of the title.
- Every exhibit has a heading (`head`) that says what the chart shows, with its number, and its unit (`unit_words`).
- One bright colour in the deck. It has one meaning on every page.
- White space below one column and not below the other looks broken. Use `strip_full`, or give the short column another exhibit.

## 6. Look, then rebuild the weakest
Open each page picture. Then name the **three weakest pages** of the deck and rebuild them. A page is weak when:
- it could be in any deck about any subject,
- its main exhibit is plain bars and the point is not a ranking,
- it has the same skeleton as the page before it,
- the side exhibit tells the same numbers again,
- there is one lonely exhibit with wide empty space.
