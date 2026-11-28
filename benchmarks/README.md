# SkewGuard benchmarks

Two independent questions, two suites:

| Suite | Question | Method | Files |
|---|---|---|---|
| **A: compatibility reasoning** | Does SkewGuard improve the analysis? | Baseline vs SkewGuard (and competitors) on realistic fixture repos. Forced skill invocation isolates instruction quality; natural invocation is measured separately. | `suites/compatibility-evals.json`, `suites/fixtures/`, `answer-keys/` |
| **B: activation** | Does Claude invoke SkewGuard at the right time? | 10 should-trigger + 10 should-not queries (with near-misses), run through Anthropic's official skill-creator `run_eval.py`. | `suites/trigger-evals.json` |

Current results: [reports/BENCHMARK_RESULTS.md](reports/BENCHMARK_RESULTS.md). Method and rules: [protocol.md](protocol.md). Reproduction: [reports/REPRODUCE.md](reports/REPRODUCE.md). Limitations: [reports/LIMITATIONS.md](reports/LIMITATIONS.md).

## Layout

```text
benchmarks/
├── protocol.md                  pre-registered method, metrics, thresholds
├── suites/
│   ├── compatibility-evals.json 22 cases (15 core + 7 extended); agent-skill-eval compatible
│   ├── trigger-evals.json       20 activation queries
│   ├── competitor-evals.json    6-case subset for competitor arms (chosen before any competitor run)
│   └── fixtures/<case>/         mini repositories copied into each run
├── answer-keys/<case>.json      hidden expectations; never copied into a run workspace
├── harness/
│   ├── run.py                   Suite A runner
│   ├── trigger.py               Suite B wrapper around skill-creator run_eval.py
│   ├── score.py                 deterministic scorer and statistics
│   ├── judge.py                 blind LLM judge (precision, rubric), optional
│   ├── arms.json                arm definitions (baseline, skewguard, competitors)
│   └── tests/                   unit tests (no model calls)
├── schemas/benchmark.schema.json
├── results/<run-id>/            metadata, summary, scores, per-case results (raw runs/ git-ignored)
└── reports/                     human-readable results, limitations, reproduction
```

## Why our own runner

We evaluated [agent-skill-eval](https://github.com/tardigrde/agent-skill-eval) 0.14.0 by reading its source, and kept the suite compatible with it. `agent-skill-eval validate suites/compatibility-evals.json` passes. We did not use its native Claude Code backend for comparative results:

- it runs `claude -p --dangerously-skip-permissions`: unrestricted shell, which conflicts with the read-only protocol;
- it uses `--output-format json`, which contains no tool events, so skill activation can only be inferred from text;
- it does not isolate `CLAUDE_CONFIG_DIR`, so the developer's installed skills and CLAUDE.md leak into both arms.

Its Harbor backend (Docker per trial, network policy) addresses isolation and is the preferred cross-check. It needs a running Docker daemon and an API key; see REPRODUCE.md.

Our runner isolates each run differently:

| Isolation | How |
|---|---|
| Config | fresh `CLAUDE_CONFIG_DIR` per run |
| Workspace | fresh temporary git workspace outside the repository |
| Tools | `dontAsk` permissions plus explicit denial of shell, subagents and web tools |
| Skill snapshot | staged from `git archive <commit>` |
| Telemetry | `stream-json` tool events for activation, tokens, cost and time |

## Isolation guarantees (what is and isn't enforced)

| Property | Enforced by | Verified |
|---|---|---|
| Answer keys / scorer invisible to agent | workspace in `$TMPDIR`, plugin staged without `benchmarks/` | unit test `test_snapshot_extract_ships_only_plugin` |
| No user plugins/skills/CLAUDE.md in any arm | fresh `CLAUDE_CONFIG_DIR` | init event `plugins` list recorded per run |
| No sibling-run access | separate temp dir per run; no shell | — (Read/Glob could still read absolute paths in `$TMPDIR` if guessed; see LIMITATIONS) |
| No network for the agent | web tools denied | model API traffic only; not a network sandbox (Harbor provides one) |
| Fixture integrity | SHA-256 before/after | `modified_files` per run |
