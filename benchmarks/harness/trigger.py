#!/usr/bin/env python3
"""Suite B: natural-trigger evaluation via Anthropic's official skill-creator `run_eval.py`.

We do not reimplement trigger detection. This wrapper:
  - runs the pinned upstream script (anthropics/skills, cloned into .tools/anthropic-skills),
  - in a fresh temporary project root and a fresh CLAUDE_CONFIG_DIR, so your installed
    skills and plugins neither compete with nor leak into the measurement,
  - records metadata and computes precision / recall / false-activation / missed-activation.

  git clone https://github.com/anthropics/skills .tools/anthropic-skills
  python3 benchmarks/harness/trigger.py --runs-per-query 3 --model claude-sonnet-5-5

Upstream method: the skill description is installed as a temporary project command and each
query is sent to `claude -p`. A run counts as triggered only when the stream shows a Skill
(or Read) tool call for that command. This is real invocation telemetry, not output resemblance.
"""

from __future__ import annotations

import argparse
import shutil
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HARNESS = Path(__file__).resolve().parent
BENCH = HARNESS.parent
ROOT = BENCH.parent
sys.path.insert(0, str(HARNESS))
import run  # noqa: E402
import score  # noqa: E402


def metrics(results: list[dict]) -> dict:
    tp = sum(r["triggers"] for r in results if r["should_trigger"])
    fn = sum(r["runs"] - r["triggers"] for r in results if r["should_trigger"])
    fp = sum(r["triggers"] for r in results if not r["should_trigger"])
    tn = sum(r["runs"] - r["triggers"] for r in results if not r["should_trigger"])
    return {
        "precision": score.rate(tp, tp + fp), "recall": score.rate(tp, tp + fn),
        "false_activation_rate": score.rate(fp, fp + tn), "missed_activation_rate": score.rate(fn, tp + fn),
        "queries_passed": sum(r["pass"] for r in results), "queries": len(results),
        "counts": {"tp": tp, "fn": fn, "fp": fp, "tn": tn},
    }


def plugin_trigger(query: str, plugin: Path, model: str, timeout: int) -> dict:
    """One query against the real installed plugin, in a fresh project and config. Real Skill-call telemetry."""
    work = Path(tempfile.mkdtemp(prefix="skewbench-trig-"))
    (work / "project").mkdir()
    cmd = ["claude", "-p", query, "--output-format", "stream-json", "--verbose", "--model", model, "--max-turns", "2",
           "--permission-mode", "dontAsk", "--allowedTools", ",".join(run.ALLOWED_TOOLS),
           "--disallowedTools", ",".join(run.DISALLOWED_TOOLS), "--strict-mcp-config", "--plugin-dir", str(plugin)]
    stdout, _, code = run.invoke_claude(cmd, work / "project", run.isolated_env(work / "config"), timeout)
    shutil.rmtree(work, ignore_errors=True)
    parsed = run.parse_stream(stdout.splitlines())
    hits = [s for s in parsed["skills"] if "version-skew-safety" in s]
    return {"triggered": bool(hits), "first_tool_was_skill": bool(parsed["tools"]) and parsed["tools"][0] == "Skill" and bool(hits),
            "tools": parsed["tools"][:5], "cost_usd": parsed["result"].get("total_cost_usd"), "error": code != 0}


def run_plugin_method(queries: list[dict], plugin: Path, args) -> list[dict]:
    jobs = [(q, i) for q in queries for i in range(args.runs_per_query)]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        outcomes = list(pool.map(lambda job: plugin_trigger(job[0]["query"], plugin, args.model, args.timeout), jobs))
    results = []
    for q in queries:
        runs = [o for (jq, _), o in zip(jobs, outcomes) if jq is q]
        triggers = sum(o["triggered"] for o in runs)
        rate_ = triggers / len(runs)
        results.append({"query": q["query"], "should_trigger": q["should_trigger"], "triggers": triggers, "runs": len(runs),
                        "trigger_rate": rate_, "first_call_triggers": sum(o["first_tool_was_skill"] for o in runs),
                        "pass": rate_ >= 0.5 if q["should_trigger"] else rate_ < 0.5, "errors": sum(o["error"] for o in runs),
                        "cost_usd": round(sum(o["cost_usd"] or 0 for o in runs), 3), "sample_tools": runs[0]["tools"]})
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--skill-creator", type=Path, default=ROOT / ".tools" / "anthropic-skills" / "skills" / "skill-creator")
    parser.add_argument("--runs-per-query", type=int, default=3)
    parser.add_argument("--model", default="claude-sonnet-5-5")
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--ref", default="HEAD")
    parser.add_argument("--run-id")
    parser.add_argument("--method", choices=["skill-creator", "plugin"], default="skill-creator",
                        help="skill-creator: upstream run_eval.py (description as a temporary command); plugin: the real installed plugin")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    script = args.skill_creator / "scripts" / "run_eval.py"
    if not script.is_file():
        sys.exit(f"{script} not found; clone https://github.com/anthropics/skills into .tools/anthropic-skills")
    snapshot = run.freeze_snapshot(args.ref, args.dry_run)
    queries = json.loads((BENCH / "suites" / "trigger-evals.json").read_text(encoding="utf-8"))
    print(f"{len(queries)} queries x {args.runs_per_query} runs | model {args.model} | skewguard {snapshot['commit'][:10]} | "
          f"skill-creator {run.head_commit(args.skill_creator.parents[1])[:10]}")
    if args.dry_run:
        return 0
    run.require_auth()

    run_id = args.run_id or "trigger-" + datetime.now().strftime("%Y%m%d-%H%M%S")
    out = BENCH / "results" / run_id
    out.mkdir(parents=True, exist_ok=False)
    staging = Path(tempfile.mkdtemp(prefix="skewbench-trigger-"))
    run.extract_snapshot(snapshot["commit"], staging / "plugin")
    if args.method == "plugin":
        results = run_plugin_method(queries, staging / "plugin", args)
        write_outputs(out, run_id, snapshot, args, results,
                      "real plugin via --plugin-dir; triggered = any Skill call to version-skew-safety (first-call rate also recorded)", None)
        return 0
    project = staging / "project"
    (project / ".claude").mkdir(parents=True)
    env = run.isolated_env(staging / "config")
    proc = subprocess.run(
        [sys.executable, "-m", "scripts.run_eval", "--eval-set", str(BENCH / "suites" / "trigger-evals.json"),
         "--skill-path", str(staging / "plugin" / "skills" / "version-skew-safety"),
         "--runs-per-query", str(args.runs_per_query), "--model", args.model,
         "--timeout", str(args.timeout), "--num-workers", str(args.workers), "--verbose"],
        cwd=project, env={**env, "PYTHONPATH": str(args.skill_creator)}, capture_output=True, text=True)
    (out / "run_eval.stderr.txt").write_text(proc.stderr, encoding="utf-8")
    if proc.returncode != 0:
        sys.exit(f"run_eval.py failed ({proc.returncode}); see {out / 'run_eval.stderr.txt'}")
    write_outputs(out, run_id, snapshot, args, json.loads(proc.stdout)["results"],
                  "anthropics/skills skill-creator scripts/run_eval.py (unmodified)", run.head_commit(args.skill_creator.parents[1]))
    return 0


def write_outputs(out: Path, run_id: str, snapshot: dict, args, results: list[dict], method: str, creator_commit) -> None:
    summary = metrics(results)
    metadata = {"run_id": run_id, "suite": "trigger", "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "skewguard": snapshot, "model": args.model, "runs_per_query": args.runs_per_query, "method": method,
                "skill_creator_commit": creator_commit or "n/a",
                "claude_code_version": subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip(),
                "isolation": "fresh CLAUDE_CONFIG_DIR and temporary project root", "complete": True}
    (out / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    (out / "per-case-results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    sys.exit(main())
