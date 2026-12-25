# Validators

**Purpose:** This file defines the first deterministic checks that keep Nuclear-grade usable, safe about sources, and low on tokens, without asking an LLM to re-audit everything on every change.

**Status:** A basic checker is built at `../../tools/ng_validate.py`. The richer checks below are still a design spec. This is not a compliance audit or a certification workflow.

---

## 1. Validator principle

Nuclear-grade checkers should check structure, links, evidence status, and language that is not allowed. They should not pretend to decide whether a system is safe, secure, compliant, or ready for regulated use.

The useful split is:

```text
human judgment decides engineering adequacy
validator checks whether the packet exposes the evidence needed for that judgment
```

This is the Quality/Verdict split stated in validator terms: the checker is part of the *system of checks that produces evidence*, never the *decision made from it*. The full three-way separation — quality, verdict, accountability — is in [`quality-verdict-accountability.md`](quality-verdict-accountability.md).

---

## 2. Activation threshold

Run the checker when any of these are true:

- a `.nuclear/changes/<slug>/` packet is opened or updated;
- a PR says a change is ready for review or release;
- a template, source-foundation doc, or worked example changes;
- an AI-assisted change produced docs, code, tests, or release evidence;
- the repo is getting ready for a public release or a README or quickstart update.

**Minimum useful version:** a local script or checklist that fails on missing required files or sections, on compliance claims that are not allowed, on broken internal links, on missing evidence status, and on source-lineage notes that do not point to public URLs.

**Overhead trap:** building a heavy audit engine before the thin evidence spine has proven itself in the worked example.

---

## 3. Validator rule set

| Check | What it verifies | Applies to | Failure condition |
|---|---|---|---|
| Public citation check | Direct citation and source-lineage links are public, open, and linkable, or clearly marked TODO. | Source docs, templates, examples | Paid or private lineage, a missing URL, or an unchecked source shown as checked. |
| Prohibited compliance language | Public docs do not claim formal compliance or certification. | All public docs/templates | Phrases like “NQA-1 compliant,” “NRC compliant,” “ISO compliant,” or similar outside disclaimers/do-not-cite contexts. |
| Activated artifact check | The required packet files exist for the chosen mode. | Change packets | Quick/Standard/Nuclear/Incident/Release mode selected but required files missing. |
| Required section check | Templates keep their purpose, activation threshold, minimum useful version, overhead trap, required links, exit criteria, and source-lineage note. | Templates and examples | A required section is gone or renamed past recognition. |
| Trace-link check | Important claims link to a basis, an implementation, a verification, a release, or a clearly marked gap. | Standard+ packets | A claim has no evidence link and no stated gap. |
| Evidence status check | Evidence is labeled planned / run / passed / failed / blocked / not applicable. | `proof.md`, `verification.md`, `ship.md` | Evidence is written as prose but has no status and no reproducible command or artifact link. |
| AI-assisted change control | The AI's scope, permissions, approvals, custody roles, and five-axis actor–evidence coupling profile are stated when the AI did real work. | AI-assisted packets | AI or tool actions changed code, docs, tests, or release evidence with no scope or no custody/coupling disclosure when strict custody is enabled. |
| Source-map reference check | Source-lineage notes point to `source-map.md` or approved public URLs. | Field guide/templates/examples | A new source shows up with no source-map entry and no public URL. |
| Token/context discipline | Agent context packs stay focused on the mode, the packet, the affected files, and the relevant source excerpts. | Context packs | The prompt or context asks for the whole repo or all standards with no reason to turn that on. |
| CM record visibility | Turned-on CM records name the controlled items, the impact, the baseline, the variance, the OPEX, and the triggers. | CM records | Controlled state changes with no owner, no evidence link, and no re-check trigger. |

**Possible future check (not built): stage-contract structure.** A stage contract (see
[`agentic-workflow-architecture.md`](agentic-workflow-architecture.md)) could be linted
structurally — does each stage name Inputs / Process / Outputs, an enforcement rung, and a
next-stage consumer for each output? That would stay inside the validator principle (structure,
not judgment). It is deliberately deferred: the roadmap keeps the deterministic checker the
default and stages any richer semantic check as an opt-in layer, so a structural stage-contract
check should arrive the same way — and never as a gate the authoring agent can edit (see
[`runtime-enforcement.md`](runtime-enforcement.md)).

**Built opt-in check: evidence-custody disclosure.** For a Standard packet,
`ng validate <packet> --strict-custody` requires the `## Evidence custody and coupling` section and
checks that it names all six custody roles (generated, selected, transformed, captured, retained,
presented), stable uppercase record IDs (for example `E-001` and `C-001`), an explicit yes/no
decisive status, raw artifact, change actor, verifier or witness, complete table-row width, all five
coupling axes (actor, context, mechanism, authority, resource), a basis for every axis, exactly one
classification, and an admissibility/residual-risk disposition. Unselected slash-delimited template
choices, escaped pipe characters, empty custody roles, and unknown decisive values fail. Custody and
profile IDs must match. A coupled actor axis cannot be labeled as independent/diverse verification;
any non-self-check
must declare a verifier or witness distinct from the change actor; and evidence generated, selected,
and presented by the change actor must be classified as a self-check. A decisive
self-check must point to its `ship.md` disposition. Without `--strict-custody`, legacy Standard packets
remain valid; if they include the section, an incomplete or internally inconsistent profile still fails.
This repository does not yet claim mandatory protected enforcement for strict custody. A PR-controlled
validator or packet mode can weaken an in-repository check. Mandatory policy therefore requires a
pinned validator and an expected packet mode supplied outside the candidate's writable tree.

**Built opt-in check: declared two-party integrity.** Recommended for any Standard packet that contains a `pass` claim. `ng validate <packet> --two-party` fails any `pass`
claim in a Standard packet's claim-to-evidence table that has no declared second party. A second
party comes from the custody record (a row whose verifier is none of its change actors and whose
profile is not classified `self-check`). For a claim the custody record does not cover, it can come
from a `## Claim authorship` table (a verifier who is neither the evidence author nor any change
actor the packet declares). Custody governs a claim it covers, so a lighter table cannot override a
self-check. Claims are read from any table with a claim column and a status column, located by
header; emphasis, code spans, and links are stripped, and a status is read by its leading word.
Placeholder verifiers such as `none`, `TBD.`, `<reviewer>`, `self`, or `no separate verifier` count as
empty. The party a verifier is compared against (the custody row's change actor, or the
authorship row's evidence author) must be named too: a placeholder such as `change actor` or `TBD`
there leaves nothing to compare, so that row is not a second party. A strict run fails on a claim row whose status cannot be read, on a claim the custody record
cites but no claim table lists, and when it finds no claim rows at all. Without the flag, existing packets are unaffected, except one that declares a
`## Claim authorship` table, which is held to it. The check compares declared identity strings. It
uses each identity's root to catch common aliases (`Claude`, `claude-opus-5.5`, and
`agent:claude` count as one) and treats generic names (`assistant`, `the agent`, `me`) as no verifier.
That fails closed: two different people sharing a first name read as one, so record verifiers as full,
stable identities such as a handle. When the only second party both generated and verified the
evidence, which is legitimate for an independent reproducer, the coupling-profile disposition must link
`ship.md` so the release decision sees it. What this checks is *declared actor separation*. It does not
check evidence independence (a different generation or selection path) or method independence (a check
that can catch a different failure class); those stay in the five-axis profile and the reviewer's
judgment. Depth and method vocabulary for the `Verification type` column is
in [`verification-methods-and-depth.md`](verification-methods-and-depth.md). Source:
[`../../nuclear_grade/two_party.py`](../../nuclear_grade/two_party.py).

This stays inside the validator principle: it checks that the packet **exposes** custody and coupling,
not that the declared profile is true or adequate. The check is opt-in during migration because a
structural check the authoring agent runs on its own packet is itself actor-controlled evidence. The
independent signal that carries a trust-bearing gate still comes from protected CI, independent
reproduction or diverse verification, and a reviewer with real authority — not from a line the
actor wrote and linted.

**Built output: validation receipt.** `ng validate <packet> --json` prints a versioned
`nuclear-grade.validation-receipt` (schema version 2) instead of the OK/FAILED lines, with the same
exit code. It records the structural result and messages, the strict flags, a SHA-256 for every file in
the packet plus one digest over the set, the repository commit, whether the packet itself has
uncommitted changes, the validator and Python versions, and counts of each evidence status declared in
status columns of `proof.md` or `verification.md`. `open_evidence_items` (fail + gap + deferred +
planned) keeps a structurally passing packet that still carries open gaps from reading as gap-free, the
same reason uber/ADR reports partial coverage as its own state. The digests let an out-of-band rerun
show it checked the same bytes. The receipt is not a signature — anyone who can edit the packet can
regenerate it — and it proves nothing about whether the evidence is adequate, independent, or true.

Schema version 2 adds an `acceptance` block that keeps separate propositions apart and has no overall
"trusted" boolean: record structure; evidence status; per-row claim support (with the weakest status and
advisory notes from the evidence-trust propagation rule); which declared-independence checks ran;
release eligibility; authorized decision; and apply permission. Release eligibility reads `blocked`
(structure invalid, a `fail`, `gap`, or `planned` item, or a claim declared in `basis.md` with no
verification row), `undetermined` (no claim rows could be read, or a row declared in `basis.md` has an id that
cannot be read, so the record cannot be assessed), or `open_to_decision` (with or without deferred items). A
status recorded in any claim row counts whatever the column is called, so a `fail` cannot be lost to a header
the status counter does not read. A claim-row status may be decorated (emphasis, case, a parenthetical, a
trailing explanation) but the cell must be nothing but status words, so prose that mentions one is not a
status. A row with several status cells, such as an expected value beside a verdict, is as strong as its weakest.
Fenced examples and HTML comments are never read as evidence, by the claim readers or the status counter; a comment
marker inside an inline code span is text. The reader follows CommonMark for fences, HTML comment blocks, inline
comments, and code spans. A code span that holds a whole status declaration is an example and is not read; a value
alone in code, as in a status followed by a code-formatted `pass`, is a declaration. It does not model indented
code, fences and comments inside quotes and list items, raw HTML blocks, code spans that run over several lines, or
markup that changes how a status label reads (character references, inline tags, image alt text, link titles), or pipe tables whose rows do not start with a pipe or that sit inside a quote or list item. A table cell that reads as a status only once its character references, inline tags, images, links or escapes are rendered is flagged the same way, and so are HTML processing instructions, declarations and CDATA sections. A backslash-escaped backtick is text, not a code delimiter. A status value that continues onto the next line, a status label that markup spells, and an HTML element a page may not show (hidden or styled, template, noscript, dialog, frames) are reported and withhold eligibility. A table header that markup spells as a status column, several backslashes before a pipe in a table row, and a link reference definition that continues onto the next line are reported the same way. Text after an HTML comment's terminator on the same line is read, because a page shows it, and a reference definition whose title opens on its line and closes on a later one is reported. A status label inside a table cell outside a status, result or outcome column is reported, since neither counter reads it. A table body row without a leading pipe is reported the same way. So is a table delimiter row with fewer than three hyphens in a cell, which a renderer takes as a table and the status counter does not. A pipe after a single backslash stays inside its cell, as a renderer reads it, and a Unicode space reads as a space. Every status declaration on a line is read, and every claims section in `basis.md` is scanned. When a file uses one of those, or leaves a fence or
comment unclosed, the record is `undetermined` instead of guessed. A differential fuzz against a CommonMark renderer
found no document where the reader and the rendered page differ about a status without the reader saying so. A record whose structure is valid but whose evidence
status cannot be read at all is `undetermined`. It never reads "approved": authorized decision and
apply permission are always `not_assessed`, because declared identities in a Markdown file are not
authentication. The propagation rule is advisory input only. Measured over this repository's own
records it would fail 21 of 56 Standard-style records, and it has no dependency edges, so alternatives,
shared assumptions, and conditional validity are not modeled; a typed dependency model comes first.
`ng validate --verify-receipt FILE` reports a stored receipt as `bound`, `stale` (other bytes, an added
or removed file, or another commit), or `invalid` (its digest does not match its own file list, or any
derived field differs from what these bytes yield, or it carries a field the contract does not define, or a
version 2 receipt has no acceptance block). For a version 2 receipt, verification rebuilds the whole receipt from
the packet and the strict flags it declares, then compares the verdict, messages, mode, flags, status counts,
boundary text, file digests, and every acceptance proposition. A schema version other than 1 or 2, or none, is `invalid`; version 1 verifies file digests only and never reads
as eligible. Only where and when it was issued (time, path,
provenance) is not compared; `--expect-commit` checks the commit. Verification shows a receipt matches these bytes
under the checks it declares, so a consumer that requires a check must read the strict flags itself. A receipt that is not a supported version 2 receipt, or whose block claims a decision or apply
permission, reads as `undetermined`. The
fixtures in `tests/test_acceptance_adversarial.py` attack this path by property, and mark two known gaps
(approval replay after a change, and an artifact kept outside the packet) as expected failures.

**Built opt-in check: evidence-conditioned decision authority.** For a Standard packet,
`ng validate <packet> --strict-authority` requires `decision-authority.md` and checks that prepare,
recommend, verify, validate, verdict, accept, apply, reopen, and close each appear exactly once; each
right names a non-null evidence-basis authority; the evidence-basis and allocation tables each occur
once inside their named sections; required episode, result, and reopening scalar fields occur once;
evidence-adjudicative rights cite Evidence IDs declared in
`verification.md`; coded source states use `observed`, `bounded_absence`, `unknown`, or `disputed`;
finite negative claims name a finite scope and time boundary; the policy record declares authority,
custodian, SHA-256 digest, and a calendar-valid, non-expired UTC validity under the validator host clock
(or a concrete non-expiry basis); authority values use the declared vocabulary; and the derived
structural result matches the apply allocation or a blocking override. Unknown, disputed, absent, or
decisive self-check evidence cannot produce `agent_apply_structurally_clearable`, and
`policy_result_indeterminate` never clears application. The check does not authenticate actors or the
declared policy, qualify evidence, prove authorization or independence, bind an approval
cryptographically to an action or effect, prevent replay, or establish effective human control. Those
require protected enforcement and additional implementation outside the writable packet.

For strict-authority records, equivalent Markdown H2 forms, including ATX headings with optional closing hashes or trailing HTML comments and Setext H2 headings, are normalized before required-section counting and extraction. HTML comments are removed, and backtick or tilde fenced examples with up to three leading spaces are ignored, before section, scalar, and table parsing. Raw HTML H2 tags are rejected. Scalar bullets recognize `-`, `+`, and `*` unordered-list markers with up to three leading spaces. This prevents visually conflicting declarations from evading uniqueness checks through the supported Markdown forms; it is not a general-purpose CommonMark parser.

---

## 4. Mode-specific validation gates

### Quick mode

Required checks:

- `risk.md` exists;
- `proof.md` exists;
- the risk states how easy it is to undo, how bad failure is, how easy it is to spot, and the escalation decision;
- the proof has at least one concrete verification step, or a clear reason why looking it over by hand is enough.

Exit criteria:

- all Quick required files exist;
- the proof status is not blank;
- no escalation trigger is left open.

### Standard mode

Required checks:

- `risk.md`, `basis.md`, `plan.md`, `trace.md`, `verification.md`, and `ship.md` exist;
- important claims have an evidence status or a named gap;
- `--strict-custody`, when enabled, confirms that evidence IDs, custody roles, decisive status, matching five-axis profiles, classifications, and dispositions are structurally consistent;
- `--two-party`, when enabled, confirms that every `pass` claim names a verifier distinct from the change actor on evidence not classified as a self-check;
- `--strict-authority`, when enabled, confirms that the activated decision-right record is structurally consistent with declared verification evidence and its apply result;
- trust decisions about a dependency, model, or API are scoped to how you will actually use it;
- the release record names the baseline, the rollback, the monitoring, and the open risks.

Exit criteria:

- the evidence needed to accept or reject the change can be reached from the packet;
- open gaps are closed, accepted by a named reviewer, or they block the ship.

### Nuclear / Incident / Research Board / Release modes

The required checks are stricter, but still scaled to the risk:

- the extra records show up only when they are turned on;
- the consequence-appropriate custody/coupling profile and review authority are recorded when the stakes call for stronger separation;
- OPEX or decision records link back to the basis, tests, monitors, or limits;
- release readiness does not lean on vague “looks good” statements.

Exit criteria:

- the packet makes the decision reviewable without rereading the whole repo;
- future maintainers can see what changed, why, what proved it, and what is still uncertain.

### Activated CM records

The required checks stay light in Public v0:

- each controlled item has a reason for being under control;
- impact screens say whether each item is updated, left alone, deferred, or blocked;
- baseline records name the accepted state and the re-check triggers;
- variance and OPEX records link back to the baseline or to packet evidence.

Exit criteria:

- the controlled state can be reached without rereading the whole repo;
- the checker does not claim to decide whether the configuration management is adequate.

---

## 5. Prohibited-language validator seed list

Flag these when they are used as claims, not as limits or disclaimers:

```text
NQA-1 compliant
ASME compliant
EPRI compliant
IEEE compliant
IEC compliant
ISO compliant
ANSI/ANS compliant
NEI compliant
NRC compliant
DOE compliant
NASA compliant
NIST compliant
CISA compliant
certified quality assurance program
regulatory approval
commercial-grade dedication package
formal V&V
formal verification and validation
NQA-1 evidence
NQA-1 record
quality-assurance record
safety-basis evidence
procurement evidence
```

Allowed places:

- `DISCLAIMER.md`;
- `do-not-cite-directly.md`;
- `compliance-boundaries.md`;
- examples that plainly say “do not claim this.”

Prefer wording like:

> public-source-inspired, original software workflow, evidence-oriented, non-compliance-claiming.

---

## 6. Required links

Validator implementation should reference:

- `docs/00-standards-foundation/source-map.md`
- `docs/00-standards-foundation/compliance-boundaries.md`
- `docs/00-standards-foundation/do-not-cite-directly.md`
- `docs/00-standards-foundation/public-citation-strategy.md`
- `docs/01-field-guide/source-to-concept-crosswalk.md`
- `docs/02-operating-system/activation-thresholds.md`
- `docs/02-operating-system/change-control-packets.md`
- active packet files under `.nuclear/changes/<slug>/`

---

## 7. Source-lineage note

This checker design is an original software workflow. It draws on public source families mapped in `source-map.md`: public nuclear and federal configuration and quality-assurance ideas, NRC public software assurance guidance, NIST SSDF and supply-chain risk guidance, CISA secure-by-design and SBOM materials, NASA software and systems engineering guidance, and open software assurance sources such as SLSA, OpenSSF, OWASP, SPDX, and CycloneDX.

It does not implement, certify, or claim compliance with those sources.
