# The final bar

A test for a finished deck. It compares our deck with 5 strong professional decks (consulting and banking) that do a similar job.

"Much better" has no number. We test it this way: a judge ranks all 6 decks on each measure below, without being told which is ours. **We pass only if our deck ranks first on all 8 measures.** One second place is a fail. The result is one verdict: pass or fail. Under it, list the measures we lost.

## The 8 measures

1. **Spacing distribution.** Equal gaps, a clear grid, real white space, nothing crowded, nothing stranded.
2. **Chart cleanliness.** No junk: few labels, light axes, the point visible at once.
3. **Diagram judgement.** Each flowchart, mind map, tree or structure is there because the idea needs it. A diagram that a sentence or table does better counts against us. A place that needed a diagram and has none also counts against us.
4. **No needless boxes or chart shapes.** Every box, panel and shape earns its place. No shape is far bigger than the text inside it.
5. **Bold and italic.** Used with a reason, and the same way on every slide. Numbers have one consistent style.
6. **Font sizes.** Few sizes, a clear order of importance, same role and same size across the deck.
7. **Readability.** A reader gets the point in five seconds, and can read every word on a laptop screen.
8. **Creative structure.** Each slide has a clear, fresh structure built with shapes, icons, native PowerPoint and native charts, and it serves the message. Different from a template, and never decoration.

## How to run it

1. Take 6 slides from each deck that do similar jobs. Hide the file names. Label the decks by random letters. Ours keeps its own template, so the test is only partly blind, and the report must say so.
2. Run `tool/clean_bar.py` on all 6 decks for measured spacing, font and box numbers. Give these to the judge.
3. The judge ranks the 6 decks on each measure, with one line of reasons.
4. A second judge, who has not seen the first ranking, repeats step 3. If the judges differ, take the lower rank for our deck.
5. Report: PASS or FAIL, a table of our rank on each measure, and the top three fixes if we fail.

Never claim a pass that the rankings do not show.
