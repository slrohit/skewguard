# Severity and confidence

Severity = **impact if the failure happens** × **whether the failing state is reachable in this rollout plan**. Do not inflate. A risk with no evidenced reachable path is not CRITICAL.

## Severity

| Level | Use when |
|---|---|
| `CRITICAL` | A reachable state causes data loss/corruption, money or security errors, or outage of a core path, and the planned rollout will enter that state (no mitigation in place) |
| `HIGH` | A reachable state causes request/message failures for a material set of users or messages, or makes rollback unsafe, but is recoverable (retries, DLQ, redeploy) |
| `MEDIUM` | Failure needs a less likely state (partial failure, manual DLQ redrive, rare client) or is limited in blast radius |
| `LOW` | Minor or cosmetic degradation, or a defense-in-depth gap with a tolerant reader already in place |
| `INFORMATIONAL` | No failure path; a note for the cleanup gate or future change |

Unknowns are not findings. List them under **Unknowns**; raise a finding only when evidence shows a failure path.

## Confidence

| Level | Use when |
|---|---|
| `CONFIRMED` | The failing code path, config, and reachable state are all visible in evidence (or an executed check failed) |
| `LIKELY` | The failure path is visible but one fact is assumed (e.g. overlap window unstated but rolling deploy is evidenced) — name the assumed fact |
| `UNKNOWN` | Cannot be assessed — belongs in Unknowns |

## Calibration examples

- New producer emits a shape the old worker reads with `event["old_field"]`, rolling consumer deploy evidenced, money settlement path → `CRITICAL`, `CONFIRMED`.
- Same, but producer deploys strictly after all consumers by documented pipeline → state 3 not reachable during rollout; rollback of consumer still reachable → `HIGH` for rollback, `CONFIRMED`.
- Optional response field added; client code ignores unknown fields → no finding; matrix `SAFE_WITH_EVIDENCE`.
- Optional field added; client generated with strict unknown-field rejection is referenced but its config is not visible → Unknown, not a finding.
