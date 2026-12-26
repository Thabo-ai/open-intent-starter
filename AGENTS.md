# AGENTS.md — for Claude / AI coding agents dropping into this repo

Read this first. This repository is the **vanilla Open Intent SDK
starter**: the template for a development culture where intent is
declared, codified, and enforced — and where agents do the building
inside that structure, not around it.

## Read order

1. `README.md` — what Open Intent is beyond this starter, status and
   evidence, limitations, and the government mental model. This repo is
   the vanilla starter/reference instantiation; refunds are the worked
   example, not the methodology.
2. `sdk/CONSTITUTION.md` — the law in English; everything else
   derives legitimacy from it.
3. `sdk/policies/` — bills in English: human intent, not yet binding.
4. `sdk/contracts/` + `sdk/manifests/` against
   `sdk/schema/contract.schema.json` — statutes and regulation;
   unknown keys are refused.
5. `agent-dev/AGENTS.md` + `agent-dev/skills/orientation/SKILL.md` —
   operative rules and orientation for the harness you are driving.
6. `sdk/studios/` — Congress: the codified skills that turn policy
   into contract/manifest changes.

## House rules

- **Studios write; runtimes enforce; the operator signs.** Never edit
  a contract or manifest freehand. Classify the change first: values
  → manifest studio; shape → contract studio; grammar → schema,
  rare and deliberate; principles → constitution amendment, operator
  only.
- **Know which room you are in.** Manifest tuning stays inside the
  contract's legal ranges. When a request hits a contract wall
  (e.g. `self_approval: const false`), refuse and escalate to the
  contract studio — never a heavier change through a lighter room.
- **Agent proposes; operator decides.** No self-approval. Loosening
  anything requires the operator's explicit word.
- **Converge in issues.** Design decisions are argued in `issues/`
  before they become contracts; the landing change cites the issue.
- **Tests test the contract, never the code.** Never edit a
  conformance fixture to make an implementation pass.
- **Receipts or it didn't happen.** Enforcement leaves stamped
  evidence: what happened, under which contract and manifest versions.
- **Fail-closed.** When in doubt, refuse and report; never guess a
  permission into existence.
- **Secrets by reference, never by value.** No personal data;
  examples are synthetic.
- **Leave it green.** `./bootstrap.sh` passes before you call work
  done, and discrepancies are reported plainly.
