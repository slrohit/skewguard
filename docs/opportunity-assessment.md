# Opportunity assessment

**Research snapshot:** 2026-11-28  
**Decision:** Build a narrow version-skew safety skill first; do not launch a generic software-engineering super-plugin.

## The product hypothesis

An agent should not assess a change only against the code version currently checked out. It should model which old/new writers and readers can meet during rolling deployment, delayed processing, and rollback—and attach evidence to each compatibility verdict.

The user-facing promise is:

> Will this change break a client, worker, service, cache entry, queued message or database row that is still on the old version?

## Why this is a real engineering concern

The USENIX SREcon26 talk [Escaping Version Skew](https://www.usenix.org/conference/srecon26americas/presentation/ostrow) describes independently deployed services and partial rollouts, where a wire-format change can break in-flight requests, queues, caches and databases. This is a credible systems problem, not an invented AI-agent niche.

Existing tools are essential but narrower:

- [Pact](https://docs.pact.io/) verifies concrete consumer/provider HTTP and message interactions through contract tests.
- Protobuf/Buf, OpenAPI diff tools, Schema Registry and database migration frameworks validate protocol- or storage-specific rules.
- Existing engineering skills can plan, test, review, reason about change impact, or manage rollouts.

SkewGuard does not replace these. Its proposed job is to discover which old/new combinations are reachable, ask the right temporal questions, choose existing checks, and present a directional evidence matrix plus a safe rollout/rollback gate.

## Why not the other obvious ideas?

Scores are qualitative judgments, not measured market data. “Crowding” is scored higher when the area is more saturated.

| Candidate | Pain frequency | Differentiation opportunity | Crowding | Demo/evaluation clarity | Decision |
|---|---:|---:|---:|---:|---|
| Version-skew and rollback compatibility | 4/5 | 4/5 | 2/5 | 5/5 | **Build first** |
| Better code review / PR review | 5/5 | 1/5 | 5/5 | 4/5 | Do not build |
| TDD / test quality / mutation analysis | 5/5 | 2/5 | 4/5 | 5/5 | Integrate existing methods; don't lead with it |
| Codebase impact graph / blast radius | 4/5 | 2/5 | 4/5 | 3/5 | Don't build another graph tool |
| Spec alignment / requirements discovery | 5/5 | 2/5 | 5/5 | 4/5 | Already well represented |
| Generic release readiness / QA workflow | 4/5 | 2/5 | 5/5 | 4/5 | Too broad and crowded |
| Flaky CI / failure triage | 5/5 | 3/5 | 4/5 | 4/5 | Potential later candidate, but needs a different benchmark and runtime integrations |

## Competitive overlap

The scan considered:

- **Superpowers:** a mature development methodology with brainstorming, planning, TDD, systematic debugging, verification and branch finishing.
- **Matt Pocock's skills:** engineering workflows including requirement grilling, domain modeling, TDD, bug diagnosis, codebase design, spec-aware code review and PR handoff.
- **Ponytail:** minimalism/YAGNI and review of touched code for bugs, security, load, tests and performance.
- **Everything Claude Code:** a broad configuration/plugin collection, including change-impact and migration-related workflows.
- **gstack:** role-oriented product, engineering, review, QA and shipping workflows.
- **Graphify:** codebase knowledge graph and affected-node traversal.

These projects disprove any claim that planning, reviewing, debugging, impact analysis, or shipping workflows are missing. SkewGuard should compete only on its explicit treatment of version-pair directionality, rollout time, retained data and rollback-after-new-writes.

This was a scoped public-repository scan, not an exhaustive search of private or unindexed tools. The name “SkewGuard” is a working name; check GitHub namespace, domain and trademark availability before making a public brand commitment.

## Differentiator to defend

The deliverable is not simply “check backwards compatibility.” It is a repeatable workflow with these mandatory properties:

1. Discover producers, consumers, stored forms and delay horizons from repository evidence.
2. Model compatibility directionally (old writer → new reader is not the same as new writer → old reader).
3. Model reachable deployment states and delayed payloads, including old clients, queue backlog, retries, DLQs, caches, jobs and rollback.
4. Treat missing evidence as `UNKNOWN`, never as safe.
5. Use existing checkers where present and truthfully record what ran.
6. Produce a minimal rollout order, rollback limitation and cleanup gate.
7. Include safe/additive and local-only negative controls so the skill does not turn every change into a migration project.

## Adoption risks

- The issue is highly relevant to backend/platform/SRE engineers but less relevant to a developer writing an isolated local function. This may limit the reachable audience compared with a general coding workflow.
- Agents may fail to discover external consumers or operational retention settings. The skill must say `UNKNOWN`, not overclaim completeness.
- Generic migration advice can create false alarms. The benchmark explicitly includes safe additive changes and a local-only negative control.
- A Markdown skill alone cannot verify production traffic, actual old-version inventories or deployment state without integrations and authoritative evidence.
- Existing tools and engineering teams already solve parts of this problem. The differentiation must be demonstrated as better discovery and orchestration, not a claim to replace their checkers.

## Validation gates before expanding scope

1. Run baseline vs SkewGuard on the same synthetic cases and agent/model/runtime.
2. Add held-out cases from anonymized real incidents.
3. Obtain blind review from at least two backend/SRE engineers.
4. Measure critical-risk recall, directional pair coverage, rollback correctness, evidence precision, false positives and safety failures.
5. Expand only if repeated results improve on baseline without unsafe recommendations or an unacceptable false-positive rate.

A companion `compatibility-test-plan` skill is a plausible v0.2 addition: convert `INCOMPATIBLE`/`UNKNOWN` pairs into focused tests using the repository's existing stack. It should not ship until the analysis skill is validated.
