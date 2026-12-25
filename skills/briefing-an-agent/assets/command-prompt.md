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
