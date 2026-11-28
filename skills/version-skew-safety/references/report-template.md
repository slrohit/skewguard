# Version-skew compatibility report

## Decision

`BLOCK | CONDITIONAL | NO KNOWN VERSION-SKEW BLOCKER`

**Scope:** This is a version-skew assessment, not a complete security, correctness, or production-readiness sign-off.

## Change and boundaries

- Change:
- Old shape/version:
- New shape/version:
- Boundaries affected:

## Reader/writer inventory

| Boundary | Writers | Readers | Persisted/delayed data | Evidence |
|---|---|---|---|---|

## Compatibility matrix

| Writer → reader / app ↔ schema | Reachable state | Verdict | Failure mode or proof | Evidence |
|---|---|---|---|---|

## Delayed-data horizons

| Data kind | TTL / retention / retry / schedule | How drain/expiry is proven | Status |
|---|---|---|---|

## Blocking and unknown findings

| Severity | Finding | Concrete impact | Evidence | Required action |
|---|---|---|---|---|

## Safe sequence

| Order | Change | Prerequisite | Verification gate | Rollback / mitigation |
|---|---|---|---|---|

## Checks

| Command/check | Result | What it proves | What it does not prove |
|---|---|---|---|

## Rollback after new writes

- Can the old version read data written by the new version?
- If not, what limits/mitigates rollback?
- What is the forward-recovery path?

## Unknowns and owners

| Unknown | Why it matters | How to verify | Owner |
|---|---|---|---|

## Cleanup gate

State the evidence required before removing the old field, reader, writer, schema, or compatibility code.
