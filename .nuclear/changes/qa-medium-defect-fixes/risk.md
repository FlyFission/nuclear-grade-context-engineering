# Risk: fix six medium evidence-gate defects from the software-QA pass

## Change identity

- Slug: qa-medium-defect-fixes
- Owner: FlyFission (maintainer); drafted by an AI agent
- Date: 2026-12-11
- Summary: fix the six medium defects (D-1 to D-6) that a software-QA pass on 729a2c1 confirmed and an independent inspector re-ran. Each is a way the evidence gate passed, or the badge showed green, on thin evidence. The QA record lives outside the repo; the repros are restated as tests in `tests/test_qa_medium_fixes.py`.

## Mission anchor

- **Objective:** make `validate`, `badge`, the CI closure rule and `migrate` do what the public docs say they do, without failing any record that already passes.
- **Success criterion:** each defect's minimal repro is a test that fails on 729a2c1 and passes here; the full suite passes; every open record in the repo still validates.
- **Non-goals:** the ten low defects from the same pass (except D-12, which sits in the same `migrate` check as D-6); any semantic judgement of evidence; wiring `required-mode` into CI.

## Questioning-attitude summary

- The fact that would change the decision: a stricter check that fails records already merged would turn a fix into a break for every downstream repo. Checked: all 87 open records validate.
- The fact still unknown: how many downstream repos (outside this one) hold records that pass only because of these defects. They will see new failures on upgrade; the changelog names each rule.

## Affected configuration items

| Item | Change |
|---|---|
| `nuclear_grade/ng_validate.py` | D-1 status rule and ship sections; D-4 claim pattern, dash folding, sentence-scoped negation; D-5 placeholder artifacts; the status counter moves here from `receipt.py` |
| `nuclear_grade/receipt.py` | imports the status counter from `ng_validate.py`; no behavior change |
| `nuclear_grade/badge.py` | D-2 per-record count is the most any one file declares |
| `nuclear_grade/cli.py` | D-3 scaffolded closure rule; D-6 and D-12 `migrate` |
| `.github/workflows/ci.yml` | D-3 closure rule reads top-level `.md` files only |
| `.github/workflows/release.yml` | D-3 same rule |
| `tests/test_qa_medium_fixes.py` | new; one or more regression tests per defect |
| `tests/test_badge.py` | one assertion updated: prose-only status is now invalid, badge result unchanged |
| `docs/05-reference/cli-reference.md` | `validate` and `badge` lines state the new rules |
| `CHANGELOG.md` | Fixed entry |
| `.nuclear/badge.json` | regenerated |

## Threshold screen

| Dimension | Rating | Why |
|---|---|---|
| Consequence | high | the validator and the CI closure rule decide which records pass the gate |
| Reversibility | high | revert the commits |
| Detectability | high | deterministic; each rule pinned by a test; every record re-validated |
| Trust boundary | yes | CI workflows and the validator |
| Uncertainty | low | each defect has a minimal repro reproduced by two separate agents |

## HPI work-mode screen

- Work mode: rule-based, one defect at a time against its repro.
- Error-likely situation: a stricter rule that breaks existing records or the vendored validator copy used by `challenge/score.py`. Control: every open record re-validated; the challenge tests run in the full suite and caught a circular import during the work.

## Selected mode

- **Mode:** Standard
- **Strict authority:** yes. The diff touches `.github/workflows/**`, which the repository policy (`ci` rule) puts at `standard+authority`, so this record carries `decision-authority.md` and validates with `--strict-authority`.
- **Why this mode:** gate code and CI workflows.

## Activated artifacts

- Standard packet: `risk.md`, `basis.md`, `plan.md`, `trace.md`, `verification.md`, `ship.md`.
- Decision-authority record: `decision-authority.md`.
- Not activated: CM baseline (no release).

## Immediate evidence obligations

- `tests/test_qa_medium_fixes.py` fails on 729a2c1 and passes here.
- The full suite, ruff, doctor, tokens, the release check and the badge check pass.
- Every open record under `.nuclear/changes/`, `challenge/.nuclear/changes/` and the worked example validates.

## Scope

- Paths covered by this record: `nuclear_grade/ng_validate.py`, `nuclear_grade/receipt.py`, `nuclear_grade/badge.py`, `nuclear_grade/cli.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `tests/test_qa_medium_fixes.py`, `tests/test_badge.py`, `docs/05-reference/cli-reference.md`, `CHANGELOG.md`, `.nuclear/badge.json`.

## Required links

- Basis: [`basis.md`](basis.md)
- Plan: [`plan.md`](plan.md)
- Verification: [`verification.md`](verification.md)
- Decision authority: [`decision-authority.md`](decision-authority.md)
- Ship: [`ship.md`](ship.md)
- CLI reference: [`cli-reference.md`](../../../docs/05-reference/cli-reference.md)

## Exit criteria

- The mode is justified and every path this change touches is named above.
- Evidence obligations are met or carried into `ship.md` as gaps.

## Source-lineage note

Original Nuclear-grade record; graded-rigor lineage is mapped in `docs/00-standards-foundation/source-map.md`. No compliance claim is made.
