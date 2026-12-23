# Claude skills for investment work

Five skills I built for Claude (Claude Code and claude.ai) to speed up the slide, chart and research work behind
investment decisions. Each folder is a self-contained skill: a `SKILL.md` that tells Claude when and how to use
it, plus the scripts and reference files it runs.

| Skill | What it does | Built with |
|---|---|---|
| [`deck-builder`](deck-builder) | Builds, checks and fixes a **whole deck**: story, cover, contents, summary, section pages, content pages, sources and thank you page. It draws each page new by code. It has 13 ready charts and 8 solids ([picture](deck-builder/references/shapes.jpg)), and [63 bans](deck-builder/references/never-again.md): mistakes from real decks that it must look for on every page. A script catches the plain ones, such as a wrong sum, a line through words or a forecast written as a fact. A separate checker looks for the rest. It uses the two skills below for charts and slide designs. | Python (`python-pptx`, `lxml`, `Pillow`, `PyMuPDF`), Markdown instructions, PowerPoint to save the pictures |
| [`presentation-slides`](presentation-slides) | Turns deal data into one investor-ready, fully editable PowerPoint slide at a time, picked from a library of 253 slide design forms (127 of them whole bank pages in the Avendus style), with four alternative designs beside it for comparison. When asked, it builds the full deck in one run: cover, contents, section dividers that state each answer, every designed slide, and a disclaimer, as `.pptx`, PDF and an overview picture. | Python (`python-pptx`, `lxml`, `Pillow`, `PyMuPDF`), Markdown instructions |
| [`presentation-charts`](presentation-charts) | Looks at your data, shows you 5 chart options from its library as one picture, and builds the one you pick as native, editable PowerPoint shapes. The library holds 25 chart types with 290 gallery examples (marimekko, waterfall, bubble, gantt, harvey balls, dashboards and more), 72 chart forms modelled on consulting and bank decks, and 6 valuation charts (football field, premiums paid, peer multiples, sensitivity table), all shown in the [chart library PDF](presentation-charts/reference/chart-library.pdf). An [index](presentation-charts/types/bank_pages.md) lists the 127 Avendus style pages, for when one chart is not enough. When nothing in the library fits, it designs a new chart kind in the same style from the same drawing code. | Python (`python-pptx`, `lxml`, `Pillow`, `PyMuPDF`), PowerShell for PNG previews |
| [`research-report-builder`](research-report-builder) | Builds a long, photo-led A4 research report and a one-pager on any industry: cover, welcome letter, contents, chapter openers, numbered exhibits, live page links and an appendix, written in plain full sentences with a number check after every rewrite. | Python (`pypdf`, `beautifulsoup4`), HTML and CSS, Node with Playwright for the PDF, charts from `presentation-charts` |
| [`research-storm`](research-storm) | Stress-tests a topic through six expert perspectives, maps where they disagree, writes a briefing, then reviews its own conclusions with confidence scores and blind spots. | Markdown instructions |

## How they work

- **Scripts do the drawing, not the model.** Claude picks the form and fills in the content; Python scripts place
  every shape, so layouts are exact and repeatable, and every bar, label and box stays editable in PowerPoint.
- **Checks are built in.** The slide tool flags text that does not fit its box, text under 11 pt, weak colour
  contrast and too much bold before a slide is handed over. The chart tool refuses impossible data, such as
  negative values in a 100 % chart.
- **Brands are swappable.** Slides ship with a neutral `standard` brand (navy, Calibri, plain 16:9 template).
  Add your own by copying `presentation-slides/tool/vendor/presentations/brands/standard`.

## Install

Each skill is also packaged as a ready-to-upload zip in [`downloads/`](downloads) (rebuild them with `python build_downloads.py`, which stops if a skill goes over claude.ai's 200 file limit):

| Skill | Download |
|---|---|
| deck-builder | [`deck-builder.zip`](downloads/deck-builder.zip) |
| presentation-slides | [`presentation-slides.zip`](downloads/presentation-slides.zip) |
| presentation-charts | [`presentation-charts.zip`](downloads/presentation-charts.zip) |
| research-report-builder | [`research-report-builder.zip`](downloads/research-report-builder.zip) |
| research-storm | [`research-storm.zip`](downloads/research-storm.zip) |

Upload a zip as a skill in Claude's settings on claude.ai, or copy the skill folder into `~/.claude/skills/` for
Claude Code. The Python skills need:

```
pip install python-pptx lxml Pillow PyMuPDF
```

PNG previews need PowerPoint (Windows) or LibreOffice.

The report builder also needs `pip install pypdf beautifulsoup4`, Node with `playwright` and Chromium, LibreOffice and
poppler, and the `presentation-charts` skill installed next to it.

The three slide skills work best together: `deck-builder` plans and draws the deck, and takes charts and page designs from the other two.

## Example

```
python presentation-charts/scripts/options_sheet.py g4 g186 f17 v:football_field --out options.png
python presentation-charts/scripts/gen/gallery.py copy 186
python presentation-slides/tool/fill.py --show hub_fan
```

See each skill's `SKILL.md` for the full procedure and input format.

Built by Abhiraj Jamwal.
