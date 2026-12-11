# 0001 — Refund approval thresholds and separation of duties

- **Status:** decided
- **Layer:** policy → contract → manifest
- **Classification:** initial codification; guardrail `self_approval`
  fixed by `const` so no manifest can loosen it
- **Operator decision:** signed (starter example)

## Intent, in English

Refunds under $50 are automatic. Anything $50 and over needs a human to
approve, and nobody can approve their own refund.

## Alternatives considered

- **Approve everything by hand.** Safe, but small refunds cost more in
  attention than they can lose in money. Rejected.
- **Threshold in the contract.** Would make every store's tuning a
  contract amendment. Rejected: the threshold is a manifest value,
  bounded by the contract ($0–$1000).
- **Self-approval as a manifest toggle.** Convenient, and exactly how
  guardrails erode. Rejected: fixed `const: false`.

## Chosen trade-off

Speed below $50, a second pair of eyes at and above it, separation of
duties non-negotiable at the regulation level.

## Consequences

`sdk/contracts/refunds.contract.json`,
`sdk/manifests/refunds.manifest.json`,
`sdk/conformance/refunds.vectors.json`, engine enforcement with stamped
receipts.

## Revisit when

Fraud patterns show repeat small refunds, or approval queues measurably
hurt customers. Either is a new bill, argued here first.
