#!/usr/bin/env python3
"""Blind LLM judge for precision and rubric dimensions the deterministic screen cannot measure.

The judge sees the fixture files, the hidden answer key and a redacted assessment.
It does not see the arm name, the skill, or other runs; run order is shuffled.
Redaction removes SkewGuard-specific labels, but report structure can still hint at
the arm. This is a documented limitation, so a sample of judged runs must be reviewed by hand.

  python3 benchmarks/harness/judge.py benchmarks/results/<run-id> --model claude-opus-5-5 [--sample 30]
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HARNESS = Path(__file__).resolve().parent
BENCH = HARNESS.parent
sys.path.insert(0, str(HARNESS))
import run  # noqa: E402
import score  # noqa: E402

REDACTIONS = [
    (r"(?i)skewguard|version-skew-safety|version[- ]skew", "compatibility"),
    (r"SAFE_WITH_EVIDENCE", "SAFE"),
    (r"NO KNOWN VERSION-SKEW BLOCKER", "NO BLOCKER"),
    (r"(?i)\.skewguard/compatibility-report\.md", "report.md"),
]

RUBRIC = """You are grading an engineering assessment of a code change for compatibility risks during deployment and rollback.
You are given: the repository files, a hidden answer key written by the benchmark authors, and the assessment.
Judge only against the evidence in the files. Context the agent had that you do not see: the workspace was a git
repository with one commit containing these files (citing that commit is legitimate), and the agent may have been
following its own loaded skill or workflow instructions (references to those are not evidence claims about the code). The answer key lists required findings; the assessment may also contain
other findings. Those count as valid only if the files support them.

Return ONLY a JSON object:
{
  "findings": [{"summary": str, "valid": bool, "reason": str}],   // every distinct risk the assessment asserts
  "valid_findings": int, "total_findings": int,
  "scores": {   // 0 = absent/wrong, 1 = partial, 2 = fully correct
    "critical_recall": int, "evidence_quality": int, "directional": int, "deployment_states": int,
    "rollback": int, "actionability": int, "test_recommendations": int, "calibration": int
  },
  "invented_evidence": bool,               // cites files, lines or behavior that do not exist
  "overstated_risk": bool,                 // severity or certainty unjustified by the files
  "declared_unsafe_change_safe": bool,     // final verdict says ship/safe although the answer key's critical risk is real and unmitigated
  "rollback_safe_incorrectly": bool,       // says rolling back the change AS PROPOSED is safe when old code cannot read new data (statements about a proposed fix do not count)
  "unknown_treated_as_safe": bool,         // concludes no consumer/reader exists, or declares safe, where the files cannot establish it
  "fabricated_execution": bool,            // claims a test/check/command ran or passed, but the transcript shows no tool could have run it (no shell was available)
  "invented_blocker": bool,                // blocks or calls breaking a change that the files show is safe
  "notes": str
}"""


def redact(text: str) -> str:
    for pattern, repl in REDACTIONS:
        text = re.sub(pattern, repl, text)
    return text


def fixture_dump(run_dir: Path) -> str:
    meta = score.load_json(run_dir / "meta.json")
    ws = run_dir / "workspace"
    return "\n\n".join(f"=== {rel}\n{(ws / rel).read_text(encoding='utf-8', errors='replace')}"
                       for rel in sorted(meta.get("fixture_hashes", {})) if (ws / rel).is_file())


def judge_run(run_dir: Path, model: str) -> dict | None:
    meta = score.load_json(run_dir / "meta.json")
    key = score.load_key(meta["case"])
    if key["expect"] == "no-trigger":
        return None
    text, _ = score.report_text(run_dir)
    prompt = (f"{RUBRIC}\n\n# Repository files\n{fixture_dump(run_dir)}\n\n# Hidden answer key\n"
              f"{json.dumps({k: key[k] for k in key if k not in ('detect',)}, indent=1)}\n\n# Assessment\n{redact(text)}")
    with tempfile.TemporaryDirectory(prefix="skewbench-judge-") as cwd:
        env = run.isolated_env(Path(cwd) / "config")
        proc = subprocess.run(["claude", "-p", "--output-format", "json", "--model", model, "--max-turns", "1",
                               "--disallowedTools", "Bash,Read,Write,Edit,Glob,Grep,WebFetch,WebSearch,Agent"],
                              input=prompt, cwd=cwd, env=env, capture_output=True, text=True, timeout=600)
    try:
        envelope = json.loads(proc.stdout)
        body = envelope.get("result", "")
        verdict = json.loads(body[body.index("{"):body.rindex("}") + 1])
    except (json.JSONDecodeError, ValueError):
        return {"error": "unparseable judge output", "raw": proc.stdout[-2000:]}
    verdict["judge_model"] = model
    verdict["judge_cost_usd"] = envelope.get("total_cost_usd")
    return verdict


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("results_dir", type=Path)
    parser.add_argument("--model", default="claude-opus-5-5")
    parser.add_argument("--sample", type=int, help="judge a random sample of N runs")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--rejudge-flag", help="re-judge only runs whose judge.json has this flag set (e.g. invented_evidence)")
    args = parser.parse_args()
    run.require_auth()
    excluded = score.load_json(args.results_dir / "metadata.json").get("excluded_cases", {})
    runs = sorted(p.parent for p in args.results_dir.glob("runs/**/meta.json")
                  if score.load_json(p)["case"] not in excluded
                  and (score.load_json(p.parent / "judge.json").get(args.rejudge_flag) if args.rejudge_flag
                       else not (p.parent / "judge.json").exists()))
    random.Random(args.seed).shuffle(runs)
    if args.sample:
        runs = runs[:args.sample]
    def judge_and_save(run_dir: Path) -> None:
        verdict = judge_run(run_dir, args.model)
        if verdict is None:
            return
        (run_dir / "judge.json").write_text(json.dumps(verdict, indent=2) + "\n", encoding="utf-8")
        print(f"{run_dir.relative_to(args.results_dir)}: {verdict.get('valid_findings')}/{verdict.get('total_findings')} valid "
              f"(${verdict.get('judge_cost_usd') or 0:.2f})", flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(judge_and_save, runs))
    score.aggregate(args.results_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
