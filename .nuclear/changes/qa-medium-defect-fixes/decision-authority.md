# Decision Authority Record

This record says who may decide each step of fixing the six medium evidence-gate defects. The controlling rule is the repository policy's `ci` rule: any change under `.github/**` requires `standard+authority`, which means a human decides the merge.

This validator checks record structure and declared consistency only. It does not authenticate actors, prove evidence quality or independence, authorize an action, or establish engineering adequacy, safety, security, or compliance.

## Decision episode

- **Decision ID:** DEC-001
- **Candidate / action:** merge the validator, badge, workflow and `migrate` fixes on branch `claude/project-thread-jxlhip` into `main`.
- **Policy version:** `.nuclear/consequence-policy.json` at commit `729a2c1`.
- **Policy authority ID:** FlyFission (repository owner).
- **Policy custodian:** FlyFission (repository owner).
- **Policy digest:** sha256:73ea9ddf3ccfb538bb2a9895a8b6ef5f1938160ea7151bfc29aef51244db8139
- **Policy valid through:** not applicable: the policy holds until a later change to it, which is itself gated.
- **Action identity:** the PR from branch `claude/project-thread-jxlhip` based on `729a2c1`.
- **Decision status:** pending maintainer review
- **Reversible:** yes; revert the commits.
- **Consequence if wrong:** a broken rule either blocks every PR or lets thin evidence through the gate.

Do not treat a general tool permission, repository role, agent capability, or prior approval as authorization for this exact action.

## Evidence basis

Allowed coded source states (the field remains named `Raw state`) are `observed`, `bounded_absence`, `unknown`, and `disputed`.

| Evidence ID | Raw state | Scope / basis | Intended use / V&V status | Custody / profile link |
|---|---|---|---|---|
| E-001 | observed | `tests/test_qa_medium_fixes.py`, 18 tests, red on 729a2c1 and green here | supports REQ-001..007; self-check | [verification.md custody profile](verification.md#evidence-custody-and-coupling) |
| E-003 | observed | every open record validated with the new rules | supports REQ-008; self-check | [verification.md custody profile](verification.md#evidence-custody-and-coupling) |

Every Evidence ID in this file must be declared in `verification.md`. The evidence state is an author-coded, source-linked determination, not a sensor-raw fact or a conclusion about control, authorization, adequacy, completeness, or independence.

## Decision-right allocation

Allowed authority values are:

- `agent_permitted`
- `human_required`
- `separate_control_required`
- `dual_authority_required`
- `blocked_pending_evidence`
- `prohibited_for_agent`

| Decision right | Proposed actor | Evidence IDs | Evidence-basis authority | Policy / standing gate | Required authority | Transfer trigger |
|---|---|---|---|---|---|---|
| prepare | AI agent | not applicable | AI agent | owner request to fix the six medium defects | agent_permitted | transfer when preparation would touch hooks or the policy file |
| recommend | AI agent | E-001, E-003 | AI agent | QA report on 729a2c1 | agent_permitted | transfer when a fix departs from a defect's repro |
| verify | AI agent; GitHub Actions re-runs the tests | E-001 | AI agent | CI on the PR | agent_permitted | transfer when CI fails or a reviewer disputes a rule |
| validate | maintainer (FlyFission) | E-001, E-003 | maintainer (FlyFission) | `ci` rule | human_required | block when a rule is judged too strict |
| verdict | maintainer (FlyFission) | E-001, E-003 | maintainer (FlyFission) | `ci` rule | human_required | block when review finds a rule wrong |
| accept | maintainer (FlyFission) | E-001, E-003 | maintainer (FlyFission) | `ci` rule | human_required | block when residual risks in `ship.md` lack an owner |
| apply | maintainer (FlyFission) merges | E-001, E-003 | maintainer (FlyFission) | `ci` rule; human merge | human_required | block while CI is red or a review thread is open |
| reopen | maintainer (FlyFission) | not applicable | maintainer (FlyFission) | any later gate change is itself gated | human_required | reopen on a downstream report of a new false failure |
| close | maintainer (FlyFission) | E-001 | maintainer (FlyFission) | `ci` rule | human_required | close after the merge and a green CI run on main |

`accept` and `apply` are separate rights. Nominal approval is not proof that the approver had the evidence, time, authority, or effective ability to stop or reverse the action.

## Derived authority result

- **Decision right evaluated:** apply
- **Result:** human_required
- **Basis:** the `ci` rule makes this change `standard+authority`, and all decisive evidence (E-001, E-003) is self-check, so the agent cannot clear its own change for merge.
- **Derived by:** AI agent, reading the repository policy; to be confirmed by the maintainer.
- **Recorded at:** 2026-12-11T15:30:00Z

Allowed derived results are `agent_apply_structurally_clearable`, `human_required`, `separate_control_required`, `dual_authority_required`, `blocked_pending_evidence`, `prohibited_for_agent`, and `policy_result_indeterminate`.

## Reopen and closure controls

- **Reopen authority:** maintainer (FlyFission)
- **Reopen trigger:** a downstream report of a new false failure; a later change to the same rules.
- **Superseded decision handling:** a later change opens a new decision episode with its own record; this one is not reused.
- **Close authority:** maintainer (FlyFission)
- **Closure evidence:** E-001, plus a green CI run on main after the merge.
- **Interim expiry:** not applicable: the decision is a single merge.

Reopening preserves the prior record and creates or identifies a successor decision episode. It does not rewrite the historical decision basis.

## Required links

- [Verification and evidence custody](verification.md)
- [Release decision, rollback, and monitoring](ship.md)
- Exact policy or standing-gate record: `.nuclear/consequence-policy.json` rule `ci` at commit `729a2c1`.

## Exit criteria

- Every required decision right appears exactly once.
- The derived result is policy-consistent with the `apply` allocation.
- Reopen and closure authorities and triggers are explicit.

## Source-lineage note

This record follows the repository's evidence-custody and actor-authority model, mapped in `docs/00-standards-foundation/source-map.md`. No compliance claim is made.
