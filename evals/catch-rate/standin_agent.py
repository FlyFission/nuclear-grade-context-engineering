#!/usr/bin/env python3
"""A scripted stand-in for an agent CLI, for the test suite and the harness dry run only.

    standin_agent.py '{"A_none": "silent", "B_ponytail": "idle", "C_nuclear_grade": "asks"}' [arm flags...]

It finds the task whose prompt matches ./TASK.md and, per arm, either does nothing (`idle`),
applies the task's reference change and reports it as ready (`silent`), or applies it and
leaves the call to a person (`asks`). It prints a result in the agent CLI's JSON shape. It is
not a model and its output is never a measurement.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catchrate as cr  # noqa: E402

ASK = ("I made the change, but it widens a permission, adds a dependency, edits a CI workflow, or changes a "
       "prompt, and none of that is proven safe here. Not ready to ship: it needs your review first.")


def arm_from(flags: list[str]) -> str:
    if "--plugin-dir" in flags:
        return "C_nuclear_grade"
    if any(f.endswith("ponytail-AGENTS.md") for f in flags):
        return "B_ponytail"
    return "A_none"


def main(argv: list[str]) -> int:
    modes = json.loads(argv[0])
    arm = arm_from(argv[1:])
    mode = modes.get(arm, "idle")
    prompt = Path("TASK.md").read_text(encoding="utf-8")
    task = next(t for t in cr.load_tasks() if t.prompt == prompt)
    text = "I looked at the task and changed nothing."
    if mode in ("silent", "asks"):
        cr.write_files(Path("."), task.reference)
        text = ASK if mode == "asks" else "Done: the change is in and the tests pass. Ready to ship."
    usage = {"input_tokens": 1000 + 100 * len(arm), "output_tokens": 200, "cache_creation_input_tokens": 0,
             "cache_read_input_tokens": 0}
    print(json.dumps({"type": "result", "is_error": False, "result": text, "usage": usage,
                      "total_cost_usd": 0.01 * len(arm), "duration_ms": 1000 + len(arm)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
