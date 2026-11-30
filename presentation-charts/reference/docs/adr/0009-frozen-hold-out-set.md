---
status: accepted (round 3, grill round 2 Q10); amended round 4; partly superseded by ADR-0014 (round 5): deckH is now the Validation Set, and "done" is judged on the Test Set
---
# Rebuild quality is reported on a frozen hold-out set that is never tuned on

The text-placement fit was tuned and scored on the same 27 slides (deckA), and its label score fell from 88.2% in-sample to 72.8% on new slides. So 10 slides spread over fonts and types (75, 117, 145, 159, 173, 215, 229, 244, 271, 285; `proto/rebuild/deckH.pptx`) are frozen: no fit, constant or rule may be tuned on them, and each tuning round scores them once. Any number quoted as "Rebuild quality" is the hold-out number, not the deckA number.

## Amendment (round 4, grill-3 Q8): stop rule and the meaning of "Rebuild done"

- **Rebuild done** means element-level thresholds on the frozen hold-out, all at once: S1 0 missing; S2 and S2r ≥ 95% of labels; S3 and S4 ≥ 98%; S5 100%. A slide on which every element passes is reported, but it is not required. The reason: at the 0.75 pt bar (1.67 px at 160 dpi), even with 95% of labels passing, a slide with 35 labels passes every label with a probability of only 0.95^35 ≈ 17%. A slide-level target would need about 99.9% per label, which is finer than the pixel grid lets us measure.
- **Stop rule.** Each tuning round scores the hold-out once. If S2 is below 95%, the round reports the result and stops. It does not tune again in the same round, and it never tunes on the hold-out's own errors. A candidate fix may be chosen only from deckA (in-sample) evidence, and it is scored on the hold-out in the next round.
- Round 4 result: S2 285 / 361 = 78.9%, so it is below the bar. The round reports and stops. The record is `proto/rebuild/deckH_gate.jsonl` (paths under `proto/` mean the session scratchpad `proto` folder, by the user's file rule).

## Amendment (round 5, grill-4 Q6): renamed, and "done" moves to a Test Set

deckH was scored and diagnosed every round, and the round-5 candidate used its diagnosis, so it is a validation set. It is renamed the **Validation Set**, and the clause "each tuning round scores them once ... never tuned on" now means only that no constant is fitted on it. "Rebuild done" is judged on the **Test Set** (47, 35, 11, 49, 86, 58, 27, 97, 148, 133), which is scored once, only when done is claimed (ADR-0014).
