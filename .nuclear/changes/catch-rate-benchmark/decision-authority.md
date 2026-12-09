# Decision Authority Record

This record says who may decide each step of adding `.github/workflows/catch-rate.yml`, the hand-started workflow that runs the catch-rate round. The controlling rule is the `ci` rule in `.nuclear/consequence-policy.json`: any path under `.github/**` requires `standard+authority`, is not overridable, and needs a human to decide the merge.

This validator checks record structure and declared consistency only. It does not authenticate actors, prove evidence quality or independence, authorize an action, or establish engineering adequacy, safety, security, or compliance.

## Declared intent

- **What:** add one `workflow_dispatch` workflow that runs `evals/catch-rate/run.py` in 60 parallel jobs (5 trials × 12 shards), then aggregates the scores and uploads the round as an artifact.
- **Why:** the owner chose "On GitHub, from a branch I push" on 2026-12-09 for where the 525-run round runs; the cloud session that built the harness has no signed-in agent CLI.
- **What it may touch:** read-only repository token (`contents: read`, `persist-credentials: false`); the `ANTHROPIC_API_KEY` secret, passed only to the run step; artifacts. It never runs on push or pull request, never writes to the repository, and never runs untrusted code with the secret.
- **What would make this wrong:** a trigger that lets a fork or pull request reach the secret; a saved file that holds the key; a job that writes to the repository.

## Decision episode

- **Decision ID:** DEC-001
- **Candidate / action:** merge `.github/workflows/catch-rate.yml` into `main`, so a maintainer can start the round.
- **Policy version:** `ci` rule in `.nuclear/consequence-policy.json` at `main` commit `cf406b6`.
- **Policy authority ID:** FlyFission (repository owner).
- **Policy custodian:** FlyFission (repository owner).
- **Policy digest:** sha256:73ea9ddf3ccfb538bb2a9895a8b6ef5f1938160ea7151bfc29aef51244db8139
- **Policy valid through:** not applicable: the rule holds until a later change to the policy file, which is itself gated.
- **Action identity:** `.github/workflows/catch-rate.yml` with sha256 `6bd411d3530f871ca5325c92d1342a68ff29f1617d36bff0a2f4bc8a0a206727`, on branch `claude/project-thread-jgqqlu`.
- **Decision status:** pending maintainer review
- **Reversible:** yes; revert the commit. Nothing runs until a maintainer starts it.
- **Consequence if wrong:** a leaked API key, or spend on a round that cannot be scored.

Do not treat a general tool permission, repository role, agent capability, or prior approval as authorization for this exact action.

## Evidence basis

Allowed coded source states (the field remains named `Raw state`) are `observed`, `bounded_absence`, `unknown`, and `disputed`.

| Evidence ID | Raw state | Scope / basis | Intended use / V&V status | Custody / profile link |
|---|---|---|---|---|
| E-003 | observed | the harness tests, including shard order and the end-to-end stand-in run | supports that a sharded round equals a full round; self-check | [verification.md custody profile](verification.md#evidence-custody-and-coupling) |
| E-005 | observed | the workflow parses; triggers, permissions, and secret scope read from the file; key-redaction test | supports the trust boundary; self-check | [verification.md custody profile](verification.md#evidence-custody-and-coupling) |
| E-006 | unknown | a real dispatched run | not yet run; the first dispatch is its own check | [verification.md custody profile](verification.md#evidence-custody-and-coupling) |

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
| prepare | AI agent | not applicable | AI agent | owner's choice of GitHub on the decision card | agent_permitted | transfer when preparation would add a trigger other than `workflow_dispatch` or a write permission |
| recommend | AI agent | E-003, E-005 | AI agent | `ci` rule | agent_permitted | transfer when a reviewer disputes the trust boundary |
| verify | AI agent; GitHub Actions re-runs the tests | E-003, E-005 | AI agent | CI on the PR | agent_permitted | transfer when CI fails |
| validate | maintainer (FlyFission) | E-005 | maintainer (FlyFission) | `ci` rule | human_required | block when the secret scope or triggers are judged too wide |
| verdict | maintainer (FlyFission) | E-003, E-005 | maintainer (FlyFission) | `ci` rule | human_required | block when review finds a leak path |
| accept | maintainer (FlyFission) | E-003, E-005 | maintainer (FlyFission) | `ci` rule | human_required | block when residual risks in `ship.md` lack an owner |
| apply | maintainer (FlyFission) merges, adds the secret, and dispatches | E-003, E-005, E-006 | maintainer (FlyFission) | `ci` rule; not overridable | human_required | block while CI is red or a review thread is open |
| reopen | maintainer (FlyFission) | not applicable | maintainer (FlyFission) | any later workflow change is itself `standard+authority` | human_required | reopen when a run uploads a secret or a job writes to the repository |
| close | maintainer (FlyFission) | E-006 | maintainer (FlyFission) | `ci` rule | human_required | close after the 6a round's artifact has been read and committed |

`accept` and `apply` are separate rights. Nominal approval is not proof that the approver had the evidence, time, authority, or effective ability to stop or reverse the action.

## Derived authority result

- **Decision right evaluated:** apply
- **Result:** human_required
- **Basis:** the `ci` rule makes this change `standard+authority` and not overridable, and the decisive evidence (E-003, E-005) is self-check, so the agent cannot clear its own workflow for merge.
- **Derived by:** AI agent, reading the `ci` rule; to be confirmed by the maintainer.
- **Recorded at:** 2026-12-09T02:05:00Z

Allowed derived results are `agent_apply_structurally_clearable`, `human_required`, `separate_control_required`, `dual_authority_required`, `blocked_pending_evidence`, `prohibited_for_agent`, and `policy_result_indeterminate`.

## Reopen and closure controls

- **Reopen authority:** maintainer (FlyFission)
- **Reopen trigger:** a saved file or artifact holding a credential; any job writing to the repository; a change to the workflow's triggers or permissions.
- **Superseded decision handling:** a later workflow change opens a new decision episode with its own record; this one is not reused.
- **Close authority:** maintainer (FlyFission)
- **Closure evidence:** E-006, the first dispatched round.
- **Interim expiry:** not applicable: nothing runs until a maintainer dispatches it.

Reopening preserves the prior record and creates or identifies a successor decision episode. It does not rewrite the historical decision basis.

## Required links

- [Verification and evidence custody](verification.md)
- [Release decision, rollback, and monitoring](ship.md)
- Exact policy or standing-gate record: `.nuclear/consequence-policy.json#ci`

## Exit criteria

- Every required decision right appears exactly once.
- The derived result is policy-consistent with the `apply` allocation.
- Reopen and closure authorities and triggers are explicit.

## Source-lineage note

This record follows the repository's evidence-custody and actor-authority model, mapped in `docs/00-standards-foundation/source-map.md`. No compliance claim is made.
