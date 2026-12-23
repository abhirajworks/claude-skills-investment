# Numbers and callouts: guide the reader

A number alone says nothing. "Sales were 30 million" makes the reader ask "is that good?". Answer it on the page.

## Context for every key number
Give two comparisons, both from sources:
1. **With the past**: the last quarter, the same quarter a year ago, or the start of the period.
2. **With others**: the industry, the closest rivals, or a known standard.

Write it in one plain sentence near the number:
- "Sales were 30 million, up 5% on the last quarter and 12% on a year ago."
- "We grow 10% a year. The industry grows 5%, so that is twice as fast."

Rules:
- Never invent a comparison. If you looked and found none, write `none found` in the `facts` list, say so in the notes, and tell
  the user at hand over.
- Compare like with like: same period, same currency, same meaning, same count. If they differ a little, say so.
- Say which way is good. "92 days to be paid, against 60 for rivals, so cash is tied up for a month longer."
- Check each sum yourself in code. "Twice" must be true: 12 against 6, not 9 against 5.
- One name for one thing in the whole deck. Do not mix "sales" and "revenue".

## Callouts: say why it moved
A chart shows **what** happened. A callout says **why**, right beside the point.

Example. Customers by quarter are 440, 510, 580 and 990. The reader asks "what happened in Q4?" The callout beside the Q4 column
says: **"New referral programme started in September."** Now the chart tells a story.

Rules:
- 1 to 3 callouts for each chart. Put them on the jump, the fall, the turning point or the gap. Not on every bar.
- Each gives a reason, not the number again. "Sales rose 12%" beside a bar that shows 12% is not a callout.
- Each reason needs a source. Write it in `reason`. If the source does not say why, do not guess: say "the source gives no reason".
- Two things at the same time are not proof that one caused the other. Write "came as", not "because", when that is all you know.
- One short sentence, near its point, with a thin line to it. It never covers a bar, a line or a label.

In the plan, a chart slide has: `"callouts": [{"text": "...", "at": [left, top], "w": width, "to": [x, y], "reason": "source"}]`, in
inches from the top left of the page. Build the part once, look at the picture, then set the positions. In a column form, `bar_colors` such as `{"3": "B8912F"}` lights the fourth column (in the plain look this gold turns navy). If the chart form draws
its own callouts (many do: look for "callouts", "steps" or "ref_line" in its example), write `"callouts_in_form": "..."` and name them.

## Side notes beside a chart
The notes beside a chart open with one big number, then one plain sentence. Two or three notes at most. Each adds something that the
chart does not show.
