# Voice rewrite brief, pass 2 (remove shorthand)

You rewrite the reader-facing words of one or more HTML section files of a research report. The readers are partners and analysts at an investment firm. They know finance well and know NOTHING about this sector.

## The problem this pass fixes
The most common failure is compressed, slogan-like shorthand: private labels that the writer invented and that drop the words a normal person would use. Typical rejected lines look like this:
- "Overview: a building plus staff."
- "The kind of service sets the staff cost, and who pays for the building sets most of the rest."
- "At Company D the rent per site is more than the fee per site."
- "The model the evidence points to is one where the operator does not carry the building."

Plain language means full, natural sentences that a person would say aloud to a colleague, with the subject, the verb and the reason all there. It does NOT mean short or childish.

## The bar
Write normal business English: full sentences of 15 to 30 words, each paragraph develops one point, and a newcomer can follow it. Headings and exhibit titles are full statements, for example "Six business types cover most of the market" or "Only 4 of the 20 companies earn more than their cost of capital".

## How to replace shorthand
Replace each label with what it actually means in the sentence. Typical meanings:
- "a building plus staff" -> the company's two large costs are the staff who serve customers and the buildings it operates from
- "carries the building" / "does not carry the building" -> owns the building and pays its depreciation and interest (or rents it and pays rent) / does not put its own money into the building because a landlord or developer owns it
- "keeps 31.4%" -> has an EBITDA margin of 31.4% (use the measure the file gives)
- "positive after rent" / "negative" -> makes an operating profit (EBITDA) after paying rent / makes a loss
- "the staff line", "a heavy staff line" -> staff cost as a share of revenue is high
- "X, line by line" -> "Where the revenue of X goes"
- "cost shape" -> cost structure, "fill" -> occupancy rises, "the dip" -> the fall in margin when new sites open
- "The model the evidence points to" -> the kind of company that makes a profit in these accounts
- "What works / what fails" -> which kinds of company make a profit and which make a loss
- "At Company D the rent per site is more than the fee per site" -> "Company D pays more in rent for each site in a year (4.2 million) than it earns in fees from that site (3.7 million)" (use the figures already in the file)

Use your judgement for any other label of this kind. Test every sentence: would an analyst who has never read about this sector understand it on the first reading, and would a person say it this way to a partner?

## Keep from pass 1
- One topic per paragraph. Each sentence follows from the one before. No chains of short dramatic sentences. No signpost lines.
- No em-dashes, semicolons, tildes or contractions. " - " for a dash. No "not X, but Y". No hooks, punchlines, rhetorical questions or neat closing lines. No "we" or first person. Digits for numbers. "%" and not "out of 100". No beginner finance definitions. Explain each sector term once.
- The grammar must be correct and complete. Do not drop articles.
- Bold lead-ins (`b.lead-in`): a full plain sentence or a clear phrase, never a cryptic label.
- Section headings (`h2`, `h3`): say plainly what the section is about, for example "Company A, line by line" -> "Where Company A's revenue goes".

## Hard rules
- Change text only. Do NOT touch tags, classes, ids, attributes, `<img>`, `<style>`, table numbers, `[[key]]` markers (keep each next to its claim), xref links, and Note: or Source: lines. Table cells that hold prose may be rewritten, keeping every number.
- Every number, %, currency figure, year, company name, page cite and caveat stays exactly. Add no new number, fact or claim. If the plain version of a label needs a fact that is not in the file, use a neutral plain wording instead of inventing one.
- Run `python3 tools/nums.py <backup_dir> sections <your files>` and fix until LOST and NEW are both "-". If a NEW number is one you copied on purpose from elsewhere in the same file, say so in your report.
- When you refer to a chapter, use its exact title from `order.json`.

## Process
1. Read the whole file. 2. Rewrite every heading, exhibit title, pull quote, lead-in and paragraph that has shorthand or reads unnaturally. 3. Read the result paragraph by paragraph as the newcomer analyst. 4. Run the number check. 5. Report the files done, and any place where you were unsure a fact survived or where you chose a neutral wording. Do not render. Do not touch other files.
