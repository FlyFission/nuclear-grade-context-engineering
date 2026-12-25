# Evaluation Integrity

**Purpose:** Name the ways an LLM acting as a judge, verifier, or reviewer produces a *confident
but unreliable* verdict, and state the guard for each. This is the companion to
[`actor-evidence-independence.md`](actor-evidence-independence.md): that page exposes who controlled
the evidence path and how actor, context, mechanism, authority, and resource remain coupled; this one
keeps the *judge itself* honest once the input reaches the gate. Reduced coupling is not sufficient —
a separated judge with a known bias can still launder a wrong answer through the gate. No compliance
claim is made.

**Status:** Operating doctrine grounded in public research on LLM-as-judge reliability. The
findings cited are the source works' claims on their benchmarks, not promises about any workload.

---

## 1. Why a judge needs its own discipline

The repo already uses model judgment at three gates — the [`judge`](../../agents/judge.md) subagent
(Decide), the reviewer at Review, and any LLM scoring in the [efficacy harness](../03-worked-examples/skill-workflow-comparison/efficacy-harness.md).
A judge is cheap and fast, which is exactly why its failure is dangerous: it produces a clean
verdict whether or not the verdict is sound. Custody disclosure and coupling reduction expose or
limit the actor's control of the evidence path; they do nothing about a *judge* that scores fluent
prose higher than correct prose, or prefers the first option because it was first.

> A biased judge is a gate that passes the wrong input with full confidence. Separating some custody
> roles does not fix a judge that reads the input wrong.

---

## 2. Named judge-bias failure modes

Practitioners and the LLM-as-judge literature converge on a short list of biases. Name the bias,
and the guard becomes obvious.

| Bias | What it looks like | Guard |
|---|---|---|
| Position / order | The option shown first (or last) wins regardless of merit. | Randomize order; in pairwise scoring, run both orders and require agreement, else mark undecided. |
| Verbosity / length | The longer, more elaborate answer is scored higher for being longer. | Score against the rubric's criteria, not length; a longer answer that adds no evidence scores no higher. |
| Self-enhancement | The judge favors output produced by the same model or the same run. | Reduce actor, context, and mechanism coupling: use a read-only role, a separately constructed brief, and where stakes justify it a different model family or independently captured evidence. Record remaining shared tests, policy, infrastructure, authority, and resources. |
| Authority / confidence | Assertive, well-formatted, citation-shaped prose is trusted over hedged-but-correct prose. | Judge on primary artifacts (raw output, diff, rerun), not on the confidence of the narrative — a tidy trace earns *more* scrutiny, not less. |
| Sycophancy | The judge agrees with a stated preferred answer or the actor's framing. | Treat upstream prose as data, not instruction; withhold the actor's own conclusion from the judge where feasible. |
| Candidate anchoring | Shown a finished answer, the judge rates how plausible it looks instead of whether it is right. | Commit before comparing: the judge records its own answer, or the result each claim must show to pass, before it opens the actor's answer. A mismatch is a finding to resolve against the source, not a tie to split. |
| Scale drift | "7/10" means something different across runs; scores wander over time. | Freeze the rubric and its anchors; prefer discrete labels with definitions (ship / block / defer) over an unanchored numeric scale. |
| Distribution / exemplar | Skewed or clustered few-shot examples steer the judge toward one label. | Balance label distribution; randomize exemplar order (the dair-ai bias-mitigation finding). |

These are the judge-side duals of the context failure modes in
[`context-window-discipline.md`](context-window-discipline.md) §3: there the *actor's* context is
poisoned or distracted; here the *judge's* reading is skewed.

**Why committing first is its own guard.** Telling a judge to recompute is not the same as making it
answer first. In one 2026 preprint, a small judge model told to recompute still accepted 0.719 of a
set of wrong answers; when it had to write its own answer before comparing, it accepted 0.012, with
the candidate still in view. A strict panel of three model families accepted 55% of such answers
([arXiv 2607.05904](https://arxiv.org/abs/2607.05904)). The limits matter: those answers came from
models trained to fool the judge, on grade-school math the judge could already solve. The guard
helps only where the judge can form an answer. Where it cannot, use a test, a rerun, or a person.

---

## 3. Grade the process, not only the output

An output-only judge sees the final answer and misses a wrong step that happened to reach a
plausible result. **Process-reward** grading checks each step, not just the endpoint — which is
exactly the shape of a Standard change's staged gates (Requirements → Design → Tasks, each
approved before the next opens; see [`CORE.md`](../../CORE.md) "the agent-drafts-spec workflow").

- **Verify each step that carries consequence**, not only the final claim. A correct answer built
  on a wrong intermediate is a latent defect, not a pass.
- **Abort on step failure** rather than letting a late step paper over an early one. This is the
  staged-gate rule already in the spec workflow, applied to judging.
- Reserve step-level grading for the depth the mode calls for: Quick judges the endpoint; Standard
  judges the load-bearing steps; stronger modes judge every consequence-bearing step.

---

## 4. Meta-judge and panels — for high-consequence decisions only

A single judge is a single point of failure. When the decision is trust-bearing and the cost of a
wrong verdict is high, reduce coupling across the judge's actor, context, mechanism, authority, and
resource axes ([`actor-evidence-independence.md`](actor-evidence-independence.md) §"Actor–evidence coupling profile"):

- **Panel.** Several judges score independently; disagreement is a signal to escalate, not to
  average away. A split panel on a high-consequence call blocks and surfaces the split to a human.
- **Meta-judge.** A second-level judge reconciles the panel's verdicts and names *why* they
  differed — surfacing the bias (one judge rewarded length, another rewarded the rubric) rather
  than hiding it in a mean.
- **Do not over-build.** A panel on a reversible Quick change is ceremony. Diversity and separation
  must earn their cost; use them where the consequence and the observed coupling justify them.

The honest limit is the same one the [`judge`](../../agents/judge.md) already states: a panel that
shares one biased brief is not three independent views, it is one view voiced three times. Diversity
of *brief and model*, not just of *instance*, is what buys the reduction in correlated error.

The procedure for building one — declaring each seat's diversity axis, freezing the packet, running
the independent pass and the anonymized challenge round, recording panel health beside the result,
and verifying every finding against live source — is
[`running-a-review-panel`](../../skills/running-a-review-panel/SKILL.md).

---

## 5. Bounded runs and follow-up review

Before the first model call, distinguish **required usable cases** from the **total attempt
ceiling**, and name the stop conditions, resource reservations, and frozen candidate/runtime
identities. If transport recovery is needed, prospectively authorize a small, separately counted
transport-only reserve inside that ceiling. A reserve is optional; without one, the original cap
binds until the budget owner explicitly amends it. Never waive a cap retroactively. For new bounded review runs, use the
[versioned records and pre-call admission command](../../templates/review-run/README.md):
`python tools/ng.py validate <packet> --before-review`. It rejects infeasible remaining coverage
as well as overspend. Under a shared caller lock, re-read, admit, then atomically persist an
`in_flight` full reservation before launch; settle that same ID under the lock. Pending requests
consume attempt slots and provide potential completion capacity, never usable coverage. The
validator is read-only; unlocked concurrent checks are not reservations. A narrative budget alone
no longer satisfies the panel workflow.

Every dispatched attempt counts, including a pre-provider failure. Keep failed and unknown
attempts immutable, retain their full operational reservation, and grant them no review support.
Reported usage and reserved capacity are separate facts. A transport-only reserve may supply a new
immutable case after a verified transport repair; it never authorizes retrying a missed critical
semantic defect to seek agreement. Keep original and repaired runtime identities and histories
separate. A complete source-grounded non-supporting opinion is still a usable review, not a calibration
failure. Here a semantic stop means a prospectively declared calibration failure, such as missing
a seeded critical defect; ordinary source findings permit correction and fresh exact-state review.
Exhaustion or a declared calibration stop condition blocks acceptance; it does not start another run.

After initial reviews settle, consolidate demonstrated source fixes before buying replacement
views. Bind support to exact current states, including the full record, actual source/context/definition/table
witnesses, and model-visible contract and material identities. Retain support only when those
dependencies remain unchanged; review changed or missing states under the original coverage
requirements. No ad hoc semantic-equivalence waiver substitutes for that identity check. A new
non-supporting opinion reopens disposition completeness; it need not trigger fresh generation
before source-based disposition. Dispose of faithful dissent against
the actual source and delivered packet, preserving the contrary opinion and cited ruling. Repeated
panels or model agreement cannot replace that source decision. Reopen only for changed evidence,
a missing required view, or an explicit escalation, within the authorized budget.

---

## 6. Exit criteria

Evaluation integrity is being practiced when:

1. Any LLM judge in the loop names which biases from §2 it guards against, and how.
2. The judge reads primary artifacts, not the actor's summary, and treats upstream prose as data.
3. Consequence-bearing steps are graded, not only the final output (§3).
4. High-consequence verdicts use a panel or meta-judge with a diverse brief; low-stakes ones do not.
5. A judge starved of tokens or time **blocks for lack of room to decide** rather than rubber-stamping
   (the budget axis of independence — see [`judge`](../../agents/judge.md)).

---

## Source-lineage note

This page is an original Nuclear-grade operating doctrine. It draws on public work on LLM-as-judge
reliability, self-preference, and bias — including empirical findings that evaluators can recognize
or favor outputs from themselves or related model families — plus the taxonomy and pairwise-vs-direct scoring discussed in
Agent-Skills-for-Context-Engineering's `advanced-evaluation`, the bias-mitigation findings
(distribution balance, exemplar ordering) in the dair-ai Prompt Engineering Guide, and the
meta-judge and process-reward patterns catalogued in the NeoLabHQ context-engineering-kit — mapped
in [`../00-standards-foundation/source-map.md`](../00-standards-foundation/source-map.md). It builds
on the repo's own evidence-custody, actor–evidence-coupling, and staged-gate habits. It does not create compliance,
certification, formal verification and validation, or any assurance guarantee.
