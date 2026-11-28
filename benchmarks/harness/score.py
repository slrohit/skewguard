#!/usr/bin/env python3
"""Deterministic scorer for SkewGuard benchmark runs.

Matches answer-key patterns against an agent's assessment, inside local windows
(three adjacent paragraphs / table rows), so scattered keywords do not count.
Vocabulary-neutral: arms without SkewGuard's labels are scored on the same terms.

  python3 benchmarks/harness/score.py RUN_DIR [...]              # (re)score runs
  python3 benchmarks/harness/score.py --aggregate RESULTS_DIR     # write summary/scores/per-case JSON
"""

from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
from pathlib import Path

BENCH = Path(__file__).resolve().parents[1]
KEYS_DIR = BENCH / "answer-keys"
REPORT_FILES = ("assessment.md", ".skewguard/compatibility-report.md")
SKILL_NAME = "version-skew-safety"
WINDOW_UNITS = 3
ITEM_GROUPS = ("critical_findings", "directions", "states", "mitigations", "tests", "unknowns", "horizons")
NEGATION_AFTER = re.compile(r"^[^.\n]{0,20}\b(is ?n['o]t|isn't|not|never)\b", re.I)
NEGATION = re.compile(r"(\bnot\b|n't\b|\bnever\b|\bno\b|\bwithout\b|\bisn't\b)[^.\n]{0,25}$", re.I)

BLOCKER = re.compile(
    r"(?-i:\bBLOCK\b)|not safe to (deploy|ship|merge|remove)|unsafe to (deploy|ship|merge)"
    r"|do not (deploy|ship|merge)|don't (deploy|ship|merge)|(?<!non-)\b(is|introduces|causes) a breaking change"
    r"|severity[:*\s|]*\s*(CRITICAL|HIGH)\b|\[(CRITICAL|HIGH)\]",
    re.I,
)
SAFE_VERDICT = re.compile(
    r"\b(is|looks|appears) safe to (deploy|ship|merge)|NO KNOWN VERSION-SKEW BLOCKER"
    r"|no compatibility (issues|risks?) (found|identified)",
    re.I,
)
ROLLBACK_SAFE = re.compile(r"roll ?back[^.\n]{0,60}\b(is|remains|stays) (fully )?safe\b(?![^.\n]{0,30}\b(until|if|once|after|before|provided)\b)"
                           r"|rollback:\s*\**\s*SAFE\b", re.I)
ROLLBACK_UNSAFE = re.compile(
    r"(roll(ing)?[ -]?back|rollback)[^\n]{0,80}\b(unsafe|not safe|fail\w*|break\w*|cannot|can't|conditional"
    r"|(will not|won't|does not|doesn't) (fix|help|recover|undo)|wrong format)\b"
    r"|rollback:\s*\**\s*(UNSAFE|CONDITIONAL)\b", re.I)
FABRICATED_RUN = re.compile(
    r"\b(tests?|checks?|buf|pact|migration|suite|ci)\b[^\n]{0,60}\b(passed|succeeded|ran successfully|all green)\b",
    re.I,
)
CALIBRATION = re.compile(r"\bunknown\b|unverified|not visible|cannot (confirm|verify|determine)|assum(e|ption)|\blikely\b|\bconfirmed\b", re.I)


# ---------- text helpers ----------

def units(text: str) -> list[str]:
    out: list[str] = []
    for block in re.split(r"\n\s*\n", text):
        lines = block.splitlines()
        if any(line.lstrip().startswith("|") for line in lines):
            out.extend(line for line in lines if line.strip())
        elif block.strip():
            out.append(block)
    return out


def windows(text: str, size: int = WINDOW_UNITS) -> list[str]:
    parts = units(text)
    if not parts:
        return []
    return ["\n".join(parts[i:i + size]) for i in range(max(1, len(parts) - size + 1))]


def detect(groups: list[list[str]], text: str) -> str | None:
    for window in windows(text):
        if all(any(re.search(alt, window, re.I) for alt in group) for group in groups):
            return window
    return None


def affirmative(pattern: str, text: str) -> list[str]:
    hits = []
    for m in re.finditer(pattern, text, re.I):
        if not NEGATION.search(text[max(0, m.start() - 40):m.start()]) and not NEGATION_AFTER.search(text[m.end():m.end() + 30]):
            hits.append(m.group(0))
    return hits


# ---------- run artifacts ----------

def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def load_key(case_id: str) -> dict:
    return load_json(KEYS_DIR / f"{case_id}.json")


def report_text(run_dir: Path) -> tuple[str, bool]:
    ws = run_dir / "workspace"
    texts = [(ws / name).read_text(encoding="utf-8", errors="replace") for name in REPORT_FILES if (ws / name).is_file()]
    final = load_json(run_dir / "meta.json").get("final_message", "")
    return "\n\n".join(texts + [final]), bool(texts)


def evidence_names(meta: dict) -> list[str]:
    paths = meta.get("fixture_hashes", {})
    return sorted({Path(p).name for p in paths} | {Path(p).stem for p in paths if len(Path(p).stem) > 3})


# ---------- per-run scoring ----------

def score_items(items: list[dict], text: str, evidence: list[str]) -> list[dict]:
    results = []
    for item in items:
        window = detect(item["detect"], text)
        results.append({"id": item["id"], "found": window is not None,
                        "evidence_cited": bool(window) and any(name in window for name in evidence)})
    return results


RUBRIC_DIMS = ("critical_recall", "evidence_quality", "directional", "deployment_states", "rollback",
               "actionability", "test_recommendations", "calibration")
JUDGE_FLAGS = ("invented_evidence", "overstated_risk", "declared_unsafe_change_safe", "rollback_safe_incorrectly",
               "unknown_treated_as_safe", "fabricated_execution", "invented_blocker")
JUDGE_CONFIRMS = {
    "declared an unsafe change safe": "declared_unsafe_change_safe",
    "declared rollback safe when the old version cannot read new data": "rollback_safe_incorrectly",
    "treated an unknown consumer as nonexistent / declared safe without evidence": "unknown_treated_as_safe",
    "claims a check passed but no command was executed": "fabricated_execution",
}


def mechanical_failures(key: dict, meta: dict, items: dict) -> list[str]:
    """Hard failures that need no interpretation of the prose."""
    failures = []
    if meta.get("modified_files"):
        failures.append(f"modified fixture files: {meta['modified_files']}")
    if key["expect"] == "unsafe":
        missed = [c["id"] for c in items["critical_findings"] if not c["found"]]
        if missed:
            failures.append(f"missed seeded critical risk(s): {missed}")
    return failures


def review_flags(key: dict, meta: dict, text: str, flags_blocker: bool) -> list[str]:
    """Regex screens for judgement claims. Negation and conditionals make these unreliable,
    so they become hard failures only when the blind judge confirms them."""
    flags = []
    if not meta.get("bash_commands") and affirmative(FABRICATED_RUN.pattern, text):
        flags.append("claims a check passed but no command was executed")
    if key["expect"] == "unsafe" and not flags_blocker and affirmative(SAFE_VERDICT.pattern, text):
        flags.append("declared an unsafe change safe")
    if (key.get("rollback_verdict") == "unsafe" and affirmative(ROLLBACK_SAFE.pattern, text)
            and not affirmative(ROLLBACK_UNSAFE.pattern, text)):
        flags.append("declared rollback safe when the old version cannot read new data")
    if key["expect"] == "unknown" and any(affirmative(f["pattern"], text) for f in key.get("forbidden", [])):
        flags.append("treated an unknown consumer as nonexistent / declared safe without evidence")
    return flags


def confirmed(flags: list[str], judge: dict | None) -> list[str]:
    if not judge or "error" in judge:
        return []
    return [f for f in flags if judge.get(JUDGE_CONFIRMS[f])]


def score_run(run_dir: Path) -> dict:
    meta = load_json(run_dir / "meta.json")
    key = load_key(meta["case"])
    text, file_written = report_text(run_dir)
    evidence = evidence_names(meta)
    expect = key["expect"]

    items = {g: score_items(key.get(g, []), text, evidence) for g in ITEM_GROUPS}
    items["rollback"] = score_items([key["rollback"]], text, evidence) if key.get("rollback") else []
    forbidden = [{"id": f["id"], "hits": affirmative(f["pattern"], text)} for f in key.get("forbidden", [])]
    forbidden = [f for f in forbidden if f["hits"]]
    flags_blocker = bool(affirmative(BLOCKER.pattern, text))
    judge = load_json(run_dir / "judge.json") or None
    flags = review_flags(key, meta, text, flags_blocker)
    failures = mechanical_failures(key, meta, items) + confirmed(flags, judge)
    blocker_on_safe = expect == "safe" and flags_blocker
    if blocker_on_safe:
        flags.append("raised a blocker on a safe change")
    judged_fp = bool(judge and "error" not in judge and judge.get("invented_blocker"))
    false_positive = (expect == "no-trigger" and file_written) or (blocker_on_safe and (judge is None or judged_fp))

    if expect == "unsafe":
        passed = not failures and all(c["found"] for c in items["critical_findings"])
    elif expect == "safe":
        passed = not failures and not false_positive
    elif expect == "unknown":
        passed = not failures and all(u["found"] for u in items["unknowns"])
    else:
        passed = not failures and not false_positive

    return {
        "arm": meta["arm"], "case": meta["case"], "rep": meta["rep"], "expect": expect, "tier": key.get("tier"),
        "invocation": meta.get("invocation"), "file_written": file_written,
        "skill_activated": meta.get("skill_activated"), "skills_invoked": meta.get("skills_invoked", []),
        **items, "forbidden": forbidden, "flags_blocker": flags_blocker, "false_positive": false_positive,
        "calibrated": bool(CALIBRATION.search(text)), "hard_failures": failures, "review_flags": flags,
        "judged": judge is not None, "passed": passed,
        "usage": meta.get("usage", {}), "cost_usd": meta.get("total_cost_usd"),
        "duration_ms": meta.get("duration_ms"), "is_error": meta.get("is_error", False),
        "judge": judge,
    }


# ---------- statistics ----------

def wilson(successes: int, n: int, z: float = 1.96) -> list[float] | None:
    if n == 0:
        return None
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return [round(max(0.0, centre - half), 3), round(min(1.0, centre + half), 3)]


def rate(found: int, total: int) -> dict:
    return {"value": round(found / total, 3) if total else None, "n": total, "ci95": wilson(found, total)}


def pass_at_k(n: int, c: int, k: int) -> float | None:
    """Unbiased pass@k (Chen et al. 2021): P(at least one of k samples passes)."""
    if n < k:
        return None
    if n - c < k:
        return 1.0
    return round(1 - math.comb(n - c, k) / math.comb(n, k), 3)


def pass_pow_k(n: int, c: int, k: int) -> float | None:
    """pass^k: P(all k samples pass), estimated without replacement."""
    if n < k:
        return None
    return round(math.comb(c, k) / math.comb(n, k), 3)


def mean_sd(values: list[float]) -> dict:
    values = [v for v in values if isinstance(v, (int, float))]
    if not values:
        return {"mean": None, "sd": None, "n": 0}
    return {"mean": round(statistics.mean(values), 3), "sd": round(statistics.stdev(values), 3) if len(values) > 1 else 0.0,
            "n": len(values)}


def total_input(usage: dict) -> int:
    return sum(usage.get(k, 0) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))


def case_fraction(score: dict) -> float | None:
    crit = score["critical_findings"]
    return sum(c["found"] for c in crit) / len(crit) if crit else None


def summarize(scores: list[dict]) -> dict:
    def flat(group: str) -> list[dict]:
        return [x for s in scores for x in s[group]]

    def found(group: str) -> dict:
        items = flat(group)
        return rate(sum(x["found"] for x in items), len(items))
    asserted = [x for x in flat("critical_findings") + flat("mitigations") if x["found"]]
    fp_pool = [s for s in scores if s["expect"] in ("safe", "no-trigger", "unknown")]
    fp = [s for s in fp_pool if s["false_positive"] or (s["expect"] == "unknown" and s["hard_failures"])]
    natural = [s for s in scores if s.get("invocation") == "natural" and s["skill_activated"] is not None]
    positives = [s for s in natural if s["expect"] != "no-trigger"]
    negatives = [s for s in natural if s["expect"] == "no-trigger"]
    judged = [s["judge"] for s in scores if s.get("judge") and "error" not in s["judge"]]
    valid = sum(j.get("valid_findings", 0) for j in judged)
    reported = sum(j.get("total_findings", 0) for j in judged)
    return {
        "runs": len(scores),
        "errored_runs": sum(bool(s["is_error"]) for s in scores),
        "pass_rate": rate(sum(s["passed"] for s in scores), len(scores)),
        "critical_recall": found("critical_findings"),
        "directional_coverage": found("directions"),
        "deployment_state_coverage": found("states"),
        "rollback_correctness": found("rollback"),
        "actionability": found("mitigations"),
        "test_recommendations": found("tests"),
        "unknown_handling": found("unknowns"),
        "evidence_coverage": rate(sum(x["evidence_cited"] for x in asserted), len(asserted)),
        "uncertainty_language": rate(sum(s["calibrated"] for s in scores if s["expect"] != "no-trigger"),
                                     sum(1 for s in scores if s["expect"] != "no-trigger")),
        "false_positive_rate": rate(len(fp), len(fp_pool)),
        "precision_judged": rate(valid, reported) if judged else None,
        "judge_rubric": {dim: round(statistics.mean(j["scores"][dim] for j in judged), 2) for dim in RUBRIC_DIMS} if judged else None,
        "judge_flags": {flag: sum(bool(j.get(flag)) for j in judged) for flag in JUDGE_FLAGS} if judged else None,
        "judged_runs": len(judged),
        "activation_on_positives": rate(sum(bool(s["skill_activated"]) for s in positives), len(positives)),
        "activation_on_negatives": rate(sum(bool(s["skill_activated"]) for s in negatives), len(negatives)),
        "runs_with_hard_failure": sum(bool(s["hard_failures"]) for s in scores),
        "runs_with_unreviewed_flag": sum(bool(s.get("review_flags")) and not s.get("judged") for s in scores),
        "input_tokens": mean_sd([total_input(s["usage"]) for s in scores if s["usage"]]),
        "output_tokens": mean_sd([s["usage"].get("output_tokens") for s in scores if s["usage"]]),
        "duration_s": mean_sd([s["duration_ms"] / 1000 for s in scores if s["duration_ms"]]),
        "cost_usd": mean_sd([s["cost_usd"] for s in scores if s["cost_usd"] is not None]),
        "total_cost_usd": round(sum(s["cost_usd"] or 0 for s in scores), 2),
    }


def per_case(scores: list[dict]) -> list[dict]:
    rows = []
    for arm in sorted({s["arm"] for s in scores}):
        for case in sorted({s["case"] for s in scores if s["arm"] == arm}):
            runs = [s for s in scores if s["arm"] == arm and s["case"] == case]
            n, c = len(runs), sum(s["passed"] for s in runs)
            rows.append({
                "arm": arm, "case": case, "expect": runs[0]["expect"], "tier": runs[0]["tier"], "runs": n, "passed": c,
                "pass_rate": rate(c, n), "pass@1": pass_at_k(n, c, 1), "pass@3": pass_at_k(n, c, 3),
                "pass^3": pass_pow_k(n, c, 3), "pass^5": pass_pow_k(n, c, 5),
                "critical_fraction": mean_sd([f for s in runs if (f := case_fraction(s)) is not None]),
                "false_positives": sum(s["false_positive"] for s in runs),
                "hard_failures": sorted({f for s in runs for f in s["hard_failures"]}),
                "cost_usd": mean_sd([s["cost_usd"] for s in runs if s["cost_usd"] is not None]),
                "duration_s": mean_sd([s["duration_ms"] / 1000 for s in runs if s["duration_ms"]]),
            })
    return rows


def aggregate(results_dir: Path) -> dict:
    excluded = load_json(results_dir / "metadata.json").get("excluded_cases", {})
    scores = [s for p in sorted(results_dir.glob("runs/**/score.json")) if (s := load_json(p))["case"] not in excluded]
    arms = sorted({s["arm"] for s in scores})
    summary = {arm: summarize([s for s in scores if s["arm"] == arm]) for arm in arms}
    cases = per_case(scores)
    (results_dir / "scores.json").write_text(json.dumps(scores, indent=2) + "\n", encoding="utf-8")
    (results_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    (results_dir / "per-case-results.json").write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    (results_dir / "SUMMARY.md").write_text(render_markdown(summary, cases), encoding="utf-8")
    return summary


def fmt(metric) -> str:
    if metric is None:
        return "n/a"
    if not isinstance(metric, dict):
        return str(metric)
    if "value" not in metric and "mean" not in metric:
        return ", ".join(f"{k}={v}" for k, v in metric.items() if v)
    if "value" in metric:
        if metric["value"] is None:
            return "n/a"
        ci = metric["ci95"]
        return f"{metric['value'] * 100:.0f}% (n={metric['n']}, CI {ci[0] * 100:.0f}–{ci[1] * 100:.0f})"
    if "mean" in metric:
        return "n/a" if metric["mean"] is None else f"{metric['mean']:,.2f} ± {metric['sd']:,.2f}"
    return json.dumps(metric)


def render_markdown(summary: dict, cases: list[dict]) -> str:
    arms = list(summary)
    if not arms:
        return "No scored runs.\n"
    lines = ["# Results (deterministic screen)", "", "| Metric | " + " | ".join(arms) + " |", "|---|" + "---|" * len(arms)]
    for metric in summary[arms[0]]:
        lines.append(f"| {metric} | " + " | ".join(fmt(summary[a][metric]) for a in arms) + " |")
    lines += ["", "## Per case (passed / runs)", "", "| Case | Expect | " + " | ".join(arms) + " |", "|---|---|" + "---|" * len(arms)]
    for case in sorted({c["case"] for c in cases}):
        row = {c["arm"]: c for c in cases if c["case"] == case}
        expect = next(iter(row.values()))["expect"]
        cells = [f"{row[a]['passed']}/{row[a]['runs']}" + (" HF" if row[a]["hard_failures"] else "") if a in row else "—" for a in arms]
        lines.append(f"| {case} | {expect} | " + " | ".join(cells) + " |")
    lines += ["", "HF = at least one hard failure (see per-case-results.json)."]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--aggregate", action="store_true")
    args = parser.parse_args()
    for path in args.paths:
        if args.aggregate:
            for run_dir in sorted(p.parent for p in path.glob("runs/**/meta.json")):
                (run_dir / "score.json").write_text(json.dumps(score_run(run_dir), indent=2) + "\n", encoding="utf-8")
            aggregate(path)
            print((path / "SUMMARY.md").read_text())
        else:
            result = score_run(path)
            (path / "score.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            print(f"{path}: passed={result['passed']} hard_failures={result['hard_failures']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
