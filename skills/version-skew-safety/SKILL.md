---
name: version-skew-safety
description: Find production failures caused by old and new versions running at the same time. Use before changing REST or GraphQL APIs, protobufs, events, queue messages, database schemas, cache/session formats, persisted jobs, files, or public interfaces; when planning rolling deploys, rollback, backfills, or contract removal; and when asking whether a change is backwards/forwards compatible. Do not use for a purely local implementation change with no shared or persisted boundary.
license: MIT
compatibility: Works with Claude Code and other Agent Skills-compatible coding agents. Requires repository read access; optional protocol-specific checkers are used only when already available.
metadata:
  author: skewguard
  version: "0.1.0"
---

# Version Skew Safety

**Check the versions production will run together, not just the version in the current branch.**

## Mission

Before a change crosses a shared or persisted boundary, identify the readers and writers that can coexist over time, test the relevant version pairs, and produce a safe change sequence. The unit of analysis is a *compatibility relationship over a deployment timeline*, not just a file or schema diff.

This skill is a focused compatibility analysis. It complements code review, TDD, migration tooling, and contract-testing tools; it does not replace them.

## Use When

- Changing a public API, event/message payload, protobuf, schema, database structure, cache/session representation, persisted job, file format, or shared configuration.
- A service, worker, client, scheduled job, or consumer can be deployed or upgraded independently.
- A rolling, canary, blue/green, mobile, queue, retry, or rollback window means multiple versions can exist together.
- Renaming/removing a field, changing a type/meaning/default, tightening validation, changing enum values, or changing serialization.
- Asking whether an interface change is backwards-compatible, forwards-compatible, or safe to roll back.

## Don't Use When

- The change is isolated to private implementation details and has no shared, persisted, external, or versioned boundary.
- The request is only to review local code for defects. Use a code-review skill.
- The request is only to design a database migration. Use a database-migration skill, then use this skill to check old/new application and data compatibility across the rollout.
- The repository is a single-version throwaway prototype with no persistent or external consumers.

## Non-negotiable Rules

1. **Never infer deployment facts.** Discover evidence for rollout strategy, active versions, consumer inventory, queue retention, retry horizon, cache TTL, client update tail, schema registry policy, and rollback mechanics. Mark missing facts `UNKNOWN` and state who or what can confirm them.
2. **Compatibility is directional.** Test old writer → new reader and new writer → old reader separately where both paths are possible. A format that parses in both directions can still have different semantics.
3. **Compatibility is temporal.** Include pre-deploy, mixed-version rollout, post-rollout, delayed/in-flight data, and rollback-after-new-writes states when they can occur.
4. **A green current-version test suite is not proof of mixed-version safety.** Ask which old binaries, clients, queued payloads, cache entries, database rows, retries, and scheduled jobs remain alive.
5. **Use evidence, not directory-name guesses.** Cite concrete paths, symbols, schema fields, configuration, tests, and command output. Separate observed facts from assumptions.
6. **Do not claim a checker ran unless it actually ran.** Do not invent Pact, Buf, OpenAPI diff, Schema Registry, migration, or test results. If a tool is absent, say so and give the exact check to add or run.
7. **Read-only by default.** Do not edit application code, run migrations, mutate databases, publish schemas, change feature flags, deploy, or call production services. You may create the report requested below. Ask before any other mutation or external side effect.
8. **Do not force a universal migration sequence.** Recommend ordering based on the actual producer/consumer roles and compatibility evidence. Explicitly call out irreversible steps and human approval gates.
9. **Rollback is a compatibility test too.** Check whether old code can read data written by the new version. An application rollback may be unsafe after a new writer has emitted or persisted data.
10. **Unknown means unknown.** Never convert absent evidence into `PASS`, `safe`, or `no impact`.

## Workflow

### 1. Establish the change boundary

- Read the request, current diff (if any), repository instructions, relevant tests, schema definitions, deployment manifests, and ownership notes.
- Identify what is changing and why. Record the old and proposed shape, including field meaning, nullability, defaults, enum/value domain, ordering, idempotency, and validation semantics.
- Decide whether this crosses a boundary. If not, explain briefly why this skill is unnecessary and stop.

### 2. Inventory readers, writers, and stored data

For every affected boundary, find:

- **Writers/producers:** services, clients, jobs, workers, cron tasks, admin tools, migrations, scripts, external partners.
- **Readers/consumers:** services, mobile/web clients, workers, replay tools, reporting/analytics, support tools, backfills, old replicas.
- **Persistence and delay:** database rows, queue backlog, retries/DLQ, scheduled jobs, cache/session TTL, object storage, exports, client update horizon.
- **Deployment facts:** rolling vs stop-the-world, independent deployability, worker drain behavior, rollback mechanism, feature flags, and dependency order.

Use repository searches and references already present. Do not imply that a repository-wide search proves there are no external consumers. Record external consumers as `UNKNOWN` unless an authoritative inventory exists.

### 3. Model the timeline

Create only the states that can actually occur, but always consider these candidates:

| State | Question |
|---|---|
| Before expansion | Does the old application work with the current schema/contracts? |
| Expanded boundary | Can old code operate while additive schema/contract changes exist? |
| Mixed rollout | Can old and new readers/writers run concurrently? |
| New-writer period | Can every still-live reader handle newly emitted or persisted data? |
| Delayed-data tail | Can new readers process old queued, retried, cached, scheduled, or client-held data? |
| Rollback after new writes | Can the old application safely read data produced by the new version? |
| Contract/cleanup | Is it proven that no old reader, writer, or retained payload still needs the old shape? |

Do not mechanically include irrelevant states. Explain why an omitted state cannot occur.

### 4. Build a directional compatibility matrix

For each relevant boundary, write explicit pairs, for example:

- `old writer -> old reader`
- `old writer -> new reader`
- `new writer -> old reader`
- `new writer -> new reader`
- `new data -> rolled-back old reader`

For databases, model application-version/schema-version pairs, not just SQL migration order. For queues, include old messages consumed after the new worker deploys and new messages consumed by any old worker that remains alive. For caches, include old entries read by new code and new entries read after rollback.

Classify each pair as:

- `SAFE_WITH_EVIDENCE` — supported by a test, compatibility checker, or unambiguous implementation evidence.
- `INCOMPATIBLE` — a concrete failure path exists.
- `UNKNOWN` — required facts or verification are missing.
- `NOT_APPLICABLE` — the pair cannot occur; explain why.

Attach evidence (`path:line`, symbol/schema field, test name, command and exit status) to every non-trivial verdict. Do not award `SAFE_WITH_EVIDENCE` based only on a schema diff or an agent's intuition.

### 5. Check semantic compatibility, not only syntax

Check for at least the relevant cases:

- Field removed, renamed, retyped, made required/non-null, or given a new meaning.
- Default changes; absent vs `null` vs zero/empty value.
- Enum additions/removals and unknown-value handling.
- Timestamp, currency, precision, units, timezone, rounding, ordering, and identifier semantics.
- Duplicate delivery, retries, idempotency keys, replay, and out-of-order events.
- Unknown fields, strict deserializers, validation tightening, and serialization differences.
- Data written by the new version that the old version may encounter after rollback.

A wire-compatible payload can still be semantically incompatible. State the invariant that must hold, not just the field type.

### 6. Run or recommend executable checks

First inspect the repository to discover the tools it already uses. Use the appropriate existing checker when available; examples include:

- REST/OpenAPI: the repository's OpenAPI diff/lint and contract tests.
- gRPC/Protobuf: the repository's `buf breaking` policy and generated-client tests.
- GraphQL: schema and persisted-operation compatibility checks.
- Events/Avro/JSON Schema: the actual Schema Registry compatibility mode, schema tests, and consumer deserialization tests.
- Service integrations: consumer/provider contract tests (for example, Pact) and deployment compatibility checks.
- Database changes: migration tests against a production-like copy, lock/large-table checks, and application-version/schema-version tests.
- Cache, sessions, persisted jobs, and files: golden payload fixtures from the previous version, replay/round-trip tests, and rollback-reader tests.

Do not add a new dependency just to complete an analysis. Propose the smallest useful automated check when no checker exists. Never run a production command as part of this skill.

### 7. Propose a safe evolution sequence

Create an ordered sequence tailored to the evidence. Common steps may include:

1. Additive expansion that old code tolerates.
2. Deploy readers that tolerate both old and new shapes.
3. Start dual-writing or switch writers only when every live reader can handle the new shape.
4. Backfill/replay in bounded, resumable batches where applicable.
5. Verify invariants and wait for the actual queue, retry, cache, scheduled-job, or client tail to drain.
6. Stop old writers/readers only after authoritative evidence says they are gone.
7. Remove old fields/paths in a later, separately approved change.

For each step, include prerequisites, verification, owner if known, and reversal/mitigation. If rollback is not safe after a step, say exactly why and define the forward-recovery or kill-switch path. Never label a destructive contract step as reversible unless it truly is.

### 8. Produce the report

Create `.skewguard/compatibility-report.md` (creating only this report file and its parent directory) unless the user asks for chat-only output. Keep it concise and evidence-led. Use the template in `references/report-template.md`.

The report must include:

- Change summary and affected boundaries.
- Evidence-backed reader/writer inventory.
- Compatibility matrix with directional pairs and verdicts.
- Timeline states considered and delayed-data horizons.
- Incompatible/unknown pairs, ranked by impact.
- Checks actually executed, checks not available, and their exact status.
- Safe deployment order, rollback limitations, cleanup gate, and human approvals.
- A clear decision: `BLOCK`, `CONDITIONAL`, or `NO KNOWN VERSION-SKEW BLOCKER`.

The decision is not a universal production-readiness verdict. It answers only whether the identified change is safe across the version-skew states that were examined. Use `CONDITIONAL` when material evidence is missing. Never use `NO KNOWN VERSION-SKEW BLOCKER` when a required pair is `UNKNOWN`.

## Output Quality Bar

A useful report answers these questions without making the reader infer them:

1. Which exact old and new versions or shapes can coexist?
2. Which writer-to-reader pair is unsafe, and what concrete operation fails?
3. What is the longest-lived copy of old data, and how is its expiry/drain proven?
4. Can a rollback read data already written by the new version?
5. What is the smallest safe order of changes, and what evidence permits each next step?

If the repository does not contain enough evidence, produce an explicit unknowns list rather than inventing an architecture.
