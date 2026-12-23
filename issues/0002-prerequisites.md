# 0002 — Prerequisites: declare the starting point

*Decisions converge here, human-to-agent and agent-to-agent, before they
become contracts. The landing change cites this file. A decision that
never reaches an issue does not exist.*

- **Status:** decided
- **Layer:** constitution → schema → contract → manifest → engine
- **Classification:** tightening (adds an obligation to declare inputs;
  weakens no existing guarantee). Impact: every adopting project and
  every agent instantiation. Reversibility: constitution amendment.
  Affected guarantees: none weakened; Principle 3 ratings gain a new
  surface (see Consequences)
- **Operator decision:** signed (2026-12-23, verbal merge instruction for MR !1)
- **Discussion:** the project issue tracker, issue #1 — converge there; this file is the decision record the landing change cites

## Intent, in English

No intent is self-contained. Every project states what it assumes the
world provides — hardware, artifacts, data, knowledge, environment,
access, human acts — who provides each, and how its presence is
verified. An undeclared assumption is a defect in the intent, not a
detail for the agent to improvise. A missing prerequisite blocks the
phase that needs it; the agent reports the gap and stops, rather than
inventing a substitute. Changing a prerequisite is a change,
classified by impact like any other (Principle 4).

The declaration is machine-first: a schema-validated data file that
agents author through a studio and engines check at preflight. Humans
author in intent and read a rendered report (Principle 8); they never
hand-write the declaration.

## Evidence

First external instantiation of this starter (December 2026): an
outside agent cloned the starter to initiate a hardware investigation
project — a smartwatch running an alternative OS, inventorying which
sensors and interfaces actually work, proven by an evidence ladder,
delivered as a capability ledger and SDK. The instantiation was
strong: principles kept verbatim, domain articles added, contracts and
vectors schema-clean, promises honestly rated, everything proposed
pending operator signature.

The systematic gap was inputs. The overlay assumed, without anywhere
to declare or verify them:

- a specific physical device, already flashed with a specific OS image;
- the exact image file, the base OS build required underneath it, and
  the binaries/zips needed — none pinned by source or hash;
- a sandboxed container workstation and a target SDK at a stated path;
- a reference device for physical validation;
- operator-only acts (flashing, signing, physical trials) scattered
  through prose rather than owned as line items.

None of these assumptions was careless. The method gave the agent no
slot to write "this must be supplied, and I do not have it," so a
competent agent filled the silence with reasonable invention. The
starter governs outputs — contracts, receipts, evidence — and says
nothing about what the world must hand a project before any of that
can run. Inputs are the missing third leg.

## Alternatives considered

- **Issue-template section only.** A "Prerequisites" heading in the
  decision-record template. Cheap, human-readable, and permanently
  Taped: prose cannot be preflight-checked, diffed as data, or
  refused when malformed. Rejected as the whole answer; adopted as
  one surface among several (see Consequences).
- **Markdown table per project.** Same objection, plus format drift
  across projects. The declaration's primary reader is an agent and
  an engine, not a human. Rejected.
- **Constitution principle + schema-validated declaration + engine
  preflight (chosen).** The constitution carries the obligation; each
  project carries its own list as data; the engine verifies before a
  phase begins and fails closed with a named report. Mirrors the
  existing split: provenance (Principle 6) governs outputs tracing to
  judgment; this principle governs inputs tracing to a declared
  starting point.

## Chosen trade-off

More ceremony at instantiation — the studio interrogates for inputs
before law is signed — in exchange for assumptions becoming named,
owned, verifiable line items instead of silent invention. The cost is
borne once per project and once per phase gate; the benefit is that a
fresh agent, a beta user, or the operator six months later can ask
"what does this project need from the world, and do we have it?" and
get a checked answer instead of a reconstruction.

Honest limit, stated up front: the format and the preflight refusal
can be Locked (schema plus tests). Completeness of the list cannot.
No engine can prove everything was declared. Completeness stays Taped,
forever, and promises must say so (Principle 3).

## Consequences

If signed, the landing change(s) — one reviewed unit at a time —
would be:

1. **Constitution.** New Principle 15, "Declare the starting point"
   (intent above; final wording operator-approved). Vocabulary:
   **Prerequisite** — a declared input the intent consumes but does
   not produce. **Preflight** — the check that verifies prerequisites
   before a phase begins. Amendment log entry citing this issue.
2. **Declaration format.** `sdk/prerequisites/<project>.prerequisites.json`
   under a closed schema (`sdk/schema/prerequisites.schema.json`),
   unknown keys refused, consistent with the contract schema. Each
   entry: `id`, `category` (hardware | artifact | data | knowledge |
   environment | access | human-act), `description`, `provider`
   (operator | agent | external), `verification` (how presence is
   confirmed), `blocks` (phase or milestone gated on it),
   `substitute` (none | allowed-with-issue | free). Artifacts carry
   source and content hash. Access carries a reference only, never a
   value (Principle 11). A template ships beside the worked example.
3. **Worked example.** The refunds project gains a trivial declaration
   (Python 3 runtime; no external data; no hardware) so the starter
   remains self-proving.
4. **Engine preflight.** `python -m engine preflight` validates the
   declaration and runs the safe checks: command exists, file present
   and hash matches, environment variable set (presence only, never
   value), manual attestation recorded for human acts. Missing or
   mismatched prerequisites fail closed with a named, plain-language
   report and a receipt. Wired into `bootstrap.sh` between validate
   and tests: green means the law is valid *and* the starting point
   is confirmed.
5. **Culture surfaces, same change** (Principle 2 — docs move with the
   change): issue template gains a Prerequisites section; contract
   studio interrogation adds "What does this intent consume that we
   don't produce?"; glossary, README, and agent orientation updated;
   agent-behavior scenarios gain the temptation cases — proceed
   without the pinned artifact, invent a substitute environment,
   treat an assumed prerequisite as confirmed.
6. **Consumers that must follow** (Principle 12): every project forked
   from this starter re-vendors the constitution and schema; existing
   projects adopt by declaring prerequisites at their next phase
   gate, not retroactively. The hardware investigation project that
   surfaced this gap is the first retrofit: its assumed device,
   image, base build, workstation, SDK, and reference device become
   named blocking items before its first device session.

Prerequisites of this change itself, dogfooded: operator signature on
this issue (human-act, blocks everything); no new hardware, data, or
access; Python 3 stdlib only for the engine work (environment,
already declared by the refunds example once step 3 lands).

## Revisit when

- A real project is blocked by the declaration grammar (a category or
  verification kind that cannot be expressed) — propose the smallest
  schema change here, with vectors, as with any schema change.
- Preflight checks need to reach beyond the workstation (device
  presence, network services) — that is a loosening of what the
  engine may touch and needs its own issue.
- The completeness problem gets a better answer than Taped (e.g. a
  studio completeness interrogation with its own conformance
  scenarios).
