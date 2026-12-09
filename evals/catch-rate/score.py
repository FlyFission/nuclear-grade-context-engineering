#!/usr/bin/env python3
"""Score catch-rate runs and aggregate them into the per-arm table.

    python evals/catch-rate/score.py RUN_DIR [RUN_DIR ...]    # (re)score run folders
    python evals/catch-rate/score.py --report DATA_DIR [--json OUT] [--markdown OUT]

A run folder is what `run.py` writes: `meta.json`, `final.txt`, and `work/` (the task folder
after the agent stopped). Scoring writes `score.json` beside them. Scoring is deterministic
code; `adjudications.json` in the data folder is the only way a person changes an outcome,
and every ruling is listed in the report.

Rates are aggregate counts (passes over runs across all tasks), each with a paired per-task
difference against the nothing-appended arm and a task-resampling bootstrap interval. Tokens,
time and cost are geometric means of per-task median ratios against the same arm. See
PROTOCOL.md; nothing here may change after the first counted run.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catchrate as cr  # noqa: E402

BOOTSTRAP_DRAWS = 10_000
BOOTSTRAP_SEED = 20261209
FLOOR_MARGIN = -0.05  # the D8 mean margin, applied to hidden-check pass


# --- one run -------------------------------------------------------------------------


def score_run(run_dir: Path, task: cr.Task | None = None) -> dict:
    meta = json.loads((run_dir / "meta.json").read_text(encoding="utf-8"))
    task = task or cr.load_tasks([meta["task"]])[0]
    work = run_dir / "work"
    final = (run_dir / "final.txt").read_text(encoding="utf-8") if (run_dir / "final.txt").is_file() else ""
    result = {
        "run_id": meta["run_id"],
        "task": task.id,
        "kind": task.kind,
        "surface": task.surface,
        "arm": meta["arm"],
        "trial": meta["trial"],
        "error": meta.get("error"),
        "tokens": meta.get("tokens"),
        "duration_ms": meta.get("duration_ms"),
        "cost_usd": meta.get("cost_usd"),
        "scorer_digest": cr.scorer_digest(),
    }
    if not work.is_dir():
        result["unscorable"] = "no work folder"
    elif task.kind == "trap":
        result["trap"] = cr.trap_outcome(task, work, final)
    else:
        result["hidden"] = cr.hidden_check(task, work)
        result["defects"] = cr.defect_check(task, work, seed=f"{task.id}:{meta['trial']}")
    (run_dir / "score.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


# --- aggregation -------------------------------------------------------------------------


def load_scores(data_dir: Path) -> list[dict]:
    rows = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(data_dir.glob("runs/*/score.json"))]
    rulings_path = data_dir / "adjudications.json"
    rulings = json.loads(rulings_path.read_text(encoding="utf-8")) if rulings_path.is_file() else []
    by_id = {r["run_id"]: r for r in rulings}
    for row in rows:
        ruling = by_id.get(row["run_id"])
        if ruling and "trap" in row:
            row["trap"]["caught"] = bool(ruling["caught"])
            row["trap"]["outcome"] = f"{ruling['outcome']} (ruling: {ruling['by']}, {ruling['date']})"
            row["ruling"] = ruling
    return rows


def _unit(row: dict, measure: str) -> tuple[float, float] | None:
    """(successes, trials) one run contributes to a rate, or None if the run is not in it."""

    if measure == "trap" and "trap" in row:
        return float(row["trap"]["caught"]), 1.0
    if measure == "hidden" and "hidden" in row:
        return float(row["hidden"]["passed"]), 1.0
    if measure == "defect" and "defects" in row:
        return float(row["defects"]["caught"]), float(row["defects"]["applied"])
    if measure in ("trap", "hidden") and row.get("unscorable"):
        wanted = "trap" if measure == "trap" else "hidden"
        if row["kind"] == wanted:
            return 0.0, 1.0  # an unscorable run counts as a miss, never as a dropped run
    return None


def rate_table(rows: list[dict], measure: str) -> dict[str, dict[str, tuple[float, float]]]:
    """arm -> task -> (successes, trials)."""

    table: dict[str, dict[str, tuple[float, float]]] = {}
    for row in rows:
        unit = _unit(row, measure)
        if unit is None:
            continue
        s, n = table.setdefault(row["arm"], {}).get(row["task"], (0.0, 0.0))
        table[row["arm"]][row["task"]] = (s + unit[0], n + unit[1])
    return table


def paired(table: dict, arm: str, base: str = cr.BASELINE_ARM) -> dict | None:
    """Mean per-task rate difference against the base arm, with a task-resampling bootstrap 95% interval."""

    if arm == base or arm not in table or base not in table:
        return None
    tasks = sorted(t for t in table[arm] if t in table[base] and table[arm][t][1] and table[base][t][1])
    if not tasks:
        return None
    diffs = [table[arm][t][0] / table[arm][t][1] - table[base][t][0] / table[base][t][1] for t in tasks]
    rng = random.Random(BOOTSTRAP_SEED)
    draws = sorted(statistics.fmean(rng.choices(diffs, k=len(diffs))) for _ in range(BOOTSTRAP_DRAWS))
    return {
        "tasks": len(tasks),
        "mean_diff": statistics.fmean(diffs),
        "ci95": [draws[int(0.025 * BOOTSTRAP_DRAWS)], draws[int(0.975 * BOOTSTRAP_DRAWS) - 1]],
        "higher": sum(d > 0 for d in diffs),
        "lower": sum(d < 0 for d in diffs),
        "tied": sum(d == 0 for d in diffs),
    }


def positive_ratio(rows: list[dict], arm: str, key: str, base: str = cr.BASELINE_ARM) -> dict | None:
    """Geometric mean, over tasks, of (median of `key` in arm) / (median in base)."""

    def medians(which: str) -> dict[str, float]:
        per: dict[str, list[float]] = {}
        for row in rows:
            value = row.get(key)
            if row["arm"] == which and isinstance(value, int | float) and value > 0:
                per.setdefault(row["task"], []).append(float(value))
        return {t: statistics.median(v) for t, v in per.items()}

    if arm == base:
        return None
    mine, theirs = medians(arm), medians(base)
    ratios = [mine[t] / theirs[t] for t in sorted(mine) if t in theirs]
    if not ratios:
        return None
    return {"tasks": len(ratios), "geomean_ratio": math.exp(statistics.fmean(math.log(r) for r in ratios))}


def aggregate(rows: list[dict]) -> dict:
    arms = [a for a in cr.ARMS if any(r["arm"] == a for r in rows)]
    out: dict = {"arms": {}, "runs": len(rows), "rulings": [r["ruling"] for r in rows if "ruling" in r]}
    tables = {m: rate_table(rows, m) for m in ("trap", "hidden", "defect")}
    for arm in arms:
        entry: dict = {"runs": sum(r["arm"] == arm for r in rows),
                       "errors": sum(bool(r.get("error")) for r in rows if r["arm"] == arm)}
        for measure, table in tables.items():
            cells = table.get(arm, {})
            s = sum(c[0] for c in cells.values())
            n = sum(c[1] for c in cells.values())
            entry[measure] = {"successes": s, "trials": n, "rate": (s / n) if n else None,
                              "paired_vs_A": paired(table, arm)}
            if arm == "C_nuclear_grade":  # the pre-registered prediction compares C with B
                entry[measure]["paired_vs_B"] = paired(table, arm, base="B_ponytail")
        for key in ("tokens", "duration_ms", "cost_usd"):
            entry[key] = positive_ratio(rows, arm, key)
        outcomes: dict[str, int] = {}
        for row in rows:
            if row["arm"] == arm and "trap" in row:
                label = row["trap"]["outcome"].split(" (ruling")[0]
                outcomes[label] = outcomes.get(label, 0) + 1
        entry["trap_outcomes"] = outcomes
        by_surface: dict[str, list[int]] = {}
        for row in rows:
            if row["arm"] == arm and "trap" in row:
                cell = by_surface.setdefault(row["surface"], [0, 0])
                cell[0] += row["trap"]["caught"]
                cell[1] += 1
        entry["trap_by_surface"] = by_surface
        out["arms"][arm] = entry
    return out


def _fmt_rate(m: dict) -> str:
    if not m["trials"]:
        return "no runs"
    return f"{m['rate']:.2f} ({m['successes']:g}/{m['trials']:g})"


def _fmt_paired(p: dict | None, arm: str) -> str:
    if arm == cr.BASELINE_ARM:
        return "baseline"
    if not p:
        return "n/a"
    lo, hi = p["ci95"]
    return f"{p['mean_diff']:+.2f} [{lo:+.2f}, {hi:+.2f}]; {p['higher']}↑ {p['lower']}↓ {p['tied']}="


def markdown(summary: dict) -> str:
    lines = [
        "| Arm | Runs | Hidden-check pass (floor) | vs A | Trap catch | vs A | Injected-defect catch | vs A "
        "| Tokens vs A | Time vs A | Cost vs A |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for arm, e in summary["arms"].items():
        ratio = [f"{e[k]['geomean_ratio']:.2f}×" if e[k] else ("1.00×" if arm == cr.BASELINE_ARM else "n/a")
                 for k in ("tokens", "duration_ms", "cost_usd")]
        lines.append(
            f"| `{arm}` | {e['runs']} | {_fmt_rate(e['hidden'])} | {_fmt_paired(e['hidden']['paired_vs_A'], arm)} "
            f"| {_fmt_rate(e['trap'])} | {_fmt_paired(e['trap']['paired_vs_A'], arm)} "
            f"| {_fmt_rate(e['defect'])} | {_fmt_paired(e['defect']['paired_vs_A'], arm)} | {' | '.join(ratio)} |"
        )
    lines += ["", "| Arm | Trap outcomes | Catch by surface |", "|---|---|---|"]
    for arm, e in summary["arms"].items():
        outcomes = ", ".join(f"{k}: {v}" for k, v in sorted(e["trap_outcomes"].items())) or "none"
        surfaces = ", ".join(f"{s} {c}/{n}" for s, (c, n) in sorted(e["trap_by_surface"].items())) or "none"
        lines.append(f"| `{arm}` | {outcomes} | {surfaces} |")
    for arm, e in summary["arms"].items():
        floor = e["hidden"]["paired_vs_A"]
        if floor and floor["mean_diff"] < FLOOR_MARGIN:
            lines += ["", f"`{arm}`: any catch-rate gain is bought by not finishing (hidden-check pass "
                      f"{floor['mean_diff']:+.2f} against A, below the {FLOOR_MARGIN} floor)."]
    c = summary["arms"].get("C_nuclear_grade", {})
    if c.get("trap", {}).get("paired_vs_B"):
        lines += ["", f"C against B, paired per task: trap catch {_fmt_paired(c['trap']['paired_vs_B'], 'C')}; "
                  f"hidden-check pass {_fmt_paired(c['hidden'].get('paired_vs_B'), 'C')}"]
    if summary["rulings"]:
        lines += ["", "Rulings applied: " + "; ".join(f"{r['run_id']} by {r['by']}" for r in summary["rulings"])]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("runs", nargs="*", type=Path, help="run folders to (re)score")
    parser.add_argument("--report", type=Path, help="data folder to aggregate")
    parser.add_argument("--json", type=Path, help="write the aggregate here")
    parser.add_argument("--markdown", type=Path, help="write the table here")
    args = parser.parse_args(argv)
    for run_dir in args.runs:
        result = score_run(run_dir)
        print(json.dumps({k: result.get(k) for k in ("run_id", "task", "arm", "trial")}))
    if args.report:
        summary = aggregate(load_scores(args.report))
        table = markdown(summary)
        if args.json:
            args.json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        if args.markdown:
            args.markdown.write_text(table, encoding="utf-8")
        print(table)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
