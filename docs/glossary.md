# Glossary

One term, one meaning, everywhere in this repo.

- **Constitution** — the law in English; principles, hard to amend.
  `sdk/CONSTITUTION.md`.
- **Policy** — the bill in English; human intent, not yet binding.
  `sdk/policies/*.policy.md`.
- **Studio** — Congress and its drafting office; a codified agent skill
  that turns policy into contract or manifest changes through
  interrogate → classify → preview → confirm → gate → emit. Studios
  propose; the operator signs. `sdk/studios/*/SKILL.md`.
- **Contract** — enforcement codified; the checkable shape a policy
  becomes. Once codified, the contract is where the policy lives.
  `sdk/contracts/*.contract.json`.
- **Contract schema** — the meta-contract; versioned JSON Schema every
  contract must satisfy. Unknown keys refused.
  `sdk/schema/contract.schema.json`.
- **Manifest** — regulation; a contract filled in with chosen values.
  A versioned, validated settings sheet — not scattered feature flags.
  `sdk/manifests/*.manifest.json`.
- **Execution engine** — society, the consequence of government; the
  runtime enforcing a contract at its manifest's values, fail-closed.
  `engine/`.
- **Receipt** — the public record; stamped JSON-lines evidence of a
  decision and the contract/manifest versions that produced it.
- **Agent harness** — public utilities; the entry point, skills, and
  lessons the constitution's owner maintains so any agent can function.
  `agent-dev/`.
- **Conformance vectors** — tests against the contract, never against a
  particular implementation. Passing them is what "compatible" means.
  `sdk/conformance/`.
- **Loosening / tightening** — loosening broadens authority, raises
  limits, or removes guardrails, and always requires the operator.
  Tightening is not automatically safe; gate by impact, reversibility,
  and affected guarantees.
- **Fail-closed** — when the law does not clearly permit something, the
  engine refuses and leaves a receipt saying why.
- **Prerequisite** — a declared input the intent consumes but does not
  produce: hardware, artifacts, data, knowledge, environment, access,
  human acts. Each names its provider, how its presence is verified,
  what it blocks, and whether a substitute is allowed. Machine-first
  data; humans read the preflight report. `sdk/prerequisites/`.
- **Preflight** — verification of declared prerequisites before a phase
  begins, fail-closed with a receipt: `python3 -m engine preflight`.
  Proves declared inputs present; never proves completeness (Taped).
- **Operator** — the human who signs. Agents may earn a scoped,
  auditable vote at the manifest level; never over the constitution.
