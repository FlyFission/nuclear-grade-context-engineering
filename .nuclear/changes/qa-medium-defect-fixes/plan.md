# Plan: fix six medium evidence-gate defects

## Change context

- Slug: qa-medium-defect-fixes
- Related risk record: [`risk.md`](risk.md)
- Related basis record: [`basis.md`](basis.md)
- Owner: FlyFission (maintainer); drafted by an AI agent
- Date: 2026-12-11
- Current lifecycle phase: Review

## Charter and anchor check

- Mission anchor confirmed (objective, success criteria, non-goals) before Plan? yes/no: yes, in `risk.md`.
- Re-checked before Verify? yes/no/not yet: yes; only D-12 was added beyond the six, because it is the same `migrate` check.
- Charter articles in play: evidence before claims; accountability stays with people.

## Build sequence

| # | Task | Reqs | Prereqs | Inputs (`file#section`) + budget | Outputs / artifact | Proof | Stop/done |
|---|---|---|---|---|---|---|---|
| 1 | Share one status counter; validator uses it | REQ-001 | none | `receipt.py#_status_counts` | `ng_validate.py#count_declared_statuses` | REQ-001 tests | done |
| 2 | Filled-section check for ship topics | REQ-002 | none | `templates/standard/ship.md` | `_check_ship_topics` | REQ-002 tests | done |
| 3 | Badge per-record maximum | REQ-003 | step 1 | `badge.py#summarize` | `_record_open_items` | REQ-003 tests | done |
| 4 | Closure rule on top-level `.md` in three workflows | REQ-004 | none | `has_closure_note` | grep on `*.md /dev/null` | REQ-004 tests | done |
| 5 | Claim pattern, dash folding, sentence-scoped negation | REQ-005 | none | `_check_prohibited_claims` | pattern and `_is_boundary_context` | REQ-005 tests | done |
| 6 | Placeholder artifact references | REQ-006 | none | `_check_evidence_custody` | `_is_placeholder_reference` | REQ-006 tests | done |
| 7 | `migrate` inference first, case-insensitive heading | REQ-007 | none | `cli.py#handle_migrate` | inference order | REQ-007 tests | done |
| 8 | Re-validate every open record; full pre-PR suite | REQ-008 | 1-7 | CONTRIBUTING.md | results in `verification.md` | E-002, E-003 | done |

## Affected files and assets

| File / asset | Change expected | Requirements covered | Why it matters | Owner |
|---|---|---|---|---|
| `nuclear_grade/ng_validate.py` | rules | REQ-001, 002, 005, 006 | the gate | maintainer |
| `nuclear_grade/badge.py` | count | REQ-003 | public signal | maintainer |
| `.github/workflows/ci.yml`, `release.yml` | closure grep | REQ-004 | CI gate | maintainer |
| `nuclear_grade/cli.py` | scaffold grep, `migrate` | REQ-004, 007 | downstream CI; record mode | maintainer |
| `tests/test_qa_medium_fixes.py` | new | all | regression | maintainer |

## Non-goals

- The ten low defects from the QA pass, except D-12.
- Semantic judgement: a filled "No rollback plan." still passes, as the CLI reference's structural boundary says.

## Review checkpoints

| Checkpoint | Required before moving on | Status |
|---|---|---|
| Requirements approved | maintainer agreed to fix the six medium defects | pass |
| Tests/evals defined | each requirement maps to tests | pass |
| Build complete | affected files match the plan | pass |
| Verification complete | evidence linked in `verification.md` | pass |
| Release decision ready | residual risks recorded in `ship.md` | pass |

## Rollback approach

- Rollback method: revert the PR's commits.
- State/data reversal notes: regenerate `.nuclear/badge.json` after a revert.
- Feature flag / kill switch: none.
- Owner: maintainer
- Time to restore estimate: minutes.

## Proof commands

```bash
python -m pytest -q tests/test_qa_medium_fixes.py
python -m pytest -q
python -m ruff check .
python tools/ng.py doctor .
python tools/ng.py validate .nuclear/changes/qa-medium-defect-fixes --strict-authority
```

## Required links

- [`risk.md`](risk.md), [`basis.md`](basis.md), [`trace.md`](trace.md), [`verification.md`](verification.md), [`ship.md`](ship.md), [`decision-authority.md`](decision-authority.md)

## Exit criteria

- The work stayed inside the non-goals.
- Proof commands are recorded with results in `verification.md`.

## Source-lineage note

Original Nuclear-grade plan; lineage mapped in `docs/00-standards-foundation/source-map.md`. No compliance claim is made.
