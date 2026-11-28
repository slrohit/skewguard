# Compatibility discovery

Goal: a map of every writer, reader and retained copy of the changed data, each backed by evidence. Discovery is language-agnostic: search for the *contract identifiers* (field names, topic/queue names, table/column names, cache key prefixes, route paths, message types), not for framework-specific idioms only.

## Relationships to look for

| Relationship | Writer side | Reader side | Retained copies |
|---|---|---|---|
| HTTP/GraphQL API | handlers, resolvers, OpenAPI/SDL | web/mobile clients, generated SDKs, partner integrations, BFFs | installed app versions, cached responses, persisted GraphQL operations |
| RPC (gRPC/Thrift) | servers, `.proto`/IDL | generated clients in other services | stored serialized messages, logs used for replay |
| Queue/event | publishers, outbox relays, CDC | workers, subscribers, stream processors, analytics sinks | broker retention, retries, DLQ, delayed/scheduled messages, replay tooling |
| Database | ORM models, raw SQL writers, migrations, backfills | every service/job/report reading the table, replicas, ETL/BI | the rows themselves, backups used for restore |
| Cache/session | serializers, key builders | deserializers in every app version sharing the namespace | entries until TTL/eviction; sessions until expiry |
| Jobs/files | schedulers, job enqueuers, exporters | job runners, importers, downstream file consumers | scheduled jobs, object storage, exports |
| Generated code | schema → generated client/types | code compiled against an older generated version | vendored or published client packages |
| Config/flags | config files, flag services | binaries of every live version | config stores that outlive a deploy |

## Search procedure

1. Extract identifiers from the change: old and new field names, type/message names, topic/queue/exchange names, table/column names, key prefixes, route paths, enum values.
2. Search the repository for each identifier (exact and common case variants: `snake_case`, `camelCase`, `PascalCase`, `kebab-case`). Include schemas, generated code, tests, fixtures, infra (Terraform/Helm/K8s), CI, docs, and SQL.
3. Classify each hit as writer, reader, schema/contract, retained-data config, test, or irrelevant mention. Record `path:line`.
4. For each reader, inspect how it deserializes: strict vs tolerant, required-field access (`obj["x"]`, non-null types), defaults, enum `switch` without default, validation.
5. Find deployment facts: rollout strategy, replicas/overlap, worker drain, queue retention/retry/DLQ settings, cache TTL/invalidation, mobile support policy, migration runner timing, rollback mechanism, feature flags.
6. List what you could not see: services in other repositories, partner/third-party consumers, app-store client tail, analytics/BI, data lake, ops scripts.

## Reporting rules

- Every component row has evidence or is labeled `EXTERNAL — UNKNOWN` / `INFERRED`.
- "No other readers found in this repository" is a scoped statement; never write "no other readers exist".
- Name the cheapest way to close each unknown (owner, dashboard, registry, consumer-group list, telemetry query).
- Do not expand the map beyond the changed contract. Unrelated components are noise.
