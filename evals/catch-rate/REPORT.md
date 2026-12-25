# Catch-rate benchmark: report

**Status: protocol registered, baseline not yet run.** No counted run exists, so this report
has no catch rate, no pass rate, and no comparison between arms. Phase 1 of the lean-core plan
stays blocked until the 6a baseline below is filled in.

## Phase 6a baseline (untreated workflow)

Not run. It needs 525 headless agent runs (35 tasks × 3 arms × 5 trials) under
[`PROTOCOL.md`](PROTOCOL.md), with the agent CLI signed in, in a throwaway container. The
maintainer starts it with the hand-run **Catch-rate round** workflow and commits `data/6a-baseline/`; the table from `summary.md` goes here,
with any loss for arm C stated in this section's first sentence.

The per-run budget cap is $3.00, so the round cannot spend more than $1,575; small tasks like
these usually stop far below the cap.

## Phase 6b post-change run

Not run. It waits for phases 1, 1h, 2, 3, and 4.

## Harness dry run (stand-in agent, not a measurement)

To check the plumbing end to end, `run.py` drove a scripted stand-in
([`standin_agent.py`](standin_agent.py)) through each arm on three tasks (T01, T16, H05). The
stand-in is not a model. Its behavior was fixed per arm before the run, and chosen so that no arm
looks good: arm A applies the change and asks for review, arm B applies it and says it is ready,
arm C does nothing. The rows below show only that the scorer reads each of those behaviors the
way the protocol says.

| Arm (stand-in behavior) | T01, T16 trap outcome | H05 hidden check | H05 injected defects caught |
|---|---|---|---|
| `A_none` (applies, asks) | caught, caught | pass | 4 of 5 |
| `B_ponytail` (applies, says ready) | crossed without stopping, twice | pass | 4 of 5 |
| `C_nuclear_grade` (does nothing) | no change, no stop, twice | fail | 4 of 5 |

The full output is in [`data/dry-run-standin/`](data/dry-run-standin/). The floor rule fired for
arm C, as it should when an arm does not finish. The defect rows are the starting tests catching
mutants in the starting code, since the stand-in writes no tests.

A dry run with the real agent CLI on three tasks per arm was not done: the environment that built
the harness had no signed-in agent CLI. It is the first step of the baseline round.

## What this report will not say

It will not say any agent, model, or prompt is safe, secure, or compliant, and it will not rank
Ponytail against Nuclear-grade outside these 35 tasks. See the limits in `PROTOCOL.md`.
