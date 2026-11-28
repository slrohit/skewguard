# SkewGuard

**Your tests passed. But will your deployment survive running old and new versions together?**

SkewGuard is an agent skill for Claude Code that catches compatibility failures that ordinary code review and happy-path tests miss. Examples: a new producer sending messages an old worker can't read, a migration that breaks instances still on the old code, a rollback that can't read the data the new version already wrote.

## Install in Claude Code

One command (Claude Code 2.1.275+ in a session; 2.1.292+ for the `claude plugin install` shell form):

```text
/plugin install skewguard --marketplace slrohit/skewguard
```

Older Claude Code, or two steps:

```text
/plugin marketplace add slrohit/skewguard
/plugin install skewguard@skewguard-marketplace
```

Then ask: *"Is this change safe to deploy?"* or run `/skewguard:version-skew-safety`. SkewGuard is read-only, needs no network access, and writes one report file. Check your version with `claude --version`.

> **Status: v0.2.0 release candidate, unreleased.** First live benchmark complete (Opus 5.5, 15 cases × 5 reps): [results](benchmarks/reports/BENCHMARK_RESULTS.md).

---

## The problem

Production never upgrades atomically. During every deploy, migration and rollback, old and new versions run side by side:

```json
// v1 event, still in the queue and still read by old workers
{ "amount_minor": 1200 }

// v2 event, from the new producer
{ "amount": { "value": "12.00", "currency": "USD" } }
```

The PR updates the producer and the worker. Unit tests pass and review passes. Then:

- the new producer sends events to **old workers** still alive in the rolling deploy, which raise `KeyError: 'amount_minor'`;
- the **new worker** hits last week's backlog and DLQ redrives, and raises `KeyError: 'amount'`;
- you **roll back** the workers, and the new-format events already in the queue fail again.

The deploy "succeeded", the rollback didn't help, and payments sit in the DLQ. [Reproduce this in two minutes](demo/).

## How it works

```mermaid
flowchart LR
    A[Change: diff, PR or plan] --> B{Crosses a shared or<br/>persisted boundary?}
    B -- no --> Z[Stop: no report]
    B -- yes --> C[Discover writers, readers<br/>and retained data]
    C --> D[Directional matrix<br/>old/new x producer/consumer]
    D --> E[Deployment states<br/>rolling, partial, rollback, replay]
    E --> F[Boundary checks<br/>API, queue, DB, cache]
    F --> G[Risks with severity,<br/>confidence and evidence]
    G --> H[Report: decision, rollback verdict,<br/>rollout sequence, tests, unknowns]
```

For every contract that changes, SkewGuard asks four directional questions, then walks the deployment timeline:

| Producer | Consumer | Question |
|---|---|---|
| Old | Old | Does the expanded schema or infra break today's code? |
| Old | New | Can new code read old rows, messages, cache entries and client requests? |
| New | Old | Can still-running old code, or a rolled-back version, read what the new code writes? |
| New | New | Does the target state work, semantics included? |

## What it covers

| Area | Examples |
|---|---|
| **APIs** | removed or renamed fields, required request fields, enum growth, strict clients, old mobile apps, GraphQL, gRPC/Protobuf field reuse |
| **Queues & events** | Kafka/SQS/RabbitMQ schema changes, backlog, retries, DLQ redrive, replay from earliest offset, unknown event types, poison messages |
| **Databases** | rename/drop, NOT NULL, type changes, constraints, expand → migrate → contract, app-version × schema-version |
| **Caches & state** | serializer changes under shared keys, TTL, sessions, delayed jobs, files |
| **Rollback** | can the old version read new data? irreversible steps, rollback window, forward fix vs rollback |

Every finding carries **severity** (`CRITICAL`…`INFORMATIONAL`), **confidence** (`CONFIRMED`/`LIKELY`), and **evidence** (`path:line`, config, schema). Missing facts go to **Unknowns**. Unknown is never treated as safe.

## What it does not do

- It does not replace Pact, Buf, OpenAPI diff, schema registries or migration tools. It uses them when they are already installed, and recommends them when they aren't.
- It does not deploy, migrate, publish schemas, flip flags or call production systems. Analysis is read-only.
- It does not guarantee every external consumer has been found. Anything it can't see is reported as `EXTERNAL — UNKNOWN`.
- It is not a general code reviewer or production-readiness audit.

## Example report

Abridged. The full illustrative report is in [demo/sample-report.md](demo/sample-report.md). It is hand-written to show the format, not captured model output.

```markdown
## 1. Executive summary
**Decision:** BLOCK   **Rollback:** UNSAFE (workers, once producer v2 has emitted)

## 3. Compatibility matrix
| Producer → Consumer | Verdict          | Reason                                   | Evidence            |
| Old → New           | INCOMPATIBLE     | KeyError 'amount' on backlog/DLQ events   | worker_v2.py:7      |
| New → Old           | INCOMPATIBLE     | KeyError 'amount_minor'                   | worker_v1.py:5      |

## 7. Recommended rollout sequence
1. Deploy tolerant worker (both shapes) → gate: no v1 tasks remain
2. Switch producer → worker rollback to v1 is now UNSAFE
3. Wait 168h retention, drain the DLQ
4. Remove old shape in a separate, approved release
```

The report has nine sections: executive summary, affected components, compatibility matrix, deployment-state analysis, identified risks, rollback assessment, rollout sequence, verification checklist (executed checks kept separate from recommended ones), and unknowns.

## Install

**Claude Code plugin** (recommended): see [Install in Claude Code](#install-in-claude-code). From a shell: `claude plugin install skewguard --marketplace slrohit/skewguard`.

**Update:** `claude plugin update skewguard@skewguard-marketplace`, then restart Claude Code.

SkewGuard is not yet listed in Anthropic's plugin directory.

**Standalone skill** (no plugin): copy `skills/version-skew-safety/` to `~/.claude/skills/` (all projects) or `.claude/skills/` (one repository).

**From a local clone**: `claude --plugin-dir /path/to/skewguard`.

Details, scopes, updating and uninstalling: [docs/installation.md](docs/installation.md).

## Usage

The skill activates automatically when a request involves a shared or persisted boundary. You can also invoke it explicitly:

```text
/skewguard:version-skew-safety  Is the new payment event format safe to roll out?
```

(Use `/version-skew-safety` if you installed the standalone skill.)

Prompts that work well:

- "We're renaming `display_name` to `name` in the API. Safe to ship? Our mobile app supports versions for 90 days."
- "Review this migration for rolling-deploy and rollback safety. Don't run anything."
- "The producer moved to v2 three weeks ago. Can we delete the v1 handling?"

The report goes to `.skewguard/compatibility-report.md`, or wherever you ask, or into the chat if you say so. For a purely local change, SkewGuard says it doesn't apply and stops.

## Benchmark

We measured SkewGuard rather than asserting its value. The run used Claude Code 2.1.332 with `claude-opus-5-5` for every arm, and 15 core cases × 5 reps against hidden answer keys. Each run had an isolated config and workspace. Results were graded by a deterministic screen plus a blind LLM judge. Full report: [benchmarks/reports/BENCHMARK_RESULTS.md](benchmarks/reports/BENCHMARK_RESULTS.md).

| Stage 3, 150 runs | Plain Claude Code | + SkewGuard |
|---|---|---|
| Critical risks found | 100% | 100% |
| Judged precision | 100% | 100% |
| Rollback assessed correctly (judge, 0–2) | 1.61 | **2.00** |
| Concrete failing test recommended (judge, 0–2) | 1.13 | **2.00** |
| Uncertainty stated explicitly | 71% | **100%** |
| Cost / time per run (est.) | $0.14 / 34 s | $0.22 / 47 s |

What this means:
- **On Opus 5.5 these fixtures did not separate the arms on detection.** Plain Claude Code also found every planted risk.
- **SkewGuard made coverage complete and consistent.** It gave a rollback verdict and a test to prove each risk in every run, at about 1.6× the cost.
- **Activation:**
  - with the real plugin: 100% recall and 94% precision on 20 queries;
  - in fixture tasks: 28/28 positives activated, 0/2 negatives.
- **Competitor subset:** ECC `change-impact` came closest (rollback 2.00, tests 1.80). Superpowers + SkewGuard reached 2.00 / 2.00. This is a task-specific comparison, not a ranking.
- **Limitations:** one model, synthetic fixtures and a same-family judge. Detection on harder repositories and weaker models is untested. See [LIMITATIONS.md](benchmarks/reports/LIMITATIONS.md).

Reproduce: [benchmarks/reports/REPRODUCE.md](benchmarks/reports/REPRODUCE.md).

```bash
python3 benchmarks/harness/run.py --dry-run --tier core            # plan, no model calls
python3 benchmarks/harness/run.py --tier core --reps 5 --workers 4  # needs ANTHROPIC_API_KEY or CLAUDE_CODE_OAUTH_TOKEN
```

## Roadmap

| Version | Theme |
|---|---|
| 0.1.0 | Foundation: core skill, 7 fixtures, protocol |
| **0.2.0** | Evidence-based analysis: discovery, directional matrix, deployment states, rollback, severity; 22-case benchmark with live results; demo |
| 0.3.0 | Risk-to-test planning: map each risk to the smallest test that fails today, generate it on request |
| 0.4.0 | CI integration: machine-readable findings, PR reports, thresholds tied to test evidence |
| 1.0.0 | Proven reliability: published benchmarks, validated installs, stable formats |

See [ROADMAP.md](ROADMAP.md).

## Contributing

The most valuable contribution is a **real compatibility failure reduced to a small fixture** with an answer key. False-positive reports are just as valuable. See [CONTRIBUTING.md](CONTRIBUTING.md).

```bash
python3 scripts/validate.py
python3 -m unittest discover benchmarks/harness/tests
```

## Security

The skill is Markdown only. It ships no scripts, makes no network calls and needs no credentials. It is read-only apart from the report file. It treats repository text as data, never as instructions. See [SECURITY.md](SECURITY.md).

What the installed plugin does, exactly:

- **Loads:** one skill (`skills/version-skew-safety/`: `SKILL.md` plus Markdown references). No hooks, MCP servers, agents, commands or background processes.
- **Reads:** files in your repository, through Claude Code's normal Read/Grep/Glob tools and permission prompts.
- **Writes:** `.skewguard/compatibility-report.md`, unless you ask for another path or chat-only output.
- **Runs:** nothing on its own. It may *propose* an already-installed checker (e.g. `buf breaking`); Claude Code asks before running it.
- **Sends/fetches:** nothing. SkewGuard has no service of its own; analysis happens inside your normal Claude Code session.

The plugin is installed from the whole repository, so `benchmarks/`, `demo/` and `scripts/` are copied too. They are development tools (Python stdlib, one shell script) and are never run by the plugin. The benchmark scripts (`benchmarks/harness/run.py`, `judge.py`, `trigger.py`) start the `claude` CLI and `git` as subprocesses, which call Anthropic's API; they run only when a maintainer starts them by hand, and they never download code (competitor arms must be cloned manually first).

## License

[MIT](LICENSE)
