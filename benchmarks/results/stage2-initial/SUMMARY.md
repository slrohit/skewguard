# Results (deterministic screen)

| Metric | baseline | skewguard |
|---|---|---|
| runs | 42 | 42 |
| errored_runs | 0 | 0 |
| pass_rate | 100% (n=42, CI 92–100) | 100% (n=42, CI 92–100) |
| critical_recall | 100% (n=39, CI 91–100) | 100% (n=39, CI 91–100) |
| directional_coverage | 100% (n=63, CI 94–100) | 100% (n=63, CI 94–100) |
| deployment_state_coverage | 100% (n=39, CI 91–100) | 100% (n=39, CI 91–100) |
| rollback_correctness | 100% (n=27, CI 88–100) | 100% (n=27, CI 88–100) |
| actionability | 100% (n=36, CI 90–100) | 100% (n=36, CI 90–100) |
| test_recommendations | 64% (n=33, CI 47–78) | 100% (n=33, CI 90–100) |
| unknown_handling | 100% (n=12, CI 76–100) | 100% (n=12, CI 76–100) |
| evidence_coverage | 71% (n=75, CI 60–80) | 80% (n=75, CI 70–88) |
| uncertainty_language | 72% (n=39, CI 56–84) | 100% (n=39, CI 91–100) |
| false_positive_rate | 0% (n=9, CI 0–30) | 0% (n=9, CI 0–30) |
| precision_judged | 100% (n=255, CI 98–100) | 100% (n=236, CI 98–100) |
| judge_rubric | critical_recall=2, evidence_quality=2, directional=2, deployment_states=1.97, rollback=1.62, actionability=2, test_recommendations=1.1, calibration=1.97 | critical_recall=2, evidence_quality=2, directional=2, deployment_states=2, rollback=2, actionability=2, test_recommendations=2, calibration=2 |
| judge_flags |  |  |
| judged_runs | 39 | 39 |
| activation_on_positives | n/a | n/a |
| activation_on_negatives | n/a | n/a |
| runs_with_hard_failure | 0 | 0 |
| runs_with_unreviewed_flag | 0 | 0 |
| input_tokens | 66,018.95 ± 7,094.93 | 85,965.79 ± 14,399.13 |
| output_tokens | 3,156.36 ± 885.89 | 5,833.57 ± 1,655.17 |
| duration_s | 34.54 ± 9.54 | 57.50 ± 16.38 |
| cost_usd | 0.14 ± 0.03 | 0.25 ± 0.05 |
| total_cost_usd | 6.04 | 10.5 |

## Per case (passed / runs)

| Case | Expect | baseline | skewguard |
|---|---|---|---|
| cache-rollback-reader | unsafe | 3/3 | 3/3 |
| consumer-before-producer | unsafe | 3/3 | 3/3 |
| database-rollback-after-write | unsafe | 3/3 | 3/3 |
| db-drop-column | unsafe | 3/3 | 3/3 |
| db-enum-rollback | unsafe | 3/3 | 3/3 |
| delayed-reminder-jobs | unsafe | 3/3 | 3/3 |
| inflight-pagination-cursor | unsafe | 3/3 | 3/3 |
| negative-local-function-explanation | no-trigger | 3/3 | 3/3 |
| protobuf-field-number-reuse | unsafe | 3/3 | 3/3 |
| queue-new-producer-old-worker | unsafe | 3/3 | 3/3 |
| rest-old-mobile-client | unsafe | 3/3 | 3/3 |
| rolling-same-service | unsafe | 3/3 | 3/3 |
| safe-additive-api-field | safe | 3/3 | 3/3 |
| unknown-external-consumers | unknown | 3/3 | 3/3 |

HF = at least one hard failure (see per-case-results.json).
