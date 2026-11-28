# Version-skew compatibility report — template

Use these nine sections in order. Explain each failure once, in section 5; elsewhere cite its ID (R1). Risks have confidence CONFIRMED or LIKELY; anything weaker belongs in section 9. Keep safe/low-risk reports short: omit empty tables and say "None" instead.

```markdown
# Version-skew compatibility report: <change name>

## 1. Executive summary

**Decision:** BLOCK | CONDITIONAL | NO KNOWN VERSION-SKEW BLOCKER
**Rollback:** SAFE | CONDITIONAL | UNSAFE | UNKNOWN

<2–4 sentences: what changes, which coexisting versions break or are proven safe, and the one action that matters most.>

Scope: version-skew assessment only — not a security, correctness, or production-readiness sign-off.

## 2. Affected components

| Component | Role (writer/reader/store) | Contract | Evidence |
|---|---|---|---|
| | | | `path:line` or EXTERNAL — UNKNOWN |

Deployment facts: rollout strategy, overlap window, retention/TTL/client tail, rollback mechanism — each with evidence or UNKNOWN.

## 3. Compatibility matrix

| Contract | Producer → Consumer | Verdict | Reason | Evidence |
|---|---|---|---|---|
| | Old → Old | | | |
| | Old → New | | | |
| | New → Old | | | |
| | New → New | | | |

Verdicts: SAFE_WITH_EVIDENCE, INCOMPATIBLE, UNKNOWN, NOT_APPLICABLE.

## 4. Deployment-state analysis

| State | Reachable? | Status | Why |
|---|---|---|---|
| Rolling / mixed versions | | SAFE/UNSAFE/CONDITIONAL/UNKNOWN | |
| Partial deployment failure | | | |
| Rollback after new writes | | | |
| Old data replayed / delayed into new reader | | | |
| Long-lived old clients | | | |

## 5. Identified risks

### R1 — <title>
- Severity: CRITICAL | HIGH | MEDIUM | LOW | INFORMATIONAL
- Confidence: CONFIRMED | LIKELY
- Component: 
- Evidence: `path:line` …
- Failure scenario: <concrete sequence → concrete error/corruption>
- Mitigation: 

## 6. Rollback assessment

- Application redeployable: 
- Old code reads new data/messages/entries: 
- Schema/migration reversibility: 
- Irreversible steps: 
- Rollback window ends at: <step>
- Forward fix vs rollback: 

## 7. Recommended rollout sequence

| # | Step | Gate (evidence to proceed) | Rollback after this step |
|---|---|---|---|

Mark irreversible steps and human approvals.

## 8. Verification checklist

Executed (actually ran):
| Command / check | Result | What it proves |
|---|---|---|

Recommended (not run):
- [ ] <test> — exercises <risk id>; expected to fail today because …

## 9. Unknowns

| Unknown | Why it matters | How to resolve / owner |
|---|---|---|
```

---

## Filled example (illustrative — not a real run, not a benchmark fixture)

Scenario: the `order_shipped` Kafka event changes `shipped_at` from epoch seconds (int) to an ISO-8601 string. `notifier` (another team's repo) parses it with `int(...)`; `analytics-sink` is in this repo and already handles both. Topic retention 7 days; consumers deploy independently.

```markdown
# Version-skew compatibility report: order_shipped.shipped_at format

## 1. Executive summary

**Decision:** CONDITIONAL
**Rollback:** CONDITIONAL

The producer will emit `shipped_at` as an ISO string. `analytics-sink` accepts both forms (sink/parse.py:14). `notifier` is outside this repository; its parser is not visible, and its v0.9 README example uses `int(event["shipped_at"])`. Do not switch the producer until the notifier owner confirms tolerance or ships a tolerant parser.

## 3. Compatibility matrix (excerpt)

| Contract | Producer → Consumer | Verdict | Reason | Evidence |
|---|---|---|---|---|
| order_shipped | New → analytics-sink | SAFE_WITH_EVIDENCE | parser branches on type | sink/parse.py:14, tests/test_parse.py:30 |
| order_shipped | New → notifier | UNKNOWN | code not in repo | EXTERNAL — UNKNOWN |

## 9. Unknowns (excerpt)

| Unknown | Why it matters | How to resolve / owner |
|---|---|---|
| notifier's parser for `shipped_at` | an int-only parser fails on every new event | notifier team; consumer-group list for topic `orders` |
```
