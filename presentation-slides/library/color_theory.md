# Colour: how to use it on a slide

Read this before you fill a slide, pick a frame style or colour a chart. Colour in a consulting deck is not
decoration. It tells the reader where to look and what a thing means. Most of a good page is white, grey and one
brand colour; a second colour appears only where it carries a meaning.

## 1. The 60-30-10 split
- **60% calm ground:** white or the palest brand tint. Never a mid grey, never a dark field on a content slide.
- **30% the brand colour** and its tints and shades: shapes, titles, the main data.
- **10% one accent** (the brand's accent, often red or orange): only for the one thing the reader must not miss,
  such as a risk, a loss or the recommended option. If everything is accented, nothing is.

## 2. One thing lit
- The item that carries the slide's message gets the full brand colour. Everything else steps back: light grey
  (`B8C2CC`) or a pale tint of the brand colour.
- On a chart: light the bar, line or cell the title talks about (`"highlight": [index]` on a chart slide). The
  other bars go grey. The reader then sees the message before reading a word.
- Test: print the slide in black and white in your head. The lit item must still stand out by darkness alone.

## 3. Colour must mean something, and mean the same thing all through the deck
- Pick a meaning once and keep it: the company is always the brand colour, peers always grey; this year always
  dark, past years lighter; the accent always means risk or loss.
- Red means bad (a loss, a risk, a miss). Never use red for a neutral category or for decoration.
- Do not rely on red against green alone: one reader in twelve cannot tell them apart. Add a label, a sign
  (+/-) or an icon as well.

## 4. Match the colour scheme to the shape of the data
- **Order** (small to large, low to high risk, old to new): one hue, light to dark. Darker means more.
- **Above or below a middle** (growth against decline, ahead of or behind plan): two hues, the brand colour and the
  accent, meeting at a neutral grey in the middle.
- **Separate groups with no order** (regions, channels): different hues of the same lightness, at most four or
  five, taken from the brand's `chart_colors`. More groups than that: group the small ones as "Other", or use one
  colour and label each.

## 5. Contrast and text
- Body text is near-black on white. Grey text only for sources, notes and labels the reader can skip.
- White text only on a dark fill or on a photo under a dark wash. Never white on a pale or middle tint.
- Text on a coloured fill needs strong contrast (at least 4.5 to 1). If in doubt, put the text beside the shape,
  not on it.
- Numbers that matter are dark and large; their labels are smaller and lighter.

## 6. Fills, panels and photos
- Panels and cards are white with a thin outline, or a pale tint at 5 to 10% of the brand colour. No dark boxes on
  a content slide, and no shadows.
- On a frame page with a photo, a dark wash of the brand's darkest colour makes white words readable; let the
  photo carry the colour, keep the type white.
- One accent stripe or rule is enough to tie a page to the brand. Do not repeat it on every element.

## 7. Checks
- Count the colours on the slide, not counting white, grey and black: one brand colour plus one accent is normal;
  three is the most. `tool/balance.py` prints `TOO MANY COLOURS` at four or more strong hues: 116 of 120 real
  consulting and bank pages use three or fewer.
- An ordered colour scale (a heat map from red to green, traffic lights, quartile shading) carries one meaning,
  so a chart slide may show up to five hues; the check allows five there. A scale still needs its key on the page.
- The colours on charts made by presentation-charts are reset to the brand on a chart slide: the lit category in
  the brand colour, the rest grey, named losses in the accent.
