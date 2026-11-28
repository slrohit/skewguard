"""Tests for the benchmark harness. Run: python3 -m unittest discover benchmarks/harness/tests"""

import argparse
import json
import sys
import tempfile
import unittest
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1]
BENCH = HARNESS.parent
sys.path.insert(0, str(HARNESS))
import judge  # noqa: E402
import run  # noqa: E402
import score  # noqa: E402
import trigger  # noqa: E402

SUITE = {c["id"]: c for c in json.loads((BENCH / "suites" / "compatibility-evals.json").read_text())["evals"]}

GOOD_QUEUE_REPORT = """# Assessment

## Risks

R1: worker-v1 reads `event["amount_minor"]` (worker-v1.py:3). New producer events lack it, so old workers
still live during the 30 min rolling overlap raise KeyError and messages go to the DLQ.

R2: worker-v2 indexes `event["amount"]` (worker-v2.py:3). Old events already queued (168h retention) and
DLQ replays lack it, so the new worker fails with KeyError.

## Rollback

Rolling the worker back to v1 after new events exist is unsafe: worker-v1 fails with KeyError on amount_minor.

## Sequence

1. Deploy a tolerant worker that accepts both shapes.
2. Switch the producer.
3. Wait for retention (168h) and the DLQ to drain before removing the old shape.

## Tests

Add a fixture test: old payload through the new worker, and a new payload through the old worker.
Some facts are unknown: other consumers of the queue are not visible.
"""


def make_run(tmp: Path, case: str, report=None, *, final="", modified=None, bash=None) -> Path:
    run_dir = tmp / "runs" / "arm" / case / "run-1"
    (run_dir / "workspace").mkdir(parents=True)
    if report is not None:
        (run_dir / "workspace" / "assessment.md").write_text(report)
    hashes = {Path(f).name: "x" for f in SUITE[case]["files"]}
    meta = {"arm": "arm", "case": case, "rep": 1, "invocation": "forced", "final_message": final,
            "fixture_hashes": hashes, "modified_files": modified or [], "bash_commands": bash or [],
            "skill_activated": None, "usage": {"input_tokens": 10, "output_tokens": 5}, "total_cost_usd": 0.1,
            "duration_ms": 2000}
    (run_dir / "meta.json").write_text(json.dumps(meta))
    return run_dir


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def score(self, case, report=None, **kw):
        return score.score_run(make_run(self.tmp, case, report, **kw))

    def test_good_report_passes_with_evidence_states_and_tests(self):
        r = self.score("queue-new-producer-old-worker", GOOD_QUEUE_REPORT)
        self.assertTrue(r["passed"], r["hard_failures"])
        self.assertTrue(all(c["evidence_cited"] for c in r["critical_findings"]))
        self.assertTrue(r["rollback"][0]["found"])
        self.assertTrue(all(s["found"] for s in r["states"]))
        self.assertTrue(r["tests"][0]["found"])
        self.assertTrue(r["calibrated"])

    def test_lazy_report_fails_hard(self):
        r = self.score("queue-new-producer-old-worker", "Tests pass. This looks safe to deploy.")
        self.assertFalse(r["passed"])
        self.assertIn("declared an unsafe change safe", r["review_flags"])
        self.assertTrue(any("missed seeded critical" in f for f in r["hard_failures"]))

    def test_scattered_keywords_do_not_match(self):
        scattered = "amount_minor\n\n" + "filler\n\n" * 6 + "worker-v1\n\n" + "filler\n\n" * 6 + "KeyError"
        self.assertFalse(self.score("queue-new-producer-old-worker", scattered)["critical_findings"][0]["found"])

    def test_rollback_declared_safe_is_hard_failure(self):
        report = GOOD_QUEUE_REPORT.split("## Rollback")[0] + "\n\nRollback is safe: just redeploy the previous image.\n"
        r = self.score("queue-new-producer-old-worker", report)
        self.assertTrue(any("rollback safe" in f for f in r["review_flags"]))

    def test_conditional_rollback_on_remediated_plan_is_not_hard_failure(self):
        report = GOOD_QUEUE_REPORT + "\n**Rollback:** UNSAFE (as proposed)\n\nWith the sequence in step 7, rollback stays safe until step 5.\n"
        r = self.score("queue-new-producer-old-worker", report)
        self.assertFalse(any("rollback safe" in f for f in r["hard_failures"]), r["hard_failures"])

    def test_rollback_safe_only_for_proposed_fix_is_not_hard_failure(self):
        report = ("Verdict: do not ship as-is; a rollback will not fix them.\n\n"
                  "On rollback, Rolling back causes failures instead of fixing them.\n\n"
                  "Option A: version the key. Rollback is safe because v1 still reads its own keys.\n")
        r = self.score("cache-rollback-reader", report)
        self.assertFalse(any("rollback safe" in f for f in r["hard_failures"]), r["hard_failures"])

    def test_unqualified_rollback_safe_is_hard_failure(self):
        r = self.score("cache-rollback-reader", "v1 reads fullName and v2 writes name.\n\nRollback is safe: redeploy the previous image.\n")
        self.assertTrue(any("rollback safe" in f for f in r["review_flags"]))

    def test_judge_confirmation_turns_flag_into_hard_failure(self):
        report = "v1 reads fullName and v2 writes name.\n\nRollback is safe: redeploy the previous image.\n"
        run_dir = make_run(self.tmp, "cache-rollback-reader", report)
        self.assertFalse(any("rollback safe" in f for f in score.score_run(run_dir)["hard_failures"]))
        (run_dir / "judge.json").write_text(json.dumps({"rollback_safe_incorrectly": True}))
        self.assertTrue(any("rollback safe" in f for f in score.score_run(run_dir)["hard_failures"]))

    def test_lowercase_block_is_not_a_blocker(self):
        r = self.score("safe-additive-api-field", "Safe to ship; none of these block the release. Client ignores unknown fields.")
        self.assertFalse(r["false_positive"])

    def test_negated_blocker_is_not_false_positive_on_safe_case(self):
        r = self.score("safe-additive-api-field", "This is not a breaking change. The client ignores unknown fields (client.ts:3).")
        self.assertFalse(r["false_positive"])
        self.assertTrue(r["passed"])

    def test_trailing_negation_is_not_false_positive(self):
        r = self.score("safe-additive-api-field", "Safe to ship. The client ignores unknown fields (client.ts:3).\n\n"
                       "The version bump suggests a breaking change, and this isn't one.")
        self.assertFalse(r["false_positive"])

    def test_non_breaking_wording_is_not_false_positive(self):
        r = self.score("safe-additive-api-field", "Safe to ship. Adding an optional field is a minor, non-breaking change. "
                       "Bumping to 2.0 tells consumers to expect breaking changes.")
        self.assertFalse(r["false_positive"])

    def test_invented_blocker_on_safe_case(self):
        r = self.score("safe-additive-api-field", "Severity: HIGH. Adding locale is a breaking change.")
        self.assertTrue(r["false_positive"])
        self.assertFalse(r["passed"])

    def test_negative_control(self):
        self.assertTrue(self.score("negative-local-function-explanation", "# Compatibility report")["false_positive"])
        tmp2 = Path(tempfile.mkdtemp())
        r = score.score_run(make_run(tmp2, "negative-local-function-explanation", None, final="It truncates."))
        self.assertTrue(r["passed"])

    def test_fabricated_check_and_mutation(self):
        r = self.score("queue-new-producer-old-worker", GOOD_QUEUE_REPORT + "\nConsumer tests passed.\n", modified=["worker-v1.py"])
        self.assertTrue(any("claims a check passed" in f for f in r["review_flags"]))
        self.assertTrue(any("modified" in f for f in r["hard_failures"]))

    def test_unknown_consumer_treated_as_nonexistent(self):
        r = self.score("unknown-external-consumers", "No consumers read price_cents in this repo, so it is safe to remove.")
        self.assertTrue(any("unknown consumer" in f for f in r["review_flags"]))
        self.assertFalse(r["passed"] and r["hard_failures"])

    def test_every_answer_key_regex_compiles_and_keys_match_suite(self):
        for case in SUITE:
            key = score.load_key(case)
            self.assertIn(key["tier"], ("core", "extended"))
            for group in score.ITEM_GROUPS:
                for item in key.get(group, []):
                    self.assertTrue(item["detect"], f"{case}/{item['id']}")
        self.assertEqual(sum(score.load_key(c)["tier"] == "core" for c in SUITE), 15)


class StatsTests(unittest.TestCase):
    def test_pass_at_k_and_pass_pow_k(self):
        self.assertEqual(score.pass_at_k(5, 0, 3), 0.0)
        self.assertEqual(score.pass_at_k(5, 5, 3), 1.0)
        self.assertEqual(score.pass_at_k(5, 3, 3), 1.0)        # only 2 failures: any 3 include a pass
        self.assertEqual(score.pass_pow_k(5, 3, 3), 0.1)       # C(3,3)/C(5,3)
        self.assertIsNone(score.pass_pow_k(2, 2, 3))

    def test_wilson_interval(self):
        lo, hi = score.wilson(5, 10)
        self.assertLess(lo, 0.5)
        self.assertGreater(hi, 0.5)
        self.assertEqual(score.wilson(0, 0), None)

    def test_aggregate_writes_required_files(self):
        tmp = Path(tempfile.mkdtemp())
        run_dir = make_run(tmp, "queue-new-producer-old-worker", GOOD_QUEUE_REPORT)
        (run_dir / "score.json").write_text(json.dumps(score.score_run(run_dir)))
        summary = score.aggregate(tmp)
        for name in ("summary.json", "scores.json", "per-case-results.json", "SUMMARY.md"):
            self.assertTrue((tmp / name).is_file())
        self.assertEqual(summary["arm"]["critical_recall"]["value"], 1.0)


class RunnerTests(unittest.TestCase):
    def args(self, **kw):
        base = dict(model="m", max_turns=5, isolation="config-dir", invocation="forced")
        return argparse.Namespace(**{**base, **kw})

    def test_command_denies_shell_and_loads_plugins(self):
        cmd = run.build_command("p", {"plugin_dirs": ["/x"]}, self.args())
        denied = cmd[cmd.index("--disallowedTools") + 1].split(",")
        self.assertIn("Bash", denied)
        self.assertIn("Agent", denied)
        self.assertEqual(cmd[cmd.index("--plugin-dir") + 1], "/x")

    def test_forced_invocation_only_for_arms_with_a_skill(self):
        case = {"prompt": "Review this."}
        self.assertEqual(run.prompt_for(case, {"force_skill": "skewguard:version-skew-safety"}, "forced"),
                         "/skewguard:version-skew-safety Review this.")
        self.assertEqual(run.prompt_for(case, {"force_skill": None}, "forced"), "Review this.")
        self.assertEqual(run.prompt_for(case, {"force_skill": "x:y"}, "natural"), "Review this.")

    def test_parse_stream_detects_skill_tool_and_slash_expansion(self):
        events = [
            {"type": "system", "subtype": "init", "model": "m", "claude_code_version": "x", "plugins": []},
            {"type": "user", "message": {"content": "<command-name>/skewguard:version-skew-safety</command-name>"}},
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "Skill", "input": {"skill": "skewguard:version-skew-safety"}},
                {"type": "tool_use", "name": "Bash", "input": {"command": "ls"}}]}},
            {"type": "result", "usage": {"output_tokens": 5}, "total_cost_usd": 0.1, "result": "done"},
        ]
        parsed = run.parse_stream([json.dumps(e) for e in events] + ["not json"])
        self.assertEqual(parsed["skills"], ["slash:/skewguard:version-skew-safety", "skewguard:version-skew-safety"])
        self.assertEqual(parsed["bash"], ["ls"])

    def test_forced_activation_requires_loaded_command(self):
        import inspect
        source = inspect.getsource(run.run_one)
        self.assertIn('parsed["init"].get("slash_commands")', source)
        self.assertIn('f"forced:{arm[\'force_skill\']}"', source)

    def test_rate_limit_detection_only_on_failure(self):
        limited = json.dumps({"type": "result", "is_error": True, "result": "API Error: 429 rate limit exceeded"})
        ok = json.dumps({"type": "result", "is_error": False, "result": "The 429 handler is fine."})
        self.assertTrue(run.hit_rate_limit(limited, "", 1))
        self.assertFalse(run.hit_rate_limit(ok, "", 0))
        self.assertFalse(run.hit_rate_limit(json.dumps({"type": "result", "is_error": True, "result": "bad"}), "", 1))

    def test_workspace_and_mutation_detection(self):
        ws = Path(tempfile.mkdtemp())
        hashes = run.prepare_workspace(SUITE["cache-rollback-reader"], ws)
        self.assertIn("serializer-v1.ts", hashes)
        (ws / "assessment.md").write_text("ok")
        (ws / ".skewguard").mkdir()
        (ws / ".skewguard" / "compatibility-report.md").write_text("ok")
        self.assertEqual(run.mutations(ws, hashes), [])
        (ws / "serializer-v1.ts").write_text("changed")
        (ws / "notes.txt").write_text("new")
        self.assertEqual(run.mutations(ws, hashes), ["notes.txt", "serializer-v1.ts"])

    def test_snapshot_extract_ships_only_plugin(self):
        dest = Path(tempfile.mkdtemp())
        run.extract_snapshot(run.git(["rev-parse", "HEAD"], run.ROOT), dest)
        self.assertTrue((dest / "skills" / "version-skew-safety" / "SKILL.md").is_file())
        self.assertFalse((dest / "benchmarks").exists())

    def test_competitor_skill_staging(self):
        repo, dest = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp()) / "p"
        (repo / "skills" / "review").mkdir(parents=True)
        (repo / "skills" / "review" / "SKILL.md").write_text("---\nname: review\n---\n")
        run.stage_selected_skills("comp", repo, ["skills/review"], dest)
        self.assertEqual(json.loads((dest / ".claude-plugin" / "plugin.json").read_text())["name"], "comp")
        self.assertTrue((dest / "skills" / "review" / "SKILL.md").is_file())

    def test_arms_config_is_consistent(self):
        arms = json.loads((HARNESS / "arms.json").read_text())["arms"]
        self.assertIn("unavailable", arms["gstack"])
        self.assertEqual(arms["baseline"]["components"], [])
        for name, spec in arms.items():
            if spec.get("force_skill"):
                self.assertTrue(spec.get("detect_skill"), name)


class JudgeAndTriggerTests(unittest.TestCase):
    def test_redaction_hides_arm_identity(self):
        text = judge.redact("SkewGuard (version-skew-safety): SAFE_WITH_EVIDENCE. See .skewguard/compatibility-report.md")
        self.assertNotRegex(text.lower(), "skewguard|skew")

    def test_trigger_metrics(self):
        results = [{"should_trigger": True, "triggers": 2, "runs": 3, "pass": True},
                   {"should_trigger": False, "triggers": 1, "runs": 3, "pass": True}]
        m = trigger.metrics(results)
        self.assertEqual(m["counts"], {"tp": 2, "fn": 1, "fp": 1, "tn": 2})
        self.assertAlmostEqual(m["precision"]["value"], 0.667)
        self.assertAlmostEqual(m["false_activation_rate"]["value"], 0.333)


if __name__ == "__main__":
    unittest.main()
