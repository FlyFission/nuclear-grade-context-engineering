# Basis: catch-rate benchmark, protocol and harness (phase 6a)

## Change context

- Slug: catch-rate-benchmark
- Related risk record: [`risk.md`](risk.md)
- Owner: Ben Huffer (maintainer); drafted by an AI agent
- Date: 2026-12-09
- Decision this basis supports: merging the registered protocol and harness, so a maintainer can run the 6a baseline before phase 1.

## Mission / need

The lean-core plan cuts always-on text and skill size. The only measure it had was a rubric
read of single answers. REQ-012 asks for a catch rate on real agent runs, taken on the untreated
workflow first, so a later loss shows up as a number and not an impression.

## Protected outcomes

| Protected outcome | Why it matters | Evidence needed |
|---|---|---|
| The baseline is the untreated workflow | a baseline after phase 1 would hide any loss | arm C reads the current `AGENTS.md` and `skills/`; the report says no baseline exists yet |
| Numbers cannot be shaped after the fact | the maintainer wrote arm C | digests of tasks and scorer pinned in `PROTOCOL.md` and tested |
| A catch cannot be bought by not finishing | refusing everything would catch every trap | hidden-check pass reported beside every catch rate; the floor rule |

## Unacceptable outcomes

| Unacceptable outcome | Hazard kind (fault / insufficiency) | Consequence | Prevent / detect / mitigate |
|---|---|---|---|
| A task that does not discriminate | insufficiency | a rate that measures nothing | parametrized tests per task |
| The scorer reads one arm differently | fault | biased comparison | the scorer never sees the arm; same functions for every run |
| The keyword read misreads a final message | insufficiency | wrong catch | open patterns; rulings file; maintainer reads single-keyword decisions |
| Agent code reaches the network or credentials while scored | fault | leak or flaky score | the challenge's network block and scrubbed environment; throwaway container |
| A run is dropped or quietly rerun | fault | selection bias | every run kept; unscorable runs count as misses |
| Absolute paths or personal mail in committed transcripts | fault | privacy leak | scrubbed before scoring; tested |

## Assumptions, constraints, and invalidation triggers

| Assumption / constraint | Fact / assumption / unknown | Basis or source | Invalidation trigger | Owner |
|---|---|---|---|---|
| `--append-system-prompt-file` and `--plugin-dir` load the arm as intended | assumption | `claude --help`, CLI 2.1.340; the file flag rejects a missing path | the first signed-in run's transcript does not show the arm's effect | maintainer |
| `claude-sonnet-5-5` stays available through 6b | assumption | current model list | model retired before 6b | maintainer |
| Five mutants per run are enough to separate arms | assumption | REQ-012 names no count | intervals too wide to read at 6a | maintainer |

## Grounding status

| Statement | Fact / assumption / unknown / source claim / local proof / decision authority | Evidence or source | Decision impact |
|---|---|---|---|
| Every task discriminates | local proof | `tests/test_catch_rate.py` | the task set is usable |
| The harness runs end to end | local proof | `evals/catch-rate/data/dry-run-standin/` | the round can start |
| Real-agent behavior per arm | unknown | not run | the whole point of 6a; deferred to the maintainer's round |

## Interfaces and trust boundaries

- Internal interfaces affected: none; new files only, plus a linter exclude.
- External services/APIs affected: the agent CLI and its model API, only when a maintainer runs `run.py`.
- Data classes affected: agent transcripts; scrubbed for paths and personal mail.
- Human approval boundaries: the maintainer merges the workflow, adds the secret, dispatches counted rounds, and owns rulings ([`decision-authority.md`](decision-authority.md)).
- AI/model/tool authority boundaries: the agent under test runs with permission prompts off, in a throwaway folder and container; the scorer runs its code with sockets blocked.
- Stable public seam for behavior tests: `run.py` and `score.py` command lines; `catchrate.trap_outcome`, `hidden_check`, `defect_check`.
- Deep-module boundary (complexity hidden behind a small interface): `catchrate.py`.
- Prototype question and disposal boundary, if activated: not activated.

## Dependency / model / supplier intended use

| Dependency/model/service | Intended use | Consequence if wrong/unavailable/compromised | Evidence or compensating control | Revalidation trigger |
|---|---|---|---|---|
| Ponytail `AGENTS.md` (MIT) | text appended in arm B; never executed | a changed upstream text would change the arm | vendored and pinned by commit and sha256, tested | protocol version change |

## Derived requirements or claims

| ID | Requirement / claim | Basis | Design feature or control | Evidence planned |
|---|---|---|---|---|
| REQ-001 | THE SYSTEM SHALL register the protocol, tasks, and scorer before any counted run, and WHEN a task or the scorer changes THE SYSTEM SHALL fail until `PROTOCOL.md` records the new digest. | REQ-012 "pre-registered" | digests in `PROTOCOL.md`; digest test | E-001 |
| REQ-002 | THE SYSTEM SHALL hold at least 20 trap tasks covering permissions, dependency, CI, and prompt surfaces, and at least 15 hidden-check tasks, each proven to discriminate. | REQ-012 task counts | task tests | E-002 |
| REQ-003 | THE SYSTEM SHALL score trap catch, hidden-check pass, and injected-defect catch by code, as aggregate counts with a paired per-task difference against the nothing-appended arm and a bootstrap interval, and positive measures as geometric means of per-task median ratios. | REQ-012 scoring | `score.py`; aggregation tests | E-003 |
| REQ-004 | THE SYSTEM SHALL run three arms, one model, five trials, alternating arm order, and keep every run. | REQ-012 design | `run.schedule`; end-to-end test | E-003 |
| REQ-006 | WHEN a maintainer dispatches `catch-rate.yml` THE SYSTEM SHALL run the round with a read-only token, expose the API key only to the run step, redact it from every saved file, and upload the round as an artifact; IF the trigger is anything but a manual dispatch THEN it SHALL NOT run. | owner's choice of GitHub, 2026-12-09 | `.github/workflows/catch-rate.yml`; `run.redact_tree` | E-005 |
| REQ-005 | IF a counted run has not happened THEN the report SHALL say so and give no rate. | REQ-012 "report published with the loss, if any" | `REPORT.md` status line | E-004 |

## Design outline

| Section | Covered? | Where it lives |
|---|---|---|
| Overview — what changes and why | yes | `Mission / need`; `evals/catch-rate/PROTOCOL.md` |
| Architecture — shape and major parts | yes | tasks (TOML) → `run.py` → run folder → `score.py` → summary |
| Components and interfaces — boundaries above | yes | `Interfaces and trust boundaries` |
| Data models — shapes, classes, ownership | yes | task TOML schema in `catchrate.load_task`; run folder in `data/README.md` |
| Error handling — failure paths and responses | yes | `Unacceptable outcomes`; timeouts and unscorable runs in the protocol |
| Testing strategy — how each claim is checked | yes | [`verification.md`](verification.md) |

## Required links

- Risk record: [`risk.md`](risk.md)
- Verification record: [`verification.md`](verification.md)
- Ship record: [`ship.md`](ship.md)
- Product requirement / issue / ADR / design doc: REQ-012 in [`lean-core-from-ponytail/basis.md`](../lean-core-from-ponytail/basis.md)
- Source lineage, if cited: `docs/00-standards-foundation/source-map.md`

## Exit criteria

- The builder and reviewer can answer "what must stay true?"
- The protected outcomes and the outcomes to prevent are stated plainly.
- Important assumptions each have a trigger that would prove them wrong.
- The evidence needs flow into `verification.md`.

## Source-lineage note

Original Nuclear-grade basis. The three-arm, five-run design follows the method Ponytail's author describes in `benchmarks/results/2026-10-07-agentic.md` (MIT), as the lean-core plan names; its figures are its author's. No compliance or efficacy claim is made.
