# Plan: guards from accuracy research

## Build sequence

1. Add the doctrine rows and short source notes in `evaluation-integrity.md`, `context-packs.md` and `context-window-discipline.md`.
2. Carry each guard to its operating surface: `agents/judge.md` and the panel, briefing and final-artifact skills.
3. Regenerate the command cards and update the golden prompt fixture for the two changed prompts.
4. Add three source-map rows, the changelog entry and one regression test.
5. Fit the existing token ceilings by tightening wording, not by raising a limit.

## Proof commands

```bash
python -m pytest -q
python -m ruff check .
python tools/ng.py gen-commands --check .
python tools/ng.py doctor .
python tools/ng.py tokens .
python tools/ng.py validate docs/03-worked-examples/ai-agent-tool-permissions/.nuclear/changes/add-agent-tool-permissions --strict-custody
python -m nuclear_grade.release
python tools/ng.py validate .nuclear/changes/accuracy-research-guards --strict-custody
git diff --check
```

## Rollback approach

Revert the commit. Nothing holds state.

## Required links

- [Basis](basis.md), [trace](trace.md), [verification](verification.md)

## Exit criteria

Every proof command passes, or its result is recorded as a gap.

## Source-lineage note

Follows [`change-control-packets.md`](../../../docs/02-operating-system/change-control-packets.md); sources are in [`source-map.md`](../../../docs/00-standards-foundation/source-map.md). No compliance claim is made.
