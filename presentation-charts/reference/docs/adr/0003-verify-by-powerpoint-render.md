---
status: accepted. The pass thresholds are now set by ADR-0007.
---
# Rebuilds are verified by rendering through PowerPoint and comparing with the gallery PNGs

The gallery PNGs were rendered by PowerPoint at 1600x1200, so rebuilt slides are rendered the same way (PowerPoint COM `Slide.Export`) and compared pixel-wise and structurally against the original. A LibreOffice or python renderer was not used because it would introduce its own text and anti-aliasing differences. Consequence: verification only runs on a Windows machine with PowerPoint and the gallery fonts (Arial, Century Gothic, Calibri, Verdana) installed.
