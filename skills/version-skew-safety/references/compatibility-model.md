# Compatibility model

## The object being checked

A contract is safe only for the writer/reader pairs that can actually meet during the system's lifetime, including rollback and delayed data.

`Boundary = {writer versions, reader versions, persisted forms, lifetime, deployment topology}`

Enumerate reachable pairs. A pair that cannot occur is `NOT_APPLICABLE` with a reason, not silently omitted.

## Directional matrix

For each contract:

| Producer | Consumer | Typical evidence needed |
|---|---|---|
| Old | Old | Old code still works once the expanded schema/infra exists (e.g. new column with default, new topic config) |
| Old | New | New reader handles old payloads, old rows, old cache entries, queued backlog, old clients' requests |
| New | Old | Old reader (still live during rollout, or restored by rollback) handles new payloads/rows/entries |
| New | New | Target state works, including semantics (units, meaning, defaults) |

For databases use **application version × schema version** pairs, plus **old application × rows written by new application**.

Verdicts:

- `SAFE_WITH_EVIDENCE` — an executed check passed, or the code path directly demonstrates tolerance (e.g. reader uses `.get()` with a correct default and nothing downstream requires the value).
- `INCOMPATIBLE` — a concrete failure path is visible (exception, rejected request, wrong value, data loss).
- `UNKNOWN` — a required fact is missing (reader code not visible, strictness unknown, retention unknown).
- `NOT_APPLICABLE` — the pair cannot occur; state why (e.g. atomic deploy evidenced, no persisted data).

A schema linter result is evidence about a schema rule, not proof of semantic compatibility.

## Semantic checks (wire-compatible is not enough)

- Units and scale: cents vs dollars, ms vs s, percent vs ratio.
- Absent vs `null` vs zero/empty; default changes.
- Enum additions read by `switch`/`match` without a default; enum removals.
- Precision and rounding (float money), time zones, inclusive/exclusive ranges.
- Identifier meaning or format changes; key format changes.
- Validation tightening (new required request field, stricter regex, smaller max length).
- Ordering, idempotency keys, deduplication identity.

## Deployment states

Consider each; include only reachable ones and state why others are excluded.

| # | State | Key question |
|---|---|---|
| 1 | Old producer + old consumer (expanded schema/infra) | Does the expansion itself break old code? |
| 2 | Old producer + new consumer | Do new readers accept old data? |
| 3 | New producer + old consumer | Do old readers accept new data? |
| 4 | New producer + new consumer | Does the target state work? |
| 5 | Mixed versions during rolling/canary deploy | Can both 2 and 3 happen at once, in any order of instance replacement? |
| 6 | Partial deployment failure | If only some components or instances upgrade, is the stuck mix safe, and for how long? |
| 7 | Rollback after new writes | Can restored old code read rows/messages/entries written by new code? |
| 8 | Old messages replayed after deployment | Do retries, DLQ redrives, or replays of old payloads work against new consumers? |
| 9 | Delayed messages delivered to new worker | Does retention/delay put old-format data in front of new code after old code is gone? |
| 10 | Long-lived clients on old contracts | Mobile/desktop/partner clients beyond the rollout window |
| 11 | Data migration / backfill in progress | Can readers handle partially migrated data? |
| 12 | Cleanup after old versions retired | What evidence proves nothing old remains? |

State labels: `SAFE`, `UNSAFE`, `CONDITIONAL` (safe if a named precondition holds), `UNKNOWN`.

## Lifetimes that decide reachability

The longest of these sets how long the old shape must stay supported:

- Rollout overlap window (minutes–hours).
- Queue retention and retry horizon; DLQ retention and whether redrive is manual.
- Cache TTL, absence of deploy-time invalidation, session expiry.
- Client support window (mobile app store tail, partner SLAs).
- Scheduled job horizon, delayed jobs, exports read later.
- Rollback window (how long after release a rollback is still realistic).
