---
description: "Prepares focused context for an AI agent, reviewer, verifier, or releaser at the start of a task, with a clear role, goal anchor, authority, evidence to produce, forbidden actions, and stop conditions."
disable-model-invocation: true
---

# ng-context-pack

Portable command prompt generated from `skills/briefing-an-agent/SKILL.md`. To change it, edit the skill and run `nuclear-grade gen-commands`.

## Use when

- An AI agent is about to edit files, run commands, call tools, or prepare release evidence, and needs its role, authority, and stop conditions stated before it starts.
- A reviewer needs a one-screen summary of a Standard change record before beginning the review.
- A long research or build thread has to be boiled down into the context needed to act.

## Do not use when

- The task is a small Quick change, and all the context is already in `risk.md` and `proof.md`.
- The agent has no power to act and only needs a file explained.
- Responsibility for work that is already open is transferring to a new owner. That is a handoff, not a start-of-task briefing -- use `handing-off-work`, which also forces the incoming owner to restate scope, authority, and stop conditions before acting.

## Inputs

- The path to the change record and the chosen mode.
- The direct source or exact quote for the governing request.
- The role: builder, reviewer, verifier, releaser, incident lead, or researcher.
- The task / intended outcome, build method and ownership, frozen inspectable bar, bar custodian, evidence retention location / policy, current largest consequential gap, iteration bound, and fresh artifact to inspect when a targeted improvement cycle is activated.
- The files affected, the allowed commands, the forbidden actions, the approval gates, and the evidence required.
- The deliverable form: files and names, format, required fields and units, coverage, and how it will be checked.
- `docs/02-operating-system/context-packs.md`.

## Prompt text

```text
Build a Nuclear-grade context pack for this work.

Inputs:
- packet: .nuclear/changes/<slug>/
- governing request: <direct source or exact quote>
- role: <builder|reviewer|verifier|releaser|researcher>
- decision question: <one sentence>
- objective: <one paragraph>
- work phase: <explore|candidate|audit|accept>
- targeted improvement cycle active: <yes|no>
- task / intended outcome: <required when active>
- build method and ownership: <independent slices, coupled sequential owner, integration owner>
- frozen inspectable bar: <requirements/reference/benchmark/test and threshold>
- bar custodian / change authority: <who may approve a variance>
- evidence retention location / policy: <where raw/adverse/rejected findings are kept>
- current largest consequential gap: <required when active>
- fresh artifact: <candidate digest and artifact the critic must inspect>
- critic coupling basis: <actor/context/mechanism/authority/resource>
- iteration bound: <rounds/time/tokens and terminal state>
- affected files: <list>
- last completed action:
- changed conditions:
- critical next action and likely error:
- allowed commands/tools: <list>
- forbidden actions: <list>
- do-not-touch targets: <list>
- approval gates: <list>
- required evidence: <commands/links/reviews>
- deliverable form: <files, format, fields/units, coverage, check>
- effective instruction state: <files/rules observed at the latest model or action boundary, with scope, precedence, and load result; otherwise "not observed">

Return a short context pack. Include the mode, the governing request's direct source or exact quote, decision question, goal, work phase, the archetype the brief places the agent in and its characteristic drift, risk summary, basis summary, evidence required, deliverable form and its open points, the effective instruction state and which source wins on conflict, the limits on what the agent may do, forbidden claims, open gaps, the last action completed, what changed, the critical next action, and the next action. When the targeted improvement cycle is active, include every cycle input listed above, the integration owner, and the bounded non-pass terminal state; a fresh critic is not automatically independent and supplies no release authority. Treat summaries as context, not permission. Use a host load event or log when available; otherwise mark instruction state `not observed` rather than inferring it from file presence. If responsibility is changing hands rather than starting fresh, use the `handing-off-work` prompt instead.
```

## Verification

- A reader can answer what they may do, what must stay true, what evidence is required, and when to stop.
- A reader can say what will be handed over, in what form, and how it will be checked, or sees that point marked open.
- An agent starting the work can tell what already happened and what changed, without reading the full chat history.
- The context pack does not ask anyone to load the whole repo or all the standards without a reason.
- Effective instructions come from a host event/log when available, or are marked `not observed` rather than guessed from file presence.

## Full skill

For the process, outputs, escalation, red flags, and source lineage, see `skills/briefing-an-agent/SKILL.md`. This command sets up evidence for engineering review; it does not create compliance, formal V&V, safety, security, certification, or regulatory adequacy (see `DISCLAIMER.md`).
