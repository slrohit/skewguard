# Contributing

SkewGuard should stay narrow, evidence-driven and useful across repositories.

## High-value contributions

- A minimal fixture that reproduces a real mixed-version failure.
- A new protocol-specific compatibility check with authoritative references.
- An evaluation case that catches a current false negative or false positive.
- A correction to a rollout or rollback pattern with clear reasoning and tests.

## Required for a new evaluation case

1. A small, self-contained fixture.
2. A prompt that a developer would realistically ask.
3. An expected output that names the seeded risk and the evidence needed.
4. At least one check that would fail if the critical risk were missed.
5. A negative/additive control where useful, to prevent checklist inflation.
6. A note describing what the case does not prove.

## Quality rules

- Never invent deployment facts, consumers, tool output or benchmark results.
- Prefer observed file/symbol evidence over generic checklists.
- Preserve a read-only default for production-facing workflows.
- Do not turn this into a generic code reviewer, system-design assistant or deployment orchestrator.
- Do not add a dependency solely to make an eval pass.
- Pin versions and cite primary documentation for protocol-specific advice.

## Local validation

```bash
python3 scripts/validate.py
```

When `agent-skill-eval` is installed, also run:

```bash
agent-skill-eval validate skills/version-skew-safety/evals/evals.json
```

Before submitting, include the validation output and describe any live-agent benchmark you ran with exact model, agent and harness versions.
