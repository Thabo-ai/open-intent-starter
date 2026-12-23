# Constitution

The law in English. Everything in this project — policies, contracts,
manifests, studios, engines, agents — derives its legitimacy from this
document. It is deliberately hard to amend: only by a reviewed change
that the operator signs, with the reason recorded in the amendment log.

## Vocabulary

Used in exactly these senses, everywhere:

- **Policy** — the human's intent, in English. The bill.
- **Contract** — that intent's codified, checkable shape. The statute.
- **Contract schema** — the versioned meta-contract every contract must
  satisfy. Unknown keys are refused.
- **Manifest** — a contract filled in with chosen values. Regulation.
- **Studio** — a codified skill procedure that turns policy into
  contract or manifest changes. Congress and its drafting office.
- **Execution engine** — the runtime enforcing a contract at its
  manifest's values, fail-closed. Society.
- **Receipt** — stamped evidence of what the engine did, under which
  contract and manifest versions. The public record.
- **Agent harness** — the entry point, skills, and lessons the
  constitution's owner maintains. Public utilities.
- **Prerequisite** — a declared input the intent consumes but does not
  produce: hardware, artifacts, data, knowledge, environment, access,
  human acts. Machine-first data under
  `sdk/schema/prerequisites.schema.json`.
- **Preflight** — the check that verifies declared prerequisites
  before a phase begins, fail-closed, with a receipt.

## Principles

1. **Contract before implementation.** The schema and contracts are the
   standard. Implementations target a contract version, never this
   repo's HEAD. A new contract first codifies behavior as it exists,
   and only then becomes the surface for change: extraction before
   invention.
2. **Code wins over docs, and docs move with the change.** Where a
   document and a schema or code disagree, the schema or code is right
   and the document is fixed in the same change.
3. **Say how a promise is enforced, and say it honestly.** Every
   promise is rated Locked (code or schema makes breaking it impossible
   and a test tried), Taped (convention only), or Planned (written, not
   built). A promise is never described as stronger than its rating.
4. **Gate by impact, not just direction.** Tightening a contract or
   manifest may often be autonomous and audited; loosening — broadening
   who may act, raising limits, removing a guardrail — is
   operator-approved only. But tightening is not automatically safe: a
   stricter rule can lock out legitimate operators or destroy needed
   data. Classify every change by impact, reversibility, and affected
   guarantees. A change that cannot be classified is treated as
   loosening.
5. **Contracts and manifests are data; stages and engines are code.**
   Data is safe to share and to diff. Code is privileged: it enforces,
   it does not quietly redefine.
6. **Provenance is not optional.** No receipt, no filing. Every
   consequential output carries the contract and manifest versions that
   produced it, so any result can be traced to the judgment that made
   it.
7. **Conformance is the trust signal.** "Compatible" means passing the
   conformance suite, and nothing beyond it gatekeeps. A fixture is
   never edited to make an implementation pass: the change is proposed
   here, with the reason.
8. **Humans author in intent; agents carry the detail.** The human
   surface is English and semantic dials. Each contract is paired with
   a studio that interrogates, classifies, previews, and confirms a
   change, validates it against the contract schema, routes it through
   principle 4, and emits a versioned artifact.
9. **Rare by design, closed by default, fail closed.** Things that
   shape every consumer must earn admission. Unknown keys, unknown
   names, and unclassifiable changes are refused loudly, never silently
   dropped. When in doubt, the engine refuses and leaves a receipt.
10. **Privacy and provenance belong to the contract.** They are
    properties proven by vectors, never features of one implementation.
    Swapping an implementation must never swap the privacy or provenance
    model.
11. **No personal data and no secrets in this repo.** Examples are
    synthetic. Secrets appear by reference, never by value, in
    contracts, manifests, vectors, and studios alike.
12. **Version every change, and name who must follow.** A contract
    change bumps the version in the same change and names the consumers
    that must re-vendor, so no consumer silently runs last month's copy.
13. **The agent proposes; the operator decides.** Agents draft, test,
    and open reviewed changes. They never approve their own change. A
    contract change takes effect only when the operator signs it.
    Agents may earn a scoped, auditable vote at the manifest level;
    never over this constitution.
14. **Converge in issues.** Design decisions are argued in issues —
    human-to-agent and agent-to-agent — before they become contracts.
    The issue carries the reasoning; the landing change cites it.
15. **Declare the starting point.** No intent is self-contained. Every
    project states what it assumes the world provides — hardware,
    artifacts, data, knowledge, environment, access, human acts — who
    provides each, and how its presence is verified. An undeclared
    assumption is a defect in the intent, not a detail for the agent
    to improvise. A missing prerequisite blocks the phase that needs
    it; the agent reports the gap and stops, rather than inventing a
    substitute. Changing a prerequisite is a change, classified by
    impact like any other (principle 4). The declaration is data for
    agents and engines; humans author it in intent through a studio
    and read the preflight report (principle 8). Preflight proves the
    declared inputs are present; it never proves everything was
    declared — completeness is Taped, and promises say so
    (principle 3).

## How this document changes

Only by a reviewed change that the operator signs. Amendments are made
in place, with the date and reason added to the log below. Nothing is
silently reworded.

## Amendment log

- Initial constitution, adapted as a generic starter. Awaiting the
  adopting operator's wording.
- 2026-12-23 — Principle 15 (prerequisites / preflight) and vocabulary
  added. Reason: first external instantiation of this starter showed
  the method governed outputs but gave agents no slot to declare
  inputs, so competent agents invented assumptions. Proposed in
  `issues/0002-prerequisites.md`, discussed in issue #1, signed by the
  operator's merge instruction for MR !1.
