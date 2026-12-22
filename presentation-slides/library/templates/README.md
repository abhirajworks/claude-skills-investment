# Slide design templates

253 whole slide design forms (126 light forms and 127 bank pages), drawn from a study of strong professional consulting and banking decks, redrawn as
editable PowerPoint shapes and made better. They are slide designs, not charts. A chart can sit inside a slide;
it is never the idea of a slide.

**The light forms are blank.** They carry placeholder words only: "Activity one", "Group heading", "XX%",
"Short line on what this row shows". Type over them with the deal's facts.

**The bank pages carry a made-up sample story**, so you can see the page at work. Every name and figure in it is invented. In
`templates.json` they have `"drawn": "page"`, and covers, dividers, contents and closing pages also have `"frame"`. They keep their own
fades, soft shadows, title look and small labels, so the script gate below does not apply to them.

## What is in a folder

- `build.py`: the script that draws the form, plus any helper kits it imports (`qkit.py`, `dkit.py`, `b7a_kit.py`
  in `tool/kits`). `tool/fill.py` builds every slide from it.
- To get a blank `template.pptx` for a form, run `python build.py` inside a copy of its folder.

`templates.json` is the index. It says, for each form, what job it does, when to use it, the form itself and the
slots it needs. **Read it before you pick.**

Two more index files are made by script, never by hand:

- `facets.json`: the list each form draws, how many items it takes, how many figures it shows, the ideas it
  carries. `tool/pick.py` reads it. Rebuild with `python facets.py` in `tool/`.
- `parts.json`: the drawing helpers inside each script, for building new forms. Rebuild with `python parts.py`.

## How to use one

The fast way: `tool/pick.py` to shortlist, `tool/fill.py --show <id>` to see the slots, `tool/fill.py --template
<id> --content content.json --work <folder>` to fill and check. See `SKILL.md`. The manual way:

1. Pick the form by the job of the slide, from `templates.json`. Match the job and the shape of the data.
2. Copy its folder into the deal's work folder. **Never edit the library copy.**
3. Edit the `CONTENT` block at the top of `build.py` and run it. `CONTENT` holds every word; `draw()` holds
   layout only, so you never touch layout to change words.
4. Look at the picture before you use it.
5. Delete the "TEMPLATE TEST" tracker line and put the real source line at the foot.

## Rules

- **Never make a lean version.** Do not cut a slide to a word limit. Keep it full, with its layers.
- **No needless boxes.** Give structure with margins, thin rules, brackets or other shapes instead.
- **Never force a form.** If the deal has no real data for the slots, pick another form. Never invent data.
- **Never invent a number.** Every figure must come from the deal.
- No tildes, no em dashes on a slide.

## The check

Each light form passes a 9 check script gate (`tool/gate.py <id>`): no pictures, nothing off the slide, no text under
11 pt, contrast at least 4.5 to 1 (3 to 1 for large text), enough words, 5 font sizes or fewer plus one display
number, bold under 30%, every shape named for an analyst, and no broken icon groups.
