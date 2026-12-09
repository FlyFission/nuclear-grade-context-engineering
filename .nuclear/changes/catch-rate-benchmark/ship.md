# Ship: catch-rate benchmark, protocol and harness (phase 6a)

## Release identity

- Change slug: catch-rate-benchmark
- Version / release / baseline: none; a registered eval, no release
- PR / commit / artifact: draft pull request on `claude/project-thread-jgqqlu`
- Owner: Ben Huffer (maintainer); drafted by an AI agent
- Date: 2026-12-09
- Intended release window: not applicable

## Scope and exclusions

- Included: `evals/catch-rate/`, `.github/workflows/catch-rate.yml` (dispatch-only), `tests/test_catch_rate.py`, the ruff exclude in `pyproject.toml`, one `CHANGELOG.md` line, this record, the regenerated `.nuclear/badge.json`.
- Excluded: the counted 6a baseline; every lean-core phase.
- Known non-goals: see [`plan.md#Non-goals`](plan.md).

## Evidence status summary

| Evidence area | Status | Link | Notes |
|---|---|---|---|
| Risk classification | pass | [`risk.md`](risk.md) | Standard |
| Basis / requirements / claims | pass | [`basis.md`](basis.md) | REQ-001 to REQ-005 from lean-core REQ-012 |
| Questioning attitude | pass | [`risk.md`](risk.md) | summary |
| Verification | pass | [`verification.md`](verification.md) | baseline deferred |
| Dependency / supply-chain evidence | pass | [`verification.md`](verification.md) | none added; Ponytail text pinned |
| AI-assisted work checks | pass | [`verification.md`](verification.md) | scope and screening stated |
| Evidence custody / coupling profile | pass | [`verification.md`](verification.md) | actor-written tests, CI-run |
| Review / approval | planned | pull request | maintainer |

## Residual risks and gaps

| Risk / gap | Impact | Disposition | Owner | Recheck trigger |
|---|---|---|---|---|
| The workflow has never been dispatched | the pinned CLI install or the arm flags may fail on the runner | defer; dispatch one trial first (`trials: [1]`) and read the transcripts before the rest | maintainer | first dispatch |
| No signed-in CLI here, so no real-agent dry run | the arm flags may not behave as read from `--help` | defer; the round's first runs check it, and a fix is a logged protocol version | maintainer | first counted run |
| The drafting agent wrote tasks and their tests | the tests check what it thought to check | accept; every task, pattern, and reference is open for review | maintainer | PR review |
| Keyword read of final words | misread catches | mitigate; rulings file and maintainer reads | maintainer | each round |
| Same model family wrote the tasks and is measured | tasks may suit the family | accept; stated in the protocol's limits | maintainer | a second model in a later version |
| Round cost up to $1,575 at the per-run cap | budget | accept or lower trials before running; trials are part of the frozen protocol | maintainer | before the round |

## Rollback / restore plan

- Rollback method: revert the commit.
- Data migration reversal or restore notes: none.
- Feature flag / kill switch: nothing runs on its own.
- Owner on call: maintainer.
- Time to restore estimate: minutes.

## Monitoring and post-release checks

| Signal | Threshold / expected behavior | Owner | Where to inspect | Action if bad |
|---|---|---|---|---|
| `tests/test_catch_rate.py` in CI | green | maintainer | pull request checks | fix before merge |
| first counted runs | transcripts show the arm loaded | maintainer | `data/6a-baseline/runs/*/transcript.txt` | stop the round; log a protocol version |

## Handoff

- Operator/customer/support notes: the counted round is the maintainer's. After merge, add the `ANTHROPIC_API_KEY` repository secret, dispatch **Catch-rate round** with `trials: [1]`, read a few transcripts to confirm each arm loaded, then dispatch `[2, 3, 4, 5]` into the same round name. Download the `catch-rate-6a-baseline-round` artifacts, commit them under `evals/catch-rate/data/6a-baseline/`, rerun `score.py --report` over the whole folder, and put `summary.md` in `REPORT.md`.
- Docs/runbook updated: `evals/catch-rate/PROTOCOL.md`.
- Communication needed: none beyond the pull request.
- Turnover record if activated: not activated; this section is the turnover.
- Follow-up date: when the round is run; phase 1 waits for it.

## Release decision

- Decision: hold for the maintainer's review and merge; the counted round follows the merge
- Decision maker: Ben Huffer (maintainer); the workflow's merge is `human_required` in [`decision-authority.md`](decision-authority.md)
- Rationale: the protocol, tasks, and scorer are complete and tested, and the report gives no rate. Merging registers the benchmark; it does not satisfy the 6a gate, which needs the counted baseline.
- Decision question answered by evidence? yes/no: yes for validity of the instrument; no for the baseline, which is deferred.
- Verdict owner's authority axis relative to the actor: separated; the maintainer did not draft it.
- Minimum coupling profile for this consequence met? yes / no; gap if no: yes for registration; the baseline's separation is set by who runs it.
- Decision rests on primary evidence the reviewer can reproduce, not the actor's narrative? yes/no: yes; every claim has a test.
- Conditions attached: no counted run before merge; no task or scorer edit after a counted run without a logged protocol version.
- Decision posture: conservative enough.
- Abort or rollback trigger: a task proven not to discriminate, or a scorer misread found in review.
- OPEX or post-release learning trigger: a misread found in the round goes to the protocol change log.

## Apply clearance

| Clearance check | Status | Notes |
|---|---|---|
| Required approvals present and current | not applicable | nothing applies |
| Release / maintenance (freeze) window open | not applicable | nothing applies |
| External state unchanged since verification | yes | new files only |
| Deployment policy satisfied | not applicable | nothing deploys |
| Rollback / kill-switch confirmed ready at apply-time | yes | revert |

- Clearance decision: not applicable (no real-world action)
- Cleared by (operator or policy owner, independent of the actor where trust-bearing): not applicable
- Apply window / valid until: not applicable
- Re-clearance trigger: not applicable

## Baseline trigger

- Baseline required? yes/no: no for this record; the eval baseline is the 6a round.
- Baseline record: `evals/catch-rate/data/6a-baseline/` once run.
- Revalidation trigger: any protocol version change.

## Required links

- [`risk.md`](risk.md)
- [`basis.md`](basis.md)
- [`verification.md`](verification.md)
- PR/commit/release artifact: the draft pull request
- Monitoring/dashboard/log query: not applicable
- Rollback/runbook: revert the commit

## Exit criteria

- The release decision is stated plainly.
- The apply-clearance call is stated or marked `not applicable`.
- The evidence status and the gaps are visible.
- Any accepted leftover risk has an owner and a recheck trigger.

## Source-lineage note

Original Nuclear-grade ship record. Lineage is mapped in `docs/00-standards-foundation/source-map.md`. No compliance claim is made.
