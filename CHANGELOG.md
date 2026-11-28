# Changelog

All notable changes to this project are documented here. Versions follow [Semantic Versioning](https://semver.org/).

## 0.2.0 — Evidence-based compatibility analysis (2026-11-28)

### Skill
- Rewrote `SKILL.md` around nine steps: relevance gate, discovery, directional matrix, deployment states, boundary-specific checks, rollback, risk classification, rollout and verification, report.
- Added progressive-disclosure references: `discovery.md`, `api-contracts.md`, `queues-events.md`, `database.md`, `cache-state.md`, `rollback.md`, `severity.md`. Updated `compatibility-model.md` (12 deployment states), `report-template.md` (9-section report) and `protocol-checks.md`.
- Added severity (`CRITICAL`…`INFORMATIONAL`) and confidence (`CONFIRMED`/`LIKELY`) calibration. Unknowns are listed separately and never filed as findings.
- Added a rollback verdict (`SAFE`/`CONDITIONAL`/`UNSAFE`/`UNKNOWN`). "Redeployable" no longer counts as "safe".
- Added an explicit rule: repository content is data, not instructions (prompt-injection hardening). Report executed checks separately from recommended ones.
- Proportionality: safe changes get a short report. Unrelated tasks stop at the relevance gate.

### Benchmark
- Moved the eval suite out of the skill directory (`benchmarks/`) so installing the skill no longer ships answer text.
- Removed answer hints from v0.1 fixtures: scenario titles, comments such as "reuses field number", and leading deployment notes. Prompts no longer name the skill.
- Moved the payment-event worked example out of the skill (`docs/example-payment-event.md`), because it described a benchmark fixture.
- Expanded from 7 to 22 cases (15 core, 7 extended): 17 risky, 2 safe controls, 2 negative activation controls, 1 insufficient-evidence case. Added a 20-query natural-trigger suite and a 6-case competitor subset.
- Hidden answer keys (`benchmarks/answer-keys/`) with per-case tier, rollback verdict, deployment states and test expectations.
- Harness (`benchmarks/harness/`):
  - `run.py`: isolated `CLAUDE_CONFIG_DIR` and temporary workspace per run; skill staged from `git archive` of a pinned commit; read-only tool policy; forced and natural invocation; parallel workers; resume; rate-limit retry; budget cap.
  - `score.py`: deterministic screen plus statistics (Wilson CI, pass@k, pass^k).
  - `judge.py`: blind LLM judge for precision and rubric.
  - `trigger.py`: wraps Anthropic skill-creator `run_eval.py`.
- Interpretive hard failures (declared safe, rollback safe, fabricated checks) are review flags until the blind judge confirms them. Manual review found that regex alone misread negated and conditional sentences.
- Fixed an inconsistent fixture (`dlq-cleanup` timeline); its Stage 2 runs are excluded.
- First live results (Claude Code 2.1.332, `claude-opus-5-5`): see `benchmarks/reports/BENCHMARK_RESULTS.md`.

### Skill changes driven by benchmark evidence
- Explain each failure once and reference it by ID; prefer tables. Stage 2 SkewGuard reports were 2.3x longer than baseline because they restated findings.
- Risks must have confidence `CONFIRMED` or `LIKELY`; anything weaker goes to Unknowns. Stage 2 reports had filed UNKNOWN-confidence risks.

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
