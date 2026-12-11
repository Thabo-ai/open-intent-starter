---
name: manifest-studio
description: Change the chosen values in a manifest — thresholds, roles, budgets — within the bounds its contract allows. Use for tuning. If the shape itself must change, that is the contract studio.
---

# Manifest studio — the drafting office for regulation

Most day-to-day change lives here. A manifest is a contract filled in
with chosen values: this store's refund threshold is $50, that one's is
$200. You tune values; you never quietly amend the statute.

## Shared base procedure

The same six steps as every studio (full text in the contract studio):
**interrogate → classify → preview → confirm → gate → emit.**

Applied to manifests:

1. **Interrogate.** Which value, to what, and why? What behavior should
   change, and what must not?
2. **Classify.** Confirm this is really a value change. Raising a
   threshold within contract bounds is regulation; exceeding the bounds,
   adding a field, or touching a `const` guardrail is not — route those
   to the contract studio or refuse. Classify tightening vs loosening
   by impact: raising an auto-approve threshold loosens (more money
   moves without a human), so the operator approves it.
3. **Preview.** Show old value, new value, and a concrete before/after
   example ("a $120 refund: before, waits for a manager; after,
   automatic").
4. **Confirm.** Explicit operator go for loosening; audited autonomy is
   acceptable only for tightening the constitution permits.
5. **Gate.** Validate the manifest against its contract: required
   values present, types and bounds honored, `const` guardrails
   untouched, no unknown values. Run `python3 -m engine validate`.
6. **Emit.** Bump the manifest version, cite the issue, run the
   conformance tests, and report what changed. Receipts from now on
   stamp the new manifest version — that is the audit trail.

## Which room you are in

Studios adjust both manifests and contracts. This room tunes values
inside the contract's legal ranges — validated, classified, fast. When
a request hits a contract wall (a `const` guardrail, a bound, a missing
field), refuse here and escalate to the contract studio, with the
heavier amendment process and the operator's signing pen. Never do a
heavier change through this lighter room.

## Hard refusals

- A manifest value outside contract bounds.
- Any attempt to set a `const` parameter to something else (for example
  `self_approval: true`). That is a contract amendment and a guardrail
  loosening; it goes to an issue and the operator, never through here.
- Unknown value keys. Regulation cannot invent statute.
