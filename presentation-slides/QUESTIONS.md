# The interview

Run this before you pick a form, every time a user comes with data and an idea for a slide. Its job is to make
the picture choice right the first time. It is short on purpose: an analyst at the end of a long day will not
answer twenty questions. It is still a real interview: where an answer is vague, say so and offer two sharper
versions, do not just accept it.

## Rules

1. **Have the data first.** No data? Ask for it and stop. Then open every file the user gave. Answer every
   question below yourself where the data answers it, and show that answer as your guess.
2. **The brand.** The default brand is `standard` (navy, Calibri, a plain template). If the user has added
   their own brand folder, ask which one to use. Never take it from the deal, the data or an older chat.
3. **About five questions, six at most, in one message.** Use `AskUserQuestion` where the answer is a choice. Give
   your own guess as the first option, marked "(Recommended)", so the user can tap through. A question tool that
   takes four questions at a time: send the four most open ones first, then the rest.
4. **Never ask what you can count.** How many segments, how many years, whether there are numbers: count them.
5. **Skip the five questions only if the user says so in words** ("skip the questions", "no questions", "just make
   it"). A plain request such as "make a deck from this" is not that. Never skip because it would be faster. When
   skipped, write your assumptions in the brief and tell the user what you
   assumed.
6. **One round only.** No second round unless an answer shows the slide has no data behind it.
7. **One slide at a time.** The interview is for the slide in hand. For the next slide on the same deal, read
   `slide_brief.md` first and ask only what is new.
8. **Write the answers down.** Save `slide_brief.md` in the deal work folder (form below). This is how the brand
   and the deal's words stay the same from slide to slide.

## No question tool? Ask in the reply

If you cannot use `AskUserQuestion`, write the questions in your reply as a numbered list, each with your own guess in brackets so the user can answer "all good". Then stop and wait. Do not build in the same turn.

## The questions for one slide

Ask these, in this order. Drop one only when the user or the data has already answered it.

| # | Ask | Why it changes the slide |
|---|---|---|
| 1 | **Brand** (only if the user has more than one). "Which brand?" | Template, colours and font. Only the user decides. |
| 2 | **The goal.** "What do you want this slide to show or recommend? In one sentence, what should the reader believe after it?" | It becomes the action title and decides the hero object. |
| 3 | **The reader.** "Who will you present this to, and when?" Choice: investment committee / investor teaser / management / internal | A teaser wants one idea and air. An IC page wants the proof on the page. |
| 4 | **The kind of slide, and why.** "What sort of slide do you see: a comparison, a flow, a change over time, a few big numbers, a ranking, something else? Why that one?" Give your own read of the data as the first option. | This is the `--idea` for `pick.py`, the strongest signal. The "why" tells you what the user wants the eye to do. |
| 5 | **Anything in mind.** "Is there a picture, a page you liked, or a must-have or must-not-have for this slide?" | A user who already sees a ring or a stair should get it as one of the five options. |
| 6 | **The hero and the soft numbers.** "If the reader keeps one number, which one? And which of these figures are management's and not checked?" | Every form has one largest object. A soft number must not be the hero. A missing one prints as a gap, never as a guess. |

Things the user may not think of. Ask one of these in place of a question the data already answered:
- **The pushback.** "What is the first objection this reader will raise?" A slide that answers it on the page is stronger.
- **The decision.** "What do you want the reader to do after this slide: approve, ask for more, meet management?"
- **Where it sits.** "Which section of the deck, and what is on the slide before it?" So a form does not repeat.
- **The comparison.** "Against what should this look good: last year, the plan, peers?"

## For a deck: ask once, then go slide by slide

Ask these five (and the brand, if there is more than one). Then plan the titles, get a yes, and build slide 1 only.

1. The one message of the deck, in a sentence.
2. Who reads it and when: IC, teaser, management, internal.
3. What you want the reader to decide or do at the end.
4. Which numbers are soft, estimated or not yet confirmed.
5. Anything the deck must show or must leave out.

## What to do with a thin answer

- **No clear message:** offer two titles written from the data and let the user pick. Do not start drawing.
- **Fewer than three real facts:** say so. A designed form with nothing in it looks empty
  and fake. Offer to fold the point into the slide before it.
- **The idea and the data disagree** (the user wants a flywheel, the data is a list of five things with no
  loop between them): say it once, plainly, show the form that fits the data as option A and the form the user
  asked for as option B. The user decides.

## slide_brief.md

```
# <Deal name>: slide briefs

## Deal words (same on every slide)
Brand: standard | <your brand>   (said by the user, or asked)
Company name as written: ...
Currency and unit: Rs Cr
Period names: FY24, FY25, FY26
Source lines to reuse: ...

## Slide: <short name>
Message: <one sentence, becomes the title>
Reader: IC | teaser | management | internal
What the reader should do next: ...
Shape of the data: <idea words given to pick.py>, and why the user wants it
In the user's mind: <a picture, a must-have, a must-not, or "nothing">
Items: <count and what they are>
Hero: <the one number, step or item>
Numbers: none | few | many
Soft or missing: <list, or "none">
Section: <deck section>
Forms used just before: <ids>
Assumed, not asked: <anything you decided yourself>
Chosen form: <id>   Alternatives shown: <id>, <id>, <id>, <id>
Custom design offered: yes   Idea offered: <one line, or "none named">
User's pick: <A, B, C, D, E or custom, and any change asked for>
```
