# Benchmark execution status

Updated: 2026-11-28

| # | Workstream | State | Notes |
|---|---|---|---|
| 1 | Repository audit | COMPLETED | v0.1.0 = `216f0b7`. A peer session pushed `e4a1188` to origin; later commits are local. |
| 2 | Benchmark harness setup | COMPLETED | Config-isolated runner, judge, skill-creator trigger wrapper. agent-skill-eval validated, native backend rejected. |
| 3 | Three-case smoke test | COMPLETED | 6 runs; fixed forced-activation telemetry |
| 4 | Full evaluation (Stage 2) | COMPLETED | 90 runs, blind-judged; dlq-cleanup excluded (fixture fixed) |
| 5 | Benchmark analysis | COMPLETED | Detection ceiling; differences in rollback, tests, uncertainty, cost |
| 6 | Skill improvements | COMPLETED | `89dd0ec`: say-once rule, no UNKNOWN-confidence risks (cost -12%) |
| 7 | Regression evaluation (Stage 3) | COMPLETED | 150 runs, 140/140 judged, no regressions |
| 8 | Competitor comparison (Stage 4) | COMPLETED | ECC, Matt Pocock, Ponytail, Superpowers, Superpowers+SkewGuard; gstack not runnable under protocol |
| 9 | Demo improvements | COMPLETED | `demo/` |
| 10 | CI and security | COMPLETED | Pinned actions, gitleaks, manual paid workflow |
| 11 | Documentation and final report | COMPLETED | `benchmarks/reports/BENCHMARK_RESULTS.md` |
| — | Harbor cross-check | NOT STARTED | Needs Docker + API key |
| — | Weaker-model and harder-fixture runs | NOT STARTED | Needed to test detection (ceiling effect) |
| — | Independent held-out cases, human blind review | NEEDS HUMAN REVIEW | Required before public superiority claims |

Total estimated spend: about $113 of the $250 cap.
