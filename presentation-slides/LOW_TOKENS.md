# Big jobs with few tokens

Read this before any job with more than 10 slides or forms, any full deck, and any job that copies the design of
pages from a PDF.

## Why

Each step sends the whole chat again. So the cost is about **steps x length of the chat**, not the words written.
One real job of 127 forms had steps that read about 230,000 tokens each. Replayed on paper with a fresh start at
120,000 tokens, the same work cost about 60% less. Long chats are the waste, so keep them short.

## The order of work

1. **Scripts first.** Anything a script can do, a script does. The list is below.
2. **Groups of 10.** Finish 10 slides, write the notes file, then stop that chat or that agent. The next group starts
   fresh and reads only the notes file. Never resume an old agent for a new group.
3. **Tell the user before the first group**: how many groups, how many agents, and that you stop after group 1 for a yes.
   A mistake found after 10 slides is cheap. After 100 it is not.
4. **Agents only on the user's yes.** Default is none, at most 2. An agent does not save tokens by itself. It saves them
   only when it starts fresh and ends early.
5. **One critic, once, at the end** of the job or of a group. Not one critic for each builder, and no rounds until it wins.
   Two rounds of fixes, then show the user what is left.

## What a script does

| Work | Tool |
|---|---|
| First draft of a page from a PDF, with its grid, sizes, colours and fades as text | `tool/trace_page.py` |
| Many slides beside their real pages in one picture, worst first | `tool/pair_sheet.py` |
| Only the slides that changed since the last look | `tool/pair_sheet.py --changed` |
| Overlap, cut text, small text, off colours | `tool/geocheck.py`, `tool/gate.py` |
| Words that do not fit, empty slots | `tool/fill.py` |
| Pictures of a deck | `tool/render_check.py` |

Needs AI: choosing the idea of a slide, covers, art, fades in more than two colours, turning a draft into a form that takes
new data, and the last look. The "like" number of `pair_sheet.py` only sorts the slides. It never says that a slide is good.

## Copying the form of pages in a PDF

```
python tool/trace_page.py report.pdf --pages 3,7-9 --out work/draft.pptx
python tool/pair_sheet.py --ours work/draft.pptx --ref report.pdf --pages 3,7-9 --out work/check
```

1. Read `draft_notes.txt`, then look at the one sheet. Do not open each page on its own.
2. In a test on 16 bank pages, tables, line charts, bars and panels came out as a useful start. Covers did not. Draw those by
   hand from the start.
3. Take the form only. The script swaps the words and empties the photo, logo and icon slots, but some simple icons and firm
   marks still come through as shapes. Look for them, above all in the corners, and delete them.
4. Write the form's `build.py` from the notes and the draft (`NEW_DESIGN.md`). The draft itself is not a form: it does not
   take new data.

## Habits that keep a chat short

- Print the result, not the log: the last lines, or only the faults.
- Never print a whole script, JSON file or index. Search it, or read the lines you need.
- One look is one sheet of slides. Open a single slide at full size only when the sheet shows a fault there.
- Change many files with one script in one step, then build and check in that same step.
- Do not write a new crop, sheet or compare script. The tools above do it.
- Load a skill or a long guide once, and only when this group needs it.

## The notes file

`work/notes.md`, at most 60 lines, written again at the end of each group:

- the job and the bar in 3 lines, with the user's own rules
- done: slide names only
- open faults: one line each, with the file
- next group: names, and the reference page of each
- what was learned: at most 5 lines

At the end, tell the user which groups are done and give the one line that starts the next group in a new chat.
