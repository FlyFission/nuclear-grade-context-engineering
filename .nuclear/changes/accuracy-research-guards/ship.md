# Ship: guards from accuracy research

## Release decision

**Decision: defer to human review.** The change goes up as a draft pull request. Merge authority stays with the maintainer.

Residual risk:

- The same AI agent chose the sources, wrote the wording and ran the checks. No separate reviewer has read it.
- No run has measured whether these guards improve results. The test proves the wording is present, not that agents follow it.
- The three sources are preprints and may be revised.

## Rollback

Revert the commit. Nothing holds state.

## Monitoring

When the catch-rate benchmark has counted runs, compare results before and after this change. Recheck the sources if a later version changes a cited figure.

## Apply clearance

Not applicable: documentation and prompts only, with no real-world action until a person merges and releases.

## Required links

- [Risk](risk.md), [verification](verification.md)

## Exit criteria

A person reviews the diff, CI passes on a clean runner, and the maintainer decides the merge.

## Source-lineage note

A repository change decision. See [`source-map.md`](../../../docs/00-standards-foundation/source-map.md). No compliance claim is made.
