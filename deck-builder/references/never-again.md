# Never again

Each line below is a mistake that got into a real deck. Most of them passed the scripts and were found later by a checker or by the user.
They are bans. **Never do them, and look for them on purpose, every time.**

## When to use this list
1. **Before you plan and before you draw**, read all of it.
2. **After each part**, open every page picture and go down the "Look for it" column of A, B and C. Do it page by page.
3. **After every fix**, do it again for the changed pages. A fix often brings a new fault: a longer title, a touched label, an old number on
   another page.
4. **Before you hand over**, write `never_again.md` beside the deck: one line for each ban number, with the page where you looked and what you
   found ("A7: page 5, the parts gave 36.4 and the total said 36. Fixed"). "All fine" for a whole group is not a check.
5. **Give this file to the separate checker** with `checker.md`.

`auto` means that `studio.py` or `check.py` looks for it too. They catch only the plain cases, so look yourself as well.

These thoughts mean that you are about to break a ban:

| You think | The truth |
|---|---|
| "The script says clean" | It said clean for most of the mistakes below |
| "This flag is a false alarm" | Open the page. If it is false, show it to the user |
| "Only one word changed, no need to look" | Small fixes made titles wrap and left old numbers on other pages |
| "The number is about right" | Readers add up the parts, and then they trust nothing else |
| "The source surely says so" | Find the sentence. If it is not there, cut the claim or call it our view |
| "The page is a bit empty, a box will help" | Give the space to the chart, or add a fact that is new |

## A. Facts and numbers

| No. | Never | Look for it | Do this |
|---|---|---|---|
| A1 | Call a target, a plan or a sales goal "capacity" or a result | Every capacity, order and growth number: what does the source call it? | Use the source's word. Say "target" on the chart |
| A2 | Write a forecast as a fact, in a title most of all (`auto` in titles) | Each date after today | "should", "plans to", "if the forecast holds" |
| A3 | Leave a plan as a plan after it happened | Search the newest news for each plant, deal and rule on the page | Change the words, the drawing and every page that builds on it |
| A4 | Stop a chart or a title before the newest data | The last point against the newest report | Add it, or say why it stops |
| A5 | Put a firm in the wrong group, such as a home maker among foreign ones | Each firm, against its own site or filing | Say how you sorted them |
| A6 | Join two unlike things: 3 months with 6, sales with orders, pieces with money, two years in one range | Unit, period and meaning of each pair of numbers | Use one kind, or say the difference on the page |
| A7 | Show parts that do not add up to the total shown (`auto` for sums written in words) | Add the printed numbers by hand | `add_up` in `shapes.py` finds the decimals |
| A8 | Add a filler row so that a chart adds up | Any row called "other" or "rest" | Name it as "not explained by the source" |
| A9 | Give a reason that does not explain the number, or that covers other months | Would this reason alone give this change, in this period? | Find the right one, or write "we found no reason" |
| A10 | Use a claim word that no source backs: usually, mostly, often, most, always (`auto`) | Each such word | Give the count, or cut the word |
| A11 | Say "the only" or "in no report" after a short search (`auto`) | Each claim that something does not exist | "We found none in the 12 sources we read" |
| A12 | Show one person's estimate or one analyst's sum as a fact | Who says it, and how many? | "One founder estimates", on the page and not only in the notes |
| A13 | Hide a weak source behind a strong name: "industry estimates", "company data", "various sources" (`auto`) | Each source line | Name it, and say "read second hand" when you did not open the original |
| A14 | Leave out a source for a number on the page, or count the sources wrong | Each number to its row on the sources page. Count the rows | Add the row |
| A15 | Call an average a price, or a count of one year a trend | Average, middle value or range? Was it a normal year? | Say which. Say it when a year was a crisis year |
| A16 | Give a title that the next line, the chart or another page goes against | Title against its own chart, then against all other titles | The title says less, or the page changes |
| A17 | Name the wrong best or worst year, or say "most" when the chart shows "all" | Read it off the chart again, after the last data change | Fix the words |
| A18 | Keep an old conclusion after a new fact came in | After each data change: summary, conclusion, checks, notes, questions file | Rewrite all of them |
| A19 | Show an old statement as new | The date of each quote and call | Give month and year |
| A20 | Hide an assumption that the title needs | "Is this true only if ...?" | Put the "if" in the title |
| A21 | Show a wide range with no middle case, or a share with no year | Low, middle, high. Year | Add it |
| A22 | Invent a number, a reason or a benchmark so that a page looks full | Each number to a source file | Write "none found" |

## B. Words

| No. | Never | Look for it | Do this |
|---|---|---|---|
| B1 | A heading that asks, names or teases: "Why they order", "Market overview", "A low wall" (`auto`) | Read all titles and chart headings aloud, in one list | Say the answer, with its number |
| B2 | A heading that nobody would say: "What the dates change" | Would you say it to a colleague? | Say it to one, then write that down |
| B3 | Half a sentence under a number: "is how much more China made" | Read number and words together | A full sentence |
| B4 | "Today", "now" or "last year" with no year on the page (`auto`) | Each of these words | Add month and year |
| B5 | "It", "this" or "that" with no clear thing behind it, at the start of a title most of all (`auto` in titles) | Each such word | Name the thing |
| B6 | Two names for one thing, or odd words: dear, brain, room for capacity (`auto`) | One list of trade words for the deck | Costly, controller, capacity |
| B7 | "We welcome your questions", "So what", "Key takeaway", "Next steps" (`auto`) | Thank you page and closing lines | "Thank you" and the author. Else a plain sentence |
| B8 | Talk about how the deck was made: earlier version, corrected, as you asked (`auto`) | Page words and speaker notes | Cut it. Changes go in your message to the user |
| B9 | Tell one fact on three pages, or one point twice on a page (`auto` for numbers) | Search each key number in the whole text | Owner page and summary only |
| B10 | A company in the title or story of a study, or most pages on one or two firms (`auto` with `company_names`) | Count the pages of each firm | More examples, or one page for firms |

## C. Drawing

| No. | Never | Look for it | Do this |
|---|---|---|---|
| C1 | A ready form filled with words, or one lonely chart on a page (`auto` for ready forms) | Could this page stand in any other deck? | Draw it for this fact. Add the exhibit that answers the first doubt |
| C2 | The same main chart twice, or two parts that look alike | Overview picture, from two metres away | Another form |
| C3 | A label that touches a line, a bar, a solid or another label (`auto` for lines and words) | Zoom in on every label | Work out its place from the number |
| C4 | A solid that sinks under its base line, covers a name or floats | The lowest corner of each solid | Base line first. Then `seat` or `q.ground` |
| C5 | Dashed for something that is built, or solid for a plan | Each dashed shape | Dashed means "not there yet", in the whole deck |
| C6 | A colour that changes its meaning, or a dot or colour with no words (`auto`: no) | Write the meaning of each colour. Check each page | One meaning. Write the word beside it |
| C7 | Columns that hit the heading rule, or a title, closing line or source that wraps (`auto` for lines that wrap) | Top of the highest column. All one-line texts | Lower scale. Shorter words |
| C8 | White patches behind labels that cut the grid | Behind each value | Move the value. No patch |
| C9 | A map that runs off the margin, or a name on another country's land | Edges and names | Change `view`, put the name in the sea |
| C10 | Bars as fat blocks, or huge dark areas (`auto`) | Does the page look heavy? | Thin bars, light fills |
| C11 | One size of text for all, or tiny text (`auto` under 11 pt) | Can you see four clear steps? | Title, number, heading, body |
| C12 | A half empty page, one cramped corner, uneven gaps (`auto` for holes) | Squint. Where is the hole? | More height for the chart, one more fact, equal steps |
| C13 | 3D that hides a value, or on a plain comparison | Can you still read the value? | Flat bars |
| C14 | A drawing that says "this flows into that" when the two sides count different things | What does each side count? | `same_count=False`, or two drawings |
| C15 | A stem or an arrow that crosses a part or a word (`auto` for words) | Follow each stem | Label on the other side |
| C16 | Pill boxes, coloured boxes at the foot, small section bars, icons as decoration (`auto` for pill boxes) | Each rounded shape | Plain words, thin rule |
| C17 | A company with no logo beside others that have one, a stretched or blurred logo (`auto` with `company_names`) | Each company name | Ask one time for the missing ones |
| C18 | A page with no number, photo pages too (`auto`) | Every page after the cover | `d.foot(p, c="FFFFFF")` |
| C19 | Words on a busy part of a photo, or crammed words on the thank you page (`auto`) | Both photo pages and section pages | Plain side of the photo, more space |
| C20 | A cover with a panel, a tint or a stock look, or a photo that is not about the subject | Is the subject itself in the photo? | A sharp full photo of it |

## D. How you work

| No. | Never | Do this |
|---|---|---|
| D1 | Judge your own deck | A separate checker with no part in the work. Then the blind test |
| D2 | Trust "clean" and skip the pictures | Open every page, at full size, after every build |
| D3 | Fix a page and not look again | Look at the page, and at each page that uses the same number |
| D4 | Rebuild a finished deck to fix some pages | Swap only those pages (`fix-a-deck.md`) |
| D5 | Drop a topic, a page or a source in silence | Tell the user what is out, and why |
| D6 | Turn a study into a pitch, or rank firms in it | `industry-study.md`. One page at most on what an investor would test |
| D7 | Show options as sample pictures | Real slides with the real title, data, notes and source |
| D8 | Wave a flag away | Show it to the user with the page |
| D9 | Say that all is fixed when some of it is not | List what is open, what was not checked and what the checker has not seen again |
| D10 | Copy the look of the last deck, or carry its facts, names or logos into this one | A new design for each subject. Search the new file for old names |
| D11 | Use a private file, name or logo in a deck for someone else | Ask first |

## When the user finds a new mistake
Fix the page. Look for the same mistake on all other pages. Then tell the user that you can add it to this list as a new line, in general words,
with no names from the deck.
