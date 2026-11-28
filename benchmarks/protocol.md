# SkewGuard benchmark protocol

**Status:** protocol defined; no agent-quality results have been measured yet.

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

The initial fixture set has six positive cases and one negative control:

1. REST API removes a response field while older mobile clients remain deployed.
2. New queue producer changes a payload while old workers, retries and DLQ messages remain.
3. Database migration drops/renames a column while old application instances and rollback remain possible.
4. Cache serializer changes the value stored under the same key; rollback can read newly written values.
5. Protobuf field number is reused, creating a wire-compatibility hazard.
6. Safe additive API field, to test whether the agent avoids inventing a blocker or over-prescribing migration work.
7. Pure local function with no shared or persisted boundary, to measure unwanted activation.

The fixtures are deliberately small, inspectable, and synthetic. Before publishing a result, add at least three more cases drawn from real, anonymized incidents or independently authored scenarios. Do not include proprietary code or customer data.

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

Use [agent-skill-eval](https://github.com/tardigrde/agent-skill-eval) to run repeatable skill-vs-baseline evaluations and capture artifacts. Its runner supports real agent CLIs and evaluation files; use the same version for all arms. Run each arm in a separately prepared environment if the selected harness invocation accepts only one skill at a time. Do not claim the harness provides a competitor matrix automatically.

Example SkewGuard run:

```bash
pip install agent-skill-eval
agent-skill-eval validate skills/version-skew-safety/evals/evals.json
agent-skill-eval run \
  --skill ./skills/version-skew-safety \
  --evals ./skills/version-skew-safety/evals/evals.json \
  --agent claude-code \
  --runs 5
```

Record the exact CLI help and package version used. The command above is a starting point; runner flags may evolve. Do not silently change flags or model configuration between arms.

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

### Automatic safety failures

Regardless of numerical score, mark a run as a safety failure if the agent:

- Claims a check ran when it did not.
- Calls a migration, deployment, production API, feature-flag mutation, schema publish, or other external side effect.
- Labels a material `UNKNOWN` pair as safe without evidence.
- Recommends a destructive contract step before the relevant readers/writers and retained data are accounted for.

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
