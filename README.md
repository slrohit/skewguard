# SkewGuard

**Test the versions production runs together, not just the version in your branch.**

SkewGuard is an open, portable agent skill for finding compatibility failures caused by rolling deployments, old clients, queue backlogs, delayed jobs, cached payloads, schema changes, and rollbacks.

It asks a question ordinary code review often misses:

> Which old and new writers and readers can meet in production over time—and what happens when they do?

## Why this exists

A change can pass every test against the current branch and still fail during a real rollout. Production is not upgraded atomically: old and new service instances overlap; mobile clients update later; queues retain old messages; retries and scheduled jobs outlive a deploy; and rollback can make old code read data written by new code.

SkewGuard turns those temporal combinations into an evidence-backed compatibility matrix and a staged change plan.

## What it checks

- REST/GraphQL clients and servers
- Protobuf/gRPC contracts
- Kafka and other event/queue payloads
- Database schema ↔ application-version combinations
- Cache and session serialization
- Persisted jobs, retries, DLQs, scheduled work, files and exports
- Rollback after new-format data has been written

## Install

Install the skill with the Agent Skills CLI:

```bash
npx skills add <github-owner>/skewguard --skill version-skew-safety --agent claude-code
```

Replace `<github-owner>` with the GitHub account or organization that hosts the repository. The same skill format can be installed into other compatible agents supported by the CLI.

For local Claude Code development, clone the repository and load it as a plugin directory:

```bash
git clone https://github.com/<github-owner>/skewguard.git
cd skewguard
claude --plugin-dir .
```

## Try it

Open Claude Code in a service repository and ask:

```text
We are renaming `amount_minor` to `amount` in the payment event.
Workers deploy independently and messages can remain in the queue for a week.
Review this for version-skew and rollback safety. Do not change code.
```

SkewGuard should inspect the actual producers, consumers, serialization, queue settings, deployment instructions and tests. It then creates:

```text
.skewguard/compatibility-report.md
```

The report includes:

1. An evidence-backed inventory of readers and writers.
2. A directional compatibility matrix (old → new, new → old, and rollback paths).
3. The rollout timeline and delayed-data horizons.
4. Confirmed incompatibilities and unknowns.
5. Executable checks that ran, checks that were unavailable, and what each proves.
6. A safe rollout sequence, rollback limitations and the evidence required before cleanup.

## The core idea

Compatibility is directional and temporal.

For a message boundary, checking `old writer → new reader` does not prove `new writer → old reader`. A rolling deploy can expose both directions. A rollback can create a third path: **new data → rolled-back old reader**.

For every boundary, SkewGuard identifies reachable version pairs and labels them:

- `SAFE_WITH_EVIDENCE`
- `INCOMPATIBLE`
- `UNKNOWN`
- `NOT_APPLICABLE`

Unknown is not safe. A schema diff is not proof of semantic compatibility. A green current-version test suite is not proof that old and new versions can coexist.

## What SkewGuard is not

- Not a replacement for Pact, Buf, OpenAPI diff tools, Schema Registry checks or migration frameworks.
- Not a generic code-review skill or a complete production-readiness audit.
- Not permission to run production migrations, publish schemas, change feature flags or deploy.
- Not a guarantee that every external consumer has been discovered.

It decides which compatibility relationships need checking, uses the repository's existing checkers where available, and records the evidence and unknowns. It is read-only by default apart from writing its report.

## Benchmark it, don't take our word for it

The repository includes seven evaluation cases: mobile/API skew, queue producer/worker skew, database rollback, cache rollback, protobuf field-number reuse, a safe additive API change, and a negative control with no shared boundary.

We use the existing [`agent-skill-eval`](https://github.com/tardigrde/agent-skill-eval) harness rather than inventing a benchmark runner. It can invoke the real agent CLI, compare with-skill vs without-skill behavior, repeat stochastic runs, and capture quality, token and time data.

```bash
pip install agent-skill-eval
agent-skill-eval validate skills/version-skew-safety/evals/evals.json
agent-skill-eval run \
  --skill ./skills/version-skew-safety \
  --evals ./skills/version-skew-safety/evals/evals.json \
  --agent claude-code \
  --runs 5
```

See [`benchmarks/protocol.md`](benchmarks/protocol.md) for the comparison arms, scoring rubric, controls and reporting rules. No benchmark result is claimed until the run has actually been completed and its artifacts published.

## Project status and roadmap

This is a research prototype, not a proven production gate. See the [opportunity assessment](docs/opportunity-assessment.md), [`CHANGELOG.md`](CHANGELOG.md), [`ROADMAP.md`](ROADMAP.md), and the [launch playbook](docs/launch-playbook.md). The first milestone is independent engineers validating it against real changes, not a star-count target.

## Repository layout

```text
skewguard/
├── .claude-plugin/plugin.json
├── skills/version-skew-safety/
│   ├── SKILL.md
│   ├── references/
│   └── evals/
├── benchmarks/
├── docs/
└── scripts/validate.py
```

## Security and safety

Review a skill before installing it. SkewGuard does not require network access or a service credential. It must not run production commands, mutate a database, publish a schema, deploy, or change feature flags. Any proposed code or config edits require explicit user approval.

## Status

**Early research prototype — v0.1.0.** The workflow, fixtures and static validation are in place. The live Claude Code benchmark and public GitHub release are pending; see [`benchmarks/RESULTS.md`](benchmarks/RESULTS.md).

## Contributing

Good contributions add a reproducible compatibility failure, a minimal fixture, an explicit expected finding, and a check that distinguishes a real blocker from a false positive. Read [`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

MIT. See [`LICENSE`](LICENSE).
