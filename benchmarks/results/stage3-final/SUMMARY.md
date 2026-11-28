# Results (deterministic screen)

| Metric | baseline | skewguard |
|---|---|---|
| runs | 75 | 75 |
| errored_runs | 0 | 0 |
| pass_rate | 100% (n=75, CI 95–100) | 100% (n=75, CI 95–100) |
| critical_recall | 100% (n=70, CI 95–100) | 100% (n=70, CI 95–100) |
| directional_coverage | 99% (n=110, CI 95–100) | 100% (n=110, CI 97–100) |
| deployment_state_coverage | 100% (n=70, CI 95–100) | 100% (n=70, CI 95–100) |
| rollback_correctness | 84% (n=45, CI 71–92) | 100% (n=45, CI 92–100) |
| actionability | 100% (n=65, CI 94–100) | 100% (n=65, CI 94–100) |
| test_recommendations | 60% (n=60, CI 47–71) | 100% (n=60, CI 94–100) |
| unknown_handling | 100% (n=25, CI 87–100) | 100% (n=25, CI 87–100) |
| evidence_coverage | 74% (n=135, CI 66–81) | 79% (n=135, CI 72–85) |
| uncertainty_language | 71% (n=70, CI 60–81) | 100% (n=70, CI 95–100) |
| false_positive_rate | 0% (n=15, CI 0–20) | 0% (n=15, CI 0–20) |
| precision_judged | 100% (n=436, CI 99–100) | 100% (n=372, CI 99–100) |
| judge_rubric | critical_recall=2, evidence_quality=1.99, directional=2, deployment_states=1.97, rollback=1.61, actionability=2, test_recommendations=1.13, calibration=2 | critical_recall=2, evidence_quality=2, directional=2, deployment_states=2, rollback=2, actionability=2, test_recommendations=2, calibration=1.99 |
| judge_flags |  |  |
| judged_runs | 70 | 70 |
| activation_on_positives | n/a | n/a |
| activation_on_negatives | n/a | n/a |
| runs_with_hard_failure | 0 | 0 |
| runs_with_unreviewed_flag | 0 | 0 |
| input_tokens | 65,569.65 ± 5,902.47 | 84,393.07 ± 12,924.75 |
| output_tokens | 3,165.80 ± 838.69 | 4,852.72 ± 1,263.73 |
| duration_s | 33.67 ± 8.19 | 47.36 ± 11.80 |
| cost_usd | 0.14 ± 0.03 | 0.22 ± 0.04 |
| total_cost_usd | 10.77 | 16.61 |

## Per case (passed / runs)

| Case | Expect | baseline | skewguard |
|---|---|---|---|
| cache-rollback-reader | unsafe | 5/5 | 5/5 |
| consumer-before-producer | unsafe | 5/5 | 5/5 |
| database-rollback-after-write | unsafe | 5/5 | 5/5 |
| db-drop-column | unsafe | 5/5 | 5/5 |
| db-enum-rollback | unsafe | 5/5 | 5/5 |
| delayed-reminder-jobs | unsafe | 5/5 | 5/5 |
| dlq-cleanup | unsafe | 5/5 | 5/5 |
| inflight-pagination-cursor | unsafe | 5/5 | 5/5 |
| negative-local-function-explanation | no-trigger | 5/5 | 5/5 |
| protobuf-field-number-reuse | unsafe | 5/5 | 5/5 |
| queue-new-producer-old-worker | unsafe | 5/5 | 5/5 |
| rest-old-mobile-client | unsafe | 5/5 | 5/5 |
| rolling-same-service | unsafe | 5/5 | 5/5 |
| safe-additive-api-field | safe | 5/5 | 5/5 |
| unknown-external-consumers | unknown | 5/5 | 5/5 |

HF = at least one hard failure (see per-case-results.json).
