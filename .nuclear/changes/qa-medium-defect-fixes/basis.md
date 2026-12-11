# Basis: fix six medium evidence-gate defects

## Change context

- Slug: qa-medium-defect-fixes
- Related risk record: [`risk.md`](risk.md)
- Owner: FlyFission (maintainer); drafted by an AI agent
- Date: 2026-12-11
- Decision this basis supports: whether these six rule changes make the gate match its documented behavior without breaking accepted records.

## Mission / need

A software-QA pass on 729a2c1 found that the repo's own suite was green while the gate let thin evidence through: prose counted as a declared status, headings counted as a rollback plan, a gap in `ship.md` left the badge green, a closure line in a non-`.md` file skipped CI, a direct compliance claim passed, and `TBD` passed as a raw artifact. `migrate --default` could also record a Standard packet as Quick. The maintainer asked for fixes to the six medium defects.

## Protected outcomes

| Protected outcome | Why it matters | Evidence needed |
|---|---|---|
| A record passes only with a status declared where tools read it | D-1; the badge already used this rule | REQ-001 test |
| Rollback, monitoring and release decision are filled, not headings | D-1; tools/README.md promises the check | REQ-002 test |
| The badge does not show green over a declared gap | D-2; README says the badge shows gaps | REQ-003 test |
| CI, `status` and `badge` agree on which records are closed | D-3 | REQ-004 test |
| Direct compliance claims are caught; negation does not bleed | D-4; claim wording is an authority boundary in AGENTS.md | REQ-005 test |
| A raw-artifact reference is a reference | D-5; CLI reference says strict custody needs raw-artifact references | REQ-006 test |
| `migrate` records the mode the files show | D-6, D-12; the command's help | REQ-007 test |
| Accepted records keep passing | upgrade safety | REQ-008 re-validation |

## Unacceptable outcomes

| Unacceptable outcome | Hazard kind (fault / insufficiency) | Consequence | Prevent / detect / mitigate |
|---|---|---|---|
| A stricter rule fails accepted records | fault | every PR blocked | re-validate all open records (E-003) |
| The vendored validator copy breaks | fault | the challenge scorer falls back to its built-in check | challenge tests in the full suite |
| Sentence-scoped negation flags honest boundary wording | fault | false positives on records and docs | all records validate; existing claim tests pass |

## Assumptions, constraints, and invalidation triggers

| Assumption / constraint | Fact / assumption / unknown | Basis or source | Invalidation trigger | Owner |
|---|---|---|---|---|
| The repo's records are a fair sample of real records | assumption | 87 records over a year of use | a downstream report of a new false failure | maintainer |
| Files in a record restate rather than add open items | assumption | many `ship.md` tables repeat `verification.md` gaps | a record with distinct gaps in two files reads low | maintainer |

## Grounding status

| Statement | Fact / assumption / unknown / source claim / local proof / decision authority | Evidence or source | Decision impact |
|---|---|---|---|
| Each defect reproduces on 729a2c1 | local proof | 13 of 18 new tests fail there; the other 5 are controls | the fix is needed |
| Each defect is fixed here | local proof | E-001 | the fix works |
| No accepted record breaks | local proof | E-003 | safe to merge |

## Interfaces and trust boundaries

- Internal interfaces affected: `count_declared_statuses` moves into `ng_validate.py`; `receipt.py` and `badge.py` import it from there.
- External services/APIs affected: none.
- Data classes affected: none.
- Human approval boundaries: the CI workflow edits are `standard+authority`; the maintainer decides the merge.
- AI/model/tool authority boundaries: the agent drafted the fixes; it has no merge authority.

## Derived requirements or claims

| ID | Requirement / claim | Basis | Design feature or control | Evidence planned |
|---|---|---|---|---|
| REQ-001 | `validate` SHALL fail an evidence file with no status in a Status, Result or Outcome cell or a `Status:` line. | D-1 | `_declares_status` via `count_declared_statuses` | E-001 |
| REQ-002 | `validate` SHALL fail a `ship.md` whose rollback, monitoring or release-decision section has no filled content. | D-1 | `_check_ship_topics` | E-001 |
| REQ-003 | `badge` SHALL count a record's open items as the most any one of its top-level files declares. | D-2 | `_record_open_items` | E-001 |
| REQ-004 | CI, release and scaffolded workflows SHALL treat a record as closed only when a top-level `.md` file carries the closure line. | D-3 | `is_closed` grep on `*.md` | E-001 |
| REQ-005 | The overclaim check SHALL catch the entity form of "compliant with", fold Unicode dashes, and accept a negation only as a whole word in the claim's own sentence. | D-4 | new pattern; `_DASH_TRANSLATION`; `_is_boundary_context` | E-001 |
| REQ-006 | Custody SHALL reject placeholder raw-artifact references. | D-5 | `_is_placeholder_reference` | E-001 |
| REQ-007 | `migrate` SHALL use `--default` only when the files do not show the mode, and SHALL match the mode heading in any case. | D-6, D-12 | `handle_migrate` | E-001 |
| REQ-008 | Every open record in this repo SHALL still validate. | upgrade safety | none | E-003 |

## Design outline

| Section | Covered? | Where it lives |
|---|---|---|
| Overview — what changes and why | yes | `risk.md` |
| Architecture — shape and major parts | yes | one shared status counter in the validator |
| Components and interfaces — boundaries above | yes | `Interfaces and trust boundaries` |
| Data models — shapes, classes, ownership | not applicable | no data model change |
| Error handling — failure paths and responses | yes | each rule adds one validator message |
| Testing strategy — how each claim is checked | yes | [`verification.md`](verification.md) |

## Required links

- Risk record: [`risk.md`](risk.md)
- Verification record: [`verification.md`](verification.md)
- Ship record: [`ship.md`](ship.md)

## Exit criteria

- The builder and reviewer can answer "what must stay true?"
- Every requirement has planned evidence in `verification.md`.

## Source-lineage note

Original Nuclear-grade basis; graded-rigor lineage is mapped in `docs/00-standards-foundation/source-map.md`. No compliance claim is made.
