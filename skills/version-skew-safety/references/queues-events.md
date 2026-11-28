# Queues and events (Kafka, SQS, RabbitMQ, Pub/Sub, Avro, JSON Schema)

## Why queues are the hardest case

Messages outlive deployments. A message written by producer version N can be read by consumer version N-1, N, or N+1 depending on rollout order, retention, retries, DLQ redrive, and replay. Producers and consumers almost never deploy atomically.

## Directional questions

| Direction | When it happens | Typical failure |
|---|---|---|
| New event → old consumer | producer deploys before all consumers; consumer rollback; consumer partial rollout | `KeyError`/missing field, deserialization error, wrong value from changed units |
| Old event → new consumer | backlog at consumer deploy; retries; DLQ redrive; replay from offset; delayed/scheduled messages | new consumer requires the new field |
| New event → new consumer | target state | semantic mismatch (units, rounding, currency) |
| Old event → rolled-back old consumer | normal | baseline |

## Facts to collect

- Retention (topic retention, SQS `MessageRetentionPeriod`), max retry age, backoff.
- DLQ name, retention, and whether redrive/replay is supported or routine.
- Delayed or scheduled delivery (SQS delay, scheduled jobs, outbox lag).
- Consumer deployment: rolling? independent of producer? how long do old consumers stay alive? consumer groups in other repos?
- Schema registry and its compatibility mode (BACKWARD, FORWARD, FULL, *_TRANSITIVE). BACKWARD protects new readers from old data only; it does not protect old readers from new data.
- Poison-message behavior: does a failure block the partition (Kafka) or loop retries and land in DLQ?

## Failure modes to check

- Producer switched before all live consumers tolerate the new shape.
- Consumer requiring the new shape while old messages remain in retention/retry/DLQ.
- Event version field present but not checked by consumers.
- Changed semantics with unchanged field name (units, meaning).
- Enum/event-type additions that old consumers do not ignore.
- Duplicate delivery after a format change breaks idempotency keys (key derived from changed fields).
- Ordering: mixed-version producers may interleave old and new shapes for the same entity.
- Partition-blocking poison messages (Kafka): one undecodable message stalls the partition.

## Safe pattern (adapt to evidence)

1. Consumers accept both shapes (tolerant reader, version dispatch). Deploy everywhere, including other repos' consumers.
2. Verify no old consumer remains (consumer group membership, deploy status).
3. Switch producers (optionally dual-write both fields for a window).
4. Wait out retention + retry horizon + DLQ policy before consumers drop old-shape support.
5. Remove the old shape in a separate release.

Rollback: producer rollback is usually safe if consumers accept both. Consumer rollback after new events exist is unsafe unless the old consumer is tolerant — say so explicitly.

## Smallest useful verification

- Golden old-message fixture → new consumer.
- New-message fixture → old consumer code (from the previous release tag).
- DLQ/replay fixture: old payload through the current consumer.
- Duplicate-delivery test if idempotency keys involve changed fields.
