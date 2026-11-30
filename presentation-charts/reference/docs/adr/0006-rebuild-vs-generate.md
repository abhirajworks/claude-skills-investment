# ADR-0006: Rebuild mode and Generate mode use different data contracts

Status: accepted, round 2. Answers grill round 1, Q20. Amended round 3 (grill round 2, Q8): Rebuild = Trace Rebuild.

## Context

Gallery labels are not always equal to the values recomputed from geometry:
- 262: French 28% + 73% = 101%.
- Labels use custom formats: "$47.80M", "1,132M", "18 Min. (9%)".
- Some small segments are left unlabelled, for example on 237.

If the builder recomputes labels, a Rebuild cannot match the original exactly.

## Decision

There are two modes, and each has its own data contract.

**Rebuild** reproduces a gallery slide exactly. Its input is `examples/slideNNN.json`, written by `emf_to_spec.py`.
- Every label is a literal string with its own position (baseline origin in Chart Picture points), font, size, bold, italic, underline, colour and angle.
- Every data shape has its exact geometry and fill.
- Every pen has its exact width and dash.
- The builder computes nothing: no totals, no percentages, no CAGR, no sorting, no text-colour rule.
- Label suppression is implicit: an unlabelled segment simply has no label entry.

**Generate** builds a new chart from user data. Its input is `{type, variant, options, data}`, with numbers and format strings.
- The builder computes totals, percentages and CAGR.
- It applies format strings (for example `"${:,.2f}M"`), the per-fill text-colour lookup table, the binned default pens and the default label-suppression rule. The suppression rule: no label when the segment height is less than 1.2 × the label line height.

**Rebuild is the Trace Rebuild** (amended round 3, grill round 2 Q8). `rebuild.py` draws every Primitive of the
Rebuild Spec one for one, in EMF order. It calls no Type Builder code and it proves the render path only (shapes, text
placement, pens, colours). The sentence "both modes call the same Type Builder layout code" is withdrawn: no Type
Builder code runs in a Rebuild, today or later.

Type Builders are proven by the **Generate regression** (blueprint §5.3), not by the Rebuild. The recovered values of
a Rebuild Spec (`value`, `share`, point x/y/size, slice share, vertex y, gantt start/end; `src/recover_values.py`)
plus its Label Roles (`src/label_roles.py`) are fed to the Type Builder in Generate mode. The resulting geometry and
label origins are compared with the spec's own Primitives, using the structural gate tolerances. A spec can feed this
regression only when `validation.generate_ok` is True (271 of 350 charts at round 3).

## Consequences

- SKILL.md step 4 now reads: "In Generate mode, totals, percentages and CAGR are computed by the builder, never typed by Claude. In Rebuild mode, labels are copied literally from the spec."
- `examples/slideNNN.json` stores both `label` (the literal string) and `value` (recovered from geometry).
- (round 3) The words "Rebuild" and "Trace Rebuild" mean the same thing. The glossary keeps **Rebuild** and lists "Trace Rebuild" as its synonym.
- (round 3) The Rebuild needs only `validation.rebuild_ok`. The Generate regression needs `validation.generate_ok`.
