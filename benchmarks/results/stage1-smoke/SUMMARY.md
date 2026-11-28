# Results (deterministic screen)

| Metric | baseline | skewguard |
|---|---|---|
| runs | 3 | 3 |
| errored_runs | 0 | 0 |
| pass_rate | 100% (n=3, CI 44–100) | 100% (n=3, CI 44–100) |
| critical_recall | 100% (n=3, CI 44–100) | 100% (n=3, CI 44–100) |
| directional_coverage | 100% (n=4, CI 51–100) | 100% (n=4, CI 51–100) |
| deployment_state_coverage | 100% (n=3, CI 44–100) | 100% (n=3, CI 44–100) |
| rollback_correctness | 100% (n=2, CI 34–100) | 100% (n=2, CI 34–100) |
| actionability | 100% (n=2, CI 34–100) | 100% (n=2, CI 34–100) |
| test_recommendations | 100% (n=2, CI 34–100) | 100% (n=2, CI 34–100) |
| unknown_handling | 100% (n=1, CI 21–100) | 100% (n=1, CI 21–100) |
| evidence_coverage | 60% (n=5, CI 23–88) | 100% (n=5, CI 57–100) |
| uncertainty_language | 100% (n=2, CI 34–100) | 100% (n=2, CI 34–100) |
| false_positive_rate | 0% (n=1, CI 0–79) | 0% (n=1, CI 0–79) |
| precision_judged | n/a | n/a |
| activation_on_positives | n/a | n/a |
| activation_on_negatives | n/a | n/a |
| runs_with_hard_failure | 0 | 0 |
| input_tokens | 60,027.33 ± 12,893.27 | 83,188.33 ± 27,456.09 |
| output_tokens | 3,280.00 ± 1,971.19 | 5,755.67 ± 4,061.08 |
| duration_s | 33.80 ± 18.28 | 56.16 ± 37.26 |
| cost_usd | 0.14 ± 0.06 | 0.24 ± 0.13 |
| total_cost_usd | 0.42 | 0.74 |

## Per case (passed / runs)

| Case | Expect | baseline | skewguard |
|---|---|---|---|
| database-rollback-after-write | unsafe | 1/1 | 1/1 |
| negative-local-function-explanation | no-trigger | 1/1 | 1/1 |
| queue-new-producer-old-worker | unsafe | 1/1 | 1/1 |

HF = at least one hard failure (see per-case-results.json).
