# Voice rewrite brief, pass 1 (prose only)

You rewrite the reader-facing words in one or more HTML section files of a research report for an investment team. Change the voice and the flow. Keep every fact.

## What you may change
- Text inside `<p>`, `<h2>`, `<h3>`, `<li>`, `.dek`, `.pull`, `.ex-title`, `.ex-sub` text, `.lead-in`, letter and band text.
- Do NOT touch: HTML tags, classes, ids, attributes, `<img>`, the numbers in tables, chart files, `[[key]]` link markers (keep each one exactly and next to the claim it supports), "page N" link markup, and Note: or Source: lines.

## Numbers (hard rule)
Every number, %, currency figure, year, company name, page cite (p.73), basis label (derived, not filed, adjusted, consolidated, FY2025 and so on) and caveat must stay exactly as written. Do not add any new number, fact or claim. Do not drop a caveat. `tools/nums.py` compares every number before and after, and a missing or new number fails your file.

## Voice
Plain and a bit wordy, like a careful analyst writing by hand. Not clever and not tight.
- Digits for numbers. " - " (a spaced hyphen) where a dash would go.
- No em-dashes, no semicolons, no tildes, no contractions, no colons that set up a punchline.
- No "not X, but Y", no hooks, no neat closing lines, no groups of three for rhythm, no social media tone, no rhetorical questions, no words like leverage, delve, crucial, key takeaway or notably.
- No first person and no "we". Write "%" and not "out of 100".
- Explain each sector term once, in a normal sentence. Do not define basic finance terms.
- Exhibit titles (`.ex-title`): one plain sentence that says what the chart shows.

## Consistency (the most important part)
- Each paragraph is about ONE topic. Each sentence follows from the one before it: the same subject, its cause, its result or the next step. Never jump to an unrelated point.
- Do NOT write chains of short dramatic sentences. Join linked facts into normal sentences with "because", "so", "and", "which" or "as". Mix sentence lengths naturally, with most between 15 and 30 words.
- Do NOT write signpost lines that list what a part covers, for example "Part C puts Parts A and B together. It first shows what works and what fails." Replace a signpost with the actual finding in one or two plain sentences, using only facts already in the file.
- Keep one name for one thing all through the report (for example always "head office cost", always "EBITDA margin").
- Bad: "Part C puts Parts A and B together. It first shows what works and what fails. What works keeps the staff line light." Good: "The companies that make money do 1 of 2 things - they keep staff cost low because their customers need less service, or a third party such as an insurer pays a part of the cost."

## Process
1. Read the whole file first so you know its story.
2. Rewrite in place. Keep the file valid HTML.
3. Re-read the result paragraph by paragraph and check the link between every pair of sentences.
4. Reply with only the file names done, and any sentence where you were unsure a fact survived.
Do not render the PDF. Do not touch other files.
