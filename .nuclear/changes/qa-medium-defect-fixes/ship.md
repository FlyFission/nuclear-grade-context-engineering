# Ship: fix six medium evidence-gate defects

## Release identity

- Slug: qa-medium-defect-fixes
- Change: validator, badge, CI closure rule and `migrate` fixes, with tests; no release version change.
- Owner: FlyFission (maintainer)

## Scope and exclusions

- In scope: the paths named in `risk.md`.
- Excluded: the ten low defects (except D-12), semantic adequacy, `required-mode` in CI.

## Evidence status summary

| Area | Status | Link |
|---|---|---|
| Rule fixes REQ-001..007 | pass | [`verification.md`](verification.md) |
| Accepted records still pass REQ-008 | pass | [`verification.md`](verification.md) |
| Independence of evidence | gap | all decisive evidence is self-check |

## Residual risks and gaps

- **Self-check evidence.** The agent wrote the fixes and their tests. The repros came from a separate QA run, CI re-runs the tests, and maintainer review is the independent check.
- **Downstream records may fail on upgrade.** Records that passed only because of these defects (prose-only status, headings-only ship sections, `TBD` artifacts) will now fail. The changelog names each rule.
- **Still structural.** A filled "No rollback plan." passes, and claim detection stays a heuristic.

## Rollback / restore plan

- Rollback: revert the PR's commits and regenerate `.nuclear/badge.json`.

## Monitoring and post-release checks

- Watch CI's `Validate change packets` step on the next few PRs, and any downstream issue reporting a new validator failure.

## Handoff

- Next owner: maintainer.
- Next steps: review and merge; the ten low defects from the QA pass remain open.

## Release decision

- **Decision:** ship with named residual risk, pending maintainer review.
- **Decider:** maintainer (FlyFission).

## Apply clearance

- Applied by merging the PR; the maintainer merges. The agent has no merge authority for this change.

## Baseline trigger

- None; the next release records the baseline.

## Required links

- [`risk.md`](risk.md), [`basis.md`](basis.md), [`plan.md`](plan.md), [`trace.md`](trace.md), [`verification.md`](verification.md), [`decision-authority.md`](decision-authority.md)

## Exit criteria

- The release decision, rollback, and monitoring are stated.
- Residual risks are named, not hidden.

## Source-lineage note

Original Nuclear-grade ship record; release-readiness lineage is mapped in `docs/00-standards-foundation/source-map.md`. No compliance claim is made.
