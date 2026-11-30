# Design system: how a section plugs in

Files: `build/style.css` (all classes), `build/render.py` (renderer), `order.json` in the project folder (section order and the running-footer part titles, see `build/order.example.json`).

- Render one section: `REPORT_ROOT=<project> python3 build/render.py --only S04` -> `sections/S04/preview.pdf` and `sections/S04/png/p-N.png` (100 dpi).
- Full report: `REPORT_ROOT=<project> python3 build/render.py` -> `out/<out_name from report.json>`.

## Rules for a body section `sections/<SID>.html`
- Write a body fragment only (no `<html>`, no `<head>`). The renderer wraps it in `<div class="flow">` (a narrow centred 122 mm column) and starts it on a new page.
- Image paths are relative to `sections/`, for example `src="S04/charts/c1.svg"`. Charts come only from `tools/mk.py`.
- Give every anchor target a short `id` (for example `market`, `margins`, `costs`, `peers`, `model`). Keep a list of the ids in the project so links stay consistent.
- Page cross-reference: `page <a class="xref" href="#margins">[[margins]]</a>` -> the real page number. In `--only` mode, keys outside the section print `?`, which is normal.
- Exhibits are numbered by the renderer across the whole report. Write the label as just `Exhibit`. To cite an exhibit number, give the exhibit `id="ex-foo"` and write `[[ex:ex-foo]]`.
- Photos: `{{photo:role}}` inserts `photos/<role>.jpg` if it exists, else nothing (the gradient behind it shows).
- Footers are added automatically. No em-dash and no semicolon in the text (see the voice briefs).
- `.newpage` forces a page break, `.keep` keeps a block together.

## Type
```html
<h2>Section heading in serif</h2>
<h3>Sub heading</h3>
<p><b class="lead-in">Lead-in phrase.</b> Rest of the paragraph in Inter light.</p>
<p class="small">Small grey text.</p>
```

## Exhibit (chart)
```html
<div class="exhibit" id="ex-margins">
  <div class="ex-label">Exhibit</div>
  <div class="ex-title">One plain sentence that says what the chart shows.</div>
  <div class="ex-sub"><b>EBITDA margin</b>, % of revenue, latest filed year</div>
  <img class="ex-chart" src="S02/charts/c1.svg" alt="">
  <div class="ex-note">Note: basis caveat here.</div>
  <div class="ex-source">Source: company filings.</div>
  <div class="ex-brand">{{brand}}</div>
</div>
```

## Exhibit (table, with heatmap cells)
Heat classes `h0` (white) `h1` `h2` (pale) `h3` (light accent) `h4` (accent) `h5` (darkest). `n` = right-aligned number, `hl` = bold, `tr.group` = group row.
```html
<div class="exhibit">
  <div class="ex-label">Exhibit</div>
  <div class="ex-title">Title sentence.</div>
  <div class="ex-sub"><b>Measure</b>, unit</div>
  <table class="t">
    <tr><th>Company</th><th class="n">EBITDA margin</th><th class="n">Staff cost</th></tr>
    <tr class="group"><td colspan="3">Group name</td></tr>
    <tr><td>Company A</td><td class="n h4">31.4</td><td class="n">35 to 40</td></tr>
  </table>
  <div class="ex-source">Source: ...</div>
  <div class="ex-brand">{{brand}}</div>
</div>
```
A plain table without the exhibit block: `<table class="t">...</table>` (same widths). Add `class="t bench"` for a dense 9-column table.

## Pull quote
```html
<div class="pull">Big serif sentence on its own, taken from the text.</div>
```

## Key questions band (only questions the evidence leaves open)
```html
<div class="kq">
  <div class="kq-band">Key questions: <span class="kw">first topic</span>, second topic, third topic</div>
  <div class="kq-panel">
    <h3>3 questions no filed account answers</h3>
    <ol>
      <li><b>Question 1?</b> Why the sources cannot answer it.</li>
      <li><b>Question 2?</b> Fact.</li>
    </ol>
  </div>
</div>
```

## Checklist (check circles, grey cross with `li.no`)
```html
<ul class="check">
  <li><b>A condition the winners meet.</b> Which companies meet it.</li>
  <li class="no"><b>A condition the winners avoid.</b> Which companies fail it.</li>
</ul>
```

## Signpost grid (3 columns)
```html
<div class="signposts">
  <div class="sp"><span class="sp-n">01</span><span class="sp-h">Heading</span><p>Text.</p></div>
  <div class="sp"><span class="sp-n">02</span><span class="sp-h">Heading</span><p>Text.</p></div>
  <div class="sp"><span class="sp-n">03</span><span class="sp-h">Heading</span><p>Text.</p></div>
</div>
```

## Exhibit grid (2 columns of small exhibits, as on the story page)
```html
<div class="exgrid">
  <div class="exhibit">...</div>
  <div class="exhibit">...</div>
</div>
```

## Fixed pages (FRONT, openers, BACK)
A fragment whose first line is `<!-- raw -->` is not wrapped: it lays out its own pages with `.bleed` (full-bleed, no footer), `.cover`, `.opener` (`.giant`, `.part`, `.ctitle`, `.dek`), `.contents-page` + `.toc` + `.photostrip`, `.greypage` (About, no footer) and `.closing`. Body pages inside a raw fragment use `<div class="newpage"><div class="flow">...</div></div>`. Starting markup for each is in `templates/sections/` (`FRONT.html`, `OPENER.html`, `BACK.html`). `{{credits}}` inserts the table from `photos/credits.tsv`, but the client-facing rule in SKILL.md keeps credits out of the deliverable, so leave it out unless the user asks for it.
