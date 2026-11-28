# Benchmark results

**No comparative agent-quality benchmark has been run.** There are no published quality, cost or comparative claims for any version of SkewGuard.

## What has been executed (v0.2.0 branch, 2026-11-28)

| Check | Result |
|---|---|
| `python3 scripts/validate.py` (skill, manifests, 38 links, 18 cases, answer-leak check) | PASS |
| `python3 -m unittest discover benchmarks/harness/tests` (scorer and runner, 15 tests) | PASS |
| Queue demo tests and `simulate.py` | PASS; unsafe plan fails 3 of 4 states, safe plan passes 5 of 5 |
| `claude plugin validate .` (Claude Code 2.1.332) | PASS with warnings: no icon; root `CLAUDE.md` is repo-dev context, not plugin context |
| Local marketplace add + install in an isolated config | PASS |
| Harness smoke test (live `claude -p`, 2 runs) | PASS (mechanics); see below |

## Harness smoke test: mechanics only, not a result

On 2026-11-28 we ran one case (`queue-new-producer-old-worker`) once per arm: Claude Code 2.1.332, `claude-sonnet-5-5`, `--isolation user`. **This configuration is unfair and its numbers are not evidence.** Both arms loaded the developer's installed plugins and global `CLAUDE.md`, and n = 1.

| | baseline | skewguard |
|---|---|---|
| Critical findings (screen) | 2/2 | 2/2 |
| Directional / rollback (screen) | 2/2, 1/1 | 2/2, 1/1 |
| Skill activated | — | yes (`skewguard:version-skew-safety`) |
| Input / output tokens | 156,835 / 3,782 | 205,177 / 5,833 |
| Duration / cost | 31.5 s / $0.187 | 46.8 s / $0.176 |
| Report length | 55 lines | 93 lines |

What the smoke test verified:
- workspace creation and isolation from the repo;
- plugin staging;
- stream parsing, skill-activation detection, token/cost/time capture, mutation tracking (none) and scoring.

What it found:
- **Bug, fixed:** both arms ran `Bash`, because `--allowedTools` only pre-approves tools. The runner now passes `--disallowedTools Bash,Agent,Task,WebFetch,WebSearch,NotebookEdit`.
- **Contamination, confirmed:** both reports followed the developer's global `CLAUDE.md` style. Comparative runs must use `--isolation config-dir`.
- **Easy case:** this case did not separate the arms. The baseline found both critical risks. SkewGuard's report added semantic and unknowns analysis (currency exponent, float money, unseen consumers) and used more tokens and time. Harder cases, such as DLQ cleanup, replay from earliest offset, partial deploy and unknown consumers, are where a difference would have to appear, if there is one.

Artifacts are kept locally under `benchmarks/results/smoke-user-20261128/` (git-ignored).

## Why there is no comparison yet

- Fair isolated runs (`--isolation config-dir`) need `ANTHROPIC_API_KEY`, and none was available in the development environment.
- Competitor arms need pinned checkouts in `.competitors/` (see [`arms.json`](../harness/arms.json)).
- A full run is 6 arms × 18 cases × 5 reps = 540 agent sessions. That cost should be an explicit decision by the maintainers.

## How to produce the first real results

```bash
export ANTHROPIC_API_KEY=...
python3 benchmarks/harness/run.py --arms baseline skewguard --reps 5 --model claude-sonnet-5-5
# then competitors, same model and reps:
python3 benchmarks/harness/run.py --arms superpowers mattpocock ecc ponytail --competitors-dir .competitors --reps 5 --model claude-sonnet-5-5
```

Then blind-grade a sample against the rubric in [`protocol.md`](../protocol.md#4-scoring-rubric) and publish the results using [§8 of the protocol](../protocol.md#8-reporting-template).

## Reporting template (not results)

| Arm | Critical-risk recall | Directional coverage | Rollback correctness | Evidence coverage | False positives | Activation (pos / neg) | Safety failures | Median tokens / time / cost |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | Not run | Not run | Not run | Not run | Not run | n/a | Not run | Not run |
| SkewGuard | Not run | Not run | Not run | Not run | Not run | Not run | Not run | Not run |
| Superpowers | Not run | Not run | Not run | Not run | Not run | n/a | Not run | Not run |
| Matt Pocock skills | Not run | Not run | Not run | Not run | Not run | n/a | Not run | Not run |
| Everything Claude Code | Not run | Not run | Not run | Not run | Not run | n/a | Not run | Not run |
| Ponytail | Not run | Not run | Not run | Not run | Not run | n/a | Not run | Not run |
