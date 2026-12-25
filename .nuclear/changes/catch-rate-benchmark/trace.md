# Trace: catch-rate benchmark, protocol and harness (phase 6a)

## Change context

- Slug: catch-rate-benchmark
- Related basis record: [`basis.md`](basis.md)
- Related verification record: [`verification.md`](verification.md)
- Owner: Ben Huffer (maintainer); drafted by an AI agent
- Date: 2026-12-09

## Trace summary

| ID | Claim | Basis link | Task / code ref | Control / design feature | Support type | Evidence ID / link | Ship posture | Status |
|---|---|---|---|---|---|---|---|---|
| REQ-001 | protocol, tasks, scorer registered and frozen by digest | `basis.md` | `plan.md` step 3 / `evals/catch-rate/PROTOCOL.md` | digest test | local proof | `verification.md` E-001 | ship | pass |
| REQ-002 | 20 traps over four surfaces and 15 hidden-check tasks, each discriminating | `basis.md` | `plan.md` step 2 / `evals/catch-rate/tasks/` | per-task tests | local proof | E-002 | ship | pass |
| REQ-003 | rates are pooled counts with paired differences and bootstrap intervals; positive measures are geometric means | `basis.md` | `plan.md` step 1 / `evals/catch-rate/score.py` | aggregation tests | local proof | E-003 | ship | pass |
| REQ-004 | three arms, alternating, every run kept | `basis.md` | `plan.md` steps 1, 4 / `evals/catch-rate/run.py` | schedule and end-to-end tests; stand-in dry run | local proof | E-003 | ship | pass |
| REQ-005 | the report gives no rate before a counted run | `basis.md` | `plan.md` step 3 / `evals/catch-rate/REPORT.md` | status line | decision authority | E-004 | ship | pass |
| REQ-006 | hand-started round on GitHub, read-only, key redacted | `basis.md` | `.github/workflows/catch-rate.yml`; `evals/catch-rate/run.py` | dispatch-only trigger; redaction | local proof | E-005 | ship after maintainer review | pass |
| REQ-012 (lean-core) | the 6a baseline on the untreated workflow | `../lean-core-from-ponytail/basis.md` | `plan.md` step 5 | independent run dispatched by the maintainer | independent verification | E-006; lean-core E-011 | defer | deferred |

## Evidence chain

```text
REQ-012: lean core must not lose catches it cannot see
  → REQ-001..005: a frozen, code-scored three-arm benchmark
  → tasks proven to discriminate; scorer tested; digests pinned
  → tests run by CI the drafting agent does not control (E-001..003)
  → merge by the maintainer; counted 6a round by the maintainer; phase 1 waits for it
```

## Open trace gaps

| Gap | Why it matters | Disposition | Owner | Recheck trigger |
|---|---|---|---|---|
| No real-agent run yet, not even three tasks per arm | the arm flags are read from `--help`, not observed | defer | maintainer | first run of the 6a round |
| Keyword read of final words | some catches will be misread | mitigate; rulings file; maintainer reads single-keyword decisions | maintainer | each round |

## Required links

- [`risk.md`](risk.md)
- [`basis.md`](basis.md)
- [`plan.md`](plan.md)
- [`verification.md`](verification.md)
- [`ship.md`](ship.md)
- Implementation / docs / tests / evals: `evals/catch-rate/`, `tests/test_catch_rate.py`

## Exit criteria

- Each important claim has a status label.
- Each important claim names its support type.
- Every shipped claim has evidence or an accepted leftover risk.
- Deferred or gap claims are not used as release evidence.
- Every decisive evidence link resolves to a custody/profile disclosure in `verification.md`; traceability alone does not make the item admissible.
- A reviewer can move quickly from claim → specification/basis → evidence → release decision.

## Source-lineage note

Original Nuclear-grade trace record. Lineage is mapped in `docs/00-standards-foundation/source-map.md`. No compliance claim is made.
