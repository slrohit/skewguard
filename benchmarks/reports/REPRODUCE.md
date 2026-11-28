# Reproducing the benchmarks

Requirements: macOS or Linux, Python 3.11+, git, Claude Code (version recorded in each run's `metadata.json`), and model credentials.

## 1. Credentials

Each run uses an empty `CLAUDE_CONFIG_DIR`, so your interactive login is not visible. Provide one of:

```bash
export ANTHROPIC_API_KEY=sk-ant-...           # API billing
# or
claude setup-token                            # subscription; prints a long-lived token
export CLAUDE_CODE_OAUTH_TOKEN=...
```

## 2. Pin the snapshot

```bash
git checkout <commit>              # the runner refuses uncommitted changes under skills/ or .claude-plugin/
python3 scripts/validate.py
python3 -m unittest discover benchmarks/harness/tests
```

## 3. Suite A — compatibility reasoning

```bash
# plan only (no model calls)
python3 benchmarks/harness/run.py --dry-run --tier core --reps 3

# smoke: 3 cases x 2 arms x 1 rep
python3 benchmarks/harness/run.py --cases queue-new-producer-old-worker database-rollback-after-write \
  negative-local-function-explanation --tier all --reps 1 --run-id smoke

# initial: 15 core cases x 2 arms x 3 reps = 90 runs
python3 benchmarks/harness/run.py --tier core --reps 3 --budget-usd 40 --run-id initial

# natural activation on the same cases (same prompt for both arms)
python3 benchmarks/harness/run.py --tier core --reps 1 --invocation natural --run-id natural

# optional blind judge on a sample
python3 benchmarks/harness/judge.py benchmarks/results/initial --sample 30
```

Results: `benchmarks/results/<run-id>/{metadata,summary,scores,per-case-results}.json` and `SUMMARY.md`. Raw transcripts and workspaces are in `runs/` (git-ignored).

## 4. Suite B — activation

```bash
git clone https://github.com/anthropics/skills .tools/anthropic-skills   # pin: git -C .tools/anthropic-skills checkout <sha>
python3 benchmarks/harness/trigger.py --runs-per-query 3
```

## 5. Competitors

```bash
mkdir -p .competitors && cd .competitors
git clone https://github.com/obra/superpowers
git clone https://github.com/mattpocock/skills
git clone https://github.com/DietrichGebert/ponytail
git clone https://github.com/affaan-m/everything-claude-code
cd ..
# check out the SHAs recorded in reports/BENCHMARK_RESULTS.md, then:
python3 benchmarks/harness/run.py --suite competitor --arms ecc mattpocock ponytail superpowers superpowers+skewguard --reps 3
```

The arms and the selected skills are defined in `benchmarks/harness/arms.json`. gstack is listed but marked unavailable; see LIMITATIONS.md.

## 6. Cross-check with agent-skill-eval + Harbor (optional)

```bash
python3 -m venv .venv-benchmark && .venv-benchmark/bin/pip install 'agent-skill-eval[harbor]==0.14.0'
.venv-benchmark/bin/agent-skill-eval validate benchmarks/suites/compatibility-evals.json
# needs a running Docker daemon and ANTHROPIC_API_KEY
.venv-benchmark/bin/agent-skill-eval run --skill skills/version-skew-safety \
  --evals benchmarks/suites/compatibility-evals.json --agent claude-code --backend harbor \
  --agent-model claude-code=claude-sonnet-5-5 --runs 3
```

Its prose assertions need an OpenAI/OpenRouter grader key. Without one, rescore its saved assessments with `benchmarks/harness/score.py`.

## 7. CI

`.github/workflows/benchmark.yml` runs Suite A on manual dispatch only, using the `ANTHROPIC_API_KEY` repository secret behind a `benchmark` environment. Pull-request CI makes no model calls.
