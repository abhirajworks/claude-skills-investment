# Research report builder kit

The scripts and rules behind the `research-report-builder` skill. It builds a long A4 research report and a one-pager on any topic. Charts are drawn by the sibling `presentation-charts` skill.

## What is in the kit
| Folder | What it holds |
|---|---|
| `build/render.py` | Renders the report. It takes HTML sections and builds one PDF with photo covers and openers, numbered exhibits, live "page N" links and running footers. Run it with `REPORT_ROOT=<project> python3 render.py` for the whole report, or add `--only S04` to render one section. It reads `report.json` (`short_title`, `out_name`) and `order.json` from the project folder. |
| `build/style.css` | The design system: cover, welcome letter, contents, chapter openers with giant faded words, narrow text column, exhibits, heatmap tables, pull quotes, Key questions band, checklists, signpost grid, About page and gradient closing page. Copy it into the project folder and change the palette there. |
| `build/DESIGN_SYSTEM.md` | How a section plugs in, with the HTML for every block. Read it before writing a section. |
| `build/order.example.json` | The order of sections, and the chapter name used in the running footer of each section. |
| `palettes/palettes.css` | 6 colour schemes, all with the same 5 colour roles. |
| `fonts/static/` | Inter and Source Serif 4 as static woff2 files (SIL Open Font License, see `fonts/OFL-*.txt`). Chromium embeds variable fonts as Type 3 fonts, which vanish in some PDF viewers. These static files embed properly. |
| `tools/mk.py` | Builds every chart with the presentation-charts scripts, then fixes label alignment, crops the chart and exports an SVG. Run it as `python3 mk.py specs.json outdir`. |
| `tools/fixalign.py` | Right-aligns category names and tick labels, and adds small insets for LibreOffice. `mk.py` calls it. |
| `tools/pdf.js` | Playwright HTML to PDF. |
| `tools/photo.py` | Wikimedia Commons search, info and get. It refuses non-free licences and logs credits in `credits.tsv`. The Commons API often answers 429, so this tool reads the HTML pages. |
| `tools/pexels.py` | Gets a Pexels photo by id and logs its credit. |
| `tools/nums.py` | Compares every number in each section with a backup before a rewrite. Any lost or new number fails the check. |
| `tools/blind.py` | Blind A/B check: it shows a critic two page images without saying which is the new one. |
| `briefs/` | Two voice briefs: pass 1 fixes flow and consistency, pass 2 removes shorthand. |
| `onepager/onepager_template.html` | One A4 summary page: photo band, the answer, 4 numbers, 2 exhibits, 4 findings and a Key questions box. |
| `templates/sections/` | Starting markup for the cover and front matter, a chapter opener and the back matter. |
| `templates/chart_specs_example.json` | The chart spec format for `tools/mk.py`, with made-up data. |

## Checks before any delivery
1. Run `pdffonts out.pdf | grep -c "Type 3"`. The result must be 0.
2. Render all pages at 40 dpi into contact sheets and look at every sheet. Check for headings cut away from their text, a page that holds only 2 lines, unreadable cover text and empty half pages.
3. Look at every chart PNG at 150 dpi. No text may sit on other text, and no label may touch a bar or be cut off.
4. Run `pdftotext out.pdf - | grep -c "\[\["`. The result must be 0, which means every link resolved.
5. Run the number check after every text rewrite.
6. Run the banned pattern scan: no em-dash, semicolon, tilde, "not X, but Y" or "out of 100".

## Network
For photos, the hosts `commons.wikimedia.org`, `upload.wikimedia.org` and `images.pexels.com` must be reachable.
