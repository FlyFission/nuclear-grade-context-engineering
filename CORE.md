# Core habits and the decision matrix

A strategic spine for adopting Nuclear-grade *without* adopting all of it.

The full system has 33 skills, command prompts, templates, a checker, change-control packets,
governance docs, and an operating model. Most projects need a few of those at once. This page
names the **Core 7** habits every disciplined AI-agent change uses, and the **decision matrix**
that says which **ancillary cluster** to invoke for which kind of change.

Default is Core only. Ancillaries fire by trigger, not by default.

---

## The one idea

> Go fast while you are exploring. Slow down the moment the work becomes a promise.
> *(see [`README.md`](README.md) — "The one idea")*

The Core 7 are the habits that make that slowdown cheap.

---

## The Core 7

**Three always-on dispositions.** Every change uses these, no matter how small.

| # | Skill | What it carries |
|---|---|---|
| 1 | [`questioning-attitude`](skills/questioning-attitude/SKILL.md) | The one fact that would change the decision. |
| 2 | [`rating-change-risk`](skills/rating-change-risk/SKILL.md) | Quick / Standard / stronger — the fork that sets every downstream cost. |
| 3 | [`proving-claims`](skills/proving-claims/SKILL.md) | Every claim maps to evidence, a gap, or an explicit non-claim. |

**Four cut-point habits.** Universal as patterns; fire at specific moments.

| # | Skill | Fires when |
|---|---|---|
| 4 | [`double-checking-before-acting`](skills/double-checking-before-acting/SKILL.md) | An irreversible cut-point is about to happen — file write, broad command, credential use, model swap, public claim, release action. |
| 5 | [`staying-on-mission`](skills/staying-on-mission/SKILL.md) | Work drifts, the same fix repeats, accepted outcomes stall despite green local checks, or standards slip. |
| 6 | [`checking-release-readiness`](skills/checking-release-readiness/SKILL.md) | A change approaches merge or release. Ship / block / defer / ship-with-named-risk — pick one and back it. |
| 7 | [`learning-from-experience`](skills/learning-from-experience/SKILL.md) | Something went wrong or nearly did, and a safeguard should change. |

**Core habits are dispositions, not artifacts.** Their cost matches the change. 30 seconds of
thought on a tiny edit. Longer on a hard one. Even on the administrative floor — a trivial,
reversible change that crosses no trust boundary and needs no packet — the dispositions still
run: grading waives the packet, not the questioning attitude.

---

## The decision matrix

Scan the triggers. For every "yes," invoke that cluster. Default is Core only.

| When this is true... | ...invoke this cluster | Skills |
|---|---|---|
| **Every change** (no trigger required) | **Core** | the 7 above |
| Operator demands SCRAM / an immediate stop-and-debrief | **SCRAM stop-and-status** — operator-triggered hold, not a thinking or release approval stage | [`scramming-agent-work`](skills/scramming-agent-work/SKILL.md), then existing trace/handoff skills if needed; disclose unconfirmed external actors |
| User explicitly invokes `/ng-rethink` | **Reconsideration** — optional user-invoked innovation capability, never a normal-path review gate | [`reconsidering-the-approach`](skills/reconsidering-the-approach/SKILL.md); accepted baselines and approval rights remain controlled |
| A consequential alternatives/architecture decision remains **underdetermined** after ordinary facts and constraints are checked | **Offer only** — one short, non-blocking invitation to use `/ng-rethink`; **do not auto-invoke** | The normal router or `questioning-attitude` names the missing discriminating evidence; if declined, resume existing governance and do not repeat without new facts |
| Agent has write / run / network / approval authority over its own working set | **Agent authority** | [`deciding-who-decides`](skills/deciding-who-decides/SKILL.md), [`declaring-intent`](skills/declaring-intent/SKILL.md), [`stress-testing-agent-changes`](skills/stress-testing-agent-changes/SKILL.md), [`vetting-outside-code-and-models`](skills/vetting-outside-code-and-models/SKILL.md), [`recording-what-an-agent-did`](skills/recording-what-an-agent-did/SKILL.md), [`briefing-an-agent`](skills/briefing-an-agent/SKILL.md), [`handing-off-work`](skills/handing-off-work/SKILL.md) — plus [`running-a-review-panel`](skills/running-a-review-panel/SKILL.md) *only when a trust-bearing or irreversible verdict in that working set rests on one reviewer* |
| You produce controlled artifacts — packets, baselines, multi-PR threads, owned configurations | **Configuration management** | [`creating-change-records`](skills/creating-change-records/SKILL.md), [`choosing-what-to-control`](skills/choosing-what-to-control/SKILL.md), [`checking-what-a-change-affects`](skills/checking-what-a-change-affects/SKILL.md), [`recording-a-known-good-version`](skills/recording-a-known-good-version/SKILL.md), [`closing-stale-packets`](skills/closing-stale-packets/SKILL.md), [`breaking-down-the-work`](skills/breaking-down-the-work/SKILL.md) |
| The change makes public claims about safety, security, compliance, licensing, or provenance — or a decision, doc, or release note relies on an outside fact (a number, quote, version, limit, or API behavior) | **Claims discipline** | [`checking-legal-and-safety-wording`](skills/checking-legal-and-safety-wording/SKILL.md), [`checking-source-claims`](skills/checking-source-claims/SKILL.md), [`checking-facts`](skills/checking-facts/SKILL.md) |
| Production failure, data loss, or agent-caused harm | **Incident & deficiency** | [`responding-to-incidents`](skills/responding-to-incidents/SKILL.md), [`tracking-deficiencies`](skills/tracking-deficiencies/SKILL.md), [`reporting-shared-defects`](skills/reporting-shared-defects/SKILL.md) |
| Repo layout / structure decision, visible code-quality drift in a diff, or a deliverable that is a produced artifact whose correctness lives in the rendered output (figure, PDF, SVG, screenshot, build, deployed response) | **Hygiene** | [`organizing-project-folders`](skills/organizing-project-folders/SKILL.md), [`reviewing-code-quality`](skills/reviewing-code-quality/SKILL.md), [`verifying-final-artifacts`](skills/verifying-final-artifacts/SKILL.md) |
| A trust-bearing or irreversible verdict — ship, block, apply-clearance, a security or authorization call — rests on one reviewer, or on several that cannot fail differently — same model, same brief, same context | **Review panel** — an overlay on the verdict-bearing step, not a cluster | [`running-a-review-panel`](skills/running-a-review-panel/SKILL.md) |
| Planning a multi-stage AI / agentic workflow (workspace, orchestration, repo convention) | **Workflow architecture** — a composing path, not a new cluster (see [`docs/02-operating-system/agentic-workflow-architecture.md`](docs/02-operating-system/agentic-workflow-architecture.md)) | [`organizing-project-folders`](skills/organizing-project-folders/SKILL.md), [`breaking-down-the-work`](skills/breaking-down-the-work/SKILL.md), [`briefing-an-agent`](skills/briefing-an-agent/SKILL.md), [`recording-what-an-agent-did`](skills/recording-what-an-agent-did/SKILL.md) |

**Two front-door lenses run before the matrix, not as clusters.** Ask what *kind* of change this
is ([`docs/02-operating-system/work-type-lens.md`](docs/02-operating-system/work-type-lens.md))
and what *posture* it is being done in
([`docs/02-operating-system/archetype-lens.md`](docs/02-operating-system/archetype-lens.md) —
Prototyper, Builder, Sweeper, Grower, Maintainer). Each archetype has a characteristic drift and
a mode floor, and when the archetype shifts mid-change — the prototype somebody decides to ship —
the change gets re-graded even though the diff did not move. Both lenses are doctrine pages, not
skills; they shape the questions and the mode, then hand off to the matrix below.

All 33 skills are accounted for: 7 Core + 25 ancillary (including reconsideration and SCRAM overlays) + 1 router
([`using-nuclear-grade`](skills/using-nuclear-grade/SKILL.md)). The workflow-architecture
trigger above composes existing skills rather than adding a sixth cluster or a new skill — its
home is the doctrine page, not a new `SKILL.md`. The review-panel row is an overlay for the same
reason: the skill is counted once, inside Agent authority, and the row exists because its own
trigger can fire where that cluster's does not — a human-led release or security review holds no
agent authority and still comes down to one reviewer.

### What each ancillary trigger feels like in practice

- **Agent authority.** Your agent can write files, run commands, call APIs, hold credentials, or
  approve actions in its working set. This cluster is *main-path*, not overlay, for that adopter
  — the trigger is permanent for you. Start from the worked example at
  [`docs/03-worked-examples/ai-agent-tool-permissions/`](docs/03-worked-examples/ai-agent-tool-permissions/);
  read [`docs/04-adoption/agent-authority-model.md`](docs/04-adoption/agent-authority-model.md)
  (especially its self-modification boundary section). When a trust-bearing or
  irreversible verdict in that working set comes down to one reviewer, add
  [`running-a-review-panel`](skills/running-a-review-panel/SKILL.md) — it is the procedure behind
  the panel paragraph in
  [`docs/02-operating-system/evaluation-integrity.md`](docs/02-operating-system/evaluation-integrity.md),
  and it is gated to that consequence, not run by default.
- **Configuration management.** You have artifacts whose accepted version matters — prompts,
  evals, dependency pins, model identifiers, release notes, public docs. The cluster keeps the
  "what is the version we agreed on, and what would invalidate it" question answerable.
- **Claims discipline.** Your repo says things in public that someone might rely on. The cluster
  keeps wording inside its evidence and away from words it cannot back, and
  [`checking-facts`](skills/checking-facts/SKILL.md) keeps the facts underneath that wording true:
  each load-bearing number, quote, version, or behavior traced to a primary source and confirmed
  a second way. See
  [`DISCLAIMER.md`](DISCLAIMER.md) and
  [`docs/00-standards-foundation/compliance-boundaries.md`](docs/00-standards-foundation/compliance-boundaries.md).
- **Incident & deficiency.** Real failures (production outage, data loss, agent did harm) — not
  ordinary bugs. The cluster also covers known problems that will outlive a single change, and
  defects in shared or supplied artifacts that downstream consumers must be told about, not just
  patched locally.
- **Hygiene.** Repo layout, naming, and code-quality drift inside a diff. Lightweight; runs
  often.

---

## The agent-drafts-spec workflow

The packet templates ship empty on purpose, but filling them by hand is *not* the intended
loop. The intended loop is:

```text
user prompt
  -> agent drafts risk.md / proof.md from the query
  -> human edits and approves
  -> agent writes code against the approved spec
  -> human reviews via the validator + the Core habits
```

The human is editor and approver, not typist. This is what makes Quick mode feel like a
speed-up rather than a tax.

For a Standard change the loop still protects requirements, design, and implementation boundaries, but it uses a **frontier review** instead of making the human schedule every reversible step. The agent drafts all currently independent consequential decisions together, retrieves missing facts autonomously, and includes its recommendation, alternatives, evidence, and downstream impact. Dependent decisions wait until their prerequisites resolve. **Reversible mechanical choices** stay delegated.

```text
current decision frontier
  -> requirements/design choices that can be decided now
  -> human approves, revises, or holds the consequential choices
  -> agent resolves dependencies and opens the next frontier
  -> agent builds against the accepted spec and named proof
```

Separate checkpoints remain when a decision materially changes scope, architecture, authority, trust, or release evidence. A small Standard change may combine requirements, design, and plan into one review when the choices are independent and readable. Staging exists to prevent a late discovery from silently rewriting an earlier decision, not to turn the human into a workflow scheduler. The accepted frontier maps into the `plan.md` review checkpoints and preserves who approved what.

**Caution.** An agent that drafts its own spec *and* self-validates it against a structural
check is the "ships green by editing its own test" trap in new clothing. Trust-bearing specs
need an independent approver — a human, or an out-of-band check the agent cannot rewrite. See
the self-modification boundary section in
[`docs/04-adoption/agent-authority-model.md`](docs/04-adoption/agent-authority-model.md).

The same coupling runs downstream of the spec: the agent that builds the change also authors most
of its Verify evidence, the Review narrative, and the Decide framing, so a confident error can
clear every gate it also wrote the input to. The dual of "don't let the agent edit its gate" is
"don't let the agent be the sole author of the gate's input" — make the load-bearing claim's
evidence reproducible or independently authored, scaled to the stakes. See
[`docs/02-operating-system/actor-evidence-independence.md`](docs/02-operating-system/actor-evidence-independence.md).

---

## Where doctrine lives

Different files hold different layers of guidance. Keep each light.

| Layer | Holds | Loaded |
|---|---|---|
| Always-on context (e.g. `CLAUDE.md`, system prompt) | One-line pointers to the vendored skills + a link to your charter | Always-on |
| Adopter [`AGENTS.md`](AGENTS.md) | Authority boundaries + completion standard | When an agent reads repo guidance |
| `.nuclear/charter.md` | The few lasting rules — authority envelope, mission anchor | Per change |
| Per-task context pack | Role, mode, allowed/forbidden actions, required proof, stop conditions | Per task |

This repo's own [`AGENTS.md`](AGENTS.md) is the reference shape: its **completion standard**
always requires changed files, reasoning or change record, evidence, and open gaps, then adds
handoff, intent, decision-right, custody, and claim-boundary details only when triggered. This
avoids performative `not applicable` reporting while keeping consequential work inspectable.
The starter kits ship it trimmed and `<fill-in>`-marked.

---

## The always-on packaging rule

Vendor each Core skill as a file (e.g. `skills/<name>/SKILL.md`) so its **body loads only when
the skill fires**. In always-on context put only a **one-line pointer per skill** — the
description-sized cost.

Run `python tools/ng.py tokens .` for the live measurement; the dated snapshots and method live
in [`docs/05-reference/skills-token-audit.md`](docs/05-reference/skills-token-audit.md). The
descriptions are the bounded always-loaded surface; skill *bodies* load only on invocation.
Pasting a fat doctrine block into always-on context multiplies that cost across every subagent
in a fan-out. The framework rejects that pattern by measurement.

---

## Starter kits

Files beat documentation. Commands beat files. Three drop-in directories:

- [`starter-kit/core/`](starter-kit/core/) — minimum universal kit (Core 7 pointers,
  `AGENTS.md` skeleton, `.nuclear/charter.md` skeleton, Quick templates).
- [`starter-kit/agent-authority/`](starter-kit/agent-authority/) — Core + the Agent-authority
  cluster vendored + context-pack template + a pre-filled PR template.
- [`starter-kit/public-claims/`](starter-kit/public-claims/) — Core + the Claims-discipline
  cluster vendored + a boundary-wording note + a DISCLAIMER skeleton.

Each kit's `README.md` states the trigger condition and a five-line "drop this in" command.

---

## What the validator does and does not do

`python tools/ng.py validate` is a structural lint — it checks that required sections are
present, the placeholder marker is gone, internal links resolve, evidence statuses are set,
and public wording stays inside its boundary. It is not a judgment on whether the code does
what the change record claims. That judgment is [`proving-claims`](skills/proving-claims/SKILL.md)
plus [`checking-release-readiness`](skills/checking-release-readiness/SKILL.md) plus a human
review. See [`docs/02-operating-system/validators.md`](docs/02-operating-system/validators.md)
("human judgment decides engineering adequacy; the validator checks whether the packet exposes
the evidence needed for that judgment").

That split is the whole spine, and it has three parts, not two. **Quality** is the system of
checks that produces evidence. **Verdict** is the accountable decision made from that evidence.
**Accountability** is being able to explain and stand behind that verdict later. The validator
is the first; the Core 7 and a named human are the second; the packet is the third. Under AI
authorship the split matters more, not less — the checks scale with the agent and the verdict
does not. See
[`docs/02-operating-system/quality-verdict-accountability.md`](docs/02-operating-system/quality-verdict-accountability.md).

---

## A note on tone

"Nuclear-grade" names the *standard of care*, not a compliance claim (see
[`DISCLAIMER.md`](DISCLAIMER.md)). When you adopt this, you do not have to adopt the
vocabulary. If the name would mis-calibrate your team — or sound like an assurance claim you
cannot back — rename the local copy. Keep the discipline; drop the branding.

---

## Source-lineage note

This page is an original synthesis of patterns from the wider Nuclear-grade repository. It
does not create assurance, certification, audit evidence, or any guarantee about how a system
should behave. See [`DISCLAIMER.md`](DISCLAIMER.md) and
[`docs/00-standards-foundation/`](docs/00-standards-foundation/) for the boundary discipline
this page sits inside.
