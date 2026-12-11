"""Evidence badge: a shields.io endpoint summary of a repository's change records.

`ng badge [repo] [--out .nuclear/badge.json]` writes JSON that shields.io renders:

    https://img.shields.io/endpoint?url=<raw URL of .nuclear/badge.json>

The message counts records and open evidence items; it never says "certified",
"compliant", or "passing". Open items are the declared fail/gap/deferred/planned
statuses, so a repo that discloses its gaps shows them instead of hiding them. A
record's count is the largest number any one of its files declares, so a gap stated
only in ship.md still keeps the badge from going green.
Generate it in CI: a badge the change actor writes and commits by hand is
self-reported evidence.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from nuclear_grade.receipt import OPEN_STATUSES, _effective_mode, _status_counts, count_declared_statuses

LABEL = "evidence records"


def summarize(repo: Path, health_of: Callable[[Path], str]) -> dict[str, int]:
    changes = repo / ".nuclear" / "changes"
    summary = {"records": 0, "closed": 0, "attention": 0, "open_items": 0}
    if not changes.is_dir():
        return summary
    for packet in sorted(path for path in changes.iterdir() if path.is_dir()):
        health = health_of(packet)
        if health == "closed":
            summary["closed"] += 1
            continue
        summary["records"] += 1
        if health != "ok":
            summary["attention"] += 1
            continue
        counts = _status_counts(packet, _effective_mode(packet))
        if not any(counts.values()):
            # The validator accepts any status word in prose ("remains planned"); a record with no
            # declared status the count can read is unknown, not zero open items.
            summary["attention"] += 1
            continue
        summary["open_items"] += _record_open_items(packet, counts)
    return summary


def _record_open_items(packet: Path, evidence_counts: dict[str, int]) -> int:
    """Open items for one record: the most that any one of its files declares.

    The evidence file (proof.md or verification.md) is the main count, but a gap
    declared only in ship.md, trace.md, or plan.md is still open. Files often restate
    the same item (ship.md summarizes verification.md), so the counts are not summed:
    the record shows the largest number any single file declares.
    """

    most = sum(evidence_counts[status] for status in OPEN_STATUSES)
    for md_file in sorted(packet.glob("*.md")):
        counts = count_declared_statuses(md_file.read_text(encoding="utf-8"))
        most = max(most, sum(counts[status] for status in OPEN_STATUSES))
    return most


def build_badge(summary: dict[str, int]) -> dict[str, Any]:
    records = summary["records"]
    if records == 0:
        message, color = "none yet", "lightgrey"
    elif summary["attention"]:
        message, color = f"{records} · {summary['attention']} need attention", "red"
    elif summary["open_items"]:
        message, color = f"{records} · {summary['open_items']} open items", "yellow"
    else:
        message, color = f"{records} · 0 open items", "brightgreen"
    return {"schemaVersion": 1, "label": LABEL, "message": message, "color": color}
