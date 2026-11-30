---
status: accepted (round 4, grill round 3 Q3); emulation setting decided in round 5 (grill round 4 Q8): no emulation
---
# Redrawn strings are one label with a strike count; only Rebuild emulates the darker ink

The add-in draws 458 strings twice or three times at the same origin, on 104 of 350 charts. It redraws whole blocks of text. Nothing ties this to a label class.

Every loader of the EMF Primitives (`dedupe.py`) keeps the first draw and records `strike_count`. All deck-wide counts are over unique strings.

- **Rebuild** draws one text box per string. It may add a faint glyph outline in the label colour to match the darker ink of the original. It never stacks boxes, because a stacked copy would survive an edit.
- **Generate** never double-strikes, because the redraw is an add-in artefact and not a design rule.

## Amendment (round 5, grill-4 Q8): no emulation, decided by S2 first and ink second

The three overdraw slides were rendered with no emulation (`proto/rebuild/deckD`) and with the chosen 0.1 pt outline at alpha 40% (`proto/rebuild/deckDa40`), in one deck of slides 5, 18 and 70. Both renders date from round 4 (2026-10-04 23:15); 18 is page 2 of each. They were re-scored per label in round 5 (`_q8_overdraw_s2.json`):

| slide | overdrawn S2, none → a40 | overdrawn ink, none → a40 | single-strike S2 (control) |
|---|---|---|---|
| 5 | 23/23 → 23/23 | 0.882 → 1.062 | 36/38 → 36/38 |
| 18 | 4/5 → 5/5 | 0.827 → 1.221 | 19/36 → 19/36 |
| 70 | 13/24 → 11/24 | 0.840 → 1.043 | 21/37 → 21/37 |
| all | **40/52 → 39/52** | under by 12-17% → over by 4-22% | unchanged |

Mechanism: PowerPoint draws any glyph outline at least 1 device pixel wide, so the outline grows the ink box by one pixel (0.45 pt at 160 dpi) on the left and bottom, and on some strings on the right. On 70, four labels whose right edge was at +0.45 pt moved to +0.9 pt and failed. Two labels whose error was on the left moved the other way and passed. The single-strike labels did not change at all, so the effect comes from the outline.

Decision: S2 is the first criterion, and it does not favour emulation (40 vs 39 of 52). Ink overshoots on 18 (1.22). So Rebuild draws **no emulation**: `MK_STRIKE_PT` now defaults to 0 in `rebuild.py`, and the 0.1 pt / 40% outline is an opt-in. Overdrawn strings render 12-17% lighter than the original, which is now a known, accepted difference.
