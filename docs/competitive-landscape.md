# Competitive landscape (research snapshot: 2026-11-28)

This is a scoped scan of prominent AI coding-agent skill projects and adjacent tools, not a claim that every repository on GitHub has been exhaustively reviewed. Stars are third-party-reported snapshots and are not active-user or quality measurements.

## Existing projects and overlap

| Project | Existing strength | What SkewGuard should not claim |
|---|---|---|
| [Superpowers](https://github.com/obra/superpowers) | Brainstorming, plans, worktrees, TDD, systematic debugging, verification-before-completion, review and branch finishing | Do not claim to invent a full engineering lifecycle or evidence-before-completion workflow |
| [Matt Pocock skills](https://github.com/mattpocock/skills) | Domain modeling, TDD, diagnosing bugs, codebase design, issue/spec-aware code review, PR structure and handoffs | Do not claim that planning, spec traceability, code review or PR evidence are missing from the ecosystem |
| [Ponytail](https://github.com/DietrichGebert/ponytail) | Minimal implementation discipline and a review workflow that examines bugs, security, load, tests, speed and code to remove | Do not position this as another generic review or YAGNI skill |
| [Everything Claude Code](https://github.com/affaan-m/ECC) | Broad plugin collection including change-impact analysis and database-migration workflows | Do not claim change-impact, migrations, or broad engineering automation are absent |
| [gstack](https://github.com/garrytan/gstack) | Product/engineering planning, architecture review, code review, browser/API QA and shipping workflows | Do not claim to simulate an engineering team or provide end-to-end QA first |
| [Addy Osmani agent skills](https://github.com/addyosmani/agent-skills) | Production-oriented lifecycle skills, including review, TDD and shipping/launch | Do not claim release checklists, rollout, feature flags or launch quality gates are new |
| [Graphify](https://github.com/Graphify-Labs/graphify) | Builds/querys a codebase knowledge graph and exposes affected-node traversal | Do not claim to be a novel dependency-graph generator |
| [Pact](https://docs.pact.io/) | Consumer/provider contract testing for HTTP and messaging integrations | Do not claim to replace contract-test frameworks |
| [agent-skill-eval](https://github.com/tardigrde/agent-skill-eval) and [SkillsBench](https://www.thebenchmark.company/) | End-to-end or benchmark evaluation of skills/agents | Do not build another generic skill benchmark as the main product |

## Candidate gap

The proposed wedge is deliberately narrower than "production readiness": **explicit, directional compatibility analysis over a deployment timeline**.

Examples of questions the workflow forces the agent to answer:

- Can new producers emit payloads while old consumers are still running?
- Can new consumers process old queued messages, retry payloads and DLQ replays?
- Can old application versions use the expanded schema during a rolling deploy?
- Can a rolled-back binary read data that the new binary has already written?
- How long can the old shape survive in mobile clients, cache entries, delayed jobs, object storage or queues?
- What evidence—not assumption—permits the old contract to be removed?

The gap is not "nobody does backwards compatibility." Existing tools, skills and engineering methods do. The opportunity is to make these temporal pairs and rollback states a first-class, portable agent workflow, with a reproducible benchmark focused on version-skew failures.

## Why this is technically credible

USENIX SREcon26 published a talk by Robbie Ostrow of OpenAI titled [Escaping Version Skew: Formalizing Compatibility in a World of Partial Rollouts](https://www.usenix.org/conference/srecon26americas/presentation/ostrow). Its synopsis describes how non-atomic deployments leave multiple versions running and how a wire-format change can break in-flight requests, queues, caches or databases.

Pact's own documentation describes contract testing across application integration boundaries, including HTTP and queue messages, and highlights avoiding version conflicts in multi-service systems: [Pact introduction](https://docs.pact.io/).

## Positioning statement

**SkewGuard finds the compatibility gaps between versions that coexist during deployment and rollback.** It uses existing contract and schema checkers when available; its contribution is the version-pair model, the temporal workflow, the evidence report and the evaluation cases.

## Limits of this research

- Public skill registries are fragmented and change quickly.
- Search results may omit private, new or poorly indexed repositories.
- Some skills are duplicated across registries or included in much larger plugins.
- Star counts change frequently and should be rechecked at launch.
- A skill's README is not proof that the skill performs well; live benchmark evidence is still required.
