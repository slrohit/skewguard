# Benchmark execution status

Updated: 2026-11-28

| # | Workstream | State | Notes |
|---|---|---|---|
| 1 | Repository audit | COMPLETED | v0.1.0 = `216f0b7` (only commit, no tags). The v0.2 work was uncommitted on `feat/v0.2-evidence-analysis`. |
| 2 | Benchmark harness setup | COMPLETED | Own runner (config-isolated, read-only, stream telemetry); skill-creator `run_eval.py` for triggers; agent-skill-eval 0.14.0 validated, native backend rejected (see benchmarks/README.md); Harbor installed, needs Docker + API key |
| 3 | Three-case smoke test | BLOCKED | Isolated runs need `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN`; probe with a fresh config returned `api_error` |
| 4 | Full evaluation (Stage 2: 15 core × 2 arms × 3) | NOT STARTED | Needs auth + budget approval |
| 5 | Benchmark analysis | NOT STARTED | |
| 6 | Skill improvements | NOT STARTED | Driven by Stage 2 failures only |
| 7 | Regression evaluation (Stage 3: × 5 reps) | NOT STARTED | |
| 8 | Competitor comparison (Stage 4) | IN PROGRESS | Repos cloned and pinned, arms defined; gstack marked unavailable; runs not started |
| 9 | Demo improvements | COMPLETED | `demo/`: schemas, recorded messages, `demo.sh`; found and fixed a decimal-scale bug in `producer_v2` |
| 10 | CI and security | COMPLETED | Actions pinned by SHA, least privilege, gitleaks, shellcheck, manual paid workflow |
| 11 | Documentation and final report | IN PROGRESS | Results sections pending real runs |

## Pinned versions

| Component | Version |
|---|---|
| Claude Code | 2.1.332 |
| OS | macOS 26.2 (arm64) |
| agent-skill-eval | 0.14.0 (+ harbor 0.26.0) |
| anthropics/skills (skill-creator) | e4bb5d960d87126ff3b3a8af1a104b7db67560ba |
| obra/superpowers | 22f0b463e7a5e579904dd6211a520321035526f7 |
| mattpocock/skills | bbadaa631c37af594e5a05c9cefacd9956136b18 |
| DietrichGebert/ponytail | ebd8654c2c627f721eb8f9c0d1bd4090a29f9e10 |
| garrytan/gstack | 09e2f44f270a9fe6aa510b73049441957b593451 (not runnable under protocol) |
| affaan-m/everything-claude-code | 4adeee6732a12d1540f49a4d50a38ce8c97f9a53 |
