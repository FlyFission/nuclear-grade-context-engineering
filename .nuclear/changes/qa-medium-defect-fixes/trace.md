# Trace: fix six medium evidence-gate defects

## Change context

- Slug: qa-medium-defect-fixes
- Related basis record: [`basis.md`](basis.md)
- Related verification record: [`verification.md`](verification.md)
- Owner: FlyFission (maintainer); drafted by an AI agent
- Date: 2026-12-11

## Trace summary

| ID | Claim | Basis link | Task / code ref | Control / design feature | Support type | Evidence ID / link | Ship posture | Status |
|---|---|---|---|---|---|---|---|---|
| REQ-001 | status declared where tools read it | `basis.md` | `plan.md` step 1 | shared counter | local proof | `verification.md` E-001 | ship | pass |
| REQ-002 | ship topics filled | `basis.md` | `plan.md` step 2 | `_check_ship_topics` | local proof | `verification.md` E-001 | ship with residual risk | pass |
| REQ-003 | badge over a declared gap is not green | `basis.md` | `plan.md` step 3 | per-record maximum | local proof | `verification.md` E-001 | ship | pass |
| REQ-004 | one closure rule | `basis.md` | `plan.md` step 4 | top-level `.md` grep | local proof | `verification.md` E-001 | ship | pass |
| REQ-005 | claims caught; negation scoped | `basis.md` | `plan.md` step 5 | pattern and sentence scope | local proof | `verification.md` E-001 | ship with residual risk | pass |
| REQ-006 | placeholder artifacts rejected | `basis.md` | `plan.md` step 6 | placeholder set | local proof | `verification.md` E-001 | ship | pass |
| REQ-007 | `migrate` keeps the shown mode | `basis.md` | `plan.md` step 7 | inference first | local proof | `verification.md` E-001 | ship | pass |
| REQ-008 | accepted records still pass | `basis.md` | `plan.md` step 8 | none | local proof | `verification.md` E-003 | ship | pass |

## Evidence chain

```text
QA pass on 729a2c1 (D-1..D-6, D-12; repros reproduced by triager and inspector)
  -> REQ-001..008 (basis)
  -> validator, badge, workflow and migrate changes (design)
  -> tests/test_qa_medium_fixes.py red on 729a2c1, green here; full suite; all records (verification)
  -> agent-generated evidence, re-run by CI; maintainer review and merge (custody, authority)
```

## Open trace gaps

| Gap | Why it matters | Disposition | Owner | Recheck trigger |
|---|---|---|---|---|
| Downstream records are untested | they may fail on upgrade | changelog names each rule; carry to `ship.md` | maintainer | first downstream report |

## Required links

- [`basis.md`](basis.md), [`verification.md`](verification.md), [`ship.md`](ship.md)

## Exit criteria

- Every requirement traces to code and evidence with a status.

## Source-lineage note

Original Nuclear-grade trace; lineage mapped in `docs/00-standards-foundation/source-map.md`. No compliance claim is made.
