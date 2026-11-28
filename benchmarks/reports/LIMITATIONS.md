# Benchmark limitations

Read these before interpreting any number in BENCHMARK_RESULTS.md.

## Construct validity
- **Synthetic fixtures.** Cases are small (3–8 files) and written by the SkewGuard authors. Real repositories are larger and noisier, and their critical evidence is harder to find. Results probably overstate absolute performance for all arms.
- **Author bias.** The authors of the skill also wrote the cases and answer keys. Fixture identifiers are checked against the skill text (`scripts/validate.py`), but the *concepts* overlap by design. Held-out, independently authored cases are required before a public claim.
- **Static analysis only.** Shell, subagents and web tools are denied for every arm. Workflows that rely on running tests or subagents, such as Superpowers or gstack, are measured outside their normal operating mode.

## Observed in the 2026-11-28 run
- **Ceiling effect.** Every arm, including plain Opus 5.5, found 100% of planted critical risks. The suite cannot currently show whether SkewGuard improves *detection*. It shows differences only in rollback analysis, test recommendations, uncertainty and cost. Harder fixtures (larger repos, distractors, subtle semantic drift) and weaker models are needed.
- **One model.** Every arm and the judge used `claude-opus-5-5`. Results may differ on Sonnet or Haiku, where a structured skill may matter more.
- **Upstream vs real-plugin triggering.** skill-creator's `run_eval.py` tests the description as a temporary project command. With that method recall was 33%; with the real plugin it was 100%. We report both. Neither uses real repository context.
- **Parallel execution.** Stages 3 and 4 and the natural-activation runs used 3–5 concurrent sessions. Per-run duration includes some contention. Token and cost figures are unaffected.
- **Cost figures are estimates.** `total_cost_usd` is Claude Code's list-price estimate. The runs were billed to a subscription token.
- **Harbor not run.** Container-isolated cross-checking was skipped because Docker was not running and the session was unattended.

## Measurement
- **Deterministic screen.** `score.py` matches regex groups within a three-paragraph window. It can miss correct findings phrased unusually, and it can credit a passing mention. It does not measure precision; `judge.py` does, but only on judged runs.
- **LLM judge.** The judge is a Claude model grading Claude outputs (same-family bias). Redaction hides SkewGuard labels, but report structure can still reveal the arm. A sample of judged runs must be reviewed by hand, and disagreements must be reported.
- **Forced vs natural invocation.** Suite A uses forced invocation for skill arms (slash command) to isolate instruction quality. Real use depends on natural activation, which is measured separately (Suite B and `--invocation natural`).
- **Small n.** With 3–5 repetitions per case, per-case pass rates have wide confidence intervals. We report Wilson 95% intervals and make no significance claims without a paired test.

## Isolation
- Workspaces live in `$TMPDIR`. The agent has no shell, but `Read`/`Glob` with a guessed absolute path could reach a sibling run's temporary directory while it exists. Up to 5 runs executed concurrently. Workspace names are random temporary directories, and each is deleted after its run. This limits the exposure but does not eliminate it. No transcript showed an access outside the run's own workspace, but this was not exhaustively audited.
- No network sandbox. Web tools are denied, but this is not network isolation. Harbor (Docker) is the stronger configuration and is documented as a cross-check.
- Fresh `CLAUDE_CONFIG_DIR` removes user plugins, skills, settings and memory. Whether any global managed policy on the host still applies has not been verified.

## Competitors
- Competitor arms load only the skills selected as most relevant (see `harness/arms.json`). This is a task-specific comparison on version-skew questions, not a ranking of those projects.
- gstack was not evaluated. Its review skills require installed binaries and shell access, which the protocol denies.
- Superpowers runs as a whole plugin with natural invocation, because its SessionStart hook is how it selects skills. It has no single skill to force.

## Completeness
Any run whose `metadata.json` has `"complete": false` (budget stop, errors) is partial and is labelled as such wherever it is cited.
