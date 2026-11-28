> **Illustrative example.** Hand-written to show the report format SkewGuard produces for this demo. It is not captured model output. Run the demo yourself to see a real report.

# Version-skew compatibility report: payment_authorized amount format

## 1. Executive summary

**Decision:** BLOCK
**Rollback:** UNSAFE (for workers, once producer v2 has emitted events)

Producer v2 replaces `amount_minor` (int) with `amount: {value, currency}`. Worker v1 indexes `event["amount_minor"]` and worker v2 indexes `event["amount"]`, so every mixed state fails. That covers the ~30-minute rolling worker overlap, the 168-hour backlog, DLQ redrives and a worker rollback. Ship `worker_v2_tolerant` everywhere before switching the producer.

## 2. Affected components

| Component | Role | Contract | Evidence |
|---|---|---|---|
| producer_v1 / producer_v2 | writer | payment_authorized | payments/producer_v1.py:5, payments/producer_v2.py:9 |
| worker_v1 | reader (live during rollout; rollback target) | reads `amount_minor` | payments/worker_v1.py:5 |
| worker_v2 | reader (proposed) | reads `amount.value` | payments/worker_v2.py:7 |
| payments-authorized queue + DLQ | retained copies | 168h retention, manual redrive | queue-config.yaml:3-6 |
| Other consumers of the queue | reader | — | EXTERNAL — UNKNOWN |

## 3. Compatibility matrix

| Contract | Producer → Consumer | Verdict | Reason | Evidence |
|---|---|---|---|---|
| payment_authorized | Old → Old | SAFE_WITH_EVIDENCE | current release | tests/test_happy_path.py |
| payment_authorized | Old → New | INCOMPATIBLE | `KeyError: 'amount'` on backlog/DLQ events | worker_v2.py:7 |
| payment_authorized | New → Old | INCOMPATIBLE | `KeyError: 'amount_minor'` | worker_v1.py:5 |
| payment_authorized | New → New | SAFE_WITH_EVIDENCE | Decimal conversion, no float rounding | tests/test_happy_path.py |

## 4. Deployment-state analysis

| State | Reachable? | Status | Why |
|---|---|---|---|
| Rolling worker deploy with producer v2 live | Yes (independent pipelines) | UNSAFE | New → Old |
| Backlog at deploy time | Yes (168h retention) | UNSAFE | Old → New |
| DLQ redrive after rollout | Yes (routine) | UNSAFE | Old → New |
| Worker rollback after new events | Yes | UNSAFE | New → Old |
| Producer rollback | Yes | SAFE only with tolerant worker | — |

## 5. Identified risks

### R1: Old workers fail on new events during rollout
- Severity: CRITICAL · Confidence: CONFIRMED
- Evidence: payments/worker_v1.py:5, queue-config.yaml:8
- Failure scenario: producer v2 deploys, an event lands on a v1 task, `KeyError`, retries, then DLQ. The payment is not settled.
- Mitigation: deploy a tolerant worker before switching the producer.

### R2: New workers fail on backlog and DLQ events
- Severity: HIGH · Confidence: CONFIRMED
- Evidence: payments/worker_v2.py:7, queue-config.yaml:3,6
- Mitigation: the worker keeps reading `amount_minor` until retention expires and the DLQ is drained.

## 6. Rollback assessment

- Producer rollback: safe once workers are tolerant.
- Worker rollback to v1 after producer v2 emits: unsafe. New events in the queue fail.
- Rollback window: ends when the producer switches. After that, roll forward or roll back the producer first.

## 7. Recommended rollout sequence

| # | Step | Gate | Rollback after this step |
|---|---|---|---|
| 1 | Deploy `worker_v2_tolerant` | all tasks report the new version | safe |
| 2 | Switch producer to v2 | step 1 verified | producer: safe; worker to v1: unsafe |
| 3 | Wait 168h retention; drain or redrive the DLQ | queue age + DLQ depth = 0 old events | safe |
| 4 | Remove `amount_minor` support (separate release, approval) | step 3 evidence | irreversible for old events |

## 8. Verification checklist

Executed: none (analysis only).

Recommended:
- [ ] `worker_v1.process(producer_v2 event)` raises: proves R1 (tests/test_mixed_versions.py)
- [ ] `worker_v2.process(producer_v1 event)` raises: proves R2
- [ ] the tolerant worker settles both shapes to the same minor-unit value

## 9. Unknowns

| Unknown | Why it matters | How to resolve |
|---|---|---|
| Other consumers of `payments-authorized` | they would also need the tolerant change | queue subscriptions / IAM policy |
| Actual DLQ contents | sets the drain gate | inspect DLQ depth and message age |
