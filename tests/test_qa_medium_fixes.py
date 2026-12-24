"""Regression tests for the six medium defects from the software-QA pass on 729a2c1.

Each test reproduces the defect's minimal repro and asserts the fixed behavior.
See `.nuclear/changes/qa-medium-defect-fixes/` for the record.
"""

import argparse
import re
import subprocess
from pathlib import Path

from nuclear_grade.badge import build_badge, summarize
from nuclear_grade.cli import CI_WORKFLOW_TEMPLATE, handle_migrate, packet_health
from nuclear_grade.ng_validate import validate_packet
from tests.test_ng_validate import COMMON_TAIL, minimal_quick_packet, minimal_standard_packet, write

REPO = Path(__file__).resolve().parents[1]
CLOSURE_LINE = "NUCLEAR-GRADE-CLOSED: abandoned, superseded by another record"


def _replace(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text, f"fixture drifted: {old!r} not in {path.name}"
    path.write_text(text.replace(old, new), encoding="utf-8")


# D-1: status words in prose and headings-only ship.md


def test_d1_status_word_in_prose_is_not_a_declared_status(tmp_path):
    packet = minimal_quick_packet(tmp_path)
    _replace(packet / "proof.md", "- Status: pass", "- This should pass review.")
    result = validate_packet(packet)
    assert not result.ok
    assert any("proof.md must include at least one evidence status" in m for m in result.messages)


def test_d1_ship_headings_without_content_fail(tmp_path):
    packet = minimal_standard_packet(tmp_path)
    write(
        packet / "ship.md",
        "# Ship\n\n## Release decision\n\n## Rollback / restore plan\n\n- Rollback method:\n\n"
        "## Monitoring and post-release checks\n\n| Signal | Owner |\n|---|---|\n| | |\n",
    )
    messages = validate_packet(packet).messages
    for topic in ("rollback", "monitoring", "release decision"):
        assert f"ship.md {topic} section has no filled content" in messages


def test_d1_topic_stated_in_body_without_heading_still_passes(tmp_path):
    packet = minimal_standard_packet(tmp_path)
    write(
        packet / "ship.md",
        "# Ship\n\n## Decision\n\nRelease decision: ship. Rollback: revert the commit. "
        "Monitoring: watch the CI validate job.\n" + COMMON_TAIL,
    )
    assert validate_packet(packet).ok


# D-2: badge ignores open items declared outside the evidence file


def test_d2_gap_declared_only_in_ship_keeps_badge_from_green(tmp_path):
    packet = minimal_standard_packet(tmp_path)
    _replace(packet / "ship.md", "| Verification | pass | verification.md |", "| Verification | gap | verification.md |")
    assert packet_health(packet) == "ok"
    badge = build_badge(summarize(tmp_path, packet_health))
    assert badge["color"] == "yellow"
    assert badge["message"] == "1 · 1 open items"


def test_d2_restated_items_are_not_double_counted(tmp_path):
    packet = minimal_standard_packet(tmp_path)
    _replace(packet / "verification.md", "| C-001 | pass | test |", "| C-001 | gap | test |")
    _replace(packet / "ship.md", "| Verification | pass | verification.md |", "| Verification | gap | verification.md |")
    assert build_badge(summarize(tmp_path, packet_health))["message"] == "1 · 1 open items"


# D-3: one closure rule for CI, status and badge


def _ci_is_closed(packet: Path, workflow: str) -> bool:
    match = re.search(r"is_closed\(\) \{ (grep .*?); \}", workflow)
    assert match, "is_closed() not found in workflow"
    command = match.group(1).replace('"$1"', f'"{packet}"')
    return subprocess.run(["bash", "-c", command], check=False).returncode == 0


def test_d3_closure_line_outside_top_level_md_does_not_skip_ci(tmp_path):
    packet = minimal_quick_packet(tmp_path)
    (packet / "proof.md").unlink()
    write(packet / "notes.txt", CLOSURE_LINE + "\n")
    write(packet / "sub" / "x.md", CLOSURE_LINE + "\n")
    assert packet_health(packet) == "invalid"
    for name in ("ci.yml", "release.yml"):
        workflow = (REPO / ".github" / "workflows" / name).read_text(encoding="utf-8")
        assert not _ci_is_closed(packet, workflow), name


def test_d3_closure_line_in_top_level_md_skips_ci_and_status(tmp_path):
    packet = minimal_quick_packet(tmp_path)
    with (packet / "risk.md").open("a", encoding="utf-8") as handle:
        handle.write("\n" + CLOSURE_LINE + "\n")
    assert packet_health(packet) == "closed"
    workflow = (REPO / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert _ci_is_closed(packet, workflow)


def test_d3_scaffolded_workflow_uses_the_same_rule(tmp_path):
    match = re.search(r"if (grep .*?); then", CI_WORKFLOW_TEMPLATE)
    assert match, "closure grep not found in the scaffolded workflow"
    open_packet = minimal_quick_packet(tmp_path / "open")
    write(open_packet / "notes.txt", CLOSURE_LINE + "\n")
    closed_packet = minimal_quick_packet(tmp_path / "closed")
    with (closed_packet / "risk.md").open("a", encoding="utf-8") as handle:
        handle.write("\n" + CLOSURE_LINE + "\n")
    for packet, expected in ((open_packet, 1), (closed_packet, 0)):
        # The scaffolded loop iterates `.nuclear/changes/*/`, so $packet ends in a slash.
        command = match.group(1).replace('"$packet"', f'"{packet}/"')
        assert subprocess.run(["bash", "-c", command], check=False).returncode == expected, packet


# D-4: overclaim misses and negation bleed


def _risk_with(tmp_path: Path, sentence: str) -> list[str]:
    packet = minimal_quick_packet(tmp_path)
    with (packet / "risk.md").open("a", encoding="utf-8") as handle:
        handle.write("\n" + sentence + "\n")
    return validate_packet(packet).messages


def _claims(messages: list[str]) -> list[str]:
    return [m for m in messages if "prohibited compliance claim" in m]


def test_d4_compliant_with_entity_is_caught(tmp_path):
    assert _claims(_risk_with(tmp_path, "This tool is fully compliant with NQA-1."))


def test_d4_unicode_dashes_are_caught(tmp_path):
    assert _claims(_risk_with(tmp_path / "a", "The tool is NRC–compliant."))
    assert _claims(_risk_with(tmp_path / "b", "The tool is NQA‑1 compliant."))


def test_d4_negation_in_an_earlier_sentence_does_not_excuse_a_claim(tmp_path):
    assert _claims(_risk_with(tmp_path / "a", "Casino night. This tool meets NQA-1 requirements."))
    assert _claims(_risk_with(tmp_path / "b", "No compliance claim is made.\n\nThis tool meets NQA-1 requirements."))


def test_d4_word_containing_no_is_not_a_negation(tmp_path):
    assert _claims(_risk_with(tmp_path, "At the casino this tool meets NQA-1 requirements."))


def test_d4_real_negation_in_the_same_sentence_still_passes(tmp_path):
    assert not _claims(_risk_with(tmp_path / "a", "This tool does not claim it meets NQA-1 requirements."))
    assert not _claims(_risk_with(tmp_path / "b", "It is not NRC compliant."))


# D-5: placeholder raw-artifact references


def test_d5_placeholder_artifact_fails_strict_custody(tmp_path):
    for placeholder in ("TBD", "-", "n/a", "—"):
        packet = minimal_standard_packet(tmp_path / placeholder.encode().hex())
        _replace(packet / "verification.md", "| yes | test-output.txt |", f"| yes | {placeholder} |")
        result = validate_packet(packet, require_custody=True)
        assert not result.ok, placeholder
        assert any("artifact/raw result is a placeholder" in m for m in result.messages), placeholder


def test_d5_real_artifact_reference_still_passes(tmp_path):
    packet = minimal_standard_packet(tmp_path)
    assert validate_packet(packet, require_custody=True).ok


# D-6: migrate --default must not override an inferable mode


def _legacy(packet: Path) -> None:
    risk = packet / "risk.md"
    text = risk.read_text(encoding="utf-8")
    risk.write_text(re.sub(r"## Selected mode[\s\S]*?(?=\n## |\Z)", "", text, count=1), encoding="utf-8")
    assert "Selected mode" not in risk.read_text(encoding="utf-8")


def test_d6_default_does_not_downgrade_a_standard_packet(tmp_path, capsys):
    packet = minimal_standard_packet(tmp_path)
    _legacy(packet)
    write(packet / "proof.md", (minimal_quick_packet(tmp_path / "q") / "proof.md").read_text(encoding="utf-8"))
    assert handle_migrate(argparse.Namespace(packet=packet, default="quick")) == 0
    out = capsys.readouterr().out
    assert "inferred Mode: Standard" in out
    assert "kept the inferred Mode: Standard" in out
    assert "**Mode:** Standard" in (packet / "risk.md").read_text(encoding="utf-8")


def test_d6_default_applies_when_files_do_not_show_the_mode(tmp_path, capsys):
    packet = tmp_path / "legacy"
    write(packet / "risk.md", "# Risk\n\nLegacy packet with only risk.md.\n")
    assert handle_migrate(argparse.Namespace(packet=packet, default="standard")) == 0
    assert "default Mode: Standard" in capsys.readouterr().out


def test_d6_selected_mode_heading_is_matched_case_insensitively(tmp_path, capsys):
    packet = minimal_standard_packet(tmp_path)
    _replace(packet / "risk.md", "## Selected mode", "## Selected Mode")
    before = (packet / "risk.md").read_text(encoding="utf-8")
    assert handle_migrate(argparse.Namespace(packet=packet, default=None)) == 0
    assert "already declares mode" in capsys.readouterr().out
    assert (packet / "risk.md").read_text(encoding="utf-8") == before
