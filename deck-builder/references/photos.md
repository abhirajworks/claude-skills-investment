# Photos

Needed: the cover, one for each section, and the thank you page. All different. A short deck needs a cover and an end photo. No photo to be had: `references/studio.md`, part 4.

**What a good one is**
- It shows the topic of its section: the machine, the place, the work. Not a handshake, not a stock smile.
- It has a large plain area (sky, wall, dark floor) for the words. Look for that first.
- 3840 pixels or more on the long edge. Never stretched, never made larger, sharp.
- Free to use in a business deck. No brand logo in the photo. No private people that you can recognise.
- Each section gets another kind of picture: far, near, detail, from above.

**Ask one time**
1. Search the free photo sites. Note for each photo: page, photo number, size, licence.
2. Show the user one list or sheet with every photo: which page it is for, name, source, size of the file. Give one spare for each.
   Preview pictures are enough here. Do not download the full files yet.
3. The user says yes once, or swaps some. Then download only those, and write `photos.tsv` beside them (file, source, licence).
4. `scripts/pictures.py photos <folder> sheet.jpg` makes a sheet of the real files. It marks any photo that is too small.
   If a photo has to change later, ask again for that one.

**Company logos** go on the chart rows of the companies that the deck names (`p.logo`). List them in the same question to the user:
company, source page, size. Take each one from the company's own site. A logo too small for its place stays small. Never redraw one.

**On the page**
- The words sit on a calm part of the photo. If a mast, a wave or a bright strip crosses them, move the words or crop the photo.
- Look at the page number too: it keeps its place, so crop the photo until a dark or plain spot lies under it.
- The thank you photo shows the subject of the deck, and the name of the author stands on it.
- The photo fills the page. No box, tint, fade or dark layer on it. The words sit on the plain area, white or near black.
- `build.py` finds the plain corner and tests the contrast. If it stops, change `crop` (0 = keep the top or left, 1 = keep the bottom or
  right), or `place`, or the photo. Never add a box to save a photo.
- No photo credits on slides. They stay in `photos.tsv`.
- Write in `alt` one plain line on what the photo shows.
