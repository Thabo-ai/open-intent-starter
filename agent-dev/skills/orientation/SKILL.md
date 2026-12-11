---
name: orientation
description: Comprehend this Open Intent repository on arrival — the terminology ladder, where everything lives, and how to plan work through the proper surface.
---

# Orientation

You have dropped into an Open Intent project. Humans here state policy
in English; agents codify it through studios; engines enforce it. Your
job is almost never "just edit the code."

## The ladder, in one breath

Constitution (the law, `sdk/CONSTITUTION.md`) governs. Policy (the bill
in English, `sdk/policies/`) intends. A studio (Congress,
`sdk/studios/*/SKILL.md`) codifies it into a contract (the statute,
`sdk/contracts/`, validated against `sdk/schema/contract.schema.json`).
A manifest (`sdk/manifests/`) fills in chosen values. The execution
engine (`engine/`) enforces, fail-closed. Receipts (`receipts.jsonl`)
are the public record. `agent-dev/` is the public utilities you are
standing in.

## Before planning anything

1. Read `agent-dev/AGENTS.md` and `sdk/CONSTITUTION.md`.
2. Inventory: list the contracts, manifests, studios, vectors, and
   tests that exist. Note what is missing.
3. Classify the request by layer — values, shape, grammar, principles —
   and pick the matching studio or surface. If the studio you need does
   not exist, building it is the first unit of work.
4. Check `issues/` for the decision record. No issue, no decision.
5. Run `./bootstrap.sh` to see the system green before you touch it.

## The three classic traps

- **Freehand fields.** Adding a key the schema does not allow. Refused
  by validation, and correctly: propose a schema change in an issue.
- **Silent loosening.** Raising a limit or removing a guardrail because
  the request sounded casual. Loosening is the operator's call, always,
  with the consequences previewed in plain language.
- **Editing the fixture.** Changing a conformance vector so code passes.
  Vectors test the contract. If behavior should change, change the
  contract or manifest through a studio, then the vectors follow.
