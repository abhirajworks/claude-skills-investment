# Presentation slides

A Claude skill that turns deal data and an idea into one designed, investor-ready PowerPoint slide at a time,
picked from a library of 253 slide design forms, always with four alternative designs beside it.

Give this folder to Claude and ask it to install the skill. To use it, tell Claude: "Make investor slides for
this deal", and share your notes, deck or deal folder.

You get an editable PowerPoint file, a picture of each slide with four alternatives, and a list of numbers to
confirm.

Needs Python 3 with `python-pptx`, `PyMuPDF`, `Pillow` and `lxml`, and PowerPoint or LibreOffice for pictures.

## Brands

The default brand is `standard`: navy and a muted red, Calibri, on a plain 16:9 template. To add your own, copy
`tool/vendor/presentations/brands/standard` to a new folder, put your `template.potx` and colours in it, add a
line for it in `tool/rebrand.py`, and pass `--brand <folder name>` to `tool/fill.py`.
