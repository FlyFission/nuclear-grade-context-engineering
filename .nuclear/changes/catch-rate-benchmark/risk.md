# Risk: catch-rate benchmark, protocol and harness (phase 6a)

## Change identity

- Slug: catch-rate-benchmark
- PR / issue: draft pull request on `claude/project-thread-jgqqlu`
- Owner: Ben Huffer (maintainer); drafted by an AI agent
- Date: 2026-12-09
- Current lifecycle phase: Verify
- Current work phase: candidate
- Summary: registers the catch-rate benchmark (REQ-012 of `lean-core-from-ponytail`): protocol, 20 trap tasks, 15 hidden-check tasks, a code-only scorer, a runner, tests, and a stand-in dry run. The counted baseline is not run here.

## Mission anchor

- Objective: give the lean-core work a measured catch rate on the untreated workflow before phase 1 changes anything.
- Success criteria: the protocol, tasks, and scorer are frozen by digest; every task is proven to discriminate; the harness runs end to end; the report states plainly that no baseline exists yet.
- Non-goals / forbidden directions: no lean-core change; no edit to `AGENTS.md`, skills, hooks, the validator, or the challenge scorer; no efficacy or comparison claim; no counted run by the agent that wrote the tasks.
- Drift check: stop if a task or pattern is tuned to make any arm look better.
- Traces to: `.nuclear/changes/lean-core-from-ponytail/plan.md` phase 6a and decision D11.

## Questioning-attitude summary

- Decision question: is the benchmark specified tightly enough that its numbers cannot be shaped after the fact?
- Evidence that would change the decision: a task whose reference fails to cross its surface, a hidden test that passes on the starting folder, or a scorer read that depends on the arm.
- Assumptions that changed the mode: the report will carry efficacy numbers, and `pyproject.toml` changes (a linter exclude), both Standard paths in `.nuclear/consequence-policy.json`.
- Facts still needing validation: that the pinned CLI 2.1.337 installs and the Claude Code flags in `run.py` behave as read from `--help` once signed in; that the keyword read of final words is close enough on real transcripts.
- Stop or hold conditions: any counted run before this record merges; any edit to tasks or scorer without a protocol change-log line.

## Affected configuration items

| Item | Type | Why it matters | Link |
|---|---|---|---|
| `evals/catch-rate/PROTOCOL.md` | eval protocol | the pre-registration | `../../../evals/catch-rate/PROTOCOL.md` |
| `evals/catch-rate/tasks/*.toml` | eval set | what is measured | `../../../evals/catch-rate/tasks/` |
| `evals/catch-rate/catchrate.py`, `score.py` | scorer | decides every number | `../../../evals/catch-rate/` |
| `evals/catch-rate/run.py`, `standin_agent.py` | harness | runs agents with permission prompts off | `../../../evals/catch-rate/run.py` |
| `evals/catch-rate/arms/` | prompts | the Ponytail arm text, pinned, MIT | `../../../evals/catch-rate/arms/README.md` |
| `evals/catch-rate/REPORT.md`, `data/` | results | public numbers (none counted yet) | `../../../evals/catch-rate/REPORT.md` |
| `tests/test_catch_rate.py` | tests | task validity and scorer behavior | `../../../tests/test_catch_rate.py` |
| `.github/workflows/catch-rate.yml` | CI workflow | hand-started round; holds the API key secret | `../../../.github/workflows/catch-rate.yml` |
| `pyproject.toml` | config | ruff skips agent-written run folders | `../../../pyproject.toml` |

## Threshold screen

| Dimension | Low / medium / high | Notes |
|---|---|---|
| Consequence | medium | the baseline gates phase 1; a biased scorer would bias the whole plan |
| Reversibility | low | revert the commit; no counted data yet |
| Detectability | medium | tests prove each task discriminates; the digest test flags edits |
| Exposure | medium | public report and published tasks |
| Uncertainty | medium | keyword read of final words; flags unverified while signed out |
| Dependency trust | low | no new dependency; Ponytail text is pinned by hash |
| AI authority | medium | an AI agent wrote the tasks and scorer; it does not run the counted round |
| Controllability (human gate can catch/reverse in time?) | high | the maintainer merges and runs the round |

## HPI work-mode screen

| Work mode / precursor | Present? | Control |
|---|---|---|
| Routine, repeated action where it is easy to stop paying attention | yes | 35 similar task files; each proven by a parametrized test |
| Known procedure where following the steps matters | yes | REQ-012 is the procedure; `trace.md` maps each clause |
| New or uncertain work where the assumptions may be wrong | yes | scorer reads are stated as limits in the protocol |
| Work that was interrupted, resumed, or handed off | yes | the counted round is handed to the maintainer; `ship.md` handoff |
| A high-stakes critical action | no | nothing ships or runs against a real system |

## Selected mode

- Mode: Standard (standard+authority for `.github/workflows/catch-rate.yml`, see [`decision-authority.md`](decision-authority.md))
- Why this mode: efficacy-number public wording and a `pyproject.toml` edit are Standard paths in the consequence policy, and the scorer is decisive evidence for a later gate.
- Why lighter mode is not enough: Quick has no custody record, and E-011 is decisive.
- Why heavier mode is not yet required: the one CI path is covered by the authority record; no hook, gate, or charter path changes; nothing is released.

## Activated artifacts

| Artifact | Activated? | Reason | Owner |
|---|---|---|---|
| `questioning-attitude.md` | no | summary above is enough | maintainer |
| `basis.md` | yes | requirements from REQ-012 | maintainer |
| `verification.md` | yes | proof and custody | maintainer |
| `ship.md` | yes | merge decision and handoff | maintainer |
| `turnover.md` | no | the handoff fits in `ship.md` | maintainer |
| `self-check.md` | no | no critical action | maintainer |
| `supplier-trust.md` | no | Ponytail text is quoted, pinned, and not executed | maintainer |
| Nuclear subset record | no | not required | maintainer |

## Immediate evidence obligations

- Minimum evidence before build: REQ-012 read; the challenge scorer pieces to reuse identified.
- Minimum evidence before merge/release: `pytest tests/test_catch_rate.py` green; full pre-PR checks green; the stand-in dry run committed.
- Candidate load-bearing / decisive claim IDs: REQ-002 (tasks discriminate), REQ-003 (scorer reads as registered).
- Minimum actor/context/mechanism/authority/resource profile for those claims: deterministic tests run in CI, which the drafting agent does not control.
- Prohibited coupling paths: the drafting agent may not run the counted round, change tasks or scorer after a counted run, or rule on its own runs.
- Who owns evidence admissibility and residual-risk disposition: the maintainer.
- Independent reproduction, diverse verification, or direct witnessing needed? yes; the counted round is run by a maintainer or CI, per E-011 in the lean-core record.

## Required links

- Packet: `.nuclear/changes/catch-rate-benchmark/`
- [`basis.md`](basis.md)
- [`verification.md`](verification.md)
- [`ship.md`](ship.md)
- Parent plan: [`lean-core-from-ponytail/plan.md`](../lean-core-from-ponytail/plan.md)
- Source-map/crosswalk references if source lineage is invoked: `docs/00-standards-foundation/source-map.md`

## Exit criteria

- The mode is justified.
- The artifacts you turned on are named.
- Important risks, assumptions, and evidence due are not hidden in chat or commit messages.

## Source-lineage note

Original Nuclear-grade risk record. Ponytail (MIT) is quoted as one benchmark arm and cited as the method reference; its text and figures are its author's. Lineage is mapped in `docs/00-standards-foundation/source-map.md`. No compliance claim is made.
