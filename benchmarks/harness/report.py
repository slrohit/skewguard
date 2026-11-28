#!/usr/bin/env python3
"""Render the data tables for benchmarks/reports/BENCHMARK_RESULTS.md from results/<run-id>/summary.json.

  python3 benchmarks/harness/report.py stage3-final stage4-competitors stage3-natural trigger-final
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

BENCH = Path(__file__).resolve().parents[1]
ROWS = [
    ("Runs (judged)", lambda s: f"{s['runs']} ({s.get('judged_runs', 0)})"),
    ("Critical-risk recall", lambda s: pct(s["critical_recall"])),
    ("Judged precision", lambda s: pct(s["precision_judged"])),
    ("Directional coverage", lambda s: pct(s["directional_coverage"])),
    ("Deployment-state coverage", lambda s: pct(s["deployment_state_coverage"])),
    ("Rollback correctness (screen)", lambda s: pct(s["rollback_correctness"])),
    ("Test recommendations (screen)", lambda s: pct(s["test_recommendations"])),
    ("Uncertainty language", lambda s: pct(s["uncertainty_language"])),
    ("Evidence coverage", lambda s: pct(s["evidence_coverage"])),
    ("False positives (judge-confirmed)", lambda s: pct(s["false_positive_rate"])),
    ("Runs with hard failure", lambda s: str(s["runs_with_hard_failure"])),
    ("Judge: rollback (0-2)", lambda s: rubric(s, "rollback")),
    ("Judge: test recommendations (0-2)", lambda s: rubric(s, "test_recommendations")),
    ("Judge: evidence quality (0-2)", lambda s: rubric(s, "evidence_quality")),
    ("Judge: calibration (0-2)", lambda s: rubric(s, "calibration")),
    ("Judge flags", lambda s: ", ".join(f"{k}={v}" for k, v in (s.get("judge_flags") or {}).items() if v) or "none"),
    ("Cost / run (USD, est.)", lambda s: f"{s['cost_usd']['mean']:.2f} ± {s['cost_usd']['sd']:.2f}"),
    ("Duration / run (s)", lambda s: f"{s['duration_s']['mean']:.0f} ± {s['duration_s']['sd']:.0f}"),
    ("Output tokens / run", lambda s: f"{s['output_tokens']['mean']:,.0f}"),
]


def pct(metric) -> str:
    if not metric or metric.get("value") is None:
        return "n/a"
    lo, hi = metric["ci95"]
    return f"{metric['value'] * 100:.0f}% [{lo * 100:.0f}–{hi * 100:.0f}] (n={metric['n']})"


def rubric(summary: dict, dim: str) -> str:
    values = summary.get("judge_rubric") or {}
    return f"{values[dim]:.2f}" if dim in values else "n/a"


def table(run_id: str) -> str:
    out = BENCH / "results" / run_id
    meta = json.loads((out / "metadata.json").read_text())
    summary = json.loads((out / "summary.json").read_text())
    if meta.get("suite") == "trigger":
        return trigger_table(run_id, meta, summary)
    arms = list(summary)
    lines = [f"### {run_id}", "",
             f"SkewGuard `{meta['skewguard']['commit'][:10]}` · {meta['model']} · Claude Code {meta['claude_code_version']} · "
             f"{len(meta['cases'])} cases × {meta['reps']} reps · invocation {meta['invocation']} · complete: {meta['complete']}", "",
             "| Metric | " + " | ".join(arms) + " |", "|---|" + "---|" * len(arms)]
    lines += [f"| {name} | " + " | ".join(fn(summary[a]) for a in arms) + " |" for name, fn in ROWS]
    return "\n".join(lines) + "\n"


def trigger_table(run_id: str, meta: dict, summary: dict) -> str:
    c = summary["counts"]
    return "\n".join([f"### {run_id}", "",
                      f"SkewGuard `{meta['skewguard']['commit'][:10]}` · {meta['model']} · {meta['runs_per_query']} runs/query · "
                      f"method: {meta['method']} @ `{meta['skill_creator_commit'][:10]}`", "",
                      "| Metric | Value |", "|---|---|",
                      f"| Precision | {pct(summary['precision'])} |", f"| Recall | {pct(summary['recall'])} |",
                      f"| False activation rate | {pct(summary['false_activation_rate'])} |",
                      f"| Missed activation rate | {pct(summary['missed_activation_rate'])} |",
                      f"| Queries passed | {summary['queries_passed']}/{summary['queries']} |",
                      f"| TP / FN / FP / TN | {c['tp']} / {c['fn']} / {c['fp']} / {c['tn']} |"]) + "\n"


if __name__ == "__main__":
    print("\n".join(table(run_id) for run_id in sys.argv[1:]))
