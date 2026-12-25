import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]

PUBLIC_DOCS = (
    "README.md",
    "INSTALL.md",
    "QUICKSTART.md",
    "WORKFLOWS.md",
    "COMMANDS.md",
    "SKILLS.md",
    "EXAMPLES.md",
    "ROADMAP.md",
    "SUPPORT.md",
    "GOVERNANCE.md",
    "AGENTS.md",
    "CORE.md",
    "MAXIMS.md",
)

UNSAFE_RESIDUE = (
    "/" "mnt/",
    "/" "home/flyfission",
    "Her" "mes",
    "public" " push",
    "local" " uncommitted",
)

# Trees that ship to readers or are read by agents but are NOT covered by the
# top-level PUBLIC_DOCS scan above. Internal codenames and machine-specific
# absolute paths kept leaking through here -- change packets under `.nuclear/`,
# worked-example transcripts under `evals/`, publication drafts under `docs/` --
# because CI only ever checked the ~13 files above.
RESIDUE_SCAN_TREES = (
    ".nuclear",
    "docs",
    "evals",
    "skills",
    "commands",
    "templates",
    "starter-kit",
    "tools",
    "challenge",
)

# Residue has appeared in prose (.md) and in checked-in run transcripts (.json).
RESIDUE_SCAN_SUFFIXES = (".md", ".json", ".jsonl", ".txt", ".py", ".tex", ".csv")

# Internal codenames and machine-specific absolute paths that must not ship in
# any repository tree. Split so this test file never matches itself. `/home/`
# and `/Users/` are generic on purpose: a sandbox path like `/home/user/...` is
# residue even though it names no person.
TREE_RESIDUE = (
    "Her" "mes",
    "/" "mnt/",
    "/" "home/",
    "/" "Users/",
)


def _iter_residue_scan_files():
    for tree in RESIDUE_SCAN_TREES:
        base = ROOT / tree
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if path.is_file() and path.suffix in RESIDUE_SCAN_SUFFIXES:
                yield path

# Personal mailbox addresses (a model can copy one from session context into a
# checked-in transcript). Domain list split so this file never matches itself.
PERSONAL_EMAIL = re.compile(
    r"[A-Za-z0-9._%+-]+@(?:" + "|".join(("gm" "ail", "ya" "hoo", "hot" "mail", "out" "look", "ic" "loud", "proton" "mail"))
    + r")\.[a-z]{2,}",
    re.IGNORECASE,
)

BOUNDARY_PHRASES = (
    "NQA-1 evidence",
    "NQA-1 record",
    "formal V&V",
    "formal verification and validation",
    "certified quality assurance program",
    "regulatory approval",
    "commercial-grade dedication package",
)

NEGATIVE_CONTEXT = (
    "not ",
    "no ",
    "does not ",
    "do not ",
    "without ",
    "never ",
)


def test_public_top_level_docs_exist():
    for public_doc in PUBLIC_DOCS:
        assert (ROOT / public_doc).exists(), f"missing {public_doc}"


def test_local_markdown_links_resolve():
    """Keep file moves from silently breaking the repository's navigation."""
    for doc in ROOT.rglob("*.md"):
        text = doc.read_text(encoding="utf-8")
        for raw_target in re.findall(r"\]\(([^)]+)\)", text):
            target = raw_target.strip().split(maxsplit=1)[0].strip("<>")
            path = unquote(target.split("#", 1)[0])
            if not path or path.startswith(("http://", "https://", "mailto:")):
                continue

            resolved = ROOT / path.lstrip("/") if path.startswith("/") else doc.parent / path
            assert resolved.exists(), f"{doc.relative_to(ROOT)} links to missing {target}"


def test_public_docs_contain_no_internal_residue():
    for public_doc in PUBLIC_DOCS:
        text = (ROOT / public_doc).read_text(encoding="utf-8")
        for unsafe in UNSAFE_RESIDUE:
            assert unsafe not in text, f"{public_doc} contains {unsafe}"


def test_repo_trees_contain_no_internal_residue():
    """Internal codenames and machine-specific absolute paths must not ship in any
    tree readers or agents consume -- not only the top-level PUBLIC_DOCS. This is
    the guard the residue used to slip past: change packets under `.nuclear/`,
    worked-example transcripts under `evals/`, and publication drafts under
    `docs/` were never scanned, so an internal codename or a `/home/...` sandbox
    path could ship undetected. See `.nuclear/changes/harden-residue-scan/`."""
    offenders = []
    for path in _iter_residue_scan_files():
        text = path.read_text(encoding="utf-8", errors="ignore")
        for token in TREE_RESIDUE:
            if token in text:
                offenders.append(f"{path.relative_to(ROOT)}: contains {token!r}")
    assert not offenders, "internal residue found in repo trees:\n" + "\n".join(sorted(offenders))


def test_boundary_phrases_are_only_used_in_negative_context():
    for public_doc in PUBLIC_DOCS:
        text = (ROOT / public_doc).read_text(encoding="utf-8")
        for line in text.splitlines():
            lowered = line.lower()
            for phrase in BOUNDARY_PHRASES:
                if phrase.lower() in lowered:
                    assert any(marker in lowered for marker in NEGATIVE_CONTEXT), (
                        f"{public_doc} has unbounded phrase: {line}"
                    )


def test_docs_readme_has_action_first_map():
    text = (ROOT / "docs" / "README.md").read_text(encoding="utf-8")

    assert "## Use the repo" in text
    assert "## Reference foundation" in text


def test_public_lifecycle_uses_questioning_attitude_golden_path():
    text = (ROOT / "README.md").read_text(encoding="utf-8")

    assert "Question -> Discover -> Specify -> Plan -> Execute -> Verify -> Review -> Decide -> Baseline -> Operate -> Learn" in text


def test_baseline_is_late_lifecycle_state():
    text = (ROOT / "docs" / "02-operating-system" / "lifecycle.md").read_text(encoding="utf-8")

    assert "Decide -> Baseline -> Operate -> Learn" in text


def test_workflow_crosswalk_and_build_track_are_explicit():
    workflows = (ROOT / "WORKFLOWS.md").read_text(encoding="utf-8")
    core = (ROOT / "CORE.md").read_text(encoding="utf-8")

    for term in (
        "## One lifecycle, several views",
        "eight control points",
        "eleven beats",
        "PROVE",
        "explore -> candidate -> audit -> accept",
        "## Engineering build track",
        "decision frontier",
        "tracer bullet",
        "public seam",
        "Spec review",
        "Standards review",
        "phase-boundary context decision",
    ):
        assert term in workflows
    assert "frontier review" in core
    assert "reversible mechanical choices" in core.lower()


def test_inspectable_builder_critic_cycle_stays_bounded_and_non_authoritative():
    workflows = (ROOT / "WORKFLOWS.md").read_text(encoding="utf-8")
    plan = (ROOT / "templates" / "standard" / "plan.md").read_text(encoding="utf-8")
    verification = (ROOT / "templates" / "standard" / "verification.md").read_text(
        encoding="utf-8"
    )
    briefing = (ROOT / "skills" / "briefing-an-agent" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    source_map = (
        ROOT / "docs" / "00-standards-foundation" / "source-map.md"
    ).read_text(encoding="utf-8")
    docs_readme = (ROOT / "docs" / "README.md").read_text(encoding="utf-8")
    pilot = (
        ROOT / "docs" / "05-reference" / "inspectable-builder-critic-pilot.md"
    ).read_text(encoding="utf-8")

    for term in (
        "targeted improvement cycle",
        "inside Execute and Verify",
        "not a new mode",
        "largest consequential unresolved gap",
        "fresh artifact",
    ):
        assert term in workflows

    for term in (
        "Task / intended outcome",
        "Build method and ownership",
        "Frozen inspectable bar",
        "Bar custodian / change authority",
        "Evidence retention location / policy",
        "Iteration bound",
        "coupled work keeps one sequential owner",
    ):
        assert term in plan

    for term in (
        "## Targeted improvement rule",
        "largest consequential unresolved gap",
        "fresh artifact",
        "INCONCLUSIVE",
        "does not create independent verification",
        "`ship.md`",
    ):
        assert term in verification

    for term in (
        "inspectable bar",
        "current largest consequential gap",
        "iteration bound",
        "fresh artifact",
        "evidence retention",
    ):
        assert term in briefing

    context_packs = (
        ROOT / "docs" / "02-operating-system" / "context-packs.md"
    ).read_text(encoding="utf-8")
    for term in (
        "Targeted improvement cycle active",
        "Frozen inspectable bar",
        "Evidence retention location / policy",
        "Iteration bound",
        "Fresh artifact",
    ):
        assert term in context_packs

    for term in (
        "paired baseline",
        "visual artifact",
        "deterministic code",
        "source-backed technical document",
        "critic scores are process telemetry, not outcome evidence",
        "fresh hidden confirmation set",
        "## promotion gate",
        "## kill conditions",
    ):
        assert term in pilot.lower()

    assert "05-reference/inspectable-builder-critic-pilot.md" in docs_readme
    assert "https://somethingbig.ai/gauntlet-loop" in source_map
    assert "does not establish efficacy, independence, or release authority" in source_map


def test_hpi_overlay_is_public_operating_doc():
    text = (
        ROOT / "docs" / "02-operating-system" / "hpi-overlays.md"
    ).read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    assert "HPI for AI agents" in text
    assert "turn over cleanly" in text
    assert "No compliance claim is made" in text
    assert "HPI for AI agents" in readme


def test_golden_path_includes_hpi_microtool_templates():
    templates = ROOT / "templates" / "golden-path"

    assert (templates / "turnover.md").exists()
    assert (templates / "self-check.md").exists()


def test_skill_workflow_comparison_covers_catalog():
    comparison = (
        ROOT / "docs" / "03-worked-examples" / "skill-workflow-comparison" / "results-summary.md"
    ).read_text(encoding="utf-8")
    catalog = (ROOT / "nuclear-grade.yaml").read_text(encoding="utf-8")

    skills_section = catalog.split("skills:", 1)[1].split("commands:", 1)[0]
    skills = [
        line.strip().removeprefix("- ").strip()
        for line in skills_section.splitlines()
        if line.strip().startswith("- ")
    ]

    for skill in skills:
        assert f"`{skill}`" in comparison, f"comparison missing skill {skill}"
        skill_line = next(line for line in comparison.splitlines() if f"`{skill}`" in line)
        assert skill_line.count("U") >= 2, f"comparison must exercise {skill} in multiple trials"


def test_skill_workflow_comparison_covers_workflows():
    comparison = (
        ROOT / "docs" / "03-worked-examples" / "skill-workflow-comparison" / "results-summary.md"
    ).read_text(encoding="utf-8")

    workflows = (
        "Questioning attitude",
        "Quick change",
        "Standard change",
        "Controlled configuration",
        "Agent authority change",
        "Release readiness",
        "Source/legal check",
    )

    for workflow in workflows:
        assert workflow in comparison, f"comparison missing workflow {workflow}"
        workflow_line = next(line for line in comparison.splitlines() if f"| {workflow} |" in line)
        assert workflow_line.count("U") >= 2, f"comparison must exercise {workflow} in multiple trials"


def test_skill_workflow_comparison_has_inspectable_trial_records():
    trial_dir = ROOT / "docs" / "03-worked-examples" / "skill-workflow-comparison" / "trial-records"
    trials = sorted(trial_dir.glob("*.md"))

    assert len(trials) >= 12

    required_sections = (
        "## Scenario Facts",
        "## Simple Prompt Trial",
        "## Nuclear-Grade Trial",
        "## Scoring Rationale",
        "## Decision",
        "## Boundary Note",
    )

    for trial in trials:
        text = trial.read_text(encoding="utf-8")
        for section in required_sections:
            assert section in text, f"{trial.name} missing {section}"


def test_skill_workflow_comparison_scores_both_paths_for_each_trial():
    summary = (
        ROOT / "docs" / "03-worked-examples" / "skill-workflow-comparison" / "results-summary.md"
    ).read_text(encoding="utf-8")

    for index in range(1, 13):
        trial_id = f"U{index:02d}"
        simple_rows = [
            line for line in summary.splitlines()
            if line.startswith(f"| {trial_id} ") and "| Simple prompt |" in line
        ]
        nuclear_rows = [
            line for line in summary.splitlines()
            if line.startswith(f"| {trial_id} ") and "| Nuclear-grade |" in line
        ]
        assert simple_rows, f"missing simple-prompt score row for {trial_id}"
        assert nuclear_rows, f"missing Nuclear-grade score row for {trial_id}"


def test_agentic_workflow_doc_stays_in_boundary():
    """The agentic-workflow-architecture doctrine makes public-facing methodology
    claims, so guard it like a public doc: boundary phrases only in negative
    context, and the assurance + source-lineage notes must stay present. Prevents
    the synthesis from drifting into an unbounded compliance claim over time.
    See .nuclear/changes/incorporate-agentic-workflow-architecture/."""
    doc = ROOT / "docs" / "02-operating-system" / "agentic-workflow-architecture.md"
    text = doc.read_text(encoding="utf-8")

    for line in text.splitlines():
        lowered = line.lower()
        for phrase in BOUNDARY_PHRASES:
            if phrase.lower() in lowered:
                assert any(marker in lowered for marker in NEGATIVE_CONTEXT), (
                    f"agentic-workflow-architecture.md has unbounded phrase: {line}"
                )

    assert "Source-lineage note" in text, "doctrine doc must keep its source-lineage note"
    assert "does not create compliance" in text.lower(), (
        "doctrine doc must keep its assurance-boundary disclaimer"
    )


def test_prove_handle_uses_educate_and_stays_consistent():
    """PROVE/PRO are memory handles mirrored across several docs. The fifth beat
    is 'Educate' (renamed from 'Embed'); guard the mirror so the rename can't
    drift and a stale 'Embed' beat cannot survive. See
    .nuclear/changes/prove-educate-rename/."""
    prove = "Plan · Run · Observe · Verdict · Educate"
    pro = "Plan · Run · Operate"
    spellout_docs = (
        "README.md",
        "WORKFLOWS.md",
        "docs/02-operating-system/lifecycle.md",
    )
    for rel in spellout_docs:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert prove in text, f"{rel} missing PROVE spellout '{prove}'"
        assert pro in text, f"{rel} missing PRO spellout '{pro}'"

    diagrams = (ROOT / "docs" / "diagrams.md").read_text(encoding="utf-8")
    assert "**E** — Educate" in diagrams, "diagrams.md crosswalk must name 'E — Educate'"
    assert 'subgraph LE["E — EDUCATE"]' in diagrams, "diagrams.md PROVE diagram must label 'E — EDUCATE'"

    stale = ("Verdict · Embed", "**E** — Embed", "E — EMBED")
    for rel in (*spellout_docs, "docs/diagrams.md"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        for token in stale:
            assert token not in text, f"{rel} still contains stale PROVE beat '{token}'"


def test_starter_kit_copy_commands_reference_existing_assets():
    """Starter-kit README snippets are executable adoption paths, not illustrative
    prose. Guard copied skill and doc paths so an adopter does not learn about a
    drifted reference only after pasting the command into their repo."""

    starter_readmes = sorted((ROOT / "starter-kit").glob("*/README.md"))
    assert starter_readmes, "expected starter-kit README files"

    for readme in starter_readmes:
        text = readme.read_text(encoding="utf-8")

        referenced_skills = set()
        # Literal `skills/<name>/SKILL.md` references (markdown links, prose).
        # Anchor on the `skills/` prefix so the `$s` placeholder inside the copy
        # loops (`cp "skills/$s/SKILL.md"`) is not mistaken for a real skill.
        referenced_skills.update(re.findall(r"skills/([a-z][a-z0-9-]+)/SKILL\.md", text))
        # Skills enumerated in `for s in <names...>; do ... cp "skills/$s/..."`
        # loops -- the actual copy payload. The list wraps across lines with a
        # trailing backslash, so normalize those away before splitting.
        for loop in re.finditer(r"for s in\s+(.+?);\s*do", text, re.DOTALL):
            referenced_skills.update(loop.group(1).replace("\\", " ").split())

        for skill in sorted(referenced_skills):
            assert (ROOT / "skills" / skill / "SKILL.md").exists(), (
                f"{readme.relative_to(ROOT)} references missing skill {skill}"
            )

        referenced_docs = set(re.findall(r"docs/[A-Za-z0-9_./-]+\.md", text))
        # Docs written with brace expansion, e.g. `docs/<dir>/{a.md,b.md}`.
        for brace in re.finditer(r"(docs/[A-Za-z0-9_./-]+/)\{([^}]*)\}", text):
            prefix = brace.group(1)
            for name in brace.group(2).split(","):
                name = name.strip()
                if name:
                    referenced_docs.add(prefix + name)

        for doc in sorted(referenced_docs):
            assert (ROOT / doc).exists(), (
                f"{readme.relative_to(ROOT)} references missing doc {doc}"
            )


def test_repo_trees_contain_no_personal_email_addresses():
    """Raw eval transcripts once carried the maintainer's personal address, copied
    by the model from session context. Redacted values read `[redacted-email]`."""
    offenders = []
    for path in _iter_residue_scan_files():
        text = path.read_text(encoding="utf-8", errors="ignore")
        if PERSONAL_EMAIL.search(text):
            offenders.append(str(path.relative_to(ROOT)))
    assert not offenders, "personal email address found in:\n" + "\n".join(sorted(offenders))


def test_llms_txt_links_resolve_and_stay_clean():
    """llms.txt is the agent-facing index; a moved file must not leave it pointing nowhere."""
    text = (ROOT / "llms.txt").read_text(encoding="utf-8")
    assert text.startswith("# Nuclear-grade Context Engineering\n")
    targets = re.findall(r"\]\(([^)]+)\)", text)
    assert "AGENTS.md" in targets and "DISCLAIMER.md" in targets
    for target in targets:
        assert not target.startswith(("http://", "https://", "/")), f"llms.txt link is not repo-relative: {target}"
        assert (ROOT / target).exists(), f"llms.txt links to missing {target}"
    for unsafe in UNSAFE_RESIDUE:
        assert unsafe not in text, f"llms.txt contains {unsafe}"


def test_accuracy_research_guards_stay_on_their_operating_surfaces():
    """Each guard must reach the surface an agent reads, not only the doctrine page."""

    def text(path: str) -> str:
        return " ".join((ROOT / path).read_text(encoding="utf-8").split())

    system = "docs/02-operating-system/"
    expected = {
        system + "evaluation-integrity.md": ("Candidate anchoring", "Commit before comparing"),
        "agents/judge.md": ("**anchoring**", "before you open the observer's results"),
        "skills/running-a-review-panel/SKILL.md": (
            "Each seat records its own answer before opening any proposed one",
        ),
        "commands/ng-panel.md": ("seats answer before comparing",),
        system + "context-packs.md": ("Deliverable form:", "how will it be checked?"),
        "skills/briefing-an-agent/SKILL.md": ("State the deliverable form.",),
        "commands/ng-context-pack.md": ("- deliverable form:",),
        system + "context-window-discipline.md": ("Silent edit loss",),
        "skills/verifying-final-artifacts/SKILL.md": (
            "diff it against the version pinned before the first edit",
        ),
    }
    for path, terms in expected.items():
        for term in terms:
            assert term in text(path), f"{path} lost: {term}"

    source_map = text("docs/00-standards-foundation/source-map.md")
    for arxiv_id in ("2607.05904", "2606.25139", "2604.15597"):
        assert f"https://arxiv.org/abs/{arxiv_id}" in source_map
