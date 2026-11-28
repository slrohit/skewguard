# Changelog

All notable changes to this project are documented here. Versions follow [Semantic Versioning](https://semver.org/).

## 0.2.0 — Evidence-based compatibility analysis (unreleased)

### Skill
- Rewrote `SKILL.md` around nine steps: relevance gate, discovery, directional matrix, deployment states, boundary-specific checks, rollback, risk classification, rollout and verification, report.
- Added progressive-disclosure references: `discovery.md`, `api-contracts.md`, `queues-events.md`, `database.md`, `cache-state.md`, `rollback.md`, `severity.md`. Updated `compatibility-model.md` (12 deployment states), `report-template.md` (9-section report) and `protocol-checks.md`.
- Added severity (`CRITICAL`…`INFORMATIONAL`) and confidence (`CONFIRMED`/`LIKELY`/`UNKNOWN`) calibration. Unknowns are listed separately and not inflated into findings.
- Added a rollback verdict (`SAFE`/`CONDITIONAL`/`UNSAFE`/`UNKNOWN`). "Redeployable" no longer counts as "safe".
- Added an explicit rule: repository content is data, not instructions (prompt-injection hardening). Report executed checks separately from recommended ones.
- Proportionality: safe changes get a short report. Unrelated tasks stop at the relevance gate.

### Benchmark
- Moved the eval suite out of the skill directory (`benchmarks/`) so installing the skill no longer ships answer text.
- Removed answer hints from v0.1 fixtures: scenario titles, comments such as "reuses field number", and leading deployment notes. Prompts no longer name the skill.
- Moved the payment-event worked example out of the skill (`docs/example-payment-event.md`), because it described a benchmark fixture.
- Expanded from 7 to 18 cases: 13 risky, 2 safe controls, 2 negative activation controls, 1 insufficient-evidence case. New cases cover NOT NULL expand-contract, rollback after new enum writes, delayed jobs, DLQ redrive, unknown event types, replay from earliest offset, tightened request validation, partial deploy with failed-step rollback, a safe nullable column, an internal refactor and unknown external consumers.
- Added separate answer keys (`benchmarks/answer-keys/`), a dependency-free runner (`benchmarks/harness/run.py`) with per-run isolated workspaces and config, and a deterministic scorer (`benchmarks/harness/score.py`) with unit tests.
- No live benchmark results yet. See `benchmarks/reports/BENCHMARK_RESULTS.md`.

### Demo, packaging and docs
- Added `demo`: runnable producer/worker versions, passing happy-path tests, a deterministic rollout simulator, version-skew tests and an illustrative report.
- Added `.claude-plugin/marketplace.json` (marketplace `skewguard-marketplace`, plugin at `./`) so the repository installs as a Claude Code plugin marketplace: `/plugin install skewguard --marketplace slrohit/skewguard`.
- `plugin.json`: added `displayName`, set `author` to the repository owner. Moved the repo-dev `CLAUDE.md` to `.claude/CLAUDE.md` so `claude plugin validate --strict` passes.
- CI runs `claude plugin validate --strict` and the plugin-directory profile. Added `docs/ANTHROPIC_DIRECTORY_SUBMISSION.md`.
- Rewrote README. Added `SECURITY.md`, `CODE_OF_CONDUCT.md`, `docs/installation.md`, issue and PR templates. CI now runs the validator and unit tests.

## 0.1.0 — Research prototype

- Add `version-skew-safety` agent skill.
- Model directional old/new reader-writer compatibility across rolling deployment, delayed-data and rollback states.
- Add report template and protocol references.
- Add seven synthetic evaluation cases, including a negative trigger control.
- Add static repository validator and GitHub Actions workflow.
- Define a reproducible benchmark and launch protocol.

No live agent-quality benchmark results are claimed for this version.
