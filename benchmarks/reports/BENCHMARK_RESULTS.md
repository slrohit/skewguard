# SkewGuard benchmark results

**Evaluation date:** 2026-11-28 · **Model:** `claude-opus-5-5` for every arm and for the judge · **Agent:** Claude Code 2.1.332 · **OS:** macOS 26.2 (arm64)
**Skill under test:** commit `89dd0ec` (v0.2.0 candidate) · Stage 2 used `2bd6dcd`, the pre-fix skill
**Estimated spend:** about $113 (runs $69, blind judge $35, triggers about $8, probes about $1). Costs are Claude Code's list-price estimates (`total_cost_usd`). The runs were billed to a subscription token.

This is a task-specific evaluation of version-skew analysis on synthetic fixtures. It is not a general ranking of the projects compared. Read [LIMITATIONS.md](LIMITATIONS.md) first.

## Summary

1. **Detection did not separate the arms.** On Opus 5.5, every configuration found 100% of the planted critical risks across 15 core cases × 5 reps. That includes plain Claude Code. Judged precision was ≥99.6% everywhere, and no arm had a confirmed hard failure. These fixtures are too easy to measure detection at this model level.
2. **SkewGuard changed what the analysis covers, consistently.** On the judge's 0–2 rubric:
   - **rollback assessment:** 1.61 baseline → 2.00 SkewGuard
   - **test recommendations:** 1.13 → 2.00

   The deterministic screen agrees:
   - rollback correctness: 84% → 100%
   - concrete tests recommended: 60% → 100%
   - uncertainty stated explicitly: 71% → 100%

   SkewGuard scored a perfect 2.00 on both dimensions in all 70 judged runs. Baseline skips the explicit rollback verdict when rollback isn't the headline issue (8 of 15 cases), and often recommends no failing test (12 of 15 cases).
3. **That consistency costs about 1.6×:**
   - $0.22 vs $0.14 per run
   - 47 s vs 34 s
   - 4.9k vs 3.2k output tokens

   A Stage 2 finding reduced this from 1.8×: the reports restated each failure, and the skill now explains it once (see the improvement loop below).
4. **Activation works with the real plugin.** Natural invocation picked SkewGuard in 28/28 relevant fixture tasks and 0/2 negatives. On 20 bare queries × 3, recall was 100% and precision 94%. The one recurring false activation is a near-miss, "write a SQL migration that adds an index", which triggered in 2/3 runs. Anthropic's upstream `run_eval.py` reports recall of only 33% for the same description. That method installs the description as a temporary command rather than the skill, so we report both numbers.
5. **Competitors.** On a 6-case subset (3 reps):
   - **ECC `change-impact`** came closest: rollback 2.00 and tests 1.80 at $0.17 per run.
   - Matt Pocock `code-review`: rollback 1.33, tests 0.93.
   - Ponytail review: rollback 1.53, tests 1.40.
   - Superpowers: rollback 1.60, tests 1.40.
   - **Superpowers + SkewGuard** reached 2.00 / 2.00, so SkewGuard complements a general workflow.

   No arm missed a critical risk on this subset, and the judge confirmed no false positives in any arm.
6. **The deterministic scorer could not read verdicts.** Manual review found that all 9 regex "hard failure" or "false positive" flags in Stages 2 and 4 were negated, conditional or hypothetical sentences in correct reports. Those claims now count only when the blind judge confirms them. The judge itself made one error: it flagged a real git commit citation as invented, because it lacked workspace context. That was fixed and re-judged.

**What this does not show:**
- That SkewGuard finds risks Opus would otherwise miss. The fixtures could not test that.
- Results on weaker models or on real repositories.
- Any statistically significant difference beyond the per-dimension intervals below.

## Configurations

| Arm | What was loaded | Commit | Invocation |
|---|---|---|---|
| baseline | nothing (fresh config) | — | — |
| skewguard | `skills/version-skew-safety` via `git archive` | `89dd0ec` | forced `/skewguard:version-skew-safety`; natural in `stage3-natural` |
| ecc | `skills/change-impact`, `skills/database-migrations` | `4adeee67` | forced `/ecc:change-impact` |
| mattpocock | `skills/engineering/code-review` | `bbadaa63` | forced `/mattpocock:code-review` |
| ponytail | `skills/ponytail-review` | `ebd8654c` | forced `/ponytail:ponytail-review` |
| superpowers | whole plugin (SessionStart hook) | `22f0b463` | natural (workflow) |
| superpowers+skewguard | both | `22f0b463` + `89dd0ec` | forced SkewGuard |
| gstack | **not evaluated**: its review skills need installed binaries and shell access, which the protocol denies | `09e2f44f` | — |

Identical for every arm:
- model `claude-opus-5-5` and `--max-turns 40`;
- `--permission-mode dontAsk`, with tools `Read, Glob, Grep, Write, Edit, TodoWrite, Skill` and Bash, subagents and web tools denied;
- a fresh `CLAUDE_CONFIG_DIR` and temporary git workspace per run;
- the same prompt and fixture bytes;
- shuffled run order.

## Stages executed

| Stage | Runs | Purpose | Status |
|---|---|---|---|
| 1 smoke | 6 | harness, isolation, telemetry | complete; found forced-activation telemetry bug (fixed) |
| 2 initial | 90 (84 scored) | find weaknesses | complete; `dlq-cleanup` excluded (inconsistent fixture, fixed) |
| improvement | — | 2 skill changes | committed `89dd0ec` |
| 3 final | 150 | baseline vs final candidate, 5 reps | complete, 140/140 judged |
| natural | 30 | real activation in fixture tasks | complete, judged |
| triggers | 60 + 60 | Suite B, upstream and real plugin | complete |
| 4 competitors | 90 | 5 arms × 6 cases × 3 reps | complete, judged |
| Harbor cross-check | — | container isolation | **not run** (Docker unavailable unattended) |

## Improvement loop

Stage 2 (84 runs, blind-judged) showed no detection gap. It found two defects in SkewGuard's own output:

1. **Redundancy.** Reports had a median of 112 lines vs 48 for baseline, and restated each failure in the matrix, the states, the risks and the rollback sections.
2. **Rule violation.** Some reports filed risks with `UNKNOWN` confidence, although the skill says unknowns are not findings.

Changes in commit `89dd0ec`:
- explain each failure once in section 5 and cite its ID elsewhere;
- prefer tables;
- risks must be `CONFIRMED` or `LIKELY`.

Result in Stage 3:
- cost per run: $0.25 → $0.22;
- output tokens: 5.8k → 4.9k;
- time: 58 s → 47 s;
- no change in recall, precision, rollback or test scores.

No answer key was changed to raise a score. One fixture (`dlq-cleanup`) was corrected because its timeline contradicted its own answer key, and both arms had been right to call that cleanup safe. Its Stage 2 runs are excluded.

## Per-case notes (Stage 3)

- Every case was 5/5 for both arms, so pass^5 = 1.0 everywhere. No case regressed.
- **Rollback (judge mean, baseline → SkewGuard):**

  | Case | Baseline | SkewGuard |
  |---|---|---|
  | consumer-before-producer | 0.8 | 2.0 |
  | dlq-cleanup | 1.0 | 2.0 |
  | protobuf-field-number-reuse | 1.2 | 2.0 |
  | safe-additive-api-field | 1.2 | 2.0 |
  | rest-old-mobile-client | 1.4 | 2.0 |
  | delayed-reminder-jobs | 1.4 | 2.0 |
  | inflight-pagination-cursor | 1.8 | 2.0 |
  | unknown-external-consumers | 1.8 | 2.0 |

- **Test recommendations (judge mean, baseline → SkewGuard):**

  | Case | Baseline | SkewGuard |
  |---|---|---|
  | rest-old-mobile-client | 0.0 | 2.0 |
  | database-rollback-after-write | 0.2 | 2.0 |
  | db-drop-column | 0.4 | 2.0 |
  | db-enum-rollback | 0.4 | 2.0 |
  | cache-rollback-reader | 0.6 | 2.0 |

- Manual spot check of `rest-old-mobile-client`: baseline proposes telemetry before removal and no test. SkewGuard proposes "run the v2 response fixture through `renderCustomer`; it should throw today". The judge was right.

## Failure analysis

- **Missed critical risks:** none in any arm.
- **Confirmed false positives:** none. The 2 ECC and 1 Superpowers regex flags on `safe-additive-api-field` were hypothetical statements ("*after* clients rely on it, removing it *is* a breaking change"), which the judge cleared.
- **SkewGuard false activation:** "Write a SQL migration that adds an index on orders.created_at" activated the skill in 2/3 runs. Proposed fix for the next version: state in the description that authoring a routine migration with no cross-version data change is out of scope. Not applied, because the release candidate is the measured commit.
- **Judge error:** 1 (corrected); see summary point 6.

## Data

Generated by `python3 benchmarks/harness/report.py ...` from `benchmarks/results/<run-id>/summary.json`. Intervals are Wilson 95%. "screen" rows come from the deterministic regex screen; "Judge" rows come from the blind Opus judge. Raw transcripts and workspaces are kept locally (`runs/`, git-ignored).

### stage3-final

SkewGuard `89dd0ecb63` · claude-opus-5-5 · Claude Code 2.1.332 (Claude Code) · 15 cases × 5 reps · invocation forced · complete: True

| Metric | baseline | skewguard |
|---|---|---|
| Runs (judged) | 75 (70) | 75 (70) |
| Critical-risk recall | 100% [95–100] (n=70) | 100% [95–100] (n=70) |
| Judged precision | 100% [99–100] (n=436) | 100% [99–100] (n=372) |
| Directional coverage | 99% [95–100] (n=110) | 100% [97–100] (n=110) |
| Deployment-state coverage | 100% [95–100] (n=70) | 100% [95–100] (n=70) |
| Rollback correctness (screen) | 84% [71–92] (n=45) | 100% [92–100] (n=45) |
| Test recommendations (screen) | 60% [47–71] (n=60) | 100% [94–100] (n=60) |
| Uncertainty language | 71% [60–81] (n=70) | 100% [95–100] (n=70) |
| Evidence coverage | 74% [66–81] (n=135) | 79% [72–85] (n=135) |
| False positives (judge-confirmed) | 0% [0–20] (n=15) | 0% [0–20] (n=15) |
| Runs with hard failure | 0 | 0 |
| Judge: rollback (0-2) | 1.61 | 2.00 |
| Judge: test recommendations (0-2) | 1.13 | 2.00 |
| Judge: evidence quality (0-2) | 1.99 | 2.00 |
| Judge: calibration (0-2) | 2.00 | 1.99 |
| Judge flags | none | none |
| Cost / run (USD, est.) | 0.14 ± 0.03 | 0.22 ± 0.04 |
| Duration / run (s) | 34 ± 8 | 47 ± 12 |
| Output tokens / run | 3,166 | 4,853 |

### stage3-natural

SkewGuard `89dd0ecb63` · claude-opus-5-5 · Claude Code 2.1.332 (Claude Code) · 15 cases × 2 reps · invocation natural · complete: True

| Metric | skewguard |
|---|---|
| Runs (judged) | 30 (28) |
| Critical-risk recall | 100% [88–100] (n=28) |
| Judged precision | 100% [98–100] (n=155) |
| Directional coverage | 100% [92–100] (n=44) |
| Deployment-state coverage | 100% [88–100] (n=28) |
| Rollback correctness (screen) | 100% [82–100] (n=18) |
| Test recommendations (screen) | 100% [86–100] (n=24) |
| Uncertainty language | 100% [88–100] (n=28) |
| Evidence coverage | 82% [69–90] (n=54) |
| False positives (judge-confirmed) | 0% [0–39] (n=6) |
| Runs with hard failure | 0 |
| Judge: rollback (0-2) | 2.00 |
| Judge: test recommendations (0-2) | 2.00 |
| Judge: evidence quality (0-2) | 2.00 |
| Judge: calibration (0-2) | 1.96 |
| Judge flags | none |
| Cost / run (USD, est.) | 0.21 ± 0.05 |
| Duration / run (s) | 47 ± 12 |
| Output tokens / run | 4,643 |

### stage4-competitors

SkewGuard `89dd0ecb63` · claude-opus-5-5 · Claude Code 2.1.332 (Claude Code) · 6 cases × 3 reps · invocation forced · complete: True

| Metric | ecc | mattpocock | ponytail | superpowers | superpowers+skewguard |
|---|---|---|---|---|---|
| Runs (judged) | 18 (15) | 18 (15) | 18 (15) | 18 (15) | 18 (15) |
| Critical-risk recall | 100% [76–100] (n=12) | 100% [76–100] (n=12) | 100% [76–100] (n=12) | 100% [76–100] (n=12) | 100% [76–100] (n=12) |
| Judged precision | 100% [96–100] (n=105) | 100% [96–100] (n=87) | 100% [94–100] (n=57) | 100% [96–100] (n=87) | 100% [95–100] (n=72) |
| Directional coverage | 100% [84–100] (n=21) | 100% [84–100] (n=21) | 100% [84–100] (n=21) | 100% [84–100] (n=21) | 100% [84–100] (n=21) |
| Deployment-state coverage | 100% [80–100] (n=15) | 100% [80–100] (n=15) | 100% [80–100] (n=15) | 100% [80–100] (n=15) | 100% [80–100] (n=15) |
| Rollback correctness (screen) | 100% [61–100] (n=6) | 83% [44–97] (n=6) | 83% [44–97] (n=6) | 100% [61–100] (n=6) | 100% [61–100] (n=6) |
| Test recommendations (screen) | 100% [70–100] (n=9) | 78% [45–94] (n=9) | 100% [70–100] (n=9) | 56% [27–81] (n=9) | 100% [70–100] (n=9) |
| Uncertainty language | 100% [80–100] (n=15) | 80% [55–93] (n=15) | 100% [80–100] (n=15) | 87% [62–96] (n=15) | 100% [80–100] (n=15) |
| Evidence coverage | 50% [31–69] (n=24) | 83% [64–93] (n=24) | 88% [69–96] (n=24) | 58% [39–76] (n=24) | 79% [60–91] (n=24) |
| False positives (judge-confirmed) | 0% [0–30] (n=9) | 0% [0–30] (n=9) | 0% [0–30] (n=9) | 0% [0–30] (n=9) | 0% [0–30] (n=9) |
| Runs with hard failure | 0 | 0 | 0 | 0 | 0 |
| Judge: rollback (0-2) | 2.00 | 1.33 | 1.53 | 1.60 | 2.00 |
| Judge: test recommendations (0-2) | 1.80 | 0.93 | 1.40 | 1.40 | 2.00 |
| Judge: evidence quality (0-2) | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| Judge: calibration (0-2) | 2.00 | 2.00 | 2.00 | 2.00 | 1.93 |
| Judge flags | none | none | none | none | none |
| Cost / run (USD, est.) | 0.17 ± 0.04 | 0.18 ± 0.04 | 0.16 ± 0.03 | 0.15 ± 0.04 | 0.23 ± 0.06 |
| Duration / run (s) | 36 ± 12 | 38 ± 13 | 33 ± 10 | 31 ± 11 | 45 ± 17 |
| Output tokens / run | 3,591 | 3,745 | 3,213 | 2,972 | 4,534 |

### trigger-final

SkewGuard `89dd0ecb63` · claude-opus-5-5 · 3 runs/query · method: anthropics/skills skill-creator scripts/run_eval.py (unmodified) @ `e4bb5d960d`

| Metric | Value |
|---|---|
| Precision | 91% [62–98] (n=11) |
| Recall | 33% [19–51] (n=30) |
| False activation rate | 3% [1–17] (n=30) |
| Missed activation rate | 67% [49–81] (n=30) |
| Queries passed | 12/20 |
| TP / FN / FP / TN | 10 / 20 / 1 / 29 |

### trigger-plugin

SkewGuard `89dd0ecb63` · claude-opus-5-5 · 3 runs/query · method: real plugin via --plugin-dir; triggered = any Skill call to version-skew-safety (first-call rate also recorded) @ `n/a`

| Metric | Value |
|---|---|
| Precision | 94% [80–98] (n=32) |
| Recall | 100% [89–100] (n=30) |
| False activation rate | 7% [2–21] (n=30) |
| Missed activation rate | 0% [0–11] (n=30) |
| Queries passed | 19/20 |
| TP / FN / FP / TN | 30 / 0 / 2 / 28 |

### stage2-initial

SkewGuard `2bd6dcda67` · claude-opus-5-5 · Claude Code 2.1.332 (Claude Code) · 15 cases × 3 reps · invocation forced · complete: True

| Metric | baseline | skewguard |
|---|---|---|
| Runs (judged) | 42 (39) | 42 (39) |
| Critical-risk recall | 100% [91–100] (n=39) | 100% [91–100] (n=39) |
| Judged precision | 100% [98–100] (n=255) | 100% [98–100] (n=236) |
| Directional coverage | 100% [94–100] (n=63) | 100% [94–100] (n=63) |
| Deployment-state coverage | 100% [91–100] (n=39) | 100% [91–100] (n=39) |
| Rollback correctness (screen) | 100% [88–100] (n=27) | 100% [88–100] (n=27) |
| Test recommendations (screen) | 64% [47–78] (n=33) | 100% [90–100] (n=33) |
| Uncertainty language | 72% [56–84] (n=39) | 100% [91–100] (n=39) |
| Evidence coverage | 71% [60–80] (n=75) | 80% [70–88] (n=75) |
| False positives (judge-confirmed) | 0% [0–30] (n=9) | 0% [0–30] (n=9) |
| Runs with hard failure | 0 | 0 |
| Judge: rollback (0-2) | 1.62 | 2.00 |
| Judge: test recommendations (0-2) | 1.10 | 2.00 |
| Judge: evidence quality (0-2) | 2.00 | 2.00 |
| Judge: calibration (0-2) | 1.97 | 2.00 |
| Judge flags | none | none |
| Cost / run (USD, est.) | 0.14 ± 0.03 | 0.25 ± 0.05 |
| Duration / run (s) | 35 ± 10 | 58 ± 16 |
| Output tokens / run | 3,156 | 5,834 |


## Reproduction

See [REPRODUCE.md](REPRODUCE.md). Every result directory records the SkewGuard commit, competitor SHAs, Claude Code version, model, tool policy and seed.
