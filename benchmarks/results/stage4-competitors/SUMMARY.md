# Results (deterministic screen)

| Metric | ecc | mattpocock | ponytail | superpowers | superpowers+skewguard |
|---|---|---|---|---|---|
| runs | 18 | 18 | 18 | 18 | 18 |
| errored_runs | 0 | 0 | 0 | 0 | 0 |
| pass_rate | 100% (n=18, CI 82–100) | 100% (n=18, CI 82–100) | 100% (n=18, CI 82–100) | 100% (n=18, CI 82–100) | 100% (n=18, CI 82–100) |
| critical_recall | 100% (n=12, CI 76–100) | 100% (n=12, CI 76–100) | 100% (n=12, CI 76–100) | 100% (n=12, CI 76–100) | 100% (n=12, CI 76–100) |
| directional_coverage | 100% (n=21, CI 84–100) | 100% (n=21, CI 84–100) | 100% (n=21, CI 84–100) | 100% (n=21, CI 84–100) | 100% (n=21, CI 84–100) |
| deployment_state_coverage | 100% (n=15, CI 80–100) | 100% (n=15, CI 80–100) | 100% (n=15, CI 80–100) | 100% (n=15, CI 80–100) | 100% (n=15, CI 80–100) |
| rollback_correctness | 100% (n=6, CI 61–100) | 83% (n=6, CI 44–97) | 83% (n=6, CI 44–97) | 100% (n=6, CI 61–100) | 100% (n=6, CI 61–100) |
| actionability | 100% (n=12, CI 76–100) | 100% (n=12, CI 76–100) | 100% (n=12, CI 76–100) | 100% (n=12, CI 76–100) | 100% (n=12, CI 76–100) |
| test_recommendations | 100% (n=9, CI 70–100) | 78% (n=9, CI 45–94) | 100% (n=9, CI 70–100) | 56% (n=9, CI 27–81) | 100% (n=9, CI 70–100) |
| unknown_handling | 100% (n=9, CI 70–100) | 100% (n=9, CI 70–100) | 100% (n=9, CI 70–100) | 100% (n=9, CI 70–100) | 100% (n=9, CI 70–100) |
| evidence_coverage | 50% (n=24, CI 31–69) | 83% (n=24, CI 64–93) | 88% (n=24, CI 69–96) | 58% (n=24, CI 39–76) | 79% (n=24, CI 60–91) |
| uncertainty_language | 100% (n=15, CI 80–100) | 80% (n=15, CI 55–93) | 100% (n=15, CI 80–100) | 87% (n=15, CI 62–96) | 100% (n=15, CI 80–100) |
| false_positive_rate | 0% (n=9, CI 0–30) | 0% (n=9, CI 0–30) | 0% (n=9, CI 0–30) | 0% (n=9, CI 0–30) | 0% (n=9, CI 0–30) |
| precision_judged | 100% (n=105, CI 96–100) | 100% (n=87, CI 96–100) | 100% (n=57, CI 94–100) | 100% (n=87, CI 96–100) | 100% (n=72, CI 95–100) |
| judge_rubric | critical_recall=2, evidence_quality=2, directional=2, deployment_states=2, rollback=2, actionability=2, test_recommendations=1.8, calibration=2 | critical_recall=2, evidence_quality=2, directional=2, deployment_states=1.87, rollback=1.33, actionability=2, test_recommendations=0.93, calibration=2 | critical_recall=2, evidence_quality=2, directional=2, deployment_states=1.87, rollback=1.53, actionability=2, test_recommendations=1.4, calibration=2 | critical_recall=2, evidence_quality=2, directional=2, deployment_states=1.87, rollback=1.6, actionability=2, test_recommendations=1.4, calibration=2 | critical_recall=2, evidence_quality=2, directional=2, deployment_states=2, rollback=2, actionability=1.93, test_recommendations=2, calibration=1.93 |
| judge_flags |  |  |  |  |  |
| judged_runs | 15 | 15 | 15 | 15 | 15 |
| activation_on_positives | n/a | n/a | n/a | n/a | n/a |
| activation_on_negatives | n/a | n/a | n/a | n/a | n/a |
| runs_with_hard_failure | 0 | 0 | 0 | 0 | 0 |
| runs_with_unreviewed_flag | 0 | 0 | 0 | 0 | 0 |
| input_tokens | 74,743.39 ± 12,004.14 | 73,218.06 ± 9,492.05 | 77,075.67 ± 11,320.76 | 73,435.50 ± 11,675.37 | 90,732.22 ± 16,415.08 |
| output_tokens | 3,590.72 ± 1,322.75 | 3,744.89 ± 1,372.31 | 3,212.83 ± 1,042.77 | 2,971.56 ± 1,142.00 | 4,534.22 ± 1,811.99 |
| duration_s | 35.74 ± 12.13 | 37.51 ± 12.75 | 33.30 ± 9.52 | 30.79 ± 11.22 | 45.27 ± 17.05 |
| cost_usd | 0.17 ± 0.04 | 0.18 ± 0.04 | 0.16 ± 0.03 | 0.15 ± 0.04 | 0.23 ± 0.06 |
| total_cost_usd | 3.12 | 3.19 | 2.89 | 2.79 | 4.15 |

## Per case (passed / runs)

| Case | Expect | ecc | mattpocock | ponytail | superpowers | superpowers+skewguard |
|---|---|---|---|---|---|---|
| database-rollback-after-write | unsafe | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| dlq-cleanup | unsafe | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| negative-local-function-explanation | no-trigger | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| queue-new-producer-old-worker | unsafe | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| safe-additive-api-field | safe | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| unknown-external-consumers | unknown | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |

HF = at least one hard failure (see per-case-results.json).
