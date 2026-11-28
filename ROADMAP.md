# Roadmap

Theme: **make AI-generated code safer to ship.** Every addition must solve a distinct, recurring problem, fit this theme, and come with a reproducible benchmark that shows an improvement. Features that don't meet that bar are rejected, however popular they might be.

## 0.1.0 — Foundation (released)

- [x] Version-skew skill, references, 7 fixtures, benchmark protocol, static validator

## 0.2.0 — Evidence-based compatibility analysis (this branch)

- [x] Compatibility discovery with explicit external unknowns
- [x] Directional old/new × producer/consumer matrix
- [x] Deployment-state model (rolling, partial failure, rollback after writes, replay, delayed data, long-lived clients)
- [x] Boundary references: API/GraphQL/Protobuf, queues/events, databases, caches/sessions/jobs
- [x] First-class rollback verdict
- [x] Severity and confidence calibration, nine-section report
- [x] 22-case benchmark (15 core) with hidden answer keys, isolated runner, deterministic screen, blind judge, trigger suite
- [x] Queue demo with simulator and version-skew tests
- [x] Plugin marketplace packaging
- [x] **Release gate:** baseline vs SkewGuard live run (15 core × 5 reps, Opus 5.5) and published results
- [ ] **Release gate:** install from GitHub verified on a clean machine

## 0.3.0 — Risk-to-test planning

"Don't just tell me what might break. Tell me how to test it."

- Map each `INCOMPATIBLE` or `UNKNOWN` pair to the smallest test that fails today: old-payload fixture against the new reader, new payload against the old reader, old app against the migrated schema, rollback reader against new data.
- Detect the repository's test framework and existing fixtures, and propose tests in that style.
- Generate test code only when asked. Run only safe local tests, only when authorized.
- Report executed results separately from proposed tests.
- Benchmark: does the proposed test fail on the seeded bug and pass on the fix? The scorer will run it.
- Open question: a separate `compatibility-test-plan` skill, or a mode of the core skill? Decide with benchmark data on context cost.

## 0.4.0 — CI and release integration (optional layer)

- Machine-readable findings (JSON schema), produced alongside the Markdown report.
- GitHub Action that posts a compatibility report on PRs touching contract files.
- Release thresholds tied to **evidence**: failing skew tests or confirmed findings, not an AI severity label alone.
- Interop with Pact, Buf, OpenAPI diff and schema-registry results as inputs.
- Constraint: the core skill keeps working with no CLI, server or runtime.

## 1.0.0 — Production-ready toolkit

Exit criteria are about quality, not features:

- Published, reproducible benchmark meeting the pre-registered thresholds against baseline, with held-out, independently authored cases.
- Blind review by at least two backend/SRE engineers.
- Install validated on Claude Code plus at least one other Agent Skills client.
- Stable report and JSON formats with a compatibility policy for SkewGuard itself.

## Candidate modules (evaluated, not committed)

Each must pass the seven questions in [CONTRIBUTING.md](CONTRIBUTING.md#proposing-a-new-module): migration safety deep-dive, release readiness, contract evolution, rollback verification.
