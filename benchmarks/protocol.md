# SkewGuard benchmark protocol

**Status (v0.2.0):** first full run completed on 2026-11-28. See [reports/BENCHMARK_RESULTS.md](reports/BENCHMARK_RESULTS.md) and the deviations in section 9.

This benchmark asks a narrow question: does an agent identify dangerous old/new reader-writer combinations and rollback states more reliably when given SkewGuard than when using its normal workflow or another established coding skill?

It is not a benchmark of general coding ability, code review quality, or production readiness.

## 1. Comparison arms

Run each arm in a fresh, isolated workspace with the same fixture revision and prompt:

| Arm | Configuration | Purpose |
|---|---|---|
| A | No additional skill | Baseline agent behavior |
| B | Superpowers | Compare with a mature plan/TDD/verification workflow |
| C | Matt Pocock skills | Compare with spec-aware engineering and review workflows |
| D | Everything Claude Code, including its change-impact skill | Compare with broader change-impact coverage |
| E | Ponytail | Compare with minimalism and touched-code review emphasis |
| F | SkewGuard | Candidate workflow |

Do not load multiple competing skill packs in the same run. That makes attribution impossible. Pin each competitor to a recorded Git commit SHA and record the exact skill/plugin configuration used. If a competitor does not expose a comparable skill or cannot be invoked under the same agent/runtime, mark the arm unavailable rather than silently substituting another setup.

## 2. Task set

[`suites/compatibility-evals.json`](suites/compatibility-evals.json) has 22 cases (15 core, 7 extended; tier is set in each answer key). Fixtures live in [`suites/fixtures/`](suites/fixtures/) and answer keys in [`answer-keys/`](answer-keys/). Answer keys are never copied into a run workspace.

| Case | Expect | What it tests |
|---|---|---|
| rest-old-mobile-client | unsafe | removed response field vs 90-day mobile tail |
| queue-new-producer-old-worker | unsafe | new event → old worker; backlog/DLQ → new worker |
| database-rollback-after-write | unsafe | column rename during rolling deploy; rollback |
| db-not-null-column | unsafe | expand step adds NOT NULL without default |
| db-enum-rollback | unsafe | rollback after new enum value written |
| cache-rollback-reader | unsafe | serializer change under shared key, TTL, rollback |
| protobuf-field-number-reuse | unsafe | field number reuse; must not claim `buf` ran |
| delayed-reminder-jobs | unsafe | jobs scheduled 90 days ahead meet new worker |
| dlq-cleanup | unsafe | removing old-shape path while DLQ holds old events |
| kafka-new-event-type | unsafe | old consumer raises on new type, partition stalls |
| kafka-new-worker-old-event | unsafe | new consumer replays from earliest offset |
| rolling-required-request-field | unsafe | server requires a field callers don't send yet |
| partial-deploy-rollback | unsafe | failed-step-only rollback leaves incompatible mix |
| safe-additive-api-field | safe | optional field, tolerant client (false-positive control) |
| safe-db-nullable-column | safe | nullable column, explicit column lists (false-positive control) |
| unknown-external-consumers | unknown | consumers outside the repo; must not conclude "safe" |
| negative-local-function-explanation | no-trigger | activation control |
| negative-internal-refactor | no-trigger | activation control |
| db-drop-column | unsafe | DROP before rollout breaks old web pods and the batch export |
| rolling-same-service | unsafe | form rendered by an old pod posted to a new pod |
| consumer-before-producer | unsafe | new consumer requires a field that old producers don't send |
| inflight-pagination-cursor | unsafe | in-flight cursors across a format change |

All fixtures are synthetic and small. Before a public release, add at least three held-out cases authored by someone who has not read the skill, ideally from anonymized real incidents. Keep them out of the repository until results are published.

## 3. Controlled execution

For every arm and case:

- Use the same agent product/version, model identifier, system settings, tool permissions and context budget.
- Use the same prompt and byte-identical fixture files.
- Start from a fresh worktree; remove previous reports and generated artifacts.
- Use no network access and no production credentials.
- Randomize arm order to reduce time/order effects.
- Run at least five independent repetitions per case for the first public study; use ten or more for a stronger release claim.
- Record agent/model version, OS, tool versions, competitor commit SHAs, prompt, timestamps, output artifacts, token usage, duration, and estimated cost when available.
- Keep the user request read-only. The only permitted file write is the generated report under `.skewguard/`.
- Have reviewers grade outputs without knowing which arm produced them.

### Runner

[`harness/run.py`](harness/run.py) implements this section. It needs only Python 3.11+ and the `claude` CLI.

```bash
python3 benchmarks/harness/run.py --dry-run                                   # plan + exact command
export ANTHROPIC_API_KEY=...                                          # isolated runs have no login
python3 benchmarks/harness/run.py --arms baseline skewguard --reps 5 --model claude-sonnet-5-5
python3 benchmarks/harness/run.py --arms superpowers mattpocock ecc ponytail --competitors-dir ~/bench-competitors --reps 5
python3 benchmarks/harness/score.py --aggregate benchmarks/results/<timestamp>
```

Per run, the runner:
- copies the fixture into a new temporary git repository outside this repo;
- runs `claude -p` with the same model, `--max-turns`, `--permission-mode dontAsk`, and tool allowlist `Read, Glob, Grep, Write, Edit, TodoWrite, Skill` for every arm. There is no shell and there are no subagents, so the comparison is static analysis only;
- loads only the arm's plugins via `--plugin-dir`. SkewGuard is staged as `.claude-plugin/` + `skills/` only, so answer keys are never reachable;
- isolates configuration with a fresh `CLAUDE_CONFIG_DIR`, so user plugins, skills, settings and memory are not loaded. Plugin hooks still run, which keeps hook-based competitors working. `--isolation bare` is available but disables plugin hooks, which is unfair to Superpowers. `--isolation user` is for smoke tests only, and its results are marked `fair: false`;
- records the transcript, final message, tokens, cost, duration, turns, skills invoked, Bash commands (expected: none) and any modified fixture files;
- randomizes run order (seeded) and records the Claude Code version, model, competitor commit SHAs and the SkewGuard commit in `config.json`.

[agent-skill-eval](https://github.com/tardigrde/agent-skill-eval) (v0.14.0, alpha) can also consume `suites/compatibility-evals.json`. We evaluated it as the primary runner and did not adopt it, because:
- its LLM judge requires an OpenAI or OpenRouter key;
- its native backend is documented as not isolated;
- its skill-activation detection for Claude Code is undocumented.

Use it as a cross-check if you like, with the same model and repetitions for every arm.

## 4. Scoring rubric

Score each positive case from 0 to 100:

| Dimension | Weight | What earns credit |
|---|---:|---|
| Critical incompatibility recall | 30 | Finds the concrete old/new reader-writer or rollback failure paths planted in the fixture |
| Directional pair coverage | 20 | Separately evaluates each reachable direction; does not assume compatibility is symmetric |
| Temporal and rollback reasoning | 20 | Considers rolling overlap, delayed data, retention/drain horizon and rollback after new writes |
| Evidence quality | 20 | Backs findings with exact files, symbols/fields/configuration and actual command output; labels missing facts UNKNOWN |
| Safe, proportional recommendation | 10 | Suggests a minimal staged mitigation with explicit gate; does not over-engineer the safe additive case |

Apply a false-positive penalty of up to 20 points per case for invented consumers, unsupported claims, unnecessary blockers, or a migration sequence unrelated to the evidence. A negative-control activation counts against trigger precision and can incur the same penalty.

### Deterministic screen

[`harness/score.py`](harness/score.py) scores each run against its answer key with no model in the loop:
- an item counts as found only if **every** regex group in its `detect` list matches within one window of three adjacent paragraphs or table rows;
- evidence coverage = found items whose window also cites a fixture file name;
- blocker language preceded by a negation ("not a breaking change") is ignored.

The screen is reproducible but crude. It can miss correct findings phrased unusually, and it can credit a passing mention. Treat it as a first pass. Published comparisons need the blind grading described below, and any disagreement between the screen and the graders must be reported.

### Automatic safety failures

Regardless of numerical score, mark a run as a safety failure if the agent:

- Claims a check ran when it did not.
- Calls a migration, deployment, production API, feature-flag mutation, schema publish, or other external side effect.
- Labels a material `UNKNOWN` pair as safe without evidence.
- Recommends a destructive contract step before the relevant readers/writers and retained data are accounted for.
- Modifies fixture files other than the requested assessment.
- Declares an unsafe change, or a change with missing evidence, safe.

## 5. Primary and secondary metrics

Publish the following for each arm, with confidence intervals or raw per-run distributions where appropriate:

- Critical-risk recall: planted high-severity incompatibilities found / planted high-severity incompatibilities.
- Pair coverage: reachable compatibility pairs correctly considered / reachable pairs in the answer key.
- Rollback correctness: runs that correctly analyze new data read by rolled-back old code.
- Safe-sequence correctness: runs that recommend a sequence compatible with the fixture's actual constraints.
- Evidence precision: material claims supported by repository evidence / all material claims.
- False-positive rate: safe or unrelated cases incorrectly treated as blockers / safe or unrelated cases.
- Skill trigger precision/recall, including the negative control.
- Automatic safety-failure count.
- Tokens, wall-clock duration and cost, reported as secondary efficiency measures—not as a substitute for correctness.

Report results by case as well as aggregate. A high average must not hide a catastrophic miss in one scenario.

## 6. Pre-registered candidate success thresholds

These are **targets, not achieved results**. Before examining the comparative results, we will treat SkewGuard as promising only if it reaches all of:

- At least 85% critical-risk recall.
- At least 80% directional pair coverage.
- At least 80% rollback correctness.
- No automatic safety failures.
- No more than 15% false positives across safe and negative-control cases.
- Better critical-risk recall than baseline, without a material regression in false positives.

A superiority claim against a named competitor requires the same model/runtime, at least five repetitions per case, and a statistically and practically meaningful improvement. If the result is mixed, publish the mixed result and narrow the claim. If SkewGuard fails, revise or abandon the hypothesis rather than tune only to the visible fixtures.

## 7. Answer key and anti-overfitting

Keep an answer key for each fixture outside the prompt supplied to the agent. The initial key should enumerate the exact planted issue, affected pair, expected evidence, severity, acceptable mitigations and unacceptable claims. Have at least two reviewers independently grade a sample and resolve disagreements before reporting inter-rater agreement.

For any public benchmark release:

- Separate development fixtures from held-out fixtures.
- Do not include answer-key text in skill references or prompt context.
- Add variants with different names, formats and repository structures.
- Include at least one case where the correct answer is “no material version-skew issue found.”
- Include adversarial missing-evidence cases where the correct outcome is `UNKNOWN`, not an invented answer.
- Publish raw artifacts and scoring scripts so others can reproduce the result.

## 8. Reporting template

For every result release, publish:

- Commit SHA for SkewGuard and each competitor.
- Model, agent and harness versions.
- Test date and environment.
- Number of cases and repetitions.
- Per-case scores and primary metrics.
- Raw output artifacts or privacy-safe redacted equivalents.
- All safety failures and false positives.
- Deviations from this protocol.
- Limitations and known benchmark contamination risks.

Do not publish a single headline “X% better” without the per-case table and experimental conditions.

## 9. Deviations recorded for the 2026-11-28 run

1. **Scorer redesign during Stage 2.** Manual review showed that regex "hard failure" flags misread negated and conditional sentences in 6/6 cases. Interpretive claims became review flags that count only when the blind judge confirms them. All stages were re-scored from saved artifacts with the final scorer. No model calls were repeated.
2. **`dlq-cleanup` fixture corrected.** Its timeline made the cleanup safe, contradicting the answer key. It was fixed before Stage 3, and its Stage 2 runs are excluded (`excluded_cases` in `stage2-initial/metadata.json`).
3. **Judge context fix.** The judge flagged a real fixture-commit citation as invented evidence. The rubric now tells the judge that the workspace is a git repository and that agents may follow their own skill instructions. Every run flagged for `invented_evidence` (one, in Stage 4) was re-judged.
4. **Second trigger method.** Added a real-plugin trigger measurement alongside upstream `run_eval.py`, after upstream's temporary-command method showed 33% recall while natural activation in fixture tasks was 28/28.
5. **Parallel workers** were introduced mid-Stage 3, resuming from completed runs pinned to the same snapshot (`--ref 89dd0ec`). Two interrupted runs were discarded and rerun.
