---
status: accepted (round 2). Supersedes the open pass threshold in ADR-0003.
---
# A Rebuild passes on a per-element structural gate, not on a global pixel percentage

The round-1 gate (at most 5% of pixels differ by more than 32) passed a rebuild in which every label was 1 to 2 px off, and it would pass a missing label. The gate is now per element (`check_rebuild.py`): every Primitive must be present with the exact string, hex and pen (S1); label ink edges within 0.75 pt (S2, S2r for rotated labels); rect edges within 0.5 pt, interior colour within 3 per channel, and path IoU of at least 0.95 (S3); pen colour found at each line midpoint (S4). A slide passes only if every element passes. The global pixel difference is reported for information only. A mutation test proves the gate fails on a deleted label, a 2 px label move, a +12 colour change and a 2 px drift, which the old gate all passed. Rendering is still through PowerPoint COM (ADR-0003).

## Consequences
- The gate checks only chart Primitives. Slide furniture (title, subtitle, source box, native extras) is not yet gated (grill round 2, Q9).
- On 2026-10-04, 0 of 27 rebuilt slides pass. The gate is the bar, and the bar is not yet met.
