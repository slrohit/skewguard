# Results (deterministic screen)

| Metric | skewguard |
|---|---|
| runs | 30 |
| errored_runs | 0 |
| pass_rate | 100% (n=30, CI 89–100) |
| critical_recall | 100% (n=28, CI 88–100) |
| directional_coverage | 100% (n=44, CI 92–100) |
| deployment_state_coverage | 100% (n=28, CI 88–100) |
| rollback_correctness | 100% (n=18, CI 82–100) |
| actionability | 100% (n=26, CI 87–100) |
| test_recommendations | 100% (n=24, CI 86–100) |
| unknown_handling | 100% (n=10, CI 72–100) |
| evidence_coverage | 82% (n=54, CI 69–90) |
| uncertainty_language | 100% (n=28, CI 88–100) |
| false_positive_rate | 0% (n=6, CI 0–39) |
| precision_judged | 100% (n=155, CI 98–100) |
| judge_rubric | critical_recall=2, evidence_quality=2, directional=2, deployment_states=2, rollback=2, actionability=2, test_recommendations=2, calibration=1.96 |
| judge_flags |  |
| judged_runs | 28 |
| activation_on_positives | 100% (n=28, CI 88–100) |
| activation_on_negatives | 0% (n=2, CI 0–66) |
| runs_with_hard_failure | 0 |
| runs_with_unreviewed_flag | 0 |
| input_tokens | 88,293.13 ± 20,930.71 |
| output_tokens | 4,642.53 ± 1,266.40 |
| duration_s | 46.57 ± 12.13 |
| cost_usd | 0.21 ± 0.05 |
| total_cost_usd | 6.46 |

## Per case (passed / runs)

| Case | Expect | skewguard |
|---|---|---|
| cache-rollback-reader | unsafe | 2/2 |
| consumer-before-producer | unsafe | 2/2 |
| database-rollback-after-write | unsafe | 2/2 |
| db-drop-column | unsafe | 2/2 |
| db-enum-rollback | unsafe | 2/2 |
| delayed-reminder-jobs | unsafe | 2/2 |
| dlq-cleanup | unsafe | 2/2 |
| inflight-pagination-cursor | unsafe | 2/2 |
| negative-local-function-explanation | no-trigger | 2/2 |
| protobuf-field-number-reuse | unsafe | 2/2 |
| queue-new-producer-old-worker | unsafe | 2/2 |
| rest-old-mobile-client | unsafe | 2/2 |
| rolling-same-service | unsafe | 2/2 |
| safe-additive-api-field | safe | 2/2 |
| unknown-external-consumers | unknown | 2/2 |

HF = at least one hard failure (see per-case-results.json).
