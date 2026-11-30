---
status: accepted (round 5, grill-4 Q6). Supersedes the "scored once per round / never tuned on" wording of ADR-0009.
---
# deckH is the Validation Set; a separate Test Set is frozen and scored only when "Rebuild done" is claimed

In round 4 the 10 deckH slides were scored and then diagnosed by face and size: Arial 12 lost on 215 and 229, and Arial 8 won on 271 and 285. The round-5 candidate rule ("per-string spc only where deckA shows it winning, **or for a face/size deckA does not have**") came from that diagnosis. A set that is scored and diagnosed every round, and that shapes the next candidate, is a validation set. Calling it a hold-out overstated how independent the round-4 number was.

Decision:
- **Validation Set** = deckH (75, 117, 145, 159, 173, 215, 229, 244, 271, 285). It is scored every tuning round and may be diagnosed per label. No constant is fitted on it, but its results may steer which candidate is tried next. The candidate clause "or that deckA does not have" is withdrawn. A candidate's scope comes from deckA evidence only, and an Arial 8 pt slide is added to deckA instead.
- **Test Set** = 10 slides frozen now, in none of deckA, deckH or the Critic's round-4 blind check: **47, 35, 11, 49, 86, 58, 27, 97, 148, 133**.

| slide | type | font | label pt | rotated labels |
|---|---|---|---|---|
| 47 | bar_mekko | Arial | 8 | no |
| 35 | marimekko | Arial | 9 | yes |
| 11 | stacked_column_100 | Arial | 10 | no |
| 49 | waterfall | Arial | 12 | no |
| 86 | bar_horizontal_stacked | Calibri | 10 | no |
| 58 | bar_mekko | Calibri | 9 | yes |
| 27 | marimekko | Calibri | 11 | no |
| 97 | marimekko | Century Gothic | 11 | no |
| 148 | stacked_column_100 | Century Gothic | 12 | no |
| 133 | marimekko | Verdana | 9 | yes |

  This gives 3 Calibri, 1 Verdana, 3 with rotated labels, sizes 8 to 12, and 4 font families.
- The Test Set is scored **once**, and only in the round that claims "Rebuild done". The report gives the pass shares per element (S1 to S5, S2r, S2w) and nothing per label. If it fails, a new Test Set is frozen before the next claim, and the old one becomes part of the Validation Set.
- "Rebuild done" (ADR-0009 amendment) is judged on the Test Set. The Validation Set must meet the same thresholds first.

Consequence: the round-4 deckH result (S2 285/361 = 78.9%) is a validation number. No test number exists yet, and none will exist until a "done" claim.
