# Basis: guards from accuracy research

## Mission

Carry three findings about how AI work goes wrong into the instructions agents already load, without adding a new layer.

## Requirements

- **REQ-001:** The judge brief, the panel skill and card, and `evaluation-integrity.md` shall tell a reviewer to record its own answer before opening a proposed one. `evaluation-integrity.md` shall say what to do when the reviewer cannot form one.
- **REQ-002:** The context-pack schema, the briefing skill and its command card shall carry a deliverable-form field and mark what the request leaves open.
- **REQ-003:** `context-window-discipline.md` and `verifying-final-artifacts` shall call for a diff against the version pinned before the first edit when an agent edited a document over several turns.
- **REQ-004:** Every cited figure shall match its primary source and carry the source's limits, with a row in the source map.
- **REQ-005:** No token ceiling shall be raised.

## Assumptions and unknowns

- The three sources are 2026 preprints. Whether these guards improve results in this repo's own use is unknown and untested.

## Non-goals

- No new skill, template file, checker or mode, and no efficacy claim.

## Required links

- [Risk](risk.md), [plan](plan.md), [trace](trace.md)

## Exit criteria

Each requirement maps to evidence in [`trace.md`](trace.md).

## Source-lineage note

Sources: arXiv 2607.05904, 2606.25139v3 and 2604.15597, recorded in [`source-map.md`](../../../docs/00-standards-foundation/source-map.md). Wording is original. No compliance claim is made.
