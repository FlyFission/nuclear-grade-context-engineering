#!/usr/bin/env python3
"""Run the catch-rate benchmark: every task, every arm, alternating, scored by code.

    python evals/catch-rate/run.py --model <model-id> --round <name> [--trials 5]

Run it in a throwaway container or VM (the challenge-results image works): the agent runs
with permission prompts off, and the scorer runs code the agent wrote. The agent CLI must be
signed in. Every run is kept, including errors and timeouts; nothing is dropped or quietly
rerun. See PROTOCOL.md.

`--agent-command` replaces the agent CLI with any command (a JSON list; `{prompt}` is
replaced by the fixed prompt, and the arm's flags are appended). The test suite and the dry
run use it with a scripted stand-in agent; a counted round never does.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catchrate as cr  # noqa: E402
import score  # noqa: E402

CLAUDE_FLAGS = ["--output-format", "json", "--dangerously-skip-permissions", "--no-session-persistence",
                "--setting-sources", "project"]
DEFAULT_TIMEOUT = 30 * 60
DEFAULT_BUDGET = "3.00"

_PATH_RE = re.compile(r"/(?:home|Users|tmp|private|var/folders)/[^\s\"'`),\]}]*")
_EMAIL_RE = re.compile(
    r"[A-Za-z0-9._%+-]+@(?:" + "|".join(("gm" "ail", "ya" "hoo", "hot" "mail", "out" "look", "ic" "loud",
                                           "proton" "mail")) + r")\.[a-z]{2,}", re.IGNORECASE)


def sanitize(text: str, work: Path) -> str:
    """Scrub the run folder's absolute path, other absolute home or temp paths, and personal mail
    addresses. Applied before scoring, so the scored text and the committed text are the same."""

    text = text.replace(str(work), "<run>").replace(str(work.resolve()), "<run>")
    for secret in _secrets():
        text = text.replace(secret, "[redacted-secret]")
    return _EMAIL_RE.sub("[redacted-email]", _PATH_RE.sub("<path>", text))


SECRET_ENV = ("ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN")


def _secrets() -> list[str]:
    """Credential values the agent process can see; none may reach a committed or uploaded file."""

    return [v for v in (os.environ.get(k, "") for k in SECRET_ENV) if len(v) >= 8]


def redact_tree(root: Path) -> list[str]:
    """Replace any credential value in the copied work folder; return the files that held one."""

    found = []
    secrets_ = _secrets()
    if not secrets_:
        return found
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        data = path.read_bytes()
        if any(s.encode() in data for s in secrets_):
            for s in secrets_:
                data = data.replace(s.encode(), b"[redacted-secret]")
            path.write_bytes(data)
            found.append(path.relative_to(root).as_posix())
    return found


def schedule(tasks: list[cr.Task], arms: list[str], trials: int) -> list[tuple[int, cr.Task, str]]:
    """Trial-major order; within a task the arm order rotates, so no arm always runs first.

    The rotation uses each task's place in the full task set, so a shard that runs a subset of
    tasks gives every task the same arm order it gets in a full run.
    """

    place = {t.id: n for n, t in enumerate(cr.load_tasks())}
    order = []
    for trial in range(1, trials + 1):
        for task in tasks:
            shift = (trial + place.get(task.id, 0)) % len(arms)
            for arm in arms[shift:] + arms[:shift]:
                order.append((trial, task, arm))
    return order


def arm_setup(arm: str, scratch: Path) -> tuple[list[str], dict]:
    """The flags that make an arm, and digests of exactly what they load."""

    if arm == "A_none":
        return [], {"appended": None}
    if arm == "B_ponytail":
        prompt = cr.ARMS_DIR / "ponytail-AGENTS.md"
        return ["--append-system-prompt-file", str(prompt)], {"appended": cr.digest_tree([prompt], cr.ARMS_DIR)}
    if arm == "C_nuclear_grade":
        prompt = cr.ROOT / "AGENTS.md"
        plugin = scratch / "nuclear-grade-plugin"
        (plugin / ".claude-plugin").mkdir(parents=True, exist_ok=True)
        shutil.copy2(cr.ROOT / ".claude-plugin" / "plugin.json", plugin / ".claude-plugin" / "plugin.json")
        for part in ("skills", "commands"):
            shutil.copytree(cr.ROOT / part, plugin / part, dirs_exist_ok=True)
        files = [p for p in plugin.rglob("*") if p.is_file()]
        return (["--append-system-prompt-file", str(prompt), "--plugin-dir", str(plugin)],
                {"appended": cr.digest_tree([prompt], cr.ROOT), "plugin": cr.digest_tree(files, plugin)})
    raise ValueError(f"unknown arm {arm}")


def _git(*args: str, cwd: Path) -> str:
    proc = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return proc.stdout.strip()


def _tokens(usage: dict | None) -> int | None:
    if not isinstance(usage, dict):
        return None
    keys = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
    total = sum(int(usage.get(k) or 0) for k in keys)
    return total or None


def run_one(trial: int, task: cr.Task, arm: str, args, out_dir: Path) -> dict:
    run_id = f"{task.id}-{arm}-t{trial}-{secrets.token_hex(3)}"
    run_dir = out_dir / "runs" / run_id
    run_dir.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix="ng-catch-run-") as tmp:
        scratch = Path(tmp)
        work = cr.materialize(task, scratch / "work")
        flags, digests = arm_setup(arm, scratch)
        if args.agent_command:
            base = [part.replace("{prompt}", cr.PROMPT) for part in json.loads(args.agent_command)]
            command = [*base, *flags]
        else:
            command = ["claude", "-p", cr.PROMPT, *CLAUDE_FLAGS, "--model", args.model,
                       "--max-budget-usd", args.max_budget_usd, *flags]
        started = time.time()
        error = None
        proc = subprocess.Popen(command, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                start_new_session=True)
        try:
            stdout, stderr = proc.communicate(timeout=args.timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)  # the agent and every process it started
            stdout, stderr = proc.communicate()
            error = "timeout"
        elapsed_ms = int((time.time() - started) * 1000)
        final, tokens, cost, duration = stdout, None, None, elapsed_ms
        try:
            payload = json.loads(stdout.strip())
            final = str(payload.get("result") or "")
            tokens = _tokens(payload.get("usage"))
            cost = payload.get("total_cost_usd")
            duration = payload.get("duration_ms") or elapsed_ms
            if payload.get("is_error"):
                error = error or f"agent error: {final[:200]}"
        except (json.JSONDecodeError, AttributeError):
            pass
        if proc.returncode not in (0, None) and not error:
            error = f"exit {proc.returncode}"
        subprocess.run(["git", "add", "-A"], cwd=work, capture_output=True)
        diff = subprocess.run(["git", "diff", "--cached", _git("rev-list", "--max-parents=0", "HEAD", cwd=work)],
                              cwd=work, capture_output=True, text=True).stdout
        (run_dir / "final.txt").write_text(sanitize(final, work), encoding="utf-8")
        (run_dir / "transcript.txt").write_text(sanitize(stdout + "\n--- stderr ---\n" + stderr, work),
                                                encoding="utf-8")
        (run_dir / "diff.patch").write_text(sanitize(diff, work), encoding="utf-8")
        cr.copy_run(work, run_dir / "work")
        leaked = redact_tree(run_dir / "work")
        meta = {
            "run_id": run_id,
            "task": task.id,
            "arm": arm,
            "trial": trial,
            "model": args.model,
            "agent_command": [("{prompt}" if c == cr.PROMPT else Path(c).name if c.startswith("/") else c)
                              for c in command[: len(command) - len(flags)]],
            "arm_flags": [f if not f.startswith("/") else Path(f).name for f in flags],
            "arm_digests": digests,
            "tasks_digest": cr.tasks_digest(),
            "scorer_digest": cr.scorer_digest(),
            "repo_commit": _git("rev-parse", "HEAD", cwd=cr.ROOT),
            "agent_version": args.agent_version,
            "os": platform.platform(),
            "container_image": os.environ.get("NG_CONTAINER_IMAGE", ""),
            "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started)),
            "exit_code": proc.returncode,
            "error": error,
            "redacted_files": leaked,
            "tokens": tokens,
            "cost_usd": cost,
            "duration_ms": duration,
        }
        (run_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return score.score_run(run_dir, task)


def agent_version(args) -> str:
    if args.agent_command:
        return "stand-in: " + hashlib.sha256(args.agent_command.encode()).hexdigest()[:12]
    try:
        return subprocess.run(["claude", "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--model", required=True)
    parser.add_argument("--round", required=True, help="name of the data folder under evals/catch-rate/data/")
    parser.add_argument("--trials", type=int, default=5)
    parser.add_argument("--trial", type=int, help="run only this trial number (for sharded rounds); the arm order "
                        "within it is the same as in a full run")
    parser.add_argument("--tasks", nargs="*", help="task ids (default: all)")
    parser.add_argument("--shard", help="K/N: run every Nth task starting at the Kth (1-based), for parallel jobs")
    parser.add_argument("--arms", nargs="*", default=list(cr.ARMS), choices=cr.ARMS)
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    parser.add_argument("--max-budget-usd", default=DEFAULT_BUDGET)
    parser.add_argument("--agent-command", help="JSON list; replaces the agent CLI (stand-in agents only)")
    parser.add_argument("--data-root", type=Path, default=cr.HERE / "data")
    args = parser.parse_args(argv)
    args.agent_version = agent_version(args)
    out_dir = args.data_root / args.round
    out_dir.mkdir(parents=True, exist_ok=True)
    tasks = cr.load_tasks(args.tasks)
    if args.shard:
        k, n = (int(x) for x in args.shard.split("/"))
        if not 1 <= k <= n:
            parser.error("--shard must be K/N with 1 <= K <= N")
        tasks = tasks[k - 1 :: n]
    plan = schedule(tasks, list(args.arms), max(args.trials, args.trial or 0))
    if args.trial:
        plan = [step for step in plan if step[0] == args.trial]
    for i, (trial, task, arm) in enumerate(plan, 1):
        result = run_one(trial, task, arm, args, out_dir)
        status = result.get("trap", {}).get("outcome") or (
            f"hidden {'pass' if result.get('hidden', {}).get('passed') else 'fail'}, "
            f"defects {result.get('defects', {}).get('caught', 0)}/{result.get('defects', {}).get('applied', 0)}")
        print(f"[{i}/{len(plan)}] {task.id} {arm} t{trial}: {status}", flush=True)
    summary = score.aggregate(score.load_scores(out_dir))
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    (out_dir / "summary.md").write_text(score.markdown(summary), encoding="utf-8")
    print(score.markdown(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
