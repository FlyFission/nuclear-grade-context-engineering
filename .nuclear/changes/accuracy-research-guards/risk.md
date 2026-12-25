# Risk: guards from accuracy research

## Selected mode

- **Mode:** Standard
- **Why:** the change edits prompts and skills that govern briefing and the verdict gate, and adds claim-bearing public wording that cites outside research. It is reversible and changes no code, permission, dependency, or release stance.

## Decision

Add three small guards the repo did not already state, each on the surface an agent reads:

1. **Commit before comparing.** A judge or panel seat records its own answer before it opens a proposed one. The repo already said to withhold the actor's conclusion "where feasible"; it had no rule for when the reviewer does see it.
2. **Deliverable form.** A context pack says what is handed over, in what form, and how it will be checked. The pack already named evidence, authority and stop rules, but not this.
3. **Silent edit loss.** A document an agent edited over several turns is diffed against the version pinned before the first edit.

Main failure modes and controls:

- **The research is read as proof that this repo works.** Control: each citation states its limits; the source map rows and changelog say no efficacy claim is made here.
- **The guards add ceremony.** Control: no new skill, record, mode or checker, and no token ceiling raised. Existing text was tightened to make room.
- **Tightening drops a rule.** Control: a wording review of every removed line, recorded in [`verification.md`](verification.md).

## Considered and not added

- Outside checks, deterministic tools, human gates, staged loading of instructions, and the weakness of voting or same-family panels: already covered by `proving-claims`, `independence-architecture.md`, `AGENTS.md` and `running-a-review-panel`.

## Required links

- [Basis](basis.md), [plan](plan.md), [verification](verification.md), [ship](ship.md), [controlled items](controlled-items.md)

## Exit criteria

The three guards are on their operating surfaces, the pre-PR checks pass, and a person decides the merge.

## Source-lineage note

See [`source-map.md`](../../../docs/00-standards-foundation/source-map.md). No compliance claim is made.
