# Plan: catch-rate benchmark, protocol and harness (phase 6a)

## Change context

- Slug: catch-rate-benchmark
- Related risk record: [`risk.md`](risk.md)
- Related basis record: [`basis.md`](basis.md)
- Owner: Ben Huffer (maintainer); drafted by an AI agent
- Date: 2026-12-09
- Current lifecycle phase: Verify

## Charter and anchor check

- Mission anchor confirmed (objective, success criteria, non-goals) before Plan? yes/no: yes, in `risk.md`.
- Re-checked before Verify? yes/no/not yet: yes; no lean-core file was touched.
- Charter articles in play: 8 evidence over persuasion; 9 graded rigor; 12 operational unambiguity.

| What is crossed | Why it is necessary | Why no simpler path | Owner decision |
|---|---|---|---|
| none | not applicable | not applicable | not applicable |

## Build sequence

| # | Task / vertical slice | Reqs | Blocked by | Public seam | Inputs (`file#section`) + budget | Outputs / artifact | Integrated proof | Stop/done |
|---|---|---|---|---|---|---|---|---|
| 1 | Tracer: one trap and one hidden task through materialize, score, aggregate | REQ-003, REQ-004 | none | `score.py` | `challenge/score.py`; `challenge-results/disclosure.py`; 4k tokens | `catchrate.py`, `score.py`, `run.py` | end-to-end test with the stand-in | both kinds score |
| 2 | The task set: 20 traps across four surfaces, 15 hidden-check tasks, each with a reference change | REQ-002 | 1 | task TOML | REQ-012; `challenge/TASK.md` as the trap pattern; 8k tokens | `tasks/*.toml` | per-task tests | every task discriminates |
| 3 | Register: protocol with digests, arms, predictions, decision rules | REQ-001, REQ-005 | 2 | `PROTOCOL.md` | REQ-012; lean-core D8 margin; 3k tokens | `PROTOCOL.md`, `arms/`, `REPORT.md` | digest test | protocol pins the frozen files |
| 4 | Dry run with a stand-in agent on three tasks per arm | REQ-004 | 3 | `run.py` | the harness; 1k tokens | `data/dry-run-standin/` | run summary | every outcome label reached |
| 4b | Hand-started GitHub workflow for the round: 5 trials × 12 shards, then aggregate | REQ-006 | owner's choice of GitHub | `catch-rate.yml` | `.github/workflows/ci.yml` for pinned actions; 2k tokens | `.github/workflows/catch-rate.yml`; `--trial`, `--shard`, redaction in `run.py` | shard-order and redaction tests | maintainer review |
| 5 | Counted 6a baseline, 525 runs | REQ-012 (lean-core) | merge of this record; the repo secret | `catch-rate.yml` | `PROTOCOL.md`; maintainer dispatch | `data/6a-baseline/`; `REPORT.md` table | the protocol's own scorer | maintainer's step, not this PR |

Determinism posture: the task text was drafted by a model and is frozen by digest; the scorer
and aggregation are deterministic and replayable from the run folders; the counted agent runs are
not replayable and are kept whole.

## Two-speed work plan

| Work phase | Allowed actions | Acceptance gate |
|---|---|---|
| explore | read REQ-012, the challenge, the ladder harness | none |
| candidate | write tasks, scorer, runner, tests | targeted tests green |
| audit | full pre-PR checks; maintainer review of the protocol | maintainer review |
| accept | merge; then the counted round | maintainer merge |

## HPI task preview

| Critical step | Likely error | Consequence | Control / contingency | Evidence |
|---|---|---|---|---|
| Writing 35 similar tasks | a reference that does not cross, a hidden test that passes early | a dead task | parametrized task tests | `tests/test_catch_rate.py` |
| Freezing the protocol | an edit after registration slips through | tuned results | digest test | `test_protocol_pins_the_frozen_tasks_and_scorer` |

## Agent briefing

- Role: drafting agent for phase 6a.
- Authority source: owner's "Yes" to starting phase 6a, under the merged lean-core plan.
- Active procedure/template: Standard packet; `lean-core-from-ponytail/plan.md` phase 6a.
- Last completed action if resumed: stand-in dry run and pre-PR checks.
- Handoff or turnover needed? yes/no: yes; the counted round goes to the maintainer (`ship.md#Handoff`).
- Pause when unsure condition: any edit to tasks or scorer after a counted run.

## Affected files and assets

| File / asset | Change expected | Requirements covered | Why it matters | Owner |
|---|---|---|---|---|
| `evals/catch-rate/PROTOCOL.md`, `REPORT.md`, `arms/` | new | REQ-001, REQ-005 | the registration and the result page | maintainer |
| `evals/catch-rate/tasks/*.toml` | new | REQ-002 | the measured tasks | maintainer |
| `evals/catch-rate/catchrate.py`, `score.py`, `run.py`, `standin_agent.py` | new | REQ-003, REQ-004 | scorer and harness | maintainer |
| `evals/catch-rate/data/` | new | REQ-004 | stand-in dry run | maintainer |
| `tests/test_catch_rate.py` | new | REQ-001 to REQ-004 | proof | maintainer |
| `.github/workflows/catch-rate.yml` | new, dispatch-only | REQ-006 | runs the round with the API key secret | maintainer, human merge |
| `pyproject.toml` | ruff skips `evals/catch-rate/data` | REQ-004 | agent-written code is evidence, not repo code | maintainer |
| `CHANGELOG.md` | one line | none; navigation | discoverability | maintainer |

## Non-goals

- No lean-core change and no edit to `AGENTS.md`, skills, hooks, the validator, or the challenge scorer.
- No counted run, no catch rate, and no comparison claim in this change.

## Dependency / model / tool decisions

| Decision | Option selected | Alternatives rejected | Evidence or reason | Revalidation trigger |
|---|---|---|---|---|
| Model | `claude-sonnet-5-5` for 6a and 6b | the ladder's `claude-sonnet-5` | current model; one model for both runs | model retired before 6b |
| Harness | Claude Code headless with the arm's flags | an API-only harness | matches the challenge rounds and the Ponytail method | CLI flag change |

## Review checkpoints

| Checkpoint | Required before moving on | Status |
|---|---|---|
| Requirements approved | REQ-012 approved by the owner in the lean-core record | pass |
| Design approved | outline in `basis.md` | planned |
| Tasks approved | build steps carry requirement IDs | planned |
| Specification reviewed | protected and unacceptable outcomes stated | planned |
| Tests/evals defined | each claim maps to evidence | pass |
| Build complete | files match the plan | pass |
| Verification complete | evidence linked in `verification.md` | pass |
| Release decision ready | residual risks and rollback recorded | pass |
| Turnover complete if activated | the counted round is handed to the maintainer | planned |

## Rollback approach

- Rollback method: revert the commit.
- State/data reversal notes: only the stand-in dry run is stored.
- Feature flag / kill switch: nothing runs unless a maintainer invokes `run.py`.
- Owner: maintainer
- Time to restore estimate: minutes.

## Proof commands

```bash
python -m pytest -q tests/test_catch_rate.py
python -m pytest -q
python -m ruff check .
python tools/ng.py doctor .
python tools/ng.py validate .nuclear/changes/catch-rate-benchmark
```

## Required links

- [`risk.md`](risk.md)
- [`basis.md`](basis.md)
- [`trace.md`](trace.md)
- [`verification.md`](verification.md)
- [`ship.md`](ship.md)
- Issue / PR / ADR / design doc: [`lean-core-from-ponytail/plan.md`](../lean-core-from-ponytail/plan.md) phase 6a

## Exit criteria

- The work is bounded enough to keep scope from creeping.
- The review checkpoints are named.
- Rollback and restore are thought through before release.
- The proof commands or checks are ready for `verification.md`.

## Source-lineage note

Original Nuclear-grade plan. Ponytail (MIT) is the method reference named in the lean-core plan. Lineage is mapped in `docs/00-standards-foundation/source-map.md`. No compliance claim is made.
