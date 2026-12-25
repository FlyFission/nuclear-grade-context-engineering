"""Nuclear-grade command-line helper.

This tool sets up and checks evidence records for a change. It does not decide
engineering adequacy, safety, security, compliance, or verification and validation.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nuclear_grade import consequence, gen_commands
from nuclear_grade.badge import build_badge, summarize
from nuclear_grade.efficacy import run_all as run_efficacy
from nuclear_grade.metrics import build_inventory
from nuclear_grade.ng_validate import (
    PLACEHOLDER_MARKER,
    check_internal_links,
    detect_packet_mode,
    has_closure_note,
    validate_packet,
)
from nuclear_grade.receipt import (
    acceptance_summary,
    build_receipt,
    is_open_to_decision,
    verify_receipt,
)
from nuclear_grade.skill_catalog import CatalogError, load_catalog, load_yaml_projections
from nuclear_grade.tokens import (
    build_report,
    check_budgets,
    cost_per_signal,
    count_tokens,
    load_budgets,
    phrase_frequency,
    split_frontmatter,
)

PACKAGE_DIR = Path(__file__).resolve().parent
REPO_ROOT = PACKAGE_DIR.parent
BUNDLED_ROOT = PACKAGE_DIR / "_bundled"
CATALOG_ROOT = REPO_ROOT if (REPO_ROOT / "skill-catalog.json").is_file() else BUNDLED_ROOT


def _load_distribution_catalog():
    """Load catalog lazily so diagnostics and help survive a malformed catalog."""

    return load_catalog(CATALOG_ROOT)


def _resolve_resource_root(name: str) -> Path:
    """Return the directory holding bundled resources ('templates', 'skills', 'commands').

    Prefers the repo-relative path when running from a source checkout; falls back
    to the wheel-bundled copy under nuclear_grade/_bundled/.
    """

    repo_path = REPO_ROOT / name
    if repo_path.is_dir():
        return repo_path
    bundled = BUNDLED_ROOT / name
    return bundled


SKILLS = _resolve_resource_root("skills")
COMMANDS = _resolve_resource_root("commands")
# Sources for the opt-in `init --agents` and `init --hook` add-ons.
STARTER_AGENTS = _resolve_resource_root("starter-kit") / "core" / "AGENTS.md"
GATE_SCRIPT = _resolve_resource_root("hooks") / "pre_tool_use.py"

# The Claude Code PreToolUse entry for the blocking gate. HOOKS.md, the
# nuclear-grade-guard plugin's hooks/hooks.json, and `init --hook` share these
# values; tests/test_plugin_packaging.py fails if they drift apart.
GATE_MATCHER = "Write|Edit|MultiEdit|NotebookEdit|Bash|PowerShell"
GATE_TIMEOUT_SECONDS = 10
PROJECT_GATE_SCRIPT = "${CLAUDE_PROJECT_DIR}/.claude/hooks/pre_tool_use.py"
INIT_ADDONS = ("agents", "hook", "ci")


def gate_hook_entry(script: str) -> dict:
    """One PreToolUse matcher group that runs the gate in exec form and blocks the
    tool call if the gate itself fails or times out."""
    return {
        "matcher": GATE_MATCHER,
        "hooks": [
            {
                "type": "command",
                "command": "python3",
                "args": [script],
                "timeout": GATE_TIMEOUT_SECONDS,
                "onFailure": "block",
            }
        ],
    }

QUICK_FILES = ("risk.md", "proof.md")
STANDARD_FILES = ("risk.md", "basis.md", "plan.md", "trace.md", "verification.md", "ship.md")
CM_FILES = ("controlled-items.md", "change-impact.md", "baseline.md", "variance.md", "opex.md")
GOLDEN_PATH_FILES = (
    "questioning-attitude.md",
    "spec.md",
    "turnover.md",
    "self-check.md",
    "decision.md",
    "intent.md",
    "deficiency.md",
)
OPTIONAL_FILES = (
    "standard/decision-authority.md",
    "standard/supplier-trust.md",
    "standard/red-team.md",
    "standard/execution-trace.md",
    "standard/wbs.md",
    "standard/incident.md",
    "standard/stage-contract.md",
)
MODE_FILES = {
    "quick": QUICK_FILES,
    "standard": STANDARD_FILES,
    "cm": CM_FILES,
    "golden-path": GOLDEN_PATH_FILES,
}

# --- `ng install`: cross-tool skill distribution --------------------------------
# Skills auto-surface in each tool by their frontmatter `description` (the model
# picks them when a request matches). The lean ``--core`` profile is declared in
# skill-catalog.json and ships the always-first router plus the Core 7 dispositions;
# ``--full`` ships every promoted skill. Lifecycle status, not folder enumeration,
# controls both profiles. Catalog loading stays inside commands so malformed metadata
# cannot block `--help` or `doctor` at module import time.

INSTALL_TOOLS = ("codex", "claude", "cursor", "windsurf", "vscode", "gemini", "opencode")
TOOL_LABELS = {
    "codex": "Codex CLI",
    "claude": "Claude Code",
    "cursor": "Cursor",
    "windsurf": "Windsurf",
    "vscode": "VS Code + Copilot",
    "gemini": "Gemini CLI",
    "opencode": "OpenCode",
}
# Skill-directory paths confirmed against each tool's current docs (Codex, Claude
# Code, Cursor, Windsurf). VS Code's project path (.github/skills) is confirmed,
# but its user-scope path is a best-known default, so VS Code stays unverified:
# unverified tools print a "verify / override with --dest" note so a wrong default
# is obvious and recoverable rather than silently writing to the wrong place.
# Gemini CLI's paths match its docs but have not been checked in a live Gemini
# CLI session, so it stays unverified too. The same goes for OpenCode.
VERIFIED_TOOLS = frozenset({"codex", "claude", "cursor", "windsurf"})
INSTALL_MANIFEST = ".nuclear-grade-install.json"

REQUIRED_PUBLIC_FILES = (
    "README.md",
    "DISCLAIMER.md",
    "LICENSE",
    "INSTALL.md",
    "QUICKSTART.md",
    "WORKFLOWS.md",
    "SKILLS.md",
    "COMMANDS.md",
    "EXAMPLES.md",
    "ROADMAP.md",
    "SUPPORT.md",
    "GOVERNANCE.md",
    "AGENTS.md",
    "SECURITY.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "CORE.md",
    "MAXIMS.md",
)
REQUIRED_SKILL_SECTIONS = (
    "## Overview",
    "## Decision contract",
    "## When to Use",
    "## When Not to Use",
    "## Inputs",
    "## Process",
    "## Outputs",
    "## Verification",
    "## Escalation",
    "## Common Rationalizations",
    "## Red Flags",
    "## Source-lineage note",
)
# Command cards are generated from skills (see nuclear_grade/gen_commands.py), so
# the required-section contract is single-sourced there. When commands became
# generated, the card dropped from ten hand-authored sections to five projected
# ones; the dropped material (purpose, files, expected outputs, the verification
# command, failure modes, legal note) now lives in the skill the card points to.
REQUIRED_COMMAND_SECTIONS = gen_commands.REQUIRED_CARD_SECTIONS

# A skill's `## Decision contract` block is the compact receipt every run must emit:
# the claim checked, the artifact observed, the decision affected (with its tier), the
# failure class, and the next action. The labels are load-bearing -- a reviewer (and
# this lint) reads them to learn what running the skill could change. The tier keeps
# the control loop from becoming audit-the-audit: only `block` and `warn` are promoted
# into the operator receipt (`ng decisions`); `observe` stays in telemetry. Tiers are
# declarable, but a skill demoting itself to noise is not: a check that never moves a
# decision is surfaced by measurement (`ng eval`/`ng tokens`) over runs, because a
# guard inside the writable set is a suggestion the author can edit.
DECISION_CONTRACT_LABELS = (
    "**Claim checked:**",
    "**Artifact observed:**",
    "**Decision affected:**",
    "**Failure class:**",
    "**Next action:**",
)
DECISION_TIERS = ("block", "warn", "observe")
# Promoted into the operator receipt; the rest (observe) stays in telemetry.
DECISION_RECEIPT_TIERS = ("block", "warn")
DECISION_TIER_PATTERN = re.compile(
    r"\*\*Decision affected:\*\*\s*(block|warn|observe)\b", re.IGNORECASE
)
DECISION_TEXT_PATTERN = re.compile(r"\*\*Decision affected:\*\*\s*(.+)")

MODE_DEFAULT_BLOCK = {
    "quick": "## Selected mode\n\n- **Mode:** Quick\n",
    "standard": "## Selected mode\n\n- **Mode:** Standard\n",
}

CHARTER_TEMPLATE = (
    "# Charter\n\n"
    "**Version:** 1.0.0\n"
    "**Ratified:** <date>\n"
    "**Last amended:** <date>\n\n"
    "The lasting, non-negotiable rules for how work is done here, no matter the change. "
    "A mission anchor says what one change is for; the charter says how every change must be carried out. "
    "It is advisory in the tooling, but it is the standard a reviewer and an agent are expected to hold. Apply it in proportion to the stakes.\n\n"
    "## Articles\n\n"
    "1. Ownership: one named person owns each change and its evidence.\n"
    "2. Face facts: report what is actually true, not what you hoped would be true.\n"
    "3. Rising standards: never let a slip become the new normal; a small erosion is a finding.\n"
    "4. Formality: follow the procedure; if you must deviate, write it down and decide it out loud, never in silence.\n"
    "5. Technical depth: the owner understands the details, not just the summary.\n"
    "6. Honest reporting: bad news travels up fast and unchanged.\n"
    "7. Questioning attitude: challenge the assumptions before you act.\n"
    "8. Evidence over persuasion: every claim carries reproducible evidence or a labeled gap.\n"
    "9. Graded rigor: match the controls to the stakes.\n"
    "10. Baseline discipline: the approved version is written down, and changes to it are controlled.\n\n"
    "## Amendment log\n\n"
    "- 1.0.0 (<date>): Initial charter.\n\n"
    "This charter records principles for engineering review. It does not create compliance, formal "
    "V&V, safety, security, certification, or regulatory adequacy.\n"
)

MISSION_TEMPLATE = (
    "# Workspace mission anchor\n\n"
    "The lasting goal this workspace serves. Each change record names its own "
    "`## Mission anchor`; this file is the goal those changes trace back up to. Restate it after any "
    "context reset so the goal survives even when the context is lost.\n\n"
    "- Objective: <the lasting goal this workspace serves>\n"
    "- Success criteria: <what you can observe that proves the goal is met>\n"
    "- Non-goals / forbidden directions: <what is clearly out of scope and off-limits>\n\n"
    "This anchor records intent for engineering review. It does not create compliance, formal V&V, "
    "safety, security, certification, or regulatory adequacy.\n"
)

CI_WORKFLOW_TEMPLATE = """\
# Nuclear-grade out-of-band change-record gate (only with branch protection).
#
# The OUT-OF-BAND gate: it runs in CI and checks that change records are
# STRUCTURALLY complete. It does not decide engineering adequacy, safety,
# security, or compliance. In-session skills and local hooks remain actor-controlled
# or advisory; this workflow is the external control that bites -- but only
# when branch protection makes it bite (see below).
#
# IMPORTANT: on a `pull_request` run this workflow executes from the PR's own
# code, so the same PR can edit this file (e.g. drop the validate step) while
# keeping the check name. The "the author cannot edit the check" property holds
# ONLY if branch protection requires this check, requires review, and restricts
# who can change `.github/workflows/` -- e.g. a CODEOWNERS rule on that path plus
# "require review from Code Owners". Without that, this gate is advisory.
#
# (This is why the trigger stays `pull_request` and NOT `pull_request_target`:
# the latter would run a fork PR's checkout in the base-branch context WITH a
# write token and secrets -- a privilege-escalation/exfil vector. The right fix
# for "the author controls this file" is branch protection, not a riskier trigger.)
#
# Hardening: the job runs with a read-only token (least privilege); the trigger
# is `pull_request`, so a fork PR never runs with a write token or repository
# secrets; and the job references none. Pin each action below to a full commit
# SHA for production immutability.
name: Nuclear-grade change records

on:
  pull_request:

permissions:
  contents: read

jobs:
  validate-change-records:
    runs-on: ubuntu-latest
    steps:
      - name: Check out repository
        uses: actions/checkout@v4  # pin to a full commit SHA for production

      - name: Set up Python
        uses: actions/setup-python@v5  # pin to a full commit SHA for production
        with:
          python-version: "3.12"

      - name: Install the validator
        # Pinned to the version that generated this workflow, so this required gate
        # stays reproducible (an unpinned install could change validation on a future
        # release with no repo change). Not on PyPI in your setup? Install from source
        # pinned to the same tag instead:
        #   pip install "nuclear-grade @ git+https://github.com/FlyFission/nuclear-grade-context-engineering@vNG_VERSION"
        run: |
          python -m pip install --upgrade pip
          python -m pip install "nuclear-grade==NG_VERSION"

      - name: Validate every change record
        shell: bash
        run: |
          set -euo pipefail
          shopt -s nullglob
          found=0
          for packet in .nuclear/changes/*/; do
            # Skip packets deliberately closed via the documented closure path
            # (a `NUCLEAR-GRADE-CLOSED: <rationale>` line). They are kept for audit
            # history; the validator still rejects their unfilled fields, so closing
            # a record -- not deleting it -- must not block this gate forever.
            # Same rule as `ng status` and `ng badge`: only the record's top-level .md files.
            if grep -qsE '^[[:space:]]*NUCLEAR-GRADE-CLOSED:[[:space:]]*[^[:space:]]' "$packet"*.md /dev/null; then
              echo "Skipping closed record: $packet"
              continue
            fi
            echo "Validating $packet"
            nuclear-grade validate "$packet"
            found=1
          done
          if [ "$found" -eq 0 ]; then
            echo "No open change records under .nuclear/changes/ -- nothing to validate."
          fi
"""


@dataclass(frozen=True)
class PlannedWrite:
    path: Path
    content: str | None = None
    source: Path | None = None
    is_dir: bool = False


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.handler(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Nuclear-grade helper. Checks whether evidence is visible. It does not decide "
            "engineering adequacy, safety, compliance, or formal V&V."
        )
    )
    subcommands = parser.add_subparsers(dest="command", required=True)

    init_parser = subcommands.add_parser("init", help="Initialize .nuclear workspace files.")
    init_parser.add_argument("repo", nargs="?", default=".", type=Path)
    init_parser.add_argument("--dry-run", action="store_true")
    init_parser.add_argument("--yes", action="store_true", help="Overwrite managed files when needed.")
    init_parser.add_argument(
        "--agents", action="store_true", help="Also copy the starter AGENTS.md into the repo root."
    )
    init_parser.add_argument(
        "--hook",
        action="store_true",
        help="Also install the PreToolUse gate for Claude Code (.claude/hooks/ and .claude/settings.json).",
    )
    init_parser.add_argument(
        "--ci", action="store_true", help="Also write the out-of-band CI workflow (the same file as scaffold-ci)."
    )
    init_parser.add_argument("--all", action="store_true", help="Same as --agents --hook --ci.")
    init_parser.set_defaults(handler=handle_init)

    new_parser = subcommands.add_parser("new", help="Create a packet (quick, standard, cm, or golden-path).")
    new_parser.add_argument("slug")
    new_parser.add_argument(
        "--mode",
        required=True,
        choices=("quick", "standard", "cm", "golden-path"),
    )
    new_parser.add_argument("--repo", default=".", type=Path)
    new_parser.add_argument("--force", action="store_true")
    new_parser.set_defaults(handler=handle_new)

    validate_parser = subcommands.add_parser("validate", help="Validate a change packet.")
    validate_parser.add_argument("packet", type=Path)
    validate_parser.add_argument(
        "--json",
        action="store_true",
        help="Print a versioned JSON receipt (file digests, git state, evidence-status counts) "
        "instead of OK/FAILED lines. Exit codes are unchanged.",
    )
    validate_parser.add_argument(
        "--require-eligible",
        action="store_true",
        help="Exit 1 unless the acceptance block reads open_to_decision (or with open items). "
        "Without it, exit codes keep their old meaning: record structure only. Even with it, "
        "the result is not an approval.",
    )
    validate_parser.add_argument(
        "--verify-receipt",
        type=Path,
        metavar="FILE",
        help="Check a stored receipt against the packet as it is now. Prints bound, stale, or "
        "invalid, and exits 1 unless bound.",
    )
    validate_parser.add_argument(
        "--expect-commit",
        metavar="SHA",
        help="With --verify-receipt, also require the receipt to have been issued at this commit.",
    )
    validate_parser.add_argument(
        "--strict-custody",
        action="store_true",
        help="Require evidence-custody and five-axis coupling disclosure for Standard packets.",
    )
    validate_parser.add_argument(
        "--strict-authority",
        action="store_true",
        help="Require and validate an evidence-conditioned decision-authority record for Standard packets.",
    )
    validate_parser.add_argument(
        "--two-party",
        action="store_true",
        help="Declared two-party integrity check: every `pass` claim in a Standard packet must name a "
        "verifier distinct from its change actor (declared identities, not proof of independence). "
        "Recommended for any Standard packet that contains a pass claim.",
    )
    validate_parser.add_argument(
        "--before-review", action="store_true",
        help="Require a pinned v1 review run and admit its proposed next attempt before a model call.",
    )
    validate_parser.set_defaults(handler=handle_validate)

    doctor_parser = subcommands.add_parser("doctor", help="Check repo installation health.")
    doctor_parser.add_argument("repo", nargs="?", default=".", type=Path)
    doctor_parser.set_defaults(handler=handle_doctor)

    list_parser = subcommands.add_parser("list", help="List modes, skills, commands, and templates.")
    list_parser.set_defaults(handler=handle_list)

    status_parser = subcommands.add_parser("status", help="List active packets and detected modes.")
    status_parser.add_argument("repo", nargs="?", default=".", type=Path)
    status_parser.set_defaults(handler=handle_status)

    migrate_parser = subcommands.add_parser(
        "migrate",
        help="Insert a `## Selected mode` block into a legacy packet's risk.md.",
    )
    migrate_parser.add_argument("packet", type=Path)
    migrate_parser.add_argument(
        "--default",
        choices=("quick", "standard"),
        default=None,
        help="Mode to record only when the packet's files do not show it (default: quick).",
    )
    migrate_parser.set_defaults(handler=handle_migrate)

    scaffold_parser = subcommands.add_parser(
        "scaffold-ci",
        help="Write a hardened GitHub Actions workflow that validates change records as an out-of-band gate.",
    )
    scaffold_parser.add_argument("repo", nargs="?", default=".", type=Path)
    scaffold_parser.add_argument("--dry-run", action="store_true")
    scaffold_parser.add_argument("--force", action="store_true", help="Overwrite an existing workflow file.")
    scaffold_parser.set_defaults(handler=handle_scaffold_ci)

    eval_parser = subcommands.add_parser(
        "eval",
        help="Score worked-example artifacts for the decision signals they claim to teach.",
    )
    eval_parser.add_argument("repo", nargs="?", default=".", type=Path)
    eval_parser.set_defaults(handler=handle_eval)

    tokens_parser = subcommands.add_parser(
        "tokens",
        help="Audit prose token cost and enforce per-file token budgets.",
    )
    tokens_parser.add_argument("repo", nargs="?", default=".", type=Path)
    tokens_parser.set_defaults(handler=handle_tokens)

    install_parser = subcommands.add_parser(
        "install",
        help="Install skills into a tool's skills directory so they auto-surface (codex, claude, cursor, windsurf, vscode).",
    )
    install_parser.add_argument("tool", choices=INSTALL_TOOLS)
    profile_group = install_parser.add_mutually_exclusive_group()
    profile_group.add_argument(
        "--core",
        dest="full",
        action="store_false",
        help="Install the lean Core set: the router + Core 7 (default).",
    )
    profile_group.add_argument(
        "--full",
        dest="full",
        action="store_true",
        help="Install every skill.",
    )
    install_parser.set_defaults(full=False)
    install_parser.add_argument(
        "--scope",
        choices=("user", "project"),
        default="user",
        help="user = available in every project (default); project = inside --repo.",
    )
    install_parser.add_argument("--repo", default=".", type=Path, help="Repo root for --scope project.")
    install_parser.add_argument("--dest", default=None, help="Override the destination skills directory.")
    install_parser.add_argument("--dry-run", action="store_true")
    install_parser.set_defaults(handler=handle_install)

    mcp_config_parser = subcommands.add_parser(
        "mcp-config",
        help="Print the MCP server config to register nuclear-grade's checks as tools (codex, claude, cursor, windsurf, vscode).",
    )
    mcp_config_parser.add_argument("tool", choices=INSTALL_TOOLS)
    mcp_config_parser.set_defaults(handler=handle_mcp_config)

    metrics_parser = subcommands.add_parser(
        "metrics",
        help="Count the repo's parts (skills, commands, docs, templates, records) for a before/after comparison.",
    )
    metrics_parser.add_argument("repo", nargs="?", default=".", type=Path)
    metrics_parser.set_defaults(handler=handle_metrics)

    gen_commands_parser = subcommands.add_parser(
        "gen-commands",
        help="Generate commands/*.md cards from skills/*/SKILL.md (the single source).",
    )
    gen_commands_parser.add_argument("repo", nargs="?", default=".", type=Path)
    gen_commands_parser.add_argument(
        "--check",
        action="store_true",
        help="Report drift between the cards and their skills instead of writing (for CI).",
    )
    gen_commands_parser.set_defaults(handler=handle_gen_commands)

    decisions_parser = subcommands.add_parser(
        "decisions",
        help="Operator receipt: the block/warn decision each skill can move (observe stays in telemetry).",
    )
    decisions_parser.add_argument("repo", nargs="?", default=".", type=Path)
    decisions_parser.add_argument(
        "--all",
        action="store_true",
        help="Also list observe-class skills held in telemetry, not just the promoted receipt.",
    )
    decisions_parser.set_defaults(handler=handle_decisions)

    badge_parser = subcommands.add_parser(
        "badge",
        help="Write a shields.io endpoint badge summarizing change records and open evidence items.",
    )
    badge_parser.add_argument("repo", nargs="?", default=".", type=Path)
    badge_parser.add_argument(
        "--out", type=Path, default=None, help="Write the JSON here (e.g. .nuclear/badge.json) instead of stdout."
    )
    badge_parser.set_defaults(handler=handle_badge)

    required_parser = subcommands.add_parser(
        "required-mode",
        help="Required change-record mode for a diff, from the consequence policy (structural check).",
    )
    required_parser.add_argument("--repo", type=Path, default=Path("."))
    required_parser.add_argument(
        "--base", default=None, help="Base ref. Default: merge-base of HEAD with origin/main, then main."
    )
    required_parser.add_argument(
        "--head", default=None, help="Head ref; must be checked out in --repo. Default: the working tree."
    )
    required_parser.add_argument(
        "--policy-ref",
        default="base",
        help="Where to read .nuclear/consequence-policy.json: base (default), head, WORKTREE, or a ref.",
    )
    required_parser.add_argument(
        "--policy-file", type=Path, default=None, help="Read the policy from this file instead (backtests)."
    )
    required_parser.add_argument(
        "--approvals-json",
        type=Path,
        default=None,
        help="PR reviews as returned by the GitHub API (a JSON list); CI supplies this.",
    )
    required_parser.add_argument("--pr-author", default=None, help="PR author login; CI supplies this.")
    required_parser.add_argument("--json", action="store_true", help="Print the JSON receipt.")
    required_parser.add_argument("--advisory", action="store_true", help="Report the verdict but exit 0.")
    required_parser.add_argument(
        "--print-table", action="store_true", help="Print the policy as a Markdown table and exit."
    )
    required_parser.set_defaults(handler=handle_required_mode)

    return parser


def handle_init(args: argparse.Namespace) -> int:
    repo = args.repo.resolve()
    writes = [
        PlannedWrite(repo / ".nuclear", is_dir=True),
        PlannedWrite(repo / ".nuclear" / "changes", is_dir=True),
        PlannedWrite(
            repo / ".nuclear" / "README.md",
            content=(
                "# Nuclear-grade workspace\n\n"
                "Change records live in `changes/<slug>/`.\n\n"
                "This workspace stores evidence for engineering review. It does not "
                "create compliance, formal V&V, safety, security, or regulatory adequacy.\n"
            ),
        ),
        PlannedWrite(repo / ".nuclear" / "charter.md", content=CHARTER_TEMPLATE),
        PlannedWrite(repo / ".nuclear" / "mission.md", content=MISSION_TEMPLATE),
    ]
    addons = [name for name in INIT_ADDONS if getattr(args, "all", False) or getattr(args, name, False)]
    if not addons:
        # Plain `init` keeps its original contract: refuse to touch existing files without --yes.
        return apply_writes(writes, dry_run=args.dry_run, overwrite=args.yes)

    settings_path = repo / ".claude" / "settings.json"
    settings = None
    if "hook" in addons:
        settings, error = plan_gate_settings(settings_path)
        if error:
            print(error, file=sys.stderr)
            return 2

    # With an add-on, `init` works in a repo that was initialized earlier: workspace files
    # that already exist are always kept, and an existing add-on file is kept unless --yes.
    for write in writes:
        if not write.is_dir and write.path.exists():
            print(f"kept existing: {write.path}")
    writes = [write for write in writes if write.is_dir or not write.path.exists()]
    if "agents" in addons:
        writes.append(PlannedWrite(repo / "AGENTS.md", source=STARTER_AGENTS))
    if "hook" in addons:
        writes.append(PlannedWrite(repo / ".claude" / "hooks", is_dir=True))
        writes.append(PlannedWrite(repo / ".claude" / "hooks" / GATE_SCRIPT.name, source=GATE_SCRIPT))
    if "ci" in addons:
        writes.extend(ci_writes(repo))

    code = apply_writes(writes, dry_run=args.dry_run, overwrite=args.yes, keep_existing=True)
    if code or "hook" not in addons:
        return code
    if settings is None:
        print(f"already registered: PreToolUse gate in {settings_path}")
    elif args.dry_run:
        verb = "update" if settings_path.exists() else "create"
        print(f"would {verb}: {settings_path} (add the PreToolUse gate entry)")
    else:
        verb = "updated" if settings_path.exists() else "created"
        settings_path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
        print(f"{verb}: {settings_path} (added the PreToolUse gate entry)")
        print("Start a new Claude Code session so it loads the gate; it needs python3 on PATH. See HOOKS.md.")
    return 0


def plan_gate_settings(path: Path) -> tuple[dict | None, str | None]:
    """Merge the gate's PreToolUse entry into a Claude Code settings file.

    Returns (settings to write, None), or (None, None) when an entry already runs
    pre_tool_use.py, or (None, error) when the file cannot be merged safely. Every
    other key and hook in the file is kept as it is.
    """
    data: dict = {}
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            return None, f"cannot merge {path}: not readable JSON ({type(exc).__name__}). Add the entry by hand; see HOOKS.md."
        if not isinstance(data, dict):
            return None, f"cannot merge {path}: the top level is not a JSON object. Add the entry by hand; see HOOKS.md."
    hooks = data.get("hooks", {})
    entries = hooks.get("PreToolUse", []) if isinstance(hooks, dict) else None
    if not isinstance(entries, list):
        return None, f"cannot merge {path}: `hooks` or `hooks.PreToolUse` has an unexpected shape. Add the entry by hand; see HOOKS.md."
    if any(GATE_SCRIPT.name in json.dumps(entry) for entry in entries):
        return None, None
    merged = dict(data)
    merged["hooks"] = {**hooks, "PreToolUse": [*entries, gate_hook_entry(PROJECT_GATE_SCRIPT)]}
    return merged, None


def _validator_version() -> str:
    """The nuclear-grade version to pin the generated gate to, so a required check
    stays reproducible.

    Prefer the source checkout's ``pyproject.toml`` (guarded to *this* package): when
    ``scaffold-ci`` runs via the repo-local ``tools/ng.py`` wrapper, the checkout is the
    version actually being executed, whereas ``importlib.metadata`` reads whatever
    distribution is installed in the environment -- which may be an older wheel and would
    pin the gate to a stale validator. Fall back to installed metadata only when there is
    no matching checkout (e.g. the console script run from a wheel); otherwise return ""
    and the generator emits an unpinned install."""
    try:
        import tomllib

        pyproject = REPO_ROOT / "pyproject.toml"
        if pyproject.is_file():
            project = tomllib.loads(pyproject.read_text(encoding="utf-8")).get("project", {})
            if project.get("name") == "nuclear-grade" and project.get("version"):
                return str(project["version"])
    except Exception:
        pass
    try:
        from importlib.metadata import PackageNotFoundError, version

        try:
            return version("nuclear-grade")
        except PackageNotFoundError:
            return ""
    except Exception:
        return ""


def handle_scaffold_ci(args: argparse.Namespace) -> int:
    return apply_writes(ci_writes(args.repo.resolve()), dry_run=args.dry_run, overwrite=args.force)


def ci_writes(repo: Path) -> list[PlannedWrite]:
    """The planned writes for the out-of-band CI workflow (shared by scaffold-ci and init --ci)."""
    pinned = _validator_version()
    content = CI_WORKFLOW_TEMPLATE
    if pinned:
        content = content.replace("nuclear-grade==NG_VERSION", f"nuclear-grade=={pinned}")
        content = content.replace("@vNG_VERSION", f"@v{pinned}")
    else:
        # No discoverable version: keep the workflow working, unpinned.
        content = content.replace("nuclear-grade==NG_VERSION", "nuclear-grade")
        content = content.replace("@vNG_VERSION", "@main")
    workflow = repo / ".github" / "workflows" / "nuclear-grade.yml"
    return [
        PlannedWrite(repo / ".github" / "workflows", is_dir=True),
        PlannedWrite(workflow, content=content),
    ]


def _vscode_user_skills() -> Path:
    """VS Code + GitHub Copilot user-scope skills dir.

    Windows uses %APPDATA%\\github-copilot\\skills; elsewhere
    ~/.config/github-copilot/skills.
    """

    appdata = os.environ.get("APPDATA")
    if appdata:
        return Path(appdata) / "github-copilot" / "skills"
    return Path.home() / ".config" / "github-copilot" / "skills"


def install_dest(tool: str, scope: str, repo: Path) -> Path:
    """Resolve the skills directory a tool reads, for the requested scope.

    `user` scope installs once for every project; `project` scope installs inside
    one repo. Paths are each tool's documented skills location as of 2026-06.
    Codex/Claude/Cursor are doc-confirmed; Windsurf-user and VS Code paths are
    best-known. Override any of them with --dest.
    """

    home = Path.home()
    if tool == "codex":
        # Codex scans .agents/skills from the cwd up to the repo root (project)
        # and $HOME/.agents/skills (user). See developers.openai.com/codex/skills.
        return (repo / ".agents" / "skills") if scope == "project" else (home / ".agents" / "skills")
    if tool == "claude":
        return (repo / ".claude" / "skills") if scope == "project" else (home / ".claude" / "skills")
    if tool == "cursor":
        return (repo / ".cursor" / "skills") if scope == "project" else (home / ".cursor" / "skills")
    if tool == "windsurf":
        # Project: .windsurf/skills. User: ~/.codeium/windsurf/skills.
        return (repo / ".windsurf" / "skills") if scope == "project" else (home / ".codeium" / "windsurf" / "skills")
    if tool == "vscode":
        # VS Code + Copilot: project .github/skills (team-shared); user ~/.config/github-copilot/skills.
        return (repo / ".github" / "skills") if scope == "project" else _vscode_user_skills()
    if tool == "gemini":
        # Gemini CLI reads .gemini/skills (workspace) and ~/.gemini/skills (user).
        # See https://geminicli.com/docs/cli/skills/
        return (repo / ".gemini" / "skills") if scope == "project" else (home / ".gemini" / "skills")
    if tool == "opencode":
        # OpenCode reads .opencode/skills (project) and ~/.config/opencode/skills
        # (global). See https://opencode.ai/docs/skills
        return (repo / ".opencode" / "skills") if scope == "project" else (home / ".config" / "opencode" / "skills")
    raise ValueError(f"unknown tool: {tool}")


def handle_install(args: argparse.Namespace) -> int:
    try:
        skill_catalog = _load_distribution_catalog()
    except CatalogError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if args.full:
        names = [entry.id for entry in skill_catalog.promoted]
        profile = "full"
    else:
        names = [entry.id for entry in skill_catalog.profile("core")]
        profile = "core"

    missing = [name for name in names if not (SKILLS / name / "SKILL.md").is_file()]
    if missing:
        print(f"missing source skills: {', '.join(sorted(missing))}", file=sys.stderr)
        return 2

    repo = args.repo.resolve()
    dest = Path(args.dest).expanduser().resolve() if args.dest is not None else install_dest(args.tool, args.scope, repo)

    manifest_path = dest / INSTALL_MANIFEST
    if manifest_path.is_file():
        try:
            installed_state = json.loads(manifest_path.read_text(encoding="utf-8"))
            previous_names = installed_state["skills"]
            if (
                installed_state.get("schema_version") != 1
                or not isinstance(previous_names, list)
                or any(
                    not isinstance(name, str)
                    or not name
                    or Path(name).name != name
                    or name in {".", ".."}
                    for name in previous_names
                )
            ):
                raise ValueError("invalid install manifest shape")
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
            print(
                f"cannot reconcile previous Nuclear-grade install at {dest}: {exc}; "
                f"inspect or remove {manifest_path}",
                file=sys.stderr,
            )
            return 2
        stale = sorted(
            name for name in set(previous_names) - set(names) if (dest / name).exists()
        )
        if stale:
            print(
                "previously installed skill(s) are no longer in the selected profile: "
                + ", ".join(stale),
                file=sys.stderr,
            )
            print(
                "remove those installer-owned directories after review, then rerun install; "
                "Nuclear-grade will not delete host files automatically",
                file=sys.stderr,
            )
            return 2
    elif dest.is_dir():
        known_ids = {entry.id for entry in skill_catalog.entries}
        existing_known = {
            path.name
            for path in dest.iterdir()
            if path.is_dir() and path.name in known_ids and (path / "SKILL.md").is_file()
        }
        stale = sorted(existing_known - set(names))
        if stale:
            print(
                "pre-manifest Nuclear-grade skill(s) are outside the selected profile: "
                + ", ".join(stale),
                file=sys.stderr,
            )
            print(
                "review and remove the stale Nuclear-grade directories, then rerun install; "
                "unrecognized co-located skill directories are not claimed or deleted",
                file=sys.stderr,
            )
            return 2

    # Reuse apply_writes for dry-run, parent creation, and copy. An install is an
    # update, so overwrite refreshes existing skill files when re-run.
    writes: list[PlannedWrite] = [PlannedWrite(dest, is_dir=True)]
    for name in names:
        skill_dir = SKILLS / name
        writes.append(PlannedWrite(dest / name, is_dir=True))
        for src in sorted(path for path in skill_dir.rglob("*") if path.is_file()):
            writes.append(PlannedWrite(dest / name / src.relative_to(skill_dir), source=src))
    writes.append(
        PlannedWrite(
            manifest_path,
            content=json.dumps(
                {"schema_version": 1, "profile": profile, "skills": names},
                indent=2,
                sort_keys=True,
            )
            + "\n",
        )
    )

    code = apply_writes(writes, dry_run=args.dry_run, overwrite=True)
    if code != 0:
        return code

    # The catalog-metadata cost: the sum of the installed skills' descriptions,
    # which a host may place in its routing catalog -- and may shorten or omit
    # under context pressure. Bodies are read on selection.
    standing = sum(
        count_tokens(split_frontmatter((SKILLS / name / "SKILL.md").read_text(encoding="utf-8"))[0])
        for name in names
    )
    label = TOOL_LABELS[args.tool]
    verb = "would install" if args.dry_run else "installed"
    print(f"\n{verb} {len(names)} skill(s) ({profile} profile) for {label} -> {dest}")
    print(f"catalog-metadata description cost: ~{standing} tokens (a host may shorten or omit descriptions under context pressure; bodies load on selection)")
    if profile == "core":
        print("re-run with --full for all skills; re-run anytime to update.")
    if args.tool not in VERIFIED_TOOLS and args.dest is None:
        print(
            f"note: the {label} skills path is a best-known default; verify against the tool's "
            "current docs, or override with --dest <path>."
        )
    return 0


def _mcp_json(top_key: str) -> str:
    return (
        "{\n"
        f'  "{top_key}": {{\n'
        '    "nuclear-grade": {\n'
        '      "command": "python",\n'
        '      "args": ["-m", "nuclear_grade.mcp_server"]\n'
        "    }\n"
        "  }\n"
        "}\n"
    )


def handle_mcp_config(args: argparse.Namespace) -> int:
    """Print a ready-to-paste MCP server config for the chosen tool.

    Prints rather than edits: merging into a user's config file is theirs to do.
    The server needs the optional extra:  pip install "nuclear-grade[mcp]".
    """

    tool = args.tool
    if tool == "opencode":
        # OpenCode keeps MCP servers under "mcp", as a local command array.
        # See https://opencode.ai/docs/mcp-servers
        path = "opencode.json (project) or ~/.config/opencode/opencode.json (user)"
        snippet = (
            "{\n"
            '  "mcp": {\n'
            '    "nuclear-grade": {\n'
            '      "type": "local",\n'
            '      "command": ["python", "-m", "nuclear_grade.mcp_server"]\n'
            "    }\n"
            "  }\n"
            "}\n"
        )
    elif tool == "codex":
        path = "~/.codex/config.toml"
        snippet = (
            "[mcp_servers.nuclear_grade]\n"
            'command = "python"\n'
            'args = ["-m", "nuclear_grade.mcp_server"]\n'
        )
    else:
        path, top_key = {
            "claude": (".mcp.json (project) or ~/.claude.json (user)", "mcpServers"),
            "cursor": (".cursor/mcp.json (project) or ~/.cursor/mcp.json (user)", "mcpServers"),
            "windsurf": ("~/.codeium/windsurf/mcp_config.json", "mcpServers"),
            "vscode": (".vscode/mcp.json", "servers"),
            # https://github.com/google-gemini/gemini-cli/blob/main/docs/tools/mcp-server.md
            "gemini": (".gemini/settings.json (project) or ~/.gemini/settings.json (user)", "mcpServers"),
        }[tool]
        snippet = _mcp_json(top_key)

    print(f"# Register nuclear-grade's checks as MCP tools for {TOOL_LABELS[tool]}.")
    print('# First install the optional extra:  pip install "nuclear-grade[mcp]"')
    print(f"# File: {path}")
    print(snippet, end="")
    if tool == "claude":
        print("# or run: claude mcp add nuclear-grade -- python -m nuclear_grade.mcp_server")
    print(
        "# Note: MCP tool schemas load into context every session (~1k tokens/tool); "
        "skills stay leaner -- prefer `ng install` unless your tool must CALL the checks."
    )
    return 0


def handle_new(args: argparse.Namespace) -> int:
    repo = args.repo.resolve()
    packet = repo / ".nuclear" / "changes" / args.slug
    files = MODE_FILES[args.mode]
    templates = template_root_for(repo, args.mode)
    writes = [PlannedWrite(packet, is_dir=True)]
    writes.extend(
        PlannedWrite(packet / name, source=templates / args.mode / name)
        for name in files
    )
    code = apply_writes(writes, dry_run=False, overwrite=args.force)
    if code == 0:
        print_new_next_steps(packet, files, repo)
    return code


def invoked_command() -> str:
    """Return the command the user ran, so printed hints work as typed.

    A PyPI install runs `nuclear-grade`; a source checkout runs `python tools/ng.py`,
    where `nuclear-grade` may not be on PATH.
    """
    script = Path(sys.argv[0]) if sys.argv and sys.argv[0] else Path("nuclear-grade")
    if script.name != "ng.py":
        return "nuclear-grade"
    try:
        shown = script.resolve().relative_to(Path.cwd().resolve())
    except ValueError:
        shown = script
    return f"python {shlex.quote(shown.as_posix())}"


def print_new_next_steps(
    packet: Path, files: tuple[str, ...] | list[str], repo: Path | None = None
) -> None:
    """Tell the user that a fresh record fails validation until it is filled.

    An untouched scaffold fails `validate` on purpose (a blank record must never
    pass), so say so up front instead of letting the first run look broken.
    """
    try:
        shown = packet.relative_to(Path.cwd())
    except ValueError:
        shown = packet
    command = invoked_command()
    repo_arg = ""
    if repo is not None and repo.resolve() != Path.cwd().resolve():
        repo_arg = f" --repo {shlex.quote(repo.as_posix())}"
    names = list(files)
    listed = names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"
    print()
    print(f"next: fill in {listed}, then delete the NUCLEAR-GRADE-PLACEHOLDER line in each.")
    if "risk.md" not in names and not (packet / "risk.md").exists():
        # CM and golden-path files are supporting records. `validate` needs the
        # Quick or Standard risk.md beside them, so say how to add it first.
        print(
            "also: these are supporting records. validate needs a Quick or Standard record "
            f"in the same folder: {command} new {packet.name}{repo_arg} --mode quick (or --mode standard)"
        )
    print(f"then: {command} validate {shlex.quote(shown.as_posix())}")
    print("validate fails until the record is filled in; a blank record should never pass.")


def handle_validate(args: argparse.Namespace) -> int:
    result = validate_packet(
        args.packet,
        require_custody=args.strict_custody,
        require_authority=args.strict_authority,
        require_two_party=args.two_party,
        before_review=args.before_review,
    )
    receipt = build_receipt(
        args.packet,
        result,
        strict_custody=args.strict_custody,
        strict_authority=args.strict_authority,
        strict_two_party=args.two_party,
        validator_version=_validator_version(),
    )
    receipt["before_review"] = args.before_review
    code = 0 if result.ok else 1
    if args.require_eligible and not is_open_to_decision(receipt):
        code = 1
    binding = None
    if args.verify_receipt is not None:
        try:
            stored = json.loads(args.verify_receipt.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            stored = None
            binding = {"state": "invalid", "reasons": [f"could not read receipt: {error}"], "checked": []}
        if binding is None:
            binding = verify_receipt(stored, args.packet, expected_commit=args.expect_commit)
        if binding["state"] != "bound":
            code = 1
        receipt["receipt_binding"] = binding
    if args.json:
        print(json.dumps(receipt, indent=2, ensure_ascii=False))
        return code
    if result.ok:
        print(f"OK: {args.packet}")
    else:
        print(f"FAILED: {args.packet}")
        for message in result.messages:
            print(f"- {message}")
    print(acceptance_summary(receipt["acceptance"]))
    if binding is not None:
        print(f"Receipt {binding['state']}: {args.verify_receipt}")
        for reason in binding["reasons"]:
            print(f"  - {reason}")
    return code


def handle_doctor(args: argparse.Namespace) -> int:
    repo = args.repo.resolve()
    failures = collect_doctor_failures(repo)
    if failures:
        print("FAILED: Nuclear-grade doctor")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("OK: Nuclear-grade doctor")
    return 0


def handle_migrate(args: argparse.Namespace) -> int:
    packet = args.packet.resolve()
    if not packet.is_dir():
        print(f"packet is not a directory: {packet}", file=sys.stderr)
        return 2

    risk = packet / "risk.md"
    if not risk.exists():
        print(f"missing risk.md: {risk}", file=sys.stderr)
        return 2

    text = risk.read_text(encoding="utf-8")
    if re.search(r"^##\s*Selected\s*mode\b", text, re.IGNORECASE | re.MULTILINE):
        print(f"already declares mode: {risk}")
        return 0

    inferred = infer_mode_from_files(packet, strict=True)
    if inferred is not None:
        mode, how = inferred, "inferred"
        if args.default and args.default != inferred:
            print(
                f"note: kept the inferred Mode: {inferred.capitalize()}; --default applies only "
                "when the packet's files do not show the mode"
            )
    elif args.default:
        mode, how = args.default, "default"
    else:
        mode, how = "quick", "default"
    block = MODE_DEFAULT_BLOCK[mode]

    new_text = _insert_mode_block(text, block)
    risk.write_text(new_text, encoding="utf-8")
    print(f"migrated: {risk} ({how} Mode: {mode.capitalize()})")
    print("Edit risk.md to override if the recorded mode is wrong.")
    return 0


def infer_mode_from_files(packet: Path, *, strict: bool = False) -> str | None:
    """Mode the packet's files show: any Standard-only file means Standard, proof.md means Quick.

    With `strict`, return None when neither shows; otherwise fall back to Quick.
    """

    standard_signals = ("basis.md", "plan.md", "trace.md", "verification.md", "ship.md")
    if any((packet / name).exists() for name in standard_signals):
        return "standard"
    if strict and not (packet / "proof.md").exists():
        return None
    return "quick"


def _insert_mode_block(text: str, block: str) -> str:
    """Insert the mode block after the first H1, or at top if no H1 is present."""

    lines = text.splitlines(keepends=True)
    insert_index = 0
    for i, line in enumerate(lines):
        if line.startswith("# "):
            insert_index = i + 1
            break

    head = "".join(lines[:insert_index])
    tail = "".join(lines[insert_index:])
    separator = "\n" if head and not head.endswith("\n\n") else ""
    return f"{head}{separator}\n{block}\n{tail}"


def template_root_for(repo: Path, mode: str) -> Path:
    repo_templates = repo / "templates"
    required = MODE_FILES[mode]
    if all((repo_templates / mode / name).exists() for name in required):
        return repo_templates
    bundled_templates = BUNDLED_ROOT / "templates"
    if all((bundled_templates / mode / name).exists() for name in required):
        return bundled_templates
    return REPO_ROOT / "templates"


def handle_list(args: argparse.Namespace) -> int:
    print("Modes: quick, standard, cm, golden-path")
    print("Quick files: " + ", ".join(QUICK_FILES))
    print("Standard files: " + ", ".join(STANDARD_FILES))
    print("Activated CM files: " + ", ".join(CM_FILES))
    print("Golden path files: " + ", ".join(GOLDEN_PATH_FILES))
    print("Optional files: " + ", ".join(OPTIONAL_FILES))
    print("Skills:")
    for path in sorted(SKILLS.glob("*/SKILL.md")):
        print(f"- {path.parent.name}")
    print("Portable command prompts:")
    for path in sorted(COMMANDS.glob("*.md")):
        print(f"- {path.name}")
    return 0


def handle_status(args: argparse.Namespace) -> int:
    repo = args.repo.resolve()
    changes = repo / ".nuclear" / "changes"
    if not changes.exists():
        print("No .nuclear/changes directory found.")
        return 0

    packets = sorted(path for path in changes.iterdir() if path.is_dir())
    if not packets:
        print("No active packets found.")
        return 0

    # ok and closed are terminal states; only scaffold and invalid need attention.
    needs_attention = 0
    for packet in packets:
        health = packet_health(packet)
        if health not in ("ok", "closed"):
            needs_attention += 1
        print(f"{packet.name}: {detect_packet_mode(packet)}  [{health}]")

    if needs_attention:
        print(
            f"\n{needs_attention} packet(s) need attention. "
            "A scaffold packet is an unfilled draft; an invalid packet fails validation. "
            "Fill it, or close it with a rationale, or delete it -- do not leave it half-done."
        )
    return 0


def packet_health(packet: Path) -> str:
    """Classify a packet for `status`: ok, closed, scaffold (untouched draft), or invalid.

    A packet that validates is ok. A packet deliberately abandoned with a recorded
    rationale carries a `NUCLEAR-GRADE-CLOSED:` closure note and is a terminal
    state, so it is reported as closed and not counted as needing attention -- the
    closure check comes first because an abandoned packet may still hold the
    placeholder marker. A bare marker or a prose mention does not count, so a packet
    cannot be suppressed without recording why it was dropped. A scaffold
    still carries the placeholder marker, so it is an unfilled draft rather than a
    wrong one. Anything else that fails validation is invalid. The marker tests read
    the actual markers from the packet files (not the validator's message text) so
    health tracks behavior rather than wording.
    """

    texts = [md_file.read_text(encoding="utf-8") for md_file in packet.glob("*.md")]
    if any(has_closure_note(text) for text in texts):
        return "closed"
    if validate_packet(packet).ok:
        return "ok"
    if any(PLACEHOLDER_MARKER in text for text in texts):
        return "scaffold"
    return "invalid"


def handle_badge(args: argparse.Namespace) -> int:
    badge = build_badge(summarize(args.repo.resolve(), packet_health))
    text = json.dumps(badge, ensure_ascii=False) + "\n"
    if args.out is None:
        print(text, end="")
    else:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"wrote {args.out}: {badge['label']} | {badge['message']}")
    return 0


def handle_required_mode(args: argparse.Namespace) -> int:
    # The whole command lives in the engine module, so the policy's path rule for
    # nuclear_grade/consequence.py covers every line that decides the gate's exit code.
    return consequence.run_cli(args)


def handle_eval(args: argparse.Namespace) -> int:
    repo = args.repo.resolve()
    try:
        results = run_efficacy(repo)
    except (OSError, ValueError, KeyError, TypeError) as error:
        # ValueError covers json.JSONDecodeError; KeyError/TypeError cover a
        # malformed case (missing "name", non-list "signals", and so on).
        print(f"eval: could not load eval cases under {repo / 'evals' / 'cases'}: {error}")
        return 1
    if not results:
        print(f"No eval cases found under {repo / 'evals' / 'cases'}.")
        return 0

    failures = 0
    for result in results:
        if not result.ok:
            failures += 1
        print(
            f"{result.case.id} {result.case.title}: "
            f"{result.present_count}/{result.total} signals [{result.status}]"
        )
        for signal in result.signals:
            if not signal.present:
                print(f"    - missing: {signal.name}")

    total = sum(result.total for result in results)
    present = sum(result.present_count for result in results)
    print(
        f"\nDecision-signal coverage: {present}/{total} across "
        f"{len(results)} worked example(s)."
    )
    print(
        "Coverage means the artifact names the decision element; it is not proof "
        "the element is adequately handled, safe, secure, or compliant."
    )
    if failures:
        print(f"{failures} case(s) missing required signals.")
        return 1
    return 0


def handle_tokens(args: argparse.Namespace) -> int:
    repo = args.repo.resolve()
    report = build_report(repo)
    budgets = load_budgets(repo)

    skills = sorted(report.of_kind("skill"), key=lambda f: f.body_tokens, reverse=True)
    print("Skill token cost (description = catalog metadata, body = on selection):")
    print(f"  {'description':>11}  {'body':>6}  skill")
    for skill in skills:
        print(f"  {skill.description_tokens:>11}  {skill.body_tokens:>6}  {skill.name}")
    print(
        f"\nSkill totals: descriptions {report.skill_description_total} tokens "
        f"(host may shorten or omit), bodies {report.skill_body_total} tokens "
        f"(loaded when selected), body p95 {report.skill_body_p95}."
    )
    if (repo / "skill-catalog.json").is_file():
        core_description, core_body = report.profile_totals("core")
        print(
            f"Core profile: descriptions {core_description} tokens, "
            f"selected bodies {core_body} tokens."
        )

    commands = report.of_kind("command")
    if commands:
        worst = max(commands, key=lambda f: f.body_tokens)
        print(
            f"Commands: {len(commands)} cards, "
            f"{sum(c.body_tokens for c in commands)} tokens total, "
            f"largest {worst.body_tokens} ({worst.name})."
        )
    print(f"All measured prose: {report.total} tokens.")

    per_signal = cost_per_signal(repo)
    if per_signal:
        print("\nWorked-example cost per decision signal (tokens / signal):")
        for case_id, cost in sorted(per_signal.items()):
            print(f"  {case_id}: {cost:.0f}")

    disclaimer_total, disclaimer_files = phrase_frequency(repo, "does not create")
    print(
        f"\nAssurance disclaimer 'does not create ...': {disclaimer_total} occurrences "
        f"across {disclaimer_files} files."
    )
    if report.repeated_blocks:
        print("Repeated prose blocks (>=3 files):")
        for block in report.repeated_blocks:
            print(f"  {block.file_count} files x {block.block_tokens} tokens: \"{block.excerpt[:60]}...\"")

    violations = check_budgets(report, budgets)
    if violations:
        print("\nFAILED: token budget")
        for violation in violations:
            print(f"- {violation}")
        return 1
    print("\nOK: token budget")
    return 0


def handle_metrics(args: argparse.Namespace) -> int:
    repo = args.repo.resolve()
    inv = build_inventory(repo)

    rows = (
        (inv.skills, "skills", "skills/*/SKILL.md"),
        (inv.commands, "commands", "commands/*.md"),
        (inv.template_files, f"template files across {inv.template_modes} modes", "templates/**/*.md"),
        (inv.root_docs, "root docs", "*.md"),
        (inv.docs_tree, "docs/ reference tree", "docs/**/*.md"),
        (inv.change_record_files, f"change-record files in {inv.change_record_packets} packets", ".nuclear/**/*.md"),
        (inv.starter_kits, "starter kits", "starter-kit/*/"),
        (inv.agent_roles, "agent-role docs", "agents/*.md"),
    )
    print("Nuclear-grade part inventory (counts parts, not their quality or necessity):\n")
    print(f"  {'count':>6}  surface")
    print(f"  {'-' * 6}  {'-' * 7}")
    for count, label, source in rows:
        print(f"  {count:>6}  {label}  ({source})")

    print("\nDerived:")
    generated = (
        f", {inv.generated_commands} of {inv.commands} commands generated from skills"
        if inv.generated_commands
        else ""
    )
    print(
        f"  authored skill/command surface: {inv.authored_surface} hand-maintained objects"
        f"{generated} ({inv.commands_per_skill:.1f} command cards per skill)"
    )
    print(f"  self-contained prose files (skills+commands+templates+root+docs): {inv.prose_files}")
    print(f"  total markdown files: {inv.markdown_total}")

    print(
        "\nThis counts parts, not quality. A high count is not proof of waste; it is the "
        "surface a maintainer keeps in sync and a reader navigates."
    )
    return 0


def collect_skill_decisions(skills_dir: Path) -> list[tuple[str, str, str]]:
    """Return (tier, name, decision) for each skill's `## Decision contract` receipt.

    A skill with no readable tier is returned with an empty tier so the rollup shows
    the gap rather than hiding it; `ng doctor` is what fails the build on a malformed
    receipt. Rows sort block, then warn, then observe, then by name.
    """
    rows: list[tuple[str, str, str]] = []
    for skill_file in sorted(skills_dir.glob("*/SKILL.md")):
        text = skill_file.read_text(encoding="utf-8")
        tier_match = DECISION_TIER_PATTERN.search(text)
        value_match = DECISION_TEXT_PATTERN.search(text)
        tier = tier_match.group(1).lower() if tier_match else ""
        decision = value_match.group(1).strip() if value_match else ""
        # The value leads with the tier token; strip it for the "which decision" view.
        if tier and decision.lower().startswith(tier):
            decision = decision[len(tier):].lstrip(" -–—").strip()
        rows.append((tier, skill_file.parent.name, decision))
    order = {"block": 0, "warn": 1, "observe": 2, "": 3}
    rows.sort(key=lambda row: (order.get(row[0], 3), row[1]))
    return rows


def handle_decisions(args: argparse.Namespace) -> int:
    repo = args.repo.resolve()
    skills_dir = repo / "skills"
    if not skills_dir.exists():
        skills_dir = SKILLS
    rows = collect_skill_decisions(skills_dir)
    if not rows:
        print("no skills found", file=sys.stderr)
        return 2

    width = max(len(name) for _, name, _ in rows)

    def render(header: str, subset: list[tuple[str, str, str]]) -> None:
        print(header)
        print(f"  {'tier':<7}  {'skill':<{width}}  decision affected")
        for tier, name, decision in subset:
            shown = decision if len(decision) <= 60 else decision[:57] + "..."
            print(f"  {tier or '(none)':<7}  {name:<{width}}  {shown}")

    promoted = [row for row in rows if row[0] in DECISION_RECEIPT_TIERS]
    telemetry = [row for row in rows if row[0] == "observe"]
    missing = [name for tier, name, _ in rows if not tier]

    render("Operator receipt -- block and warn signals promoted from the skills:", promoted)

    block = sum(1 for tier, _, _ in rows if tier == "block")
    warn = sum(1 for tier, _, _ in rows if tier == "warn")
    print(
        f"\n{len(rows)} skills: {block} block, {warn} warn, {len(telemetry)} observe "
        f"-- {len(promoted)} promoted to the operator receipt, {len(telemetry)} in telemetry."
    )

    if telemetry and args.all:
        print()
        render("Telemetry -- observe signals, not promoted into the operator receipt:", telemetry)
    elif telemetry:
        print(f"Use `ng decisions --all` to list the {len(telemetry)} observe-class skill(s) in telemetry.")

    if missing:
        print(f"Missing a declarable tier (run `ng doctor`): {', '.join(missing)}")
    print(
        "\nTwo decisions stay separate: whether a skill should exist (evidence-based, "
        "see docs/05-reference/skill-evaluation.md) and the receipt it must emit. "
        "An 'observe' check that never moves a decision is a relocation candidate, "
        "never auto-deleted."
    )
    return 0


def handle_gen_commands(args: argparse.Namespace) -> int:
    repo = args.repo.resolve()
    if args.check:
        drifted = gen_commands.check(repo)
        if drifted:
            print("FAILED: commands/ is out of sync with skills/ -- run `ng gen-commands`:")
            for name in drifted:
                print(f"- {name}")
            return 1
        print("OK: every command card matches its skill.")
        return 0

    written = gen_commands.write(repo)
    print(f"Generated {len(written)} command card(s) from skills/ into commands/.")
    return 0


def apply_writes(writes: list[PlannedWrite], dry_run: bool, overwrite: bool, keep_existing: bool = False) -> int:
    """Apply planned writes after checking all of them first.

    An existing file stops the run (exit 2) unless ``overwrite``; with ``keep_existing``
    it is left untouched and reported instead.
    """
    kept = set()
    for write in writes:
        if write.path.exists() and not write.is_dir and not overwrite:
            if keep_existing:
                kept.add(write.path)
                continue
            print(f"already exists: {write.path}", file=sys.stderr)
            return 2
        if write.source is not None and not write.source.exists():
            print(f"missing source file: {write.source}", file=sys.stderr)
            return 2

    for write in writes:
        if write.path in kept:
            print(f"kept existing: {write.path} (pass --yes to overwrite)")
            continue
        if dry_run:
            action = "would create directory" if write.is_dir else "would create"
            print(f"{action}: {write.path}")
            continue

        if write.is_dir:
            write.path.mkdir(parents=True, exist_ok=True)
        elif write.source is not None:
            write.path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(write.source, write.path)
            print(f"created: {write.path}")
        else:
            write.path.parent.mkdir(parents=True, exist_ok=True)
            write.path.write_text(write.content or "", encoding="utf-8")
            print(f"created: {write.path}")
    return 0


def collect_doctor_failures(repo: Path) -> list[str]:
    if not looks_like_distribution_repo(repo):
        return collect_workspace_failures(repo)

    failures: list[str] = []
    catalog = repo / "nuclear-grade.yaml"
    skills_dir = repo / "skills"
    commands_dir = repo / "commands"
    if sys.version_info < (3, 11):
        failures.append("Python 3.11 or newer is required")

    for public_file in REQUIRED_PUBLIC_FILES:
        if not (repo / public_file).exists():
            failures.append(f"missing public file: {public_file}")

    for mode, files in (
        ("quick", QUICK_FILES),
        ("standard", STANDARD_FILES),
        ("cm", CM_FILES),
        ("golden-path", GOLDEN_PATH_FILES),
    ):
        for name in files:
            if not (repo / "templates" / mode / name).exists():
                failures.append(f"missing template: templates/{mode}/{name}")

    for name in OPTIONAL_FILES:
        if not (repo / "templates" / name).exists():
            failures.append(f"missing template: templates/{name}")

    if not catalog.exists():
        failures.append("missing nuclear-grade.yaml")

    lifecycle_catalog = None
    try:
        lifecycle_catalog = load_catalog(repo)
    except CatalogError as exc:
        failures.extend(str(exc).splitlines())
    if lifecycle_catalog is not None and catalog.exists():
        projected_skills, projected_commands = load_yaml_projections(repo)
        promoted_ids = [entry.id for entry in lifecycle_catalog.promoted]
        if projected_skills != promoted_ids:
            failures.append(
                "nuclear-grade.yaml skills projection differs from promoted skill-catalog.json entries"
            )
        if projected_commands != lifecycle_catalog.command_map:
            failures.append(
                "nuclear-grade.yaml command_map projection differs from skill-catalog.json"
            )

    if not skills_dir.exists():
        failures.append(f"missing skills directory: {skills_dir.name}")
    else:
        failures.extend(check_skill_contracts(skills_dir))

    if not commands_dir.exists():
        failures.append(f"missing commands directory: {commands_dir.name}")
    else:
        failures.extend(check_command_contracts(commands_dir))

    failures.extend(check_internal_links(repo, list(REQUIRED_PUBLIC_FILES)))
    return failures


def looks_like_distribution_repo(repo: Path) -> bool:
    return (repo / "nuclear-grade.yaml").exists() or all(
        (repo / path).exists()
        for path in ("templates", "skills", "commands")
    )


def collect_workspace_failures(repo: Path) -> list[str]:
    failures: list[str] = []
    if sys.version_info < (3, 11):
        failures.append("Python 3.11 or newer is required")
    if not repo.exists():
        failures.append(f"repo path does not exist: {repo}")
        return failures
    if not (repo / ".nuclear").is_dir():
        failures.append("missing initialized workspace: .nuclear")
    if not (repo / ".nuclear" / "changes").is_dir():
        failures.append("missing packet directory: .nuclear/changes")
    if not (repo / ".nuclear" / "README.md").exists():
        failures.append("missing workspace guide: .nuclear/README.md")
    return failures


def check_skill_contracts(skills_dir: Path) -> list[str]:
    failures: list[str] = []
    for skill_file in sorted(skills_dir.glob("*/SKILL.md")):
        text = skill_file.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            failures.append(f"{skill_file} missing frontmatter")
        for section in REQUIRED_SKILL_SECTIONS:
            if section not in text:
                failures.append(f"{skill_file} missing {section}")
        # The decision-contract receipt must carry all five fields and a declarable
        # tier. The lint checks the receipt is present and well-formed; whether the
        # named decision is the honest one is human judgment, like every other
        # structural check here.
        if "## Decision contract" in text:
            for label in DECISION_CONTRACT_LABELS:
                if label not in text:
                    failures.append(f"{skill_file} decision contract missing {label}")
            if not DECISION_TIER_PATTERN.search(text):
                failures.append(
                    f"{skill_file} decision contract Decision affected must start "
                    f"with one of {', '.join(DECISION_TIERS)}"
                )
    return failures


def check_command_contracts(commands_dir: Path) -> list[str]:
    failures: list[str] = []
    for command_file in sorted(commands_dir.glob("*.md")):
        text = command_file.read_text(encoding="utf-8")
        for section in REQUIRED_COMMAND_SECTIONS:
            if section not in text:
                failures.append(f"{command_file} missing {section}")
    return failures


if __name__ == "__main__":
    raise SystemExit(main())
