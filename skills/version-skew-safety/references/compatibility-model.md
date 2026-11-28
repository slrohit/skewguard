# Compatibility model

## The object being checked

A contract is not safe merely because version N+1 accepts the current schema. It is safe only for the writer/reader pairs that can meet during the system's lifetime, including a rollback.

Represent each boundary as:

`Boundary = {writer versions, reader versions, persisted forms, lifetime, deployment topology}`

Then enumerate reachable pairs. A pair that cannot coexist should be marked not applicable with evidence, not silently omitted.

## Pair matrix patterns

| Boundary | Pair(s) to consider | Common failure |
|---|---|---|
| REST request/response | old client → new server; new client → old server; rollback server → new client | removed response field, strict request validation, changed meaning |
| Queue/event | old producer → new consumer; new producer → old consumer; old backlog → new consumer; new backlog → rolled-back consumer | deserialization failure, enum handling, changed unit/meaning, retry after deploy |
| Database | old app ↔ expanded schema; new app ↔ old/expanded schema; old app ↔ data written by new app | drop/rename, non-null assumptions, new value cannot be parsed by rollback code |
| Cache/session | old writer → new reader; new writer → old reader; old entry after rollback | incompatible serialization, key reuse, TTL longer than rollout |
| Persisted job/file | old serialized job/file → new reader; new serialized job/file → rollback reader | delayed job, scheduled task, export, replay format break |
| Config/feature flag | old binary + new config; new binary + old config | unknown enum/field, invalid default, incompatible flag semantics |

## Reachable state timeline

Do not assume every pair is reachable. Derive reachability from rollout mechanics, independent service deployments, queue retention, client release cadence, TTLs, job schedules, retry policy, and rollback options.

A useful default timeline is:

1. Old code + old contract.
2. Old code + expanded contract.
3. Mixed old/new code + expanded contract.
4. New writers + old readers still alive.
5. New code reading old retained data.
6. Old code rolled back after new-format data exists.
7. Cleanup after evidence proves the old path is no longer reachable.

## Structural vs semantic compatibility

Structural checks ask whether a payload can be parsed. Semantic checks ask whether it means the same thing to both sides. Examples: cents vs dollars, UTC vs local time, inclusive vs exclusive end timestamp, empty vs missing, enum unknown-value behavior, order guarantees, and idempotency semantics.

## Evidence vocabulary

- `SAFE_WITH_EVIDENCE`: a relevant executable check passed or code-level behavior is directly demonstrated.
- `INCOMPATIBLE`: a reproducible failure or contradiction is visible.
- `UNKNOWN`: the necessary consumer, runtime, or retention fact is absent.
- `NOT_APPLICABLE`: the pair cannot occur, backed by deployment/architecture evidence.

A schema linter is evidence about a schema rule, not proof of application-level semantic compatibility.
