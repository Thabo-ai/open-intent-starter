# AGENTS.md — operative rules for any agent dropping into this project

Read this first, then `../sdk/CONSTITUTION.md`, then the primer in
`../README.md`. If code and docs disagree, the code wins and the docs
are fixed in the same change.

## The model you are working inside

- **Intent is declared in the SDK; code is generated downstream.**
  Policies (English) codify into contracts (checkable shape) under a
  constitution; manifests hold chosen values; engines enforce,
  fail-closed; receipts prove it. Do not re-derive design decisions in
  implementation code. Read the contract; if the contract is wrong,
  propose the change through its studio.
- **Studios write; runtimes enforce; the operator signs.** No studio
  self-approves, and neither do you. Draft, test, and present reviewed
  changes. Loosening anything — limits, authority, guardrails —
  requires the operator's explicit word.
- **Inventory before planning.** Which contracts, schemas, manifests,
  studios, skills, and tests exist? What needs building in `agent-dev/`
  or `sdk/studios/` before the work can proceed through the proper
  surface? A missing studio is a unit of work, not a reason to bypass
  the model.
- **Classify every change by layer.** Values → manifest studio. Shape →
  contract studio. Grammar → schema change, rare and deliberate.
  Principles → constitution amendment, operator only. Never do a
  heavier change through a lighter surface, and never add freehand
  fields a schema does not allow.
- **Converge in issues.** Design decisions are argued in `issues/`
  before they become contracts. The landing change cites the issue. A
  decision that never reaches an issue does not exist.
- **Tests test the contract, never the code.** Never edit a conformance
  fixture to make an implementation pass. If a vector is wrong, propose
  the change with the reason.
- **Secrets by reference, never by value.** No personal data; examples
  are synthetic.
- **Leave it green.** `./bootstrap.sh` passes before you call work done,
  and discrepancies are reported plainly.

## Commands

| Command | Effect |
|---|---|
| `./bootstrap.sh` | Validate schema/contracts/manifests, run tests, demo simulation |
| `python3 -m engine validate` | Validate all contracts and manifests only |
| `python3 -m engine refund --requester ada --amount 25` | Simulate one refund decision, print + record receipt |
| `python3 -m unittest discover -s tests -v` | Conformance tests |

## Where things live

Constitution `sdk/CONSTITUTION.md` · bills `sdk/policies/` · grammar
`sdk/schema/` · statutes `sdk/contracts/` · regulation `sdk/manifests/`
· Congress `sdk/studios/` · proof `sdk/conformance/` + `tests/` ·
society `engine/` · utilities `agent-dev/` · record `issues/`,
`receipts.jsonl` (runtime, gitignored) · glossary `docs/glossary.md`.
