# Caches, sessions, persisted jobs and files

## Why it breaks

Shared caches (Redis, Memcached, CDN) and session stores are read by every live app version. Entries written by one version are read by another until TTL/eviction. Deployments rarely flush caches, and rollback never does.

## Directional questions

| Direction | When | Failure |
|---|---|---|
| Old entry → new reader | right after deploy, until TTL | new code expects new field → exception or wrong default |
| New entry → old reader | rolling peers; rollback | old code expects old field → exception, often on a hot path |
| Key format change | both | cache miss storm (load spike) or two versions writing different shapes to the same key |

## Facts to collect

- Namespace shared across versions? Key builder and whether it includes a schema/version component.
- TTL (default and per-key), eviction policy, whether deploys invalidate.
- Serialization: JSON, MessagePack, language-native (pickle, Java serialization, PHP serialize) — native formats are often class-version-sensitive.
- Fallback on deserialization error: treat as miss (safe) or throw (unsafe)?
- Session store format and session lifetime (can be days or weeks).

## Mitigations (choose by evidence)

- **Versioned keys** (`user:v2:{id}`): old and new never read each other's entries. Cost: cold cache on rollout; check backend load.
- **Tolerant reader:** read both shapes; treat undecodable entries as misses.
- **Dual-shape write** during transition so either version can read.
- **Flush** only if the load impact is understood and approved — this is an operational action, not something this skill performs.

## Persisted jobs and files

Background job payloads (Sidekiq, Celery, BullMQ, Quartz), scheduled jobs, and exported files behave like queue messages: old payloads can execute on new code days later; new payloads can execute on rolled-back code. Apply the queue checklist ([queues-events.md](queues-events.md)) with the job/scheduler horizon as retention.

## Smallest useful verification

- Serialize with old code, deserialize with new code (golden fixture).
- Serialize with new code, deserialize with old code (rollback test).
- Deserialization-failure path returns a miss, not an exception.
